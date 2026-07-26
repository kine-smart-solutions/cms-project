"""
Tenant resolution for the internal JSON API.

The Next.js frontend renders server-side, so it fetches Django over the
Docker network at http://web:8000/ -- which means django-tenants would see
the Host "web:8000" and find no tenant. Node's fetch silently ignores an
explicit Host header, so the visitor's hostname is forwarded as
X-Tenant-Host instead and swapped in below.

Deliberately scoped to /api/ only. Public traffic (the Wagtail admin, file
downloads) keeps resolving its tenant from the real Host header set by Caddy,
so this header cannot be used to cross tenant boundaries on those paths.
Caddy does not proxy /api/ publicly, so only the frontend container can
reach it.
"""


class APITenantHostMiddleware:
    """Must be listed BEFORE django_tenants' TenantMainMiddleware."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tenant_host = request.META.pop("HTTP_X_TENANT_HOST", None)
        if tenant_host and request.path.startswith("/api/"):
            request.META["HTTP_HOST"] = tenant_host
        return self.get_response(request)
