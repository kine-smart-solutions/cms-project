"""
One-off migration: turn every legacy 'hero' block into a one-slide
'hero_slider', so the deprecated HeroBlock can be retired.

Runs through the real Wagtail models rather than a data migration, because
page content is versioned: assigning to page.body and publishing a revision
keeps the admin's editing view and the live page in step. A raw-SQL migration
would update the live row and leave the latest revision holding the old block,
so the next admin save would silently resurrect it.

Every other block on the page is passed through untouched.

Idempotent -- pages with no 'hero' block are skipped.

Usage:
    python manage.py convert_hero_to_slider            # all tenants, dry run
    python manage.py convert_hero_to_slider --apply
    python manage.py convert_hero_to_slider --apply --schema=bwsmb
"""
from django.core.management.base import BaseCommand
from django_tenants.utils import get_tenant_model, schema_context

# The old hero hard-coded rgba(1, 67, 85, 0.66) in each tenant's CSS. Carry
# that across as explicit block data so the page looks identical afterwards.
LEGACY_OVERLAY = {
    "overlay_type": "color",
    "overlay_color": "#014355",
    "overlay_color_end": "#0681ae",
    "overlay_direction": "to bottom",
    "overlay_opacity": 66,
}


def convert_page(page):
    """Returns the rebuilt body, or None when there is no hero to convert."""
    new_body = []
    converted = 0

    for block in page.body:
        if block.block_type != "hero":
            # Untouched: gallery, text, card_grid, downloads, contact form...
            new_body.append((block.block_type, block.value))
            continue

        value = block.value
        image = value.get("background_image")
        if image is None:
            # A slide requires an image; leave this one alone rather than
            # producing invalid content.
            new_body.append((block.block_type, block.value))
            continue

        new_body.append((
            "hero_slider",
            {
                "slides": [{
                    "image": image,
                    "heading": value.get("heading") or "",
                    "subheading": value.get("subheading") or "",
                    **LEGACY_OVERLAY,
                }],
                "autoplay": True,
                "interval": 5,
            },
        ))
        converted += 1

    return (new_body, converted) if converted else None


class Command(BaseCommand):
    help = "Convert legacy 'hero' blocks into one-slide 'hero_slider' blocks."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true", help="Write changes (default is a dry run).")
        parser.add_argument("--schema", default=None, help="Limit to one tenant schema.")

    def handle(self, *args, **options):
        from apps.pages.models import FlexPage

        tenants = get_tenant_model().objects.exclude(schema_name="public")
        if options["schema"]:
            tenants = tenants.filter(schema_name=options["schema"])

        total = 0
        for tenant in tenants:
            with schema_context(tenant.schema_name):
                for page in FlexPage.objects.all():
                    result = convert_page(page)
                    if result is None:
                        continue
                    new_body, converted = result
                    total += converted

                    kept = len(new_body) - converted
                    self.stdout.write(
                        f"  {tenant.schema_name}: '{page.title}' -- "
                        f"{converted} hero -> hero_slider, {kept} other block(s) preserved"
                    )

                    if options["apply"]:
                        page.body = new_body
                        page.save()
                        page.save_revision().publish()

        if not total:
            self.stdout.write(self.style.SUCCESS("Nothing to convert."))
        elif options["apply"]:
            self.stdout.write(self.style.SUCCESS(f"Converted {total} hero block(s)."))
        else:
            self.stdout.write(self.style.WARNING(f"Dry run: {total} block(s) would change. Re-run with --apply."))
