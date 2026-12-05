from django.core.files.base import ContentFile
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.utils.http import content_disposition_header
from django.views.decorators.http import require_safe

from .models import StoredAsset

ONE_YEAR = 60 * 60 * 24 * 365


@require_safe
def serve_database_file(request, name):
    """Stream an upload that lives in PostgreSQL.

    Each upload gets a unique name (uuid/filename), so the bytes behind a URL never change. That makes it safe
    to let browsers and Vercel's CDN keep them for a year, which also stops every image view from hitting the database.
    """
    asset = get_object_or_404(StoredAsset, name=name)
    filename = name.rsplit("/", 1)[-1]
    response = FileResponse(ContentFile(bytes(asset.data), name=filename), content_type=asset.content_type)
    response["Content-Length"] = str(asset.size)
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = f"public, max-age={ONE_YEAR}, s-maxage={ONE_YEAR}, immutable"
    # Images show inline; PDFs open in the browser or download via the link's download attribute.
    response["Content-Disposition"] = content_disposition_header(False, filename)
    return response
