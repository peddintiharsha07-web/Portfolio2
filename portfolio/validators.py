from urllib.parse import urlparse

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator

_http = URLValidator(schemes=["http", "https"])


def _host_matches(value, domains):
    host = (urlparse(value).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in domains)


def validate_http_url(value):
    """Only http(s) links are accepted (blocks javascript:, ftp:, data: ...)."""
    _http(value)


def validate_behance_url(value):
    validate_http_url(value)
    if not _host_matches(value, ["behance.net"]):
        raise ValidationError("Enter a Behance link, e.g. https://www.behance.net/gallery/123456/Project-Name")
    if urlparse(value).path.strip("/") == "":
        raise ValidationError("Use the exact Behance project page, not the Behance homepage.")


def validate_figma_url(value):
    validate_http_url(value)
    if not _host_matches(value, ["figma.com"]):
        raise ValidationError("Enter a Figma link, e.g. https://www.figma.com/design/... or /proto/...")


<<<<<<< HEAD
MAX_IMAGE_BYTES = 4 * 1024 * 1024  # Vercel rejects request bodies over 4.5 MB


def validate_image_size(f):
    """Reject new uploads over 4 MB (already-stored files are skipped so the storage backend is never hit)."""
=======
MAX_IMAGE_BYTES = 5 * 1024 * 1024


def validate_image_size(f):
    """Reject new uploads over 5 MB (already-stored files are skipped so the storage backend is never hit)."""
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
    if getattr(f, "_committed", False):
        return
    try:
        size = f.size
    except Exception:
        return
    if size > MAX_IMAGE_BYTES:
<<<<<<< HEAD
        raise ValidationError("This image is larger than 4 MB. Please compress it and try again.")
=======
        raise ValidationError("This image is larger than 5 MB. Please compress it and try again.")
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
