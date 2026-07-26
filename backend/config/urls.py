from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from wagtail.admin import urls as wagtailadmin_urls
from wagtail import urls as wagtail_urls
from wagtail.documents import urls as wagtaildocs_urls

from config.api import api_router, site_info
from apps.forms.api import submit_contact_form_api

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("cms-admin/", include(wagtailadmin_urls)),  # Wagtail editor, per tenant
    path("docs/", include(wagtaildocs_urls)),
    path("files/", include("apps.filemanager.urls")),
    path("contact/", include("apps.forms.urls")),
    # Consumed by the Next.js frontend over the internal Docker network.
    # Caddy deliberately does not expose these publicly.
    path("api/v2/", api_router.urls),
    path("api/v2/site/", site_info, name="api_site_info"),
    path("api/v2/contact/", submit_contact_form_api, name="api_contact_submit"),
    # Wagtail's page-serving catch-all must stay last.
    path("", include(wagtail_urls)),
]

if settings.DEBUG:
    from django.conf.urls.static import static

    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
