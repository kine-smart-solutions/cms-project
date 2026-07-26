"""
Load the second client site's content: Hotel Star Chitwan, replicated from
hotelstarchitwan.com (the Joomla site this replaces).

Same shape as seed_bwsmb -- content into Wagtail, design in the frontend. The
point of this command existing alongside that one is the proof: identical
backend, identical block library, two sites that look nothing alike.

Idempotent -- re-running replaces the homepage body and re-points the theme,
but never duplicates images.

Usage:
    python manage.py seed_hotelstar
"""
from pathlib import Path

from django.core.files.images import ImageFile
from django.core.management.base import BaseCommand
from django_tenants.utils import schema_context

SCHEMA = "hotelstar"
SITE_NAME = "Hotel Star Chitwan"
SEED_DIR = Path(__file__).resolve().parents[4] / "seed" / "hotelstar"

# Design tokens read off the live site.
PRIMARY = "#ec430f"
SECONDARY = "#252525"
FONT = "Arial, Helvetica, sans-serif"

WELCOME_HTML = (
    "<h2>Welcome to Hotel Star Chitwan</h2>"
    "<p>Hotel Star Chitwan was established at 2000 AD with limited facilities and "
    "different name in Ratnanager, Chitwan. Hotel Star Chitwan (HSB) begun to get "
    "recognized as one of the most versatile company after the establishment of "
    "Swoyambhu Party Place (with slogan of ALL Nepal Rental Catering Services) in "
    "Kathmandu on 2007. Since it&rsquo;s establishment Swoyambhu Party Palace has "
    "been able to provide world class catering services in National and "
    "International Level program. It has got the certificate of appreciation from "
    "UNMIN, UNDP, UNICEF, Ministry of Peace &amp; Reconstruction, 2nd National "
    "Scout Jamboree, US Air Force and many more for it&rsquo;s service. Swyambhu "
    "party palace was renamed to Star Banquet in 2012 AD. It has two branches, "
    "which are located in chitwan.</p>"
)

ROOMS_HTML = (
    "<h2>Our Rooms</h2>"
    "<p>Hotel Star Chitwan offers an array of room variations to suit diverse "
    "preferences, ranging from spacious suites with stunning garden views to cozy "
    "deluxe rooms with modern amenities, ensuring a comfortable stay for every "
    "guest.</p>"
    "<p>With options that cater to different budgets and needs, Hotel Star Chitwan "
    "ensures a delightful experience for all visitors, providing a range of room "
    "choices that combine comfort, style, and affordability.</p>"
)

ROOM_IMAGES = [
    ("room-1.jpg", "Hotel Star Chitwan room 1"),
    ("room-2.jpg", "Hotel Star Chitwan room 2"),
    ("room-3.jpg", "Hotel Star Chitwan room 3"),
    ("room-4.jpg", "Hotel Star Chitwan room 4"),
]

GALLERY_IMAGES = [
    ("kitchen-food.jpeg", "Hotel Star Chitwan kitchen"),
    ("gallery-1.jpg", "Hotel Star Chitwan gallery 1"),
    ("gallery-2.jpg", "Hotel Star Chitwan gallery 2"),
    ("gallery-3.jpg", "Hotel Star Chitwan gallery 3"),
]

# The reservation strip on the original homepage.
OFFERS = [
    ("We welcome parties in the main dining room", "Special Offers", ""),
    ("For Wedding Party / any kinds of events.", "Call @ +977 9855051992", "tel:+9779855051992"),
]


def get_or_create_image(filename, title):
    from wagtail.images.models import Image

    existing = Image.objects.filter(title=title).first()
    if existing:
        return existing

    path = SEED_DIR / filename
    if not path.exists():
        return None
    with path.open("rb") as fh:
        image = Image(title=title, file=ImageFile(fh, name=filename))
        image.save()
    return image


class Command(BaseCommand):
    help = "Load Hotel Star Chitwan's content (replicated from hotelstarchitwan.com)."

    def handle(self, *args, **options):
        if not SEED_DIR.exists():
            self.stderr.write(self.style.ERROR(f"Seed assets not found at {SEED_DIR}"))
            return
        with schema_context(SCHEMA):
            self._seed()

    def _seed(self):
        from wagtail.models import Site

        from apps.pages.models import FlexPage
        from apps.sitesettings.models import ThemeSettings

        site = Site.objects.filter(is_default_site=True).first()
        home = FlexPage.objects.first()
        if site is None or home is None:
            self.stderr.write(self.style.ERROR(
                "Run: manage.py add_client --schema=hotelstar "
                '--name="Hotel Star Chitwan" --domain=hotelstarchitwan.localhost'
            ))
            return

        logo = get_or_create_image("logo.png", "Hotel Star Chitwan logo")
        hero = get_or_create_image("hero-home.jpg", "Hotel Star Chitwan exterior")
        rooms = [get_or_create_image(f, t) for f, t in ROOM_IMAGES]
        gallery = [get_or_create_image(f, t) for f, t in GALLERY_IMAGES]
        self.stdout.write(
            f"  images: logo={bool(logo)} hero={bool(hero)} "
            f"rooms={sum(1 for r in rooms if r)}/{len(ROOM_IMAGES)} "
            f"gallery={sum(1 for g in gallery if g)}/{len(GALLERY_IMAGES)}"
        )

        theme = ThemeSettings.for_site(site)
        theme.primary_color = PRIMARY
        theme.secondary_color = SECONDARY
        theme.font_family = FONT
        theme.logo = logo
        theme.favicon = logo
        theme.contact_email = theme.contact_email or "info@hotelstarchitwan.com"
        theme.save()
        self.stdout.write(f"  theme: {PRIMARY} / {SECONDARY}, contact_email={theme.contact_email}")

        # A hotel front page is the obvious place for the slideshow: the room
        # photos rotate behind the welcome heading.
        slides = []
        for image, heading, sub in [
            (hero, "Hotel Star Chitwan", "Best Hotel In Chitwan"),
            (rooms[0], "Rooms for every budget", "Suites with garden views and cozy deluxe rooms"),
            (gallery[0], "Kitchen Gallery", "Explore our food"),
        ]:
            if image is None:
                continue
            slides.append({
                "image": image,
                "heading": heading,
                "subheading": sub,
                "overlay_type": "gradient",
                "overlay_color": SECONDARY,
                "overlay_color_end": PRIMARY,
                "overlay_direction": "to bottom",
                "overlay_opacity": 55,
            })

        body = [
            ("hero_slider", {"slides": slides, "autoplay": True, "interval": 5}),
            ("text", WELCOME_HTML),
            ("text", ROOMS_HTML),
            ("card_grid", {
                "heading": "Our Rooms",
                "cards": [
                    {"title": t.replace("Hotel Star Chitwan ", "").title(), "description": "", "image": img}
                    for img, (_, t) in zip(rooms, ROOM_IMAGES) if img
                ],
            }),
            ("gallery", {
                "heading": "Kitchen Gallery",
                "images": [g for g in gallery if g],
            }),
            ("card_grid", {
                "heading": "Make a Reservation",
                "cards": [
                    {"title": title, "description": desc, "link_url": url}
                    for title, desc, url in OFFERS
                ],
            }),
            ("contact_form", {
                "heading": "Make a Reservation",
                "intro": "Tell us your dates and we will get back to you.",
            }),
        ]

        home.title = SITE_NAME
        home.intro = "Best Hotel In Chitwan -- rooms, catering and events in Ratnanagar."
        home.body = body
        home.save()
        home.save_revision().publish()

        site.site_name = SITE_NAME
        site.save(update_fields=["site_name"])

        self.stdout.write(self.style.SUCCESS(
            f"  homepage: {len(body)} blocks, {len(slides)} slides published\nSeeded Hotel Star Chitwan."
        ))
