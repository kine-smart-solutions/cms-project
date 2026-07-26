"""
One-time bootstrap: creates the public tenant (schema 'public', required by
django-tenants for the shared apps) and the pilot client, Bharatpur Water
Supply Management Board (schema 'bwsmb'), on its own schema + domain.

Re-runnable: every step is get_or_create / idempotent, so this doubles as the
onboarding path for each new client site.

This creates the tenant and an empty home page only. To load BWSMB's real
content, run `manage.py seed_bwsmb` afterwards.

Usage:
    python manage.py bootstrap_tenants
    python manage.py bootstrap_tenants --domain=localhost --pilot-domain=bwsmb.localhost
"""
from django.core.management.base import BaseCommand

from apps.tenants.models import Client, Domain
from apps.tenants.provisioning import setup_wagtail_site

PILOT_SCHEMA = "bwsmb"
PILOT_NAME = "Bharatpur Water Supply Management Board"



class Command(BaseCommand):
    help = "Create the public tenant and the pilot client tenant."

    def add_arguments(self, parser):
        parser.add_argument("--domain", default="localhost")
        parser.add_argument("--pilot-domain", default="bwsmb.localhost")

    def handle(self, *args, **options):
        public_tenant, created = Client.objects.get_or_create(
            schema_name="public",
            defaults={"name": "Public / shared"},
        )
        if created:
            self.stdout.write(self.style.SUCCESS("Created public tenant"))

        Domain.objects.get_or_create(
            tenant=public_tenant,
            domain=options["domain"],
            defaults={"is_primary": True},
        )

        # Deliberately NOT get_or_create: it wraps the insert in
        # transaction.atomic(), and django-tenants runs every migration for the
        # new schema inside Client.save(). Nested in an outer transaction those
        # migrations only reach savepoints, never commit, so Wagtail's
        # add-a-column-then-populate-it migrations blow up with
        # 'cannot ALTER TABLE ... because it has pending trigger events'.
        pilot_tenant = Client.objects.filter(schema_name=PILOT_SCHEMA).first()
        created = pilot_tenant is None
        if created:
            pilot_tenant = Client(schema_name=PILOT_SCHEMA, name=PILOT_NAME)
            pilot_tenant.save()  # autocommit: each migration commits on its own
            self.stdout.write(self.style.SUCCESS(
                f"Created pilot tenant '{PILOT_SCHEMA}' -- schema and migrations provisioned automatically"
            ))

        Domain.objects.get_or_create(
            tenant=pilot_tenant,
            domain=options["pilot_domain"],
            defaults={"is_primary": True},
        )

        result = setup_wagtail_site(PILOT_SCHEMA, options["pilot_domain"], PILOT_NAME)
        self.stdout.write(self.style.SUCCESS(f"Pilot site: {result}"))

        self.stdout.write(self.style.SUCCESS(
            f"Done. Site: http://{options['pilot_domain']}/ | "
            f"Admin: http://{options['pilot_domain']}/cms-admin/\n"
            f"Next: python manage.py seed_bwsmb   (loads the real BWSMB content)"
        ))
