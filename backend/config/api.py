"""
Read-only JSON API consumed by the Next.js frontend.

Tenant resolution is NOT reimplemented here: the frontend forwards the
visitor's Host header, django-tenants' middleware maps it to a schema, and
every query below is already scoped to that schema. So the same endpoints
serve every client site with no per-tenant code.

ponytail: pages endpoint only. Images arrive embedded in block payloads and
documents aren't used by the frontend, so their endpoints would be dead
weight -- add them when something actually calls them.
"""
from django.db import connection
from django.http import JsonResponse
from wagtail.api.v2.router import WagtailAPIRouter
from wagtail.api.v2.views import PagesAPIViewSet
from wagtail.rich_text import expand_db_html

api_router = WagtailAPIRouter("wagtailapi")
api_router.register_endpoint("pages", PagesAPIViewSet)


def site_info(request):
    """
    Everything the frontend's shell needs in one request: which tenant this
    is (picks the component set), its theme tokens, and any live notice.
    """
    from apps.notices.models import get_active_notice
    from apps.sitesettings.models import ThemeSettings

    theme = ThemeSettings.for_request(request)
    notice = get_active_notice()

    def image_url(image, spec):
        return image.get_rendition(spec).url if image else None

    return JsonResponse(
        {
            "schema": connection.schema_name,
            "theme": {
                "primary_color": theme.primary_color,
                "secondary_color": theme.secondary_color,
                "font_family": theme.font_family,
                # Wide enough for a banner-style logo on a HiDPI screen; the
                # favicon only ever renders at tab size.
                "logo": image_url(theme.logo, "width-800"),
                "favicon": image_url(theme.favicon, "fill-64x64"),
            },
            "notice": notice
            and {
                "id": notice.id,
                "title": notice.title,
                # Same expansion the |richtext filter did; without it the
                # frontend would receive raw <a linktype="page"> markup.
                "body": expand_db_html(notice.body),
                "display_style": notice.display_style,
                "link_url": notice.link_url,
                "link_text": notice.link_text,
            },
        }
    )
