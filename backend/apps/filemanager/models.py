from django.db import models
from wagtail.snippets.models import register_snippet
from wagtail.admin.panels import FieldPanel


def upload_to(instance, filename):
    return f"downloads/{instance.category or 'general'}/{filename}"


@register_snippet
class DownloadableFile(models.Model):
    """
    Admin-facing file manager: staff upload documents (notices, forms,
    price lists, brochures) through Wagtail's admin, and they appear on
    the public site for visitors to download. Backed by object storage
    in production (see USE_OBJECT_STORAGE in settings) so the VPS disk
    never fills up and downloads are served via signed URLs rather than
    routed through the Django process.
    """
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to=upload_to)
    category = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    sort_order = models.PositiveIntegerField(
        default=0,
        help_text="Lower numbers first. Files sharing a number fall back to newest-first.",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_public = models.BooleanField(default=True)
    download_count = models.PositiveIntegerField(default=0)

    panels = [
        FieldPanel("title"),
        FieldPanel("file"),
        FieldPanel("category"),
        FieldPanel("description"),
        FieldPanel("sort_order"),
        FieldPanel("is_public"),
    ]

    class Meta:
        # sort_order lets an editor fix the order of things like application
        # forms, where "newest upload first" is meaningless; everything else
        # keeps the newest-first default.
        ordering = ["sort_order", "-uploaded_at"]

    def __str__(self):
        return self.title
