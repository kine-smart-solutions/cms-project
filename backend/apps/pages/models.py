from django.db import models
from wagtail.api import APIField
from wagtail.models import Page
from wagtail.fields import StreamField
from wagtail.admin.panels import FieldPanel

from .blocks import PAGE_BUILDER_BLOCKS


class FlexPage(Page):
    """
    General-purpose page: home, about, services, contact -- built by stacking
    content blocks in whatever order the editor wants.

    The public site is rendered by the Next.js frontend from api_fields below,
    NOT by this template. Per-client design lives in the frontend's tenant
    registry (frontend/lib/tenants.ts). The template here only backs Wagtail's
    admin preview, so it shows generic chrome rather than the client's real
    design -- wire up wagtail-headless-preview to make preview match.
    """
    intro = models.CharField(max_length=250, blank=True)
    body = StreamField(PAGE_BUILDER_BLOCKS, use_json_field=True, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        FieldPanel("body"),
    ]

    # What the Next.js frontend reads. Blocks serialise themselves; see
    # APIImageChooserBlock and DownloadsListBlock in blocks.py.
    api_fields = [
        APIField("intro"),
        APIField("body"),
    ]

    template = "pages/flex_page.html"

    class Meta:
        verbose_name = "Flexible page"
