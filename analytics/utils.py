"""Small, dependency-free helpers for anonymous analytics."""
import hashlib
import re
import secrets
from urllib.parse import urlparse

from django.conf import settings

VID_COOKIE = "pf_vid"        # returning-visitor identity (1 year, random, anonymous)
VISIT_COOKIE = "pf_visit"    # one browser session = one visit

BOT_RE = re.compile(r"bot|crawl|spider|slurp|facebookexternalhit|preview|monitor|uptime|headless|curl|wget|python-requests|httpclient|lighthouse", re.I)

SEARCH_HOSTS = ("google.", "bing.", "duckduckgo.", "yahoo.", "baidu.", "yandex.", "ecosia.", "brave.", "startpage.")
SOCIAL_HOSTS = ("linkedin.", "lnkd.in", "facebook.", "fb.", "instagram.", "twitter.", "t.co", "x.com", "github.", "behance.",
                "dribbble.", "youtube.", "youtu.be", "reddit.", "whatsapp.", "t.me", "telegram.", "pinterest.", "tiktok.")


def new_token():
    return secrets.token_urlsafe(24)


def hash_value(value):
    """Salted hash so raw cookie values / IPs are never stored."""
    return hashlib.sha256(f"{settings.SECRET_KEY}:{value}".encode()).hexdigest()[:32]


def client_ip(request):
    fwd = request.META.get("HTTP_X_FORWARDED_FOR", "")
    return (fwd.split(",")[0].strip() if fwd else request.META.get("REMOTE_ADDR", "")) or "unknown"


def is_bot(ua):
    return not ua or bool(BOT_RE.search(ua))


def parse_ua(ua):
    ua = ua or ""
    low = ua.lower()
    if "ipad" in low or "tablet" in low or ("android" in low and "mobile" not in low):
        device = "tablet"
    elif any(k in low for k in ("mobi", "iphone", "ipod", "android")):
        device = "mobile"
    else:
        device = "desktop"

    if "edg/" in low or "edge/" in low:
        browser = "Edge"
    elif "opr/" in low or "opera" in low:
        browser = "Opera"
    elif "samsungbrowser" in low:
        browser = "Samsung Internet"
    elif "firefox" in low or "fxios" in low:
        browser = "Firefox"
    elif "chrome" in low or "crios" in low:
        browser = "Chrome"
    elif "safari" in low:
        browser = "Safari"
    else:
        browser = "Other"

    if "windows" in low:
        os_name = "Windows"
    elif "iphone" in low or "ipad" in low or "ipod" in low:
        os_name = "iOS"
    elif "android" in low:
        os_name = "Android"
    elif "mac os" in low or "macintosh" in low:
        os_name = "macOS"
    elif "cros" in low:
        os_name = "ChromeOS"
    elif "linux" in low:
        os_name = "Linux"
    else:
        os_name = "Other"
    return device, browser, os_name


def classify_source(request):
    """Return (source_type, source_name) from utm_source or the Referer header."""
    utm = (request.GET.get("utm_source") or request.GET.get("ref") or "").strip()[:60]
    if utm:
        return "social" if any(h.rstrip(".") in utm.lower() for h in SOCIAL_HOSTS) else "referral", utm.lower()
    ref = request.META.get("HTTP_REFERER", "")
    if not ref:
        return "direct", ""
    host = (urlparse(ref).hostname or "").lower().removeprefix("www.")
    if not host:
        return "direct", ""
    if host == request.get_host().split(":")[0].lower().removeprefix("www."):
        return "internal", ""
    if any(h in host for h in SEARCH_HOSTS):
        return "search", host
    if any(h in host for h in SOCIAL_HOSTS):
        return "social", host
    return "referral", host
