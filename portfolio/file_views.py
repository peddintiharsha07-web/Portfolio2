from django.core.files.base import ContentFile
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.utils.http import content_disposition_header

from .models import StoredAsset


def serve_database_file(request, name):
    asset = get_object_or_404(StoredAsset, name=name)
    response = FileResponse(
        ContentFile(bytes(asset.data), name=name.rsplit("/", 1)[-1]),
        content_type=asset.content_type,
    )
    response["Content-Length"] = str(asset.size)
    response["X-Content-Type-Options"] = "nosniff"
    # Display images inline; PDFs may open in the browser or download via the link's download attribute.
    response["Content-Disposition"] = content_disposition_header(False, name.rsplit("/", 1)[-1])
    return response
