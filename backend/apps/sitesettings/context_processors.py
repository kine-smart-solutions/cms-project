from wagtail.models import Site


def site_theme(request):
    """
    Makes {{ theme.primary_color }} etc. available in every template
    without every view having to fetch it manually.
    """
    site = Site.find_for_request(request)
    if not site:
        return {}
    try:
        from .models import ThemeSettings
        theme = ThemeSettings.for_request(request)
    except Exception:
        theme = None
    return {"theme": theme}
