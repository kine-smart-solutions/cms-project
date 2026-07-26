from django.db import models
from django_tenants.models import TenantMixin, DomainMixin


class Client(TenantMixin):
    """
    One row per client website. Each Client gets its own Postgres schema
    (created automatically by django-tenants) holding that site's Wagtail
    pages, notices, contact submissions, and uploaded files -- fully
    isolated from every other client's data.
    """
    name = models.CharField(max_length=200)
    schema_name_display = models.CharField(max_length=200, blank=True)
    created_on = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    # Auto-create the schema and run tenant migrations on save.
    auto_create_schema = True

    def __str__(self):
        return self.name


class Domain(DomainMixin):
    """
    Hostnames that route to a given Client (tenant). A client can have
    multiple domains (e.g. apex + www), only one marked primary.
    """
    pass
