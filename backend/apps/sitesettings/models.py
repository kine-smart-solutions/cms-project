from django.db import models
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.admin.panels import FieldPanel


@register_setting
class ThemeSettings(BaseSiteSetting):
    """
    Per-tenant design tokens. Each client site fills these in once; the
    site's custom template pulls them in via CSS variables, so the same
    template code can support small palette/logo differences without a
    redeploy. For a fully bespoke design, the tenant's own template set
    in templates/<schema_name>/ overrides everything below anyway.
    """
    primary_color = models.CharField(max_length=7, default="#0F6E56", help_text="Hex, e.g. #0F6E56")
    secondary_color = models.CharField(max_length=7, default="#26215C")
    font_family = models.CharField(
        max_length=100,
        default="Inter, sans-serif",
        help_text="CSS font-family value",
    )
    logo = models.ForeignKey(
        "wagtailimages.Image", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+",
    )
    favicon = models.ForeignKey(
        "wagtailimages.Image", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+",
    )
    contact_email = models.EmailField(
        help_text="Where contact form submissions are sent",
    )

    panels = [
        FieldPanel("primary_color"),
        FieldPanel("secondary_color"),
        FieldPanel("font_family"),
        FieldPanel("logo"),
        FieldPanel("favicon"),
        FieldPanel("contact_email"),
    ]

    class Meta:
        verbose_name = "Theme settings"
