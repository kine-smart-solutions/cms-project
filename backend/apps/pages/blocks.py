"""
Content blocks for the page builder.

Design philosophy: these blocks carry STRUCTURED DATA only (text, images,
links) -- never markup or styling choices. How a "hero" or "gallery" block
actually looks is up to the Next.js frontend, which is where full custom
design freedom now lives: frontend/components/blocks/ holds the shared
defaults and a client can override any of them from its own tenant module
(frontend/lib/tenants.ts). The same Wagtail-edited content can render as
three completely different-looking sections across three client sites.

The `template` on each block below only backs Wagtail's admin preview; the
public site never renders it.
"""
from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock


class APIImageChooserBlock(ImageChooserBlock):
    """
    The default API representation of an image is just its primary key, which
    is useless to the frontend. Emit a rendition URL instead, at the size the
    block actually needs.
    """

    def __init__(self, rendition="width-1600", **kwargs):
        self.rendition = rendition
        super().__init__(**kwargs)

    def get_api_representation(self, value, context=None):
        if not value:
            return None
        rendition = value.get_rendition(self.rendition)
        return {
            "url": rendition.url,
            "alt": value.title,
            "width": rendition.width,
            "height": rendition.height,
        }

    def deconstruct(self):
        # Keep migrations pointing at the stock block: the override above is
        # render-time only and changes no stored data.
        path, args, kwargs = super().deconstruct()
        kwargs.pop("rendition", None)
        return "wagtail.images.blocks.ImageChooserBlock", args, kwargs



# A hex colour, because these values are rendered straight into CSS. Validate
# them here at the point of entry rather than trusting the frontend to cope
# with whatever an editor typed.
HEX_COLOUR = r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$"

OVERLAY_CHOICES = [
    ("none", "None -- use the image as-is"),
    ("color", "Solid colour"),
    ("gradient", "Gradient"),
]

GRADIENT_DIRECTIONS = [
    ("to bottom", "Top to bottom"),
    ("to top", "Bottom to top"),
    ("to right", "Left to right"),
    ("135deg", "Diagonal"),
]


class HeroSlideBlock(blocks.StructBlock):
    """
    One slide. Heading and subheading are optional per slide -- an editor can
    have a purely pictorial slide and a captioned one in the same slideshow.
    """

    image = APIImageChooserBlock(rendition="fill-1920x900")
    heading = blocks.CharBlock(max_length=120, required=False)
    subheading = blocks.CharBlock(max_length=250, required=False)

    overlay_type = blocks.ChoiceBlock(
        choices=OVERLAY_CHOICES,
        default="color",
        help_text="Tints the image so heading text stays readable over it.",
    )
    overlay_color = blocks.RegexBlock(
        regex=HEX_COLOUR,
        default="#014355",
        max_length=7,
        help_text="Hex, e.g. #014355. For a gradient this is the starting colour.",
        error_messages={"invalid": "Enter a hex colour such as #014355."},
    )
    overlay_color_end = blocks.RegexBlock(
        regex=HEX_COLOUR,
        default="#0681ae",
        max_length=7,
        required=False,
        help_text="Gradient only: the colour to fade into.",
        error_messages={"invalid": "Enter a hex colour such as #0681ae."},
    )
    overlay_direction = blocks.ChoiceBlock(
        choices=GRADIENT_DIRECTIONS,
        default="to bottom",
        required=False,
        help_text="Gradient only.",
    )
    overlay_opacity = blocks.IntegerBlock(
        default=55,
        min_value=0,
        max_value=100,
        help_text="0 = image untouched, 100 = overlay fully hides the image.",
    )

    class Meta:
        icon = "image"
        label = "Slide"


class HeroSliderBlock(blocks.StructBlock):
    """
    The page's opening slideshow. A single slide renders exactly like a plain
    hero (no arrows or dots), which is why this replaced the old HeroBlock
    rather than sitting alongside it.
    """

    slides = blocks.ListBlock(HeroSlideBlock(), min_num=1)
    autoplay = blocks.BooleanBlock(
        default=True,
        required=False,
        help_text="Advance slides automatically. Ignored when there is only one slide.",
    )
    interval = blocks.IntegerBlock(
        default=5,
        min_value=2,
        max_value=30,
        help_text="Seconds each slide stays on screen.",
    )

    class Meta:
        icon = "image"
        template = "blocks/hero_slider.html"
        label = "Hero slideshow"


class RichTextBlock(blocks.RichTextBlock):
    class Meta:
        icon = "doc-full"
        template = "blocks/richtext.html"
        label = "Text section"


class ImageGalleryBlock(blocks.StructBlock):
    heading = blocks.CharBlock(max_length=120, required=False)
    images = blocks.ListBlock(APIImageChooserBlock(rendition="fill-600x400"))

    class Meta:
        icon = "image"
        template = "blocks/gallery.html"
        label = "Image gallery"


class CardItemBlock(blocks.StructBlock):
    title = blocks.CharBlock(max_length=100)
    description = blocks.TextBlock(required=False)
    image = APIImageChooserBlock(
        rendition="fill-256x256", required=False,
        help_text="Optional. Used for people/staff cards; themes render it as an avatar.",
    )
    icon_name = blocks.CharBlock(
        max_length=50, required=False,
        help_text="e.g. an icon identifier your theme knows how to render",
    )
    link_url = blocks.URLBlock(required=False)


class CardGridBlock(blocks.StructBlock):
    heading = blocks.CharBlock(max_length=120, required=False)
    cards = blocks.ListBlock(CardItemBlock())

    class Meta:
        icon = "grip"
        template = "blocks/card_grid.html"
        label = "Card grid (services / features)"


class TestimonialBlock(blocks.StructBlock):
    quote = blocks.TextBlock()
    author_name = blocks.CharBlock(max_length=100)
    author_role = blocks.CharBlock(max_length=100, required=False)

    class Meta:
        icon = "openquote"
        template = "blocks/testimonial.html"
        label = "Testimonial"


class ContactFormBlock(blocks.StructBlock):
    heading = blocks.CharBlock(max_length=120, default="Get in touch")
    intro = blocks.TextBlock(required=False)

    class Meta:
        icon = "mail"
        template = "blocks/contact_form.html"
        label = "Contact form"


class DownloadsListBlock(blocks.StructBlock):
    heading = blocks.CharBlock(max_length=120, default="Downloads")
    category = blocks.CharBlock(
        max_length=100, required=False,
        help_text="Only show files tagged with this category. Leave blank for all public files.",
    )

    class Meta:
        icon = "download"
        template = "blocks/downloads_list.html"
        label = "Downloads list"

    def _files(self, value):
        from apps.filemanager.models import DownloadableFile

        qs = DownloadableFile.objects.filter(is_public=True)
        if value.get("category"):
            qs = qs.filter(category=value["category"])
        return qs

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        context["files"] = self._files(value)
        return context

    def get_api_representation(self, value, context=None):
        # get_context never runs headless, so the file list has to be resolved
        # here too or the frontend renders an empty downloads section.
        rep = super().get_api_representation(value, context)
        rep["files"] = [
            {
                "id": f.pk,
                "title": f.title,
                "description": f.description,
                # Keep hitting Django's counter/redirect view rather than
                # exposing the storage URL directly.
                "url": f"/files/{f.pk}/download/",
            }
            for f in self._files(value)
        ]
        return rep


PAGE_BUILDER_BLOCKS = [
    ("hero_slider", HeroSliderBlock()),
    ("text", RichTextBlock()),
    ("gallery", ImageGalleryBlock()),
    ("card_grid", CardGridBlock()),
    ("testimonial", TestimonialBlock()),
    ("contact_form", ContactFormBlock()),
    ("downloads_list", DownloadsListBlock()),
]
