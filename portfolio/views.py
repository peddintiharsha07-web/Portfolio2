from datetime import timedelta

from django import forms
from django.contrib import messages
from django.core import signing
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from analytics.utils import client_ip, hash_value

<<<<<<< HEAD
from .context_processors import get_site
=======
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
from .models import Certificate, ContactMessage, Project, Service, SiteSettings, Skill

FORM_SIGNER = signing.TimestampSigner(salt="contact-form")
MIN_FILL_SECONDS = 3
MAX_PER_HOUR = 3


class ContactForm(forms.Form):
    name = forms.CharField(max_length=100, strip=True, error_messages={"required": "Please enter your name."})
    email = forms.EmailField(max_length=254, error_messages={"required": "Please enter your email.", "invalid": "Enter a valid email address."})
    message = forms.CharField(max_length=3000, min_length=5, strip=True, error_messages={
        "required": "Please write a message.", "min_length": "Your message is too short."})


def _project_filters(projects):
    """Category chips (with counts) and technology options for the Projects filter bar."""
    labels = dict(Project.CATEGORIES)
    counts = {}
    techs = {}
    for p in projects:
        counts[p.category] = counts.get(p.category, 0) + 1
        for t in p.tech_list:
            techs.setdefault(t.lower(), t)
    cats = [{"key": k, "label": labels[k], "count": counts[k]} for k, _ in Project.CATEGORIES if k in counts]
    return cats, sorted(techs.items(), key=lambda kv: kv[1].lower())


def home(request):
<<<<<<< HEAD
    site = get_site(request)
    words = [t.text for t in site.typing_texts.all()] or [site.role]
    # The long case-study texts are only needed on the detail page: do not pull them for every card.
    projects = list(Project.objects.defer("problem_statement", "solution", "responsibilities",
                                          "development_process", "challenges_solutions", "outcome"))
=======
    site = SiteSettings.objects.get(pk=1) if SiteSettings.objects.exists() else SiteSettings.objects.create(pk=1)
    words = [t.text for t in site.typing_texts.all()] or [site.role]
    projects = list(Project.objects.all())
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
    project_categories, project_techs = _project_filters(projects)
    return render(request, "portfolio/home.html", {
        "skills": Skill.objects.all(),
        "certificates": Certificate.objects.all(),
        "projects": projects,
        "project_categories": project_categories,
        "project_techs": project_techs,
        "has_featured": any(p.is_featured for p in projects),
        "services": Service.objects.all(),
        "typing_words": words,
        "form_ts": FORM_SIGNER.sign("form"),
    })


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    ids = list(Project.objects.values_list("pk", flat=True))
    i = ids.index(project.pk)
    return render(request, "portfolio/project_detail.html", {
        "p": project,
        "categories": project.categories.all(),
        "features": project.features.all(),
        "flow": project.flow_steps.all(),
        "gallery": project.gallery.all(),
        "prev": Project.objects.filter(pk=ids[i - 1]).first() if i > 0 else None,
        "next": Project.objects.filter(pk=ids[i + 1]).first() if i < len(ids) - 1 else None,
    })


@require_POST
def set_color(request):
    """Only logged-in admins can change the site colour; it is saved for every visitor."""
    if not request.user.is_staff:
        return JsonResponse({"ok": False}, status=403)
    color = request.POST.get("color")
    if color not in dict(SiteSettings.COLORS):
        return JsonResponse({"ok": False}, status=400)
    site, _ = SiteSettings.objects.get_or_create(pk=1)
    site.default_color = color
    site.save()
    return JsonResponse({"ok": True})


@require_POST
def contact_submit(request):
    """Public contact form. No login needed; CSRF-protected, honeypot + timing + rate-limit spam checks."""
    wants_json = request.headers.get("X-Requested-With") == "XMLHttpRequest" or "application/json" in request.headers.get("Accept", "")

    def respond(ok, message, status=200, errors=None):
        if wants_json:
            return JsonResponse({"ok": ok, "message": message, "errors": errors or {}}, status=status)
        (messages.success if ok else messages.error)(request, message)
        return redirect("/#contact")

    form = ContactForm(request.POST)
    if not form.is_valid():
        errs = {k: v[0] for k, v in form.errors.items()}
        return respond(False, "Please fix the highlighted fields.", 400, errs)

    # Honeypot: real visitors never see or fill this field. Pretend success so bots learn nothing.
    if request.POST.get("website"):
        return respond(True, "Thank you! Your message has been sent.")
    try:
        FORM_SIGNER.unsign(request.POST.get("ts", ""), max_age=60 * 60 * 6)
    except signing.BadSignature:
        return respond(False, "This form has expired. Please reload the page and try again.", 400)
    ts_age = _signed_age(request.POST.get("ts", ""))
    if ts_age is not None and ts_age < MIN_FILL_SECONDS:
        return respond(False, "That was too fast. Please try again in a moment.", 429)

    sender = hash_value("contact:" + client_ip(request))
    since = timezone.now() - timedelta(hours=1)
    if ContactMessage.objects.filter(sender_hash=sender, created_at__gte=since).count() >= MAX_PER_HOUR:
        return respond(False, "You have sent several messages recently. Please try again later.", 429)

    d = form.cleaned_data
    if ContactMessage.objects.filter(sender_hash=sender, email=d["email"], message=d["message"], created_at__gte=since).exists():
        return respond(True, "Thank you! Your message has been sent.")
    ContactMessage.objects.create(name=d["name"], email=d["email"], message=d["message"], sender_hash=sender)
    return respond(True, "Thank you! Your message has been sent. I will get back to you soon.")


def _signed_age(value):
    """Seconds since the form token was issued (None if it cannot be read)."""
    try:
        timestamp = value.rsplit(":", 2)[1]
        return timezone.now().timestamp() - signing.b62_decode(timestamp)
    except Exception:
        return None
