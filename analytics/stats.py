"""All dashboard numbers come from real PostgreSQL queries on PageView / ClickEvent / Visitor."""
from datetime import date, datetime, time, timedelta

<<<<<<< HEAD
from django.db.models import Count, Q
=======
from django.db.models import Count
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone

from .models import ClickEvent, PageView, Visitor

RANGES = [("today", "Today"), ("7", "7 days"), ("30", "30 days"), ("90", "90 days"), ("all", "All time")]


def _aware(d, end=False):
    dt = datetime.combine(d + timedelta(days=1) if end else d, time.min)
    return timezone.make_aware(dt)


def parse_range(request):
    """Date filter from ?range=today|7|30|90|all or ?from=YYYY-MM-DD&to=YYYY-MM-DD."""
    today = timezone.localdate()
    f, t = request.GET.get("from", ""), request.GET.get("to", "")
    key = request.GET.get("range", "30")
    start = end = None
    if f or t:
        try:
            d1 = date.fromisoformat(f) if f else None
            d2 = date.fromisoformat(t) if t else today
            if d1 and d1 > d2:
                d1, d2 = d2, d1
            start, end, key = (_aware(d1) if d1 else None), _aware(d2, end=True), "custom"
        except ValueError:
            f = t = ""
            key = "30"
    if key != "custom":
        if key not in dict(RANGES):
            key = "30"
        if key == "today":
            start = _aware(today)
        elif key != "all":
            start = _aware(today - timedelta(days=int(key) - 1))
    first_day = timezone.localtime(start).date() if start else None
    last_day = timezone.localtime(end - timedelta(seconds=1)).date() if end else today
    return {"key": key, "start": start, "end": end, "from": f, "to": t, "first_day": first_day, "last_day": last_day}


def _apply(qs, rng, field="created_at"):
    if rng["start"]:
        qs = qs.filter(**{f"{field}__gte": rng["start"]})
    if rng["end"]:
        qs = qs.filter(**{f"{field}__lt": rng["end"]})
    return qs


def _days(rng, fallback_qs=None):
    last = rng["last_day"]
    first = rng["first_day"]
    if first is None:
        oldest = fallback_qs.order_by("created_at").values_list("created_at", flat=True).first() if fallback_qs is not None else None
        first = timezone.localtime(oldest).date() if oldest else last - timedelta(days=29)
    if (last - first).days > 365:
        first = last - timedelta(days=365)
    return [first + timedelta(days=i) for i in range((last - first).days + 1)]


def visitors_series(rng):
    """Per-day page views and unique visitors across the selected range."""
    qs = _apply(PageView.objects.all(), rng)
    rows = (qs.annotate(d=TruncDate("created_at")).values("d")
            .annotate(views=Count("id"), visitors=Count("visitor", distinct=True)).order_by("d"))
    by_day = {r["d"]: r for r in rows}
    days = _days(rng, PageView.objects.all())
    return {
        "labels": [d.strftime("%d %b") for d in days],
        "views": [by_day[d]["views"] if d in by_day else 0 for d in days],
        "visitors": [by_day[d]["visitors"] if d in by_day else 0 for d in days],
    }


def overview():
<<<<<<< HEAD
    """Headline numbers that do not depend on the range filter (2 queries instead of 9)."""
    now = timezone.now()
    today = _aware(timezone.localdate())
    month_start = _aware(timezone.localdate().replace(day=1))

    def uniq(since):
        return Count("visitor", distinct=True, filter=Q(created_at__gte=since))

    data = PageView.objects.aggregate(
        page_views=Count("id"),
        total_visitors=Count("visit_id", distinct=True),      # visits (browser sessions)
        unique_visitors=Count("visitor", distinct=True),
        today=uniq(today), last7=uniq(now - timedelta(days=7)),
        last30=uniq(now - timedelta(days=30)), month=uniq(month_start),
    )
    data["clicks"] = ClickEvent.objects.count()
    return data
=======
    """Headline numbers that do not depend on the range filter."""
    now = timezone.now()
    today = _aware(timezone.localdate())
    month_start = _aware(timezone.localdate().replace(day=1))
    pv = PageView.objects

    def uniq_since(dt):
        return pv.filter(created_at__gte=dt).values("visitor").distinct().count()

    return {
        "total_visitors": pv.values("visit_id").distinct().count(),     # visits (browser sessions)
        "unique_visitors": Visitor.objects.filter(page_views__isnull=False).distinct().count(),
        "page_views": pv.count(),
        "today": uniq_since(today),
        "last7": uniq_since(now - timedelta(days=7)),
        "last30": uniq_since(now - timedelta(days=30)),
        "month": uniq_since(month_start),
        "clicks": ClickEvent.objects.count(),
    }
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a


def monthly_visitors(months=12):
    today = timezone.localdate()
    y, m = today.year, today.month
    keys = []
    for _ in range(months):
        keys.append((y, m))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    keys.reverse()
    start = _aware(date(keys[0][0], keys[0][1], 1))
    rows = (PageView.objects.filter(created_at__gte=start).annotate(mo=TruncMonth("created_at")).values("mo")
            .annotate(c=Count("visitor", distinct=True)))
    got = {(timezone.localtime(r["mo"]).year, timezone.localtime(r["mo"]).month): r["c"] for r in rows}
    return {"labels": [date(a, b, 1).strftime("%b %Y") for a, b in keys], "values": [got.get(k, 0) for k in keys]}


def _group(qs, field, limit=8, label_map=None):
    rows = qs.values(field).annotate(c=Count("id")).order_by("-c")[:limit]
    return [{"label": (label_map or {}).get(r[field], r[field]) or "Unknown", "count": r["c"]} for r in rows]


<<<<<<< HEAD
def breakdowns(rng, keys=None):
    """Grouped counts for the charts. Pass `keys` to run only the groups a page actually shows."""
    qs = _apply(PageView.objects.all(), rng)
    visits = qs.filter(is_entry=True)
    src_names = {"direct": "Direct", "search": "Search engines", "social": "Social", "referral": "Referral"}
    groups = {
        "top_pages": lambda: _group(qs, "path", 10),
        "devices": lambda: _group(visits, "device_type", 5),
        "browsers": lambda: _group(visits, "browser", 6),
        "os": lambda: _group(visits, "os", 6),
        "sources": lambda: _group(visits, "source_type", 6, src_names),
        "source_sites": lambda: _group(visits.exclude(source=""), "source", 8),
    }
    return {k: fn() for k, fn in groups.items() if keys is None or k in keys}
=======
def breakdowns(rng):
    qs = _apply(PageView.objects.all(), rng)
    visits = qs.filter(is_entry=True)
    src_names = {"direct": "Direct", "search": "Search engines", "social": "Social", "referral": "Referral"}
    return {
        "top_pages": _group(qs, "path", 10),
        "devices": _group(visits, "device_type", 5),
        "browsers": _group(visits, "browser", 6),
        "os": _group(visits, "os", 6),
        "sources": _group(visits, "source_type", 6, src_names),
        "source_sites": [r for r in _group(visits.exclude(source=""), "source", 8)],
    }
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a


def range_summary(rng):
    qs = _apply(PageView.objects.all(), rng)
    return {
        "page_views": qs.count(),
        "visits": qs.values("visit_id").distinct().count(),
        "unique": qs.values("visitor").distinct().count(),
    }


def click_stats(rng):
    qs = _apply(ClickEvent.objects.all(), rng)
    labels = dict(zip(*zip(*[(k, k.replace("_", " ").title()) for k in
                             ("live", "github", "behance", "figma", "video", "docs", "project_card", "social", "certificate", "resume", "external")])))
    labels.update({"behance": "Case Study", "live": "Live Demo", "project_card": "Project details"})
    by_project = list(qs.exclude(project_title="").values("project_title").annotate(c=Count("id")).order_by("-c")[:10])
    by_type = [{"label": labels.get(r["link_type"], r["link_type"]), "count": r["c"]}
               for r in qs.values("link_type").annotate(c=Count("id")).order_by("-c")]
    top_links = list(qs.exclude(url="").values("url", "label", "link_type").annotate(c=Count("id")).order_by("-c")[:10])
    rows = (qs.annotate(d=TruncDate("created_at")).values("d").annotate(c=Count("id")).order_by("d"))
    by_day = {r["d"]: r["c"] for r in rows}
    days = _days(rng, ClickEvent.objects.all())
    return {
        "total": qs.count(),
        "projects_clicked": qs.exclude(project__isnull=True).values("project").distinct().count(),
        "by_project": [{"label": r["project_title"], "count": r["c"]} for r in by_project],
        "by_type": by_type,
        "top_links": top_links,
        "series": {"labels": [d.strftime("%d %b") for d in days], "values": [by_day.get(d, 0) for d in days]},
        "type_labels": labels,
    }
