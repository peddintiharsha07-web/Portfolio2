"""Records anonymous page views for the public site only.

Skipped: admins, the dashboard, static/media, tracking endpoints, bots, prefetch,
non-GET requests, non-HTML and error responses. A repeat of the same page by the same
visitor within 30 seconds (refresh / double load) is not stored again.
"""
import logging
from datetime import timedelta

from django.conf import settings
from django.db import DatabaseError
from django.utils import timezone

from . import utils

log = logging.getLogger(__name__)
<<<<<<< HEAD
SKIP_PREFIXES = ("/admin", "/dashboard", "/static/", "/db-media/", "/track/", "/set-color/", "/contact/", "/favicon", "/robots.txt")
=======
SKIP_PREFIXES = ("/dashboard", "/static/", "/db-media/", "/track/", "/set-color/", "/contact/", "/favicon", "/robots.txt")
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
DEDUP_SECONDS = 30


class VisitorTrackingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            self._track(request, response)
        except DatabaseError:
            log.exception("analytics: could not store page view")
        except Exception:  # analytics must never break the site
            log.exception("analytics: unexpected tracking error")
        return response

    def _track(self, request, response):
        if not getattr(settings, "ANALYTICS_ENABLED", True):
            return
        if request.method != "GET" or response.status_code != 200:
            return
        if request.path.startswith(SKIP_PREFIXES):
            return
        if "text/html" not in response.get("Content-Type", ""):
            return
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated and user.is_staff:
            return
        ua = request.META.get("HTTP_USER_AGENT", "")
        if utils.is_bot(ua):
            return
        purpose = (request.META.get("HTTP_SEC_PURPOSE", "") + request.META.get("HTTP_PURPOSE", "")).lower()
        if "prefetch" in purpose or request.META.get("HTTP_X_MOZ") == "prefetch":
            return

        from .models import PageView, Visitor

        vid_raw = request.COOKIES.get(utils.VID_COOKIE)
        new_vid = not vid_raw
        if new_vid:
            vid_raw = utils.new_token()
        visit_raw = request.COOKIES.get(utils.VISIT_COOKIE)
        new_visit = not visit_raw
        if new_visit:
            visit_raw = utils.new_token()

<<<<<<< HEAD
        visitor, created = Visitor.objects.get_or_create(anon_id=utils.hash_value(vid_raw))
=======
        visitor, _ = Visitor.objects.get_or_create(anon_id=utils.hash_value(vid_raw))
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
        visit_id = utils.hash_value("visit:" + visit_raw)
        path = request.path[:300]

        recent = timezone.now() - timedelta(seconds=DEDUP_SECONDS)
        if not PageView.objects.filter(visitor=visitor, visit_id=visit_id, path=path, created_at__gte=recent).exists():
            device, browser, os_name = utils.parse_ua(ua)
            if new_visit:
                source_type, source = utils.classify_source(request)
                if source_type == "internal":
                    source_type, source = "direct", ""
            else:
                source_type, source = "internal", ""
            PageView.objects.create(
                visitor=visitor, visit_id=visit_id, path=path, device_type=device, browser=browser,
                os=os_name, source_type=source_type, source=source, is_entry=new_visit,
            )
<<<<<<< HEAD
            if not created:
                Visitor.objects.filter(pk=visitor.pk).update(last_seen=timezone.now())
=======
            Visitor.objects.filter(pk=visitor.pk).update(last_seen=timezone.now())
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a

        secure = not settings.DEBUG
        if new_vid:
            response.set_cookie(utils.VID_COOKIE, vid_raw, max_age=60 * 60 * 24 * 365, httponly=True, samesite="Lax", secure=secure)
        if new_visit:
            response.set_cookie(utils.VISIT_COOKIE, visit_raw, httponly=True, samesite="Lax", secure=secure)
