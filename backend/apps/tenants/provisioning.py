"""
Shared tenant provisioning, used by both bootstrap_tenants (the pilot) and
create_tenant (every client after it).
"""
from django_tenants.utils import schema_context


def setup_wagtail_site(schema_name, domain, site_name):
    """
    A freshly migrated tenant schema ships with Wagtail's stock "Welcome to
    your new Wagtail site!" page and a Site row pointing at localhost. Neither
    is usable: the welcome page is a plain Page (so it has no blocks and the
    frontend can't render it), and the wrong hostname makes Wagtail generate
    wrong URLs in the API and previews. Replace both with a real FlexPage home.

    Idempotent: re-running only re-points the Site.
    """
    from wagtail.models import Page, Site

    from apps.pages.models import FlexPage

    with schema_context(schema_name):
        site = Site.objects.filter(is_default_site=True).first()
        if site is None:
            return "no default Site row -- skipped"

        home = FlexPage.objects.first()
        if home is None:
            stock = site.root_page
            # Free up the 'home' slug before creating the replacement; slugs
            # are unique per parent.
            if stock and stock.slug == "home":
                stock.slug = "stock-welcome-page"
                stock.save(update_fields=["slug"])

            home = FlexPage(title=site_name, slug="home", intro="", body=[])
            Page.get_first_root_node().add_child(instance=home)
            home.save_revision().publish()

            # Repoint the Site before deleting the stock page: Site.root_page
            # cascades, so deleting it first would delete the Site too.
            site.root_page = home
            site.save(update_fields=["root_page"])
            if stock and stock.pk != home.pk:
                stock.delete()

        site.root_page = home
        site.hostname = domain
        site.port = 80
        site.site_name = site_name
        site.save()
        return f"home page '{home.title}' at {domain}"
