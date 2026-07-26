"""
Load the pilot site's real content: Bharatpur Water Supply Management Board,
replicated from bwsmb.org.np (the Joomla site this replaces).

Everything here is CONTENT, so it lives in Wagtail rather than the frontend:
images become Wagtail images, forms become DownloadableFile rows, the homepage
becomes FlexPage blocks, and the palette becomes Theme settings. The design
that renders it is frontend/components/tenants/bwsmb/.

Idempotent -- re-running replaces the homepage body and re-points the theme,
but never duplicates images or files.

Usage:
    python manage.py seed_bwsmb
"""
from pathlib import Path

from django.core.files.images import ImageFile
from django.core.files.base import File
from django.core.management.base import BaseCommand
from django_tenants.utils import schema_context

SCHEMA = "bwsmb"
SITE_NAME = "Bharatpur Water Supply Management Board"
SEED_DIR = Path(__file__).resolve().parents[4] / "seed" / "bwsmb"

# Palette lifted from the live site's inline styles.
PRIMARY = "#0681ae"
SECONDARY = "#014355"
FONT = "Arial, Helvetica, sans-serif"

INTRO_HTML = (
    "<h2>Introduction</h2>"
    "<p>Bharatpur Water Supply Management Board (BWSMB) is a public statutory entity, "
    "which as the asset owner of the Water Supply Systems within the Bharatpur "
    "Municipality. Government of Nepal (GON) has formed the Board on Bhadra 31, 2064 "
    "as per &ldquo;Water supply Management Board Act 2063&rdquo; on recommendation of "
    "Bharatpur Municipality. It is an autonomous and corporate body with perpetual "
    "succession. The Board shall have a separate seal of its own, may acquire, use, "
    "sell, dispose of or otherwise manage any movable, immovable property, like an "
    "individual and may sue and be also sued by its name, like an individual. BWSMB "
    "can adopt different modes of operation of water supply systems. It can run the "
    "systems by itself, from user groups or from other service providers.</p>"
    "<p>Originally there were two major water supply systems. First system run by Nepal "
    "Water Supply Corporation, Bharatpur, which was handed over by GoN on B.S. 2056, "
    "the second system was constructed by Bharatpur Municipality under Urban and "
    "Environment Improvement Program (UEIP). GoN has recently (Bhadra 20, 2069) handed "
    "overed the assets and liabilities of the Nepal Water Supply Corporation to BWSMS.</p>"
)

FUNCTIONS = [
    "To acquire, build, expand, reform and rehabilitate the service system,",
    "To formulate and implement policies on the use of the service,",
    "To prevent the misuse of potable water and prevent pollution of potable water",
    "To carry out study, research and survey on the source, distribution of potable water, and sanitation,",
    "To formulate and implement short-term and long-term policies on the service system",
    "To ascertain such investment as required for the operation of the service and prepare a plan "
    "for the same, and arrange financial resources",
    "To have the rate of tariff service fixed pursuant to the prevailing laws",
    "To make necessary arrangements for the provision of qualitative and effective service, of the "
    "development of the service and acquire the same, To identify the source of funding required "
    "for the expansion and",
    "To give license to the service providers for providing the service, or provide the service by "
    "entering into an agreement with the service providers",
    "To recover the fixed tariff in consideration for the service provided to the users",
    "If any user is aggrieved while providing the service by the service provider, to hear the "
    "grievance and provide appropriate remedy",
    "To perform such other functions as prescribed as may be required for the operation of the service.",
]

OFFICIALS = [
    ("Mr. Sanjay Baral", "Office Chief", "+977-9855091457", "sanjay-baral.png"),
    ("Mr. Santosh Sharma", "Information Officer", "+977-9855091459", "santosh-sharma.png"),
]

QUICK_LINKS = [
    ("Register Complaints", "Report a problem with your water supply or billing.", "/contact/"),
    ("Water Quality Test Reports", "Published results of our periodic water quality testing.",
     "/publications/water-quality-test-reports/"),
    ("Annual Reports", "The Board's yearly reports and published accounts.",
     "/publications/annual-reports/"),
]

DOWNLOAD_FORMS = [
    ("New Tap Connection Form", "new-tap-connection.pdf", "Application for a new tap connection, with map."),
    ("Name Transfer Form", "name-transfer.pdf", "Transfer an existing connection to a new name."),
    ("Complain Form", "complaint-form.pdf", "Register a formal complaint with the Board."),
    ("CV Template", "cv-template.docx", "Standard CV template for career applications."),
]


def get_or_create_image(filename, title):
    """Wagtail image, uploaded once. Returns None if the asset is missing."""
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


def get_or_create_download(title, filename, description, sort_order):
    from apps.filemanager.models import DownloadableFile

    existing = DownloadableFile.objects.filter(title=title).first()
    if existing:
        # Keep the listed order correct even for files seeded before
        # sort_order existed.
        if existing.sort_order != sort_order:
            existing.sort_order = sort_order
            existing.save(update_fields=["sort_order"])
        return existing

    path = SEED_DIR / filename
    if not path.exists():
        return None
    with path.open("rb") as fh:
        return DownloadableFile.objects.create(
            title=title,
            description=description,
            category="forms",
            is_public=True,
            sort_order=sort_order,
            file=File(fh, name=filename),
        )


class Command(BaseCommand):
    help = "Load the BWSMB pilot site's real content (replicated from bwsmb.org.np)."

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
            self.stderr.write(self.style.ERROR("Run bootstrap_tenants first."))
            return

        # --- images -------------------------------------------------------
        logo = get_or_create_image("logo.png", "BWSMB logo")
        favicon = get_or_create_image("favicon.jpg", "BWSMB favicon")
        office = get_or_create_image("office-building.jpeg", "BWSMB office building")
        self.stdout.write(f"  images: logo={bool(logo)} favicon={bool(favicon)} office={bool(office)}")

        # --- theme --------------------------------------------------------
        theme = ThemeSettings.for_site(site)
        theme.primary_color = PRIMARY
        theme.secondary_color = SECONDARY
        theme.font_family = FONT
        theme.logo = logo
        theme.favicon = favicon
        # Real address unknown; the site publishes phone numbers only. Set this
        # to a real inbox or contact-form notifications go nowhere.
        theme.contact_email = theme.contact_email or "info@bwsmb.org.np"
        theme.save()
        self.stdout.write(f"  theme: {PRIMARY} / {SECONDARY}, contact_email={theme.contact_email}")

        # --- downloadable forms -------------------------------------------
        # Enumerated so they list in the same order as the original site.
        created = [
            get_or_create_download(t, f, d, i)
            for i, (t, f, d) in enumerate(DOWNLOAD_FORMS)
        ]
        self.stdout.write(f"  downloads: {sum(1 for c in created if c)}/{len(DOWNLOAD_FORMS)} forms")

        # --- officials (cards with photos) --------------------------------
        official_cards = []
        for name, role, phone, filename in OFFICIALS:
            photo = get_or_create_image(filename, name)
            card = {"title": name, "description": f"{role}\n{phone}", "link_url": ""}
            if photo:
                card["image"] = photo
            official_cards.append(card)

        functions_html = (
            "<h2>Functions, duties and powers of the Board:</h2><ul>"
            + "".join(f"<li>{f}</li>" for f in FUNCTIONS)
            + "</ul>"
        )

        # --- homepage -----------------------------------------------------
        body = [
            # One slide to start; editors add more in the admin.
            ("hero_slider", {
                "slides": [{
                    "image": office,
                    "heading": "Welcome to Bharatpur Water Supply Management Board",
                    "subheading": "Bharatpur, Chitwan",
                    "overlay_type": "color",
                    "overlay_color": SECONDARY,
                    "overlay_color_end": PRIMARY,
                    "overlay_direction": "to bottom",
                    "overlay_opacity": 66,
                }],
                "autoplay": True,
                "interval": 5,
            }),
            ("text", INTRO_HTML),
            ("text", functions_html),
            ("card_grid", {
                "heading": "Officials of Bharatpur Water Supply Management Board",
                "cards": official_cards,
            }),
            ("card_grid", {
                "heading": "Quick Links",
                "cards": [
                    {"title": t, "description": d, "link_url": u} for t, d, u in QUICK_LINKS
                ],
            }),
            ("downloads_list", {"heading": "Download Forms", "category": "forms"}),
            ("contact_form", {
                "heading": "Register Complaints",
                "intro": "Tell us about a problem with your water supply, billing or connection.",
            }),
        ]

        home.title = SITE_NAME
        home.intro = "A public statutory entity and asset owner of the water supply systems within Bharatpur Municipality."
        home.body = body
        home.save()
        home.save_revision().publish()

        site.site_name = SITE_NAME
        site.save(update_fields=["site_name"])

        self.stdout.write(self.style.SUCCESS(
            f"  homepage: {len(body)} blocks published\nSeeded BWSMB content."
        ))
