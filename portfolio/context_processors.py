from .models import SiteSettings, SocialLink

ADMIN_PREFIX = "/admin"


def get_site(request=None):
    """The one SiteSettings row, fetched at most once per request."""
    if request is not None and hasattr(request, "_site_settings"):
        return request._site_settings
    site = SiteSettings.objects.filter(pk=1).first() or SiteSettings.objects.create(pk=1)
    if request is not None:
        request._site_settings = site
    return site


def site(request):
    if request.path.startswith(ADMIN_PREFIX):  # the dashboard does not use any of this: skip 3 queries per page
        return {}
    return {"s": get_site(request), "socials": SocialLink.objects.all(), "color_choices": SiteSettings.COLORS}
