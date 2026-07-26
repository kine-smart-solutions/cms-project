"""
Onboard a client site. This is the generic path -- bootstrap_tenants exists
only because the pilot predates it.

Named add_client, not create_tenant: django-tenants ships its own
create_tenant command and, being earlier in INSTALLED_APPS, it wins the name.

django-tenants creates the Postgres schema and runs every migration into it
automatically when the Client row is saved (auto_create_schema), so this
command is mostly registering the domain and giving the site a usable home
page.

Still to do by hand afterwards (neither belongs in the database):
  * add the domain to caddy/Caddyfile and reload Caddy
  * add the schema to frontend/lib/tenants.ts if it has its own design

Usage:
    python manage.py add_client --schema=hotelstar \
        --name="Hotel Star Chitwan" --domain=hotelstarchitwan.localhost
"""
from django.core.management.base import BaseCommand, CommandError

from apps.tenants.models import Client, Domain
from apps.tenants.provisioning import setup_wagtail_site


class Command(BaseCommand):
    help = "Create a client tenant: schema, domain, and a usable home page."

    def add_arguments(self, parser):
        parser.add_argument("--schema", required=True, help="Postgres schema name, e.g. hotelstar")
        parser.add_argument("--name", required=True, help='Client name, e.g. "Hotel Star Chitwan"')
        parser.add_argument("--domain", required=True, help="Hostname django-tenants resolves, e.g. client.localhost")

    def handle(self, *args, **options):
        schema = options["schema"]
        if schema == "public":
            raise CommandError("'public' is the shared schema, not a client.")
        if not schema.isidentifier() or not schema.islower():
            raise CommandError("Schema must be a lowercase identifier (letters, digits, underscore).")

        # Deliberately NOT get_or_create: it wraps the insert in
        # transaction.atomic(), and django-tenants runs every migration for the
        # new schema inside Client.save(). Nested in an outer transaction those
        # migrations only reach savepoints, never commit, so Wagtail's
        # add-a-column-then-populate-it migrations blow up with
        # 'cannot ALTER TABLE ... because it has pending trigger events'.
        tenant = Client.objects.filter(schema_name=schema).first()
        created = tenant is None
        if created:
            tenant = Client(schema_name=schema, name=options["name"])
            tenant.save()  # autocommit: each migration commits on its own
        self.stdout.write(self.style.SUCCESS(
            f"{'Created' if created else 'Found'} tenant '{schema}'"
            + (" -- schema and migrations provisioned automatically" if created else "")
        ))

        domain, dcreated = Domain.objects.get_or_create(
            tenant=tenant, domain=options["domain"], defaults={"is_primary": True},
        )
        self.stdout.write(self.style.SUCCESS(
            f"{'Created' if dcreated else 'Found'} domain '{domain.domain}'"
        ))

        self.stdout.write(self.style.SUCCESS(
            "Site: " + setup_wagtail_site(schema, options["domain"], options["name"])
        ))
        self.stdout.write(
            "\nNext:\n"
            f"  1. caddy/Caddyfile: add a block for {options['domain']}, then restart caddy\n"
            f"  2. DJANGO_ALLOWED_HOSTS in .env: add {options['domain']}, then `docker compose up -d web`\n"
            f"  3. frontend/lib/tenants.ts: register '{schema}' if it has its own design\n"
            f"  4. Create its login (separate from every other site's):\n"
            f"     manage.py tenant_command createsuperuser --schema={schema}"
        )
