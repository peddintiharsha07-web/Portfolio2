from urllib.parse import urlparse

from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from portfolio.models import Project

from . import utils
from .models import ClickEvent, Visitor

LINK_TYPES = {"live", "github", "behance", "figma", "video", "docs", "project_card", "social", "certificate", "resume", "external"}


@csrf_exempt  # beacon from the public site; protected by same-origin check below, carries no privileged action
@require_POST
def track_click(request):
    """Store one click. Always answers 204 so tracking can never interfere with navigation."""
    ok = HttpResponse(status=204)
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated and user.is_staff:
        return ok
    if utils.is_bot(request.META.get("HTTP_USER_AGENT", "")):
        return ok
    origin = request.META.get("HTTP_ORIGIN") or request.META.get("HTTP_REFERER", "")
    if origin and (urlparse(origin).hostname or "") != request.get_host().split(":")[0]:
        return ok

    link_type = request.POST.get("link_type", "external")
    if link_type not in LINK_TYPES:
        link_type = "external"
    url = request.POST.get("url", "")[:500]
    if url and urlparse(url).scheme not in ("http", "https", ""):
        return ok

    project = None
    pid = request.POST.get("project_id", "")
    if pid.isdigit():
        project = Project.objects.filter(pk=int(pid)).first()

    visitor = None
    raw = request.COOKIES.get(utils.VID_COOKIE)
    if raw:
        visitor = Visitor.objects.filter(anon_id=utils.hash_value(raw)).first()

    ClickEvent.objects.create(
        visitor=visitor, project=project, project_title=(project.title if project else "")[:100],
        link_type=link_type, label=request.POST.get("label", "")[:100], url=url,
        page_path=request.POST.get("page", "")[:300],
    )
    return ok
