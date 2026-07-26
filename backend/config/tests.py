"""
Tenant isolation boundaries.

Two ways one client's data has reached (or could reach) another's site:

1. APITenantHostMiddleware lets the frontend name a tenant via X-Tenant-Host.
   Honored on a public path, one client's domain could reach another's schema.
2. One Redis serves every tenant. Anything keyed on a primary key collides,
   because each schema's ids start at 1 -- this actually happened: Wagtail
   caches renditions as (image_pk, filter_spec), so the pilot's logo and staff
   photos were served on the second client's homepage.

Neither fails loudly, which is why both are pinned here. No DB needed.
"""
from django.core.cache import cache
from django.test import RequestFactory, SimpleTestCase
from django_tenants.cache import make_key, reverse_key

from config.middleware import APITenantHostMiddleware


class APITenantHostMiddlewareTests(SimpleTestCase):
    def setUp(self):
        self.factory = RequestFactory()
        # Echo middleware: hand back the request so we can inspect it.
        self.middleware = APITenantHostMiddleware(lambda request: request)

    def test_rewrites_host_for_api_paths(self):
        request = self.factory.get("/api/v2/site/", HTTP_X_TENANT_HOST="bwsmb.localhost")
        self.middleware(request)
        self.assertEqual(request.get_host(), "bwsmb.localhost")

    def test_header_is_ignored_outside_api(self):
        for path in ("/", "/cms-admin/", "/files/1/download/", "/contact/submit/"):
            with self.subTest(path=path):
                request = self.factory.get(path, HTTP_X_TENANT_HOST="other-client.example")
                self.middleware(request)
                # Still the real Host, so Caddy's routing decides the tenant.
                self.assertEqual(request.get_host(), "testserver")

    def test_header_is_consumed_not_forwarded(self):
        request = self.factory.get("/api/v2/site/", HTTP_X_TENANT_HOST="bwsmb.localhost")
        self.middleware(request)
        self.assertNotIn("HTTP_X_TENANT_HOST", request.META)

    def test_no_header_leaves_host_alone(self):
        request = self.factory.get("/api/v2/site/")
        self.middleware(request)
        self.assertEqual(request.get_host(), "testserver")

    def test_api_prefix_is_not_matched_loosely(self):
        # A public page whose path merely starts with the letters "api" must
        # not be treated as the internal API.
        request = self.factory.get("/apiary/", HTTP_X_TENANT_HOST="other-client.example")
        self.middleware(request)
        self.assertEqual(request.get_host(), "testserver")


class CacheKeyIsolationTests(SimpleTestCase):
    """
    Regression: Wagtail's rendition cache is keyed on (image pk, filter spec).
    Every schema's ids start at 1, so on a shared Redis without a schema
    prefix, tenant B's image 1 returned tenant A's rendition -- the pilot's
    logo appeared on the second client's site.
    """

    def test_key_function_is_configured(self):
        # The whole defence is this one setting; if it is ever dropped, every
        # pk-keyed cache entry silently crosses tenants again.
        self.assertEqual(cache.key_func, make_key)

    def test_same_key_differs_per_schema(self):
        from django.db import connection

        original = connection.schema_name
        try:
            connection.schema_name = "bwsmb"
            first = cache.make_key("rendition-1")
            connection.schema_name = "hotelstar"
            second = cache.make_key("rendition-1")
        finally:
            connection.schema_name = original

        self.assertNotEqual(first, second)
        self.assertTrue(first.startswith("bwsmb:"))
        self.assertTrue(second.startswith("hotelstar:"))

    def test_reverse_key_recovers_the_original(self):
        # django-redis needs this to round-trip for keys() / delete_pattern().
        self.assertEqual(reverse_key(make_key("rendition-1", "prefix", 1)), "rendition-1")
