"""Database-backed Django storage for uploads (PostgreSQL bytea via BinaryField)."""
import mimetypes
import uuid
from pathlib import PurePosixPath

from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible
from django.utils.text import get_valid_filename
from django.urls import reverse


SAFE_TYPES = {"image/png", "image/jpeg", "image/webp", "image/gif", "application/pdf", "application/msword",
              "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}


@deconstructible
class PostgreSQLFileStorage(Storage):
    """Stores uploaded file bytes in portfolio.StoredAsset instead of local disk."""

    def _save(self, name, content):
        from .models import StoredAsset

        original = PurePosixPath(name.replace('\\', '/'))
        suffix = original.suffix.lower()
        safe_stem = get_valid_filename(original.stem)[:60] or "upload"
        stored_name = f"{uuid.uuid4().hex}/{safe_stem}{suffix}"
        chunks = []
        for chunk in content.chunks():
            chunks.append(chunk)
        data = b"".join(chunks)
        # Never trust the browser-supplied type: derive it from the (validated) extension and allow-list it,
        # so an upload can never be served as HTML/SVG/JS.
        guessed = mimetypes.guess_type(f"x{suffix}")[0] or ""
        content_type = guessed if guessed in SAFE_TYPES else "application/octet-stream"
        StoredAsset.objects.create(
            name=stored_name,
            data=data,
            content_type=content_type,
            size=len(data),
        )
        return stored_name

    def _open(self, name, mode="rb"):
        from .models import StoredAsset
<<<<<<< HEAD
        try:
            asset = StoredAsset.objects.only("data").get(name=name)
        except StoredAsset.DoesNotExist:
            raise FileNotFoundError(name)
=======
        asset = StoredAsset.objects.get(name=name)
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
        return ContentFile(bytes(asset.data), name=PurePosixPath(name).name)

    def delete(self, name):
        from .models import StoredAsset
        StoredAsset.objects.filter(name=name).delete()

    def exists(self, name):
        from .models import StoredAsset
        return StoredAsset.objects.filter(name=name).exists()

    def size(self, name):
        from .models import StoredAsset
<<<<<<< HEAD
        try:
            return StoredAsset.objects.values_list("size", flat=True).get(name=name)
        except StoredAsset.DoesNotExist:
            raise FileNotFoundError(name)
=======
        return StoredAsset.objects.values_list("size", flat=True).get(name=name)
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a

    def url(self, name):
        return reverse("database_file", kwargs={"name": name})

    def get_valid_name(self, name):
        return get_valid_filename(PurePosixPath(name).name)
