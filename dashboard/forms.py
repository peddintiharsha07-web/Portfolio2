import os

from django import forms
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import UploadedFile
from django.forms import inlineformset_factory

from portfolio import models as m
from portfolio.validators import MAX_IMAGE_BYTES

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
DOC_EXT = {".pdf", ".doc", ".docx"}
<<<<<<< HEAD
MAX_DOC_BYTES = 4 * 1024 * 1024  # Vercel rejects request bodies over 4.5 MB
=======
MAX_DOC_BYTES = 10 * 1024 * 1024
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a


class StyledMixin:
    """Gives every widget the dashboard CSS classes and validates new uploads (type + size)."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        for f in self.fields.values():
            w = f.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs["class"] = "check"
            elif isinstance(w, forms.ClearableFileInput):
                w.attrs["class"] = "file"
                w.attrs["accept"] = ".pdf,.doc,.docx" if not isinstance(f, forms.ImageField) else "image/png,image/jpeg,image/webp,image/gif"
            elif isinstance(w, forms.Select):
                w.attrs["class"] = "input"
            else:
                w.attrs["class"] = "input"
            if isinstance(w, forms.Textarea):
                w.attrs.setdefault("rows", 3)

    def clean(self):
        data = super().clean()
        for name, field in self.fields.items():
            up = data.get(name) if data else None
            if not isinstance(up, UploadedFile):
                continue
            ext = os.path.splitext(up.name)[1].lower()
            if isinstance(field, forms.ImageField):
                if ext not in IMG_EXT:
                    self.add_error(name, "Only JPG, PNG, WebP or GIF images are allowed.")
                elif up.size > MAX_IMAGE_BYTES:
<<<<<<< HEAD
                    self.add_error(name, "Image is larger than 4 MB. Please compress it.")
=======
                    self.add_error(name, "Image is larger than 5 MB. Please compress it.")
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
            elif isinstance(field, forms.FileField):
                if ext not in DOC_EXT:
                    self.add_error(name, "Only PDF, DOC or DOCX files are allowed.")
                elif up.size > MAX_DOC_BYTES:
<<<<<<< HEAD
                    self.add_error(name, "File is larger than 4 MB.")
=======
                    self.add_error(name, "File is larger than 10 MB.")
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
        return data


def make_form(model, fields):
    meta = type("Meta", (), {"model": model, "fields": fields})
    return type(f"{model.__name__}DashForm", (StyledMixin, forms.ModelForm), {"Meta": meta})


class _FSBase(forms.BaseInlineFormSet):
    def add_fields(self, form, index):
        super().add_fields(form, index)
        for f in form.fields.values():
            w = f.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs["class"] = "check"
            elif isinstance(w, forms.ClearableFileInput):
                w.attrs.update({"class": "file", "accept": "image/png,image/jpeg,image/webp,image/gif"})
            else:
                w.attrs["class"] = "input"
            if isinstance(w, forms.Textarea):
                w.attrs.setdefault("rows", 3)

    def clean(self):
        super().clean()
        for form in self.forms:
            for name, field in form.fields.items():
                up = form.cleaned_data.get(name) if hasattr(form, "cleaned_data") else None
                if isinstance(up, UploadedFile) and isinstance(field, forms.ImageField):
                    if os.path.splitext(up.name)[1].lower() not in IMG_EXT:
                        form.add_error(name, "Only JPG, PNG, WebP or GIF images are allowed.")
                    elif up.size > MAX_IMAGE_BYTES:
<<<<<<< HEAD
                        form.add_error(name, "Image is larger than 4 MB.")
=======
                        form.add_error(name, "Image is larger than 5 MB.")
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a


def make_formset(parent, child, fields):
    return inlineformset_factory(parent, child, formset=_FSBase, fields=fields, extra=1, can_delete=True)


# --------------------------------------------------------------------------- site settings
PORTFOLIO_FIELDS = [
    ("Hero", ["name", "role", "availability_text", "intro", "years_experience", "projects_done", "happy_clients", "hero_image"]),
    ("About", ["show_about", "about_title", "about_highlight", "about_text", "about_image"]),
    ("Skills section", ["show_skills", "skills_title", "skills_highlight", "skills_subtitle", "skills_image"]),
    ("Certificates section", ["show_certificates", "certificates_title", "certificates_highlight", "certificates_subtitle", "certificate_image", "keep_learning_text"]),
    ("Projects section", ["show_projects", "projects_label", "projects_title", "projects_highlight"]),
    ("Services section", ["show_services", "services_badge", "services_title", "services_highlight", "services_subtitle"]),
    ("Contact section", ["contact_title", "contact_highlight", "contact_text", "contact_image", "footer_text"]),
]
SETTINGS_FIELDS = [
    ("Website identity", ["site_title", "logo_text", "logo_image"]),
    ("SEO", ["seo_title", "meta_description"]),
    ("Resume", ["cv_file", "resume_url"]),
    ("Contact information", ["email", "phone", "location"]),
    ("Appearance", ["default_mode", "default_color", "show_mode_toggle"]),
]


def settings_form(section):
    groups = PORTFOLIO_FIELDS if section == "portfolio" else SETTINGS_FIELDS
    flat = [f for _, fs in groups for f in fs]
    return make_form(m.SiteSettings, flat), groups


TypingFormSet = make_formset(m.SiteSettings, m.TypingText, ("text", "order"))


# --------------------------------------------------------------------------- profile
class ProfileForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ("first_name", "last_name", "email")


# --------------------------------------------------------------------------- reply
class ReplyForm(StyledMixin, forms.Form):
    subject = forms.CharField(max_length=150)
    body = forms.CharField(widget=forms.Textarea(attrs={"rows": 7}), max_length=5000)
