from django.db import models
from wagtail.snippets.models import register_snippet
from wagtail.admin.panels import FieldPanel
from wagtail.fields import RichTextField


@register_snippet
class Notice(models.Model):
    """
    A site-wide popup/banner notice. Editors create these in Wagtail's
    snippet admin without touching code -- e.g. "Closed for Dashain",
    "New branch opening in Bharatpur", a promo, a maintenance notice.

    Rendered client-side once per session (see notices/static/notices.js)
    so a returning visitor isn't shown the same popup on every page.
    """
    DISPLAY_STYLE_CHOICES = [
        ("modal", "Modal popup"),
        ("banner_top", "Banner - top of page"),
        ("banner_bottom", "Banner - bottom of page"),
    ]

    title = models.CharField(max_length=200)
    body = RichTextField(features=["bold", "italic", "link"])
    display_style = models.CharField(
        max_length=20, choices=DISPLAY_STYLE_CHOICES, default="modal"
    )
    link_url = models.URLField(blank=True, help_text="Optional 'learn more' link")
    link_text = models.CharField(max_length=50, blank=True, default="Learn more")

    is_active = models.BooleanField(default=True)
    start_at = models.DateTimeField(null=True, blank=True)
    end_at = models.DateTimeField(null=True, blank=True)

    panels = [
        FieldPanel("title"),
        FieldPanel("body"),
        FieldPanel("display_style"),
        FieldPanel("link_url"),
        FieldPanel("link_text"),
        FieldPanel("is_active"),
        FieldPanel("start_at"),
        FieldPanel("end_at"),
    ]

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Notice"
        verbose_name_plural = "Notices"


def get_active_notice():
    """Returns the current notice to show, or None. Used by the base template."""
    from django.utils import timezone

    now = timezone.now()
    qs = Notice.objects.filter(is_active=True)
    qs = qs.filter(models.Q(start_at__isnull=True) | models.Q(start_at__lte=now))
    qs = qs.filter(models.Q(end_at__isnull=True) | models.Q(end_at__gte=now))
    return qs.order_by("-id").first()
