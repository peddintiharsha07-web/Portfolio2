"""Declarative description of every managed resource; one set of generic views serves them all."""
from dataclasses import dataclass, field

from portfolio import models as m

from . import forms as f


@dataclass
class Resource:
    key: str
    model: type
    title: str
    singular: str
    icon: str
    cols: list                      # (header, attribute-or-method)
    fieldsets: list                 # (section title, [field names])
    search: tuple = ()
    filters: tuple = ()
    thumb: str = ""
    formsets: list = field(default_factory=list)   # (title, prefix, FormSet class, hint)
    reorder_hint: str = ""

    @property
    def form_class(self):
        flat = [n for _, names in self.fieldsets for n in names]
        return f.make_form(self.model, flat)


PROJECT_SETS = [
    ("Content blocks", "categories", f.make_formset(m.Project, m.ProjectCategory, ("number", "title", "items", "order")),
     "Numbered blocks on the project page. One item per line; optional description: Item | description"),
    ("Key features", "features", f.make_formset(m.Project, m.ProjectFeature, ("title", "description", "icon", "order")), ""),
    ("User-flow steps", "flow", f.make_formset(m.Project, m.ProjectFlowStep, ("title", "description", "step_type", "arrow_label", "image", "order")), ""),
<<<<<<< HEAD
    ("Screenshot gallery", "gallery", f.make_formset(m.Project, m.ProjectImage, ("image", "caption", "order")), "Upload extra screenshots (max 4 MB each)."),
=======
    ("Screenshot gallery", "gallery", f.make_formset(m.Project, m.ProjectImage, ("image", "caption", "order")), "Upload extra screenshots (max 5 MB each)."),
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
]

RESOURCES = {r.key: r for r in [
    Resource("projects", m.Project, "Projects", "Project", "bi-kanban",
             cols=[("Title", "title"), ("Category", "get_category_display"), ("Status", "get_status_display"), ("Featured", "is_featured"), ("Order", "order")],
             fieldsets=[
                 ("Basics", ["title", "description", "image", "category", "status", "is_featured", "order", "year", "role_in_project", "tech_stack"]),
                 ("Links & buttons", ["link", "show_live", "github_url", "show_github", "behance_url", "show_behance",
                                      "figma_url", "show_figma", "video_url", "show_video", "docs_url", "show_docs"]),
                 ("Case study", ["problem_statement", "solution", "responsibilities", "development_process", "challenges_solutions", "outcome", "flow_image"]),
             ],
             search=("title", "description", "tech_stack"), filters=("category", "status"), thumb="image", formsets=PROJECT_SETS),
    Resource("skills", m.Skill, "Skills", "Skill", "bi-lightning-charge",
             cols=[("Name", "name"), ("Level %", "percent"), ("Colour", "color"), ("Order", "order")],
             fieldsets=[("Skill", ["name", "percent", "icon_image", "icon", "color", "order"])], search=("name",), thumb="icon_image"),
    Resource("certificates", m.Certificate, "Certificates", "Certificate", "bi-award",
             cols=[("Title", "title"), ("Issuer", "issuer"), ("Year", "year"), ("Status", "status"), ("Order", "order")],
             fieldsets=[("Certificate", ["title", "issuer", "logo", "logo_icon", "status", "year", "verify_url", "order"])],
             search=("title", "issuer"), thumb="logo"),
    Resource("services", m.Service, "Services", "Service", "bi-briefcase",
             cols=[("Title", "title"), ("Description", "description"), ("Order", "order")],
             fieldsets=[("Service", ["title", "description", "icon", "order"])], search=("title", "description")),
    Resource("socials", m.SocialLink, "Social Links", "Social link", "bi-share",
             cols=[("Platform", "get_platform_display"), ("URL", "url"), ("Order", "order")],
             fieldsets=[("Social link", ["platform", "url", "order"])], search=("url",), filters=("platform",)),
]}

NAV = [
    ("home", "Dashboard", "bi-speedometer2"),
    ("portfolio", "Portfolio Content", "bi-person-badge"),
    ("projects", "Projects", "bi-kanban"),
    ("skills", "Skills", "bi-lightning-charge"),
    ("certificates", "Certificates", "bi-award"),
    ("services", "Services", "bi-briefcase"),
    ("socials", "Social Links", "bi-share"),
    ("visitors", "Visitor Analytics", "bi-graph-up-arrow"),
    ("clicks", "Project Click Analytics", "bi-cursor"),
    ("messages", "Contact Messages", "bi-envelope"),
    ("settings", "Website Settings", "bi-gear"),
    ("profile", "Profile Settings", "bi-person-circle"),
]
