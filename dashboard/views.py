from datetime import timedelta
from functools import wraps
from urllib.parse import quote

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.core.cache import cache
from django.core.files.storage import default_storage
from django.core.mail import EmailMessage
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import FileField, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from analytics import stats
from analytics.models import ClickEvent, PageView
from analytics.utils import client_ip, hash_value
from portfolio.models import ContactMessage, SiteSettings

from . import forms as f
from .registry import NAV, RESOURCES

PAGE_SIZE = 10
LOGIN_MAX_FAILS = 5
LOGIN_LOCK_SECONDS = 15 * 60


def staff_required(view):
    """Only active staff users get in. Everyone else is sent to the dashboard login."""
    @wraps(view)
    @never_cache
<<<<<<< HEAD
    def wrapper(request, *a, **kw):
=======
    def wrapper(request,*a,**kw):
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
        u = request.user
        if not (u.is_authenticated and u.is_active and u.is_staff):
            return redirect(f"{reverse('dashboard:login')}?next={quote(request.get_full_path())}")
        return view(request, *a, **kw)
    return wrapper


def render_page(request, template, ctx, active):
    nav = [{"key": k, "label": lbl, "icon": ic,
            "url": reverse("dashboard:list", args=[k]) if k in RESOURCES else reverse(f"dashboard:{k}")} for k, lbl, ic in NAV]
    ctx.update({
        "nav": nav, "active": active,
        "unread_count": ContactMessage.objects.filter(is_read=False).count(),
        "email_configured": settings.EMAIL_CONFIGURED,
    })
<<<<<<< HEAD
    return render(request, template, ctx)
=======
    return render(request, template,ctx)
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a


def paginate(request, qs, size=PAGE_SIZE):
    return Paginator(qs, size).get_page(request.GET.get("page"))


# ------------------------------------------------------------------ auth
@never_cache
def login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("dashboard:home")
    form = AuthenticationForm(request, data=request.POST or None)
    form.fields["username"].widget.attrs.update({"class": "input", "autofocus": True, "autocomplete": "username"})
    form.fields["password"].widget.attrs.update({"class": "input", "autocomplete": "current-password"})
    key = "dashlogin:" + hash_value(client_ip(request))
    locked = cache.get(key, 0) >= LOGIN_MAX_FAILS
    if request.method == "POST":
        if locked:
            form.add_error(None, "Too many failed attempts. Please wait 15 minutes and try again.")
        elif form.is_valid():
            user = form.get_user()
            if user.is_staff and user.is_active:
                cache.delete(key)
                login(request, user)
                nxt = request.POST.get("next") or request.GET.get("next") or ""
                if not url_has_allowed_host_and_scheme(nxt, {request.get_host()}, require_https=request.is_secure()):
                    nxt = reverse("dashboard:home")
                return redirect(nxt)
            form.add_error(None, "This account does not have dashboard access.")
        else:
            cache.set(key, cache.get(key, 0) + 1, LOGIN_LOCK_SECONDS)
    return render(request, "dashboard/login.html", {"form": form, "next": request.GET.get("next", "")})


@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, "You have been signed out.")
    return redirect("dashboard:login")


# ------------------------------------------------------------------ home
def _activity(limit=10):
    items = []
    for mm in ContactMessage.objects.order_by("-created_at")[:6]:
        items.append({"t": mm.created_at, "icon": "bi-envelope", "text": f"New message from {mm.name}",
                      "url": reverse("dashboard:message", args=[mm.pk])})
    for c in ClickEvent.objects.order_by("-created_at")[:6]:
        items.append({"t": c.created_at, "icon": "bi-cursor", "text": f"{c.label or c.link_type} clicked" + (f" on {c.project_title}" if c.project_title else ""), "url": ""})
    for v in PageView.objects.filter(is_entry=True).select_related("visitor").order_by("-created_at")[:6]:
        items.append({"t": v.created_at, "icon": "bi-person", "text": f"New visit {v.visitor.label} ({v.device_type})", "url": ""})
    items.sort(key=lambda x: x["t"], reverse=True)
    return items[:limit]


def _live_numbers():
    s = stats.overview()
    s["unread"] = ContactMessage.objects.filter(is_read=False).count()
    return s


@staff_required
def home(request):
    from portfolio.models import Certificate, Project, Skill
    rng = stats.parse_range(type("R", (), {"GET": {"range": "30"}})())
<<<<<<< HEAD
    bd = stats.breakdowns(rng, ("sources", "top_pages"))
    data = {
        "series": stats.visitors_series(rng),
        "monthly": stats.monthly_visitors(),
        "sources": bd["sources"],
    }
    top_pages = bd["top_pages"][:5]
=======
    data = {
        "series": stats.visitors_series(rng),
        "monthly": stats.monthly_visitors(),
        "sources": stats.breakdowns(rng)["sources"],
    }
    top_pages = stats.breakdowns(rng)["top_pages"][:5]
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
    return render_page(request, "dashboard/home.html", {
        "s": _live_numbers(), "chart_data": data, "top_pages": top_pages, "activity": _activity(),
        "counts": {"projects": Project.objects.count(), "skills": Skill.objects.count(), "certificates": Certificate.objects.count()},
        "recent_messages": ContactMessage.objects.order_by("-created_at")[:5],
    }, "home")


@staff_required
def api_stats(request):
    rng = stats.parse_range(type("R", (), {"GET": {"range": "30"}})())
    return JsonResponse({"stats": _live_numbers(), "series": stats.visitors_series(rng)})


<<<<<<< HEAD
=======







>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
# ------------------------------------------------------------------ generic CRUD
def _res(key):
    r = RESOURCES.get(key)
    if not r:
        raise Http404
    return r


def _file_fields(model):
    return [fld for fld in model._meta.fields if isinstance(fld, FileField)]


def _purge_files(instance):
    """Remove stored uploads that belong to an object (and its inline children) being deleted."""
    for fld in _file_fields(instance._meta.model):
        name = getattr(instance, fld.name).name
        if name:
            default_storage.delete(name)
    for rel in instance._meta.related_objects:
        if rel.one_to_many and _file_fields(rel.related_model):
            for child in getattr(instance, rel.get_accessor_name()).all():
                _purge_files(child)


@staff_required
def resource_list(request, key):
    r = _res(key)
    qs = r.model.objects.all()
    q = request.GET.get("q", "").strip()
    if q and r.search:
        cond = Q()
        for fld in r.search:
            cond |= Q(**{f"{fld}__icontains": q})
        qs = qs.filter(cond)
    filters = []
    for fld in r.filters:
        field = r.model._meta.get_field(fld)
        val = request.GET.get(fld, "")
        valid = {str(c[0]) for c in field.choices}
        if val in valid:
            qs = qs.filter(**{fld: val})
        filters.append({"name": fld, "label": field.verbose_name.title(), "choices": field.choices, "value": val})
    page = paginate(request, qs)
    rows = []
    for o in page:
        cells = []
        for _, attr in r.cols:
            v = getattr(o, attr)
            v = v() if callable(v) else v
            cells.append({"v": v, "bool": isinstance(v, bool)})
        thumb = ""
        if r.thumb:
            try:
                thumb = getattr(o, r.thumb).url if getattr(o, r.thumb) else ""
            except Exception:
                thumb = ""
        rows.append({"obj": o, "cells": cells, "thumb": thumb})
    return render_page(request, "dashboard/list.html", {"r": r, "page": page, "rows": rows, "q": q, "filters": filters, "total": qs.count()}, key)


@staff_required
def resource_form(request, key, pk=None):
    r = _res(key)
    obj = get_object_or_404(r.model, pk=pk) if pk else None
    bound = request.method == "POST"
    old = {fld.name: getattr(obj, fld.name).name for fld in _file_fields(r.model)} if obj else {}  # before validation touches the instance
    form = r.form_class(request.POST if bound else None, request.FILES if bound else None, instance=obj)
    sets = [(title, FS(request.POST if bound else None, request.FILES if bound else None, instance=form.instance, prefix=prefix), hint)
            for title, prefix, FS, hint in r.formsets]
    if bound and form.is_valid() and all(fs.is_valid() for _, fs, _ in sets):
        with transaction.atomic():
            saved = form.save()
            for _, fs, _ in sets:
                fs.instance = saved
                fs.save()
                for gone in fs.deleted_objects:
                    _purge_files(gone)
            for name, old_name in old.items():
                new_name = getattr(saved, name).name
                if old_name and old_name != new_name:
                    default_storage.delete(old_name)
        messages.success(request, f"{r.singular} {'updated' if obj else 'created'} successfully.")
        return redirect("dashboard:list", key=key)
    if bound:
        messages.error(request, "Please fix the errors below.")
    return render_page(request, "dashboard/form.html", {"r": r, "form": form, "obj": obj, "sets": sets, "groups": r.fieldsets}, key)


@staff_required
def resource_delete(request, key, pk):
    r = _res(key)
    obj = get_object_or_404(r.model, pk=pk)
    if request.method == "POST":
        with transaction.atomic():
            _purge_files(obj)
            obj.delete()
        messages.success(request, f"{r.singular} deleted.")
        return redirect("dashboard:list", key=key)
    return render_page(request, "dashboard/confirm_delete.html", {"r": r, "obj": obj}, key)


# ------------------------------------------------------------------ site content & settings
@staff_required
def site_settings(request, section):
    if section not in ("portfolio", "settings"):
        raise Http404
    site, _ = SiteSettings.objects.get_or_create(pk=1)
    Form, groups = f.settings_form(section)
    bound = request.method == "POST"
    old = {fld.name: getattr(site, fld.name).name for fld in _file_fields(SiteSettings)}  # before validation touches the instance
    form = Form(request.POST if bound else None, request.FILES if bound else None, instance=site)
    typing = f.TypingFormSet(request.POST if bound else None, instance=site, prefix="typing") if section == "portfolio" else None
    if bound and form.is_valid() and (typing is None or typing.is_valid()):
        with transaction.atomic():
            saved = form.save()
            if typing is not None:
                typing.save()
            for name, old_name in old.items():
                new_name = getattr(saved, name).name
                if old_name and old_name != new_name:
                    default_storage.delete(old_name)
        messages.success(request, "Changes saved. They are live on your website.")
        return redirect("dashboard:portfolio" if section == "portfolio" else "dashboard:settings")
    if bound:
        messages.error(request, "Please fix the errors below.")
    title = "Portfolio Content" if section == "portfolio" else "Website Settings"
    return render_page(request, "dashboard/settings.html", {
        "form": form, "groups": groups, "typing": typing, "title": title, "section": section,
    }, section)


@staff_required
def profile(request):
    user = request.user
    pform = f.ProfileForm(request.POST if request.POST.get("action") == "profile" else None, instance=user)
    pwform = PasswordChangeForm(user, request.POST if request.POST.get("action") == "password" else None)
    for fld in pwform.fields.values():
        fld.widget.attrs["class"] = "input"
    if request.method == "POST":
        if request.POST.get("action") == "profile" and pform.is_valid():
            pform.save()
            messages.success(request, "Profile updated.")
            return redirect("dashboard:profile")
        if request.POST.get("action") == "password" and pwform.is_valid():
            pwform.save()
            update_session_auth_hash(request, pwform.user)
            messages.success(request, "Password changed.")
            return redirect("dashboard:profile")
    return render_page(request, "dashboard/profile.html", {"pform": pform, "pwform": pwform}, "profile")


# ------------------------------------------------------------------ contact messages
@staff_required
def message_list(request):
    qs = ContactMessage.objects.all()
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(email__icontains=q) | Q(message__icontains=q))
    if status == "unread":
        qs = qs.filter(is_read=False)
    elif status == "read":
        qs = qs.filter(is_read=True)
    elif status == "replied":
        qs = qs.filter(replied_at__isnull=False)
    base = ContactMessage.objects
    return render_page(request, "dashboard/messages.html", {
        "page": paginate(request, qs, 15), "q": q, "status": status,
        "totals": {"all": base.count(), "unread": base.filter(is_read=False).count(), "replied": base.filter(replied_at__isnull=False).count()},
    }, "messages")


@staff_required
def message_detail(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    if not msg.is_read and request.method == "GET":
        msg.is_read = True
        msg.save(update_fields=["is_read"])
    site, _ = SiteSettings.objects.get_or_create(pk=1)
    form = f.ReplyForm(initial={"subject": f"Re: Your message to {site.name}"})
    if request.method == "POST":
        form = f.ReplyForm(request.POST)
        if not settings.EMAIL_CONFIGURED:
            messages.error(request, "Email is not configured on the server. Set EMAIL_HOST, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD and DEFAULT_FROM_EMAIL, then try again.")
        elif form.is_valid():
            try:
                EmailMessage(form.cleaned_data["subject"], form.cleaned_data["body"], settings.DEFAULT_FROM_EMAIL,
                             [msg.email], reply_to=[site.email]).send(fail_silently=False)
            except Exception as exc:  # SMTP/network/header errors; never echo credentials
                messages.error(request, f"The email could not be sent ({exc.__class__.__name__}). Check your email settings.")
            else:
                msg.replied_at, msg.reply_text, msg.is_read = timezone.now(), form.cleaned_data["body"], True
                msg.save(update_fields=["replied_at", "reply_text", "is_read"])
                messages.success(request, f"Reply sent to {msg.email}.")
                return redirect("dashboard:message", pk=pk)
    return render_page(request, "dashboard/message_detail.html", {"m": msg, "form": form}, "messages")


@require_POST
@staff_required
def message_toggle(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    msg.is_read = not msg.is_read
    msg.save(update_fields=["is_read"])
    messages.success(request, "Marked as read." if msg.is_read else "Marked as unread.")
    nxt = request.POST.get("next", "")
    return redirect(nxt if url_has_allowed_host_and_scheme(nxt, {request.get_host()}) else "dashboard:messages")


@require_POST
@staff_required
def message_delete(request, pk):
    get_object_or_404(ContactMessage, pk=pk).delete()
    messages.success(request, "Message deleted.")
    return redirect("dashboard:messages")


# ------------------------------------------------------------------ analytics pages
@staff_required
def visitors(request):
    rng = stats.parse_range(request)
    qs = stats._apply(PageView.objects.select_related("visitor"), rng)
    q = request.GET.get("q", "").strip()
    device = request.GET.get("device", "")
    if q:
        qs = qs.filter(Q(path__icontains=q) | Q(visitor__anon_id__startswith=q.lower().replace("v-", "")))
    if device in ("desktop", "mobile", "tablet"):
        qs = qs.filter(device_type=device)
<<<<<<< HEAD
    bd = stats.breakdowns(rng)
    chart = {"series": stats.visitors_series(rng), "monthly": stats.monthly_visitors(), **bd}
    return render_page(request, "dashboard/visitors.html", {
        "rng": rng, "ranges": stats.RANGES, "o": stats.overview(), "sel": stats.range_summary(rng),
        "b": bd, "chart_data": chart, "page": paginate(request, qs, 15), "q": q, "device": device,
=======
    chart = {"series": stats.visitors_series(rng), "monthly": stats.monthly_visitors(), **stats.breakdowns(rng)}
    return render_page(request, "dashboard/visitors.html", {
        "rng": rng, "ranges": stats.RANGES, "o": stats.overview(), "sel": stats.range_summary(rng),
        "b": stats.breakdowns(rng), "chart_data": chart, "page": paginate(request, qs, 15), "q": q, "device": device,
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
    }, "visitors")


@staff_required
def clicks(request):
    rng = stats.parse_range(request)
    cs = stats.click_stats(rng)
    qs = stats._apply(ClickEvent.objects.select_related("project"), rng)
    ltype = request.GET.get("type", "")
    if ltype:
        qs = qs.filter(link_type=ltype)
    return render_page(request, "dashboard/clicks.html", {
        "rng": rng, "ranges": stats.RANGES, "c": cs, "page": paginate(request, qs, 15), "ltype": ltype,
        "type_labels": cs["type_labels"], "chart_data": {"series": cs["series"], "by_type": cs["by_type"], "by_project": cs["by_project"]},
    }, "clicks")
