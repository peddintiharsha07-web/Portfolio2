from django.db import models
import re
from urllib.parse import parse_qs, urlparse

from django.urls import reverse

from .validators import validate_behance_url, validate_figma_url, validate_http_url, validate_image_size


class SiteSettings(models.Model):
    """Single record that controls all the text, images and theme of the site."""
    MODES = [("dark", "Dark"), ("light", "Light")]
    COLORS = [("red", "Crimson Red"), ("blue", "Ocean Blue"), ("green", "Emerald Green"), ("yellow", "Sunshine Yellow"),
              ("purple", "Royal Purple"), ("orange", "Sunset Orange"), ("pink", "Rose Pink")]

    # Branding / theme
    site_title = models.CharField(max_length=100, default="Charlotte | Frontend Developer")
    logo_text = models.CharField(max_length=6, default="PH", help_text="Short letters shown in the logo")
    default_mode = models.CharField(max_length=10, choices=MODES, default="dark")
    default_color = models.CharField(max_length=10, choices=COLORS, default="red")

    seo_title = models.CharField("SEO title", max_length=70, blank=True, help_text="Browser tab / Google title. Leave empty to use the site title")
    logo_image = models.ImageField("Website logo", upload_to="images/", blank=True, help_text="Optional image logo. Leave empty to show the logo letters")
    meta_description = models.CharField("SEO description", max_length=160, blank=True, help_text="Shown in Google search results")
    show_mode_toggle = models.BooleanField(default=True, help_text="Let visitors switch light/dark mode")

    # Section switches & headings
    show_about = models.BooleanField(default=True)
    show_skills = models.BooleanField(default=True)
    show_certificates = models.BooleanField(default=True)
    show_projects = models.BooleanField(default=True)
    show_services = models.BooleanField(default=True)
    skills_title = models.CharField(max_length=40, default="My")
    skills_highlight = models.CharField(max_length=40, default="Skills")
    certificates_title = models.CharField(max_length=40, default="My")
    certificates_highlight = models.CharField(max_length=40, default="Certificates")
    projects_title = models.CharField(max_length=40, default="My Creative")
    projects_highlight = models.CharField(max_length=40, default="Projects")
    services_title = models.CharField(max_length=40, default="What I")
    services_highlight = models.CharField(max_length=40, default="Do")

    # Hero
    name = models.CharField(max_length=80, default="Charlotte")
    role = models.CharField(max_length=80, default="Frontend Developer", help_text="Fallback when no typing texts are added")
    availability_text = models.CharField(max_length=60, default="Available for work", blank=True)
    intro = models.TextField(default="I craft beautiful and responsive web experiences with modern technologies.")
    years_experience = models.CharField(max_length=10, default="2+")
    projects_done = models.CharField(max_length=10, default="15+")
    happy_clients = models.CharField(max_length=10, default="10+")
    cv_file = models.FileField("Resume file", upload_to="cv/", blank=True, help_text="PDF used by the Download CV button")
    resume_url = models.URLField("Resume URL", max_length=500, blank=True, validators=[validate_http_url],
                                 help_text="Optional. Used by the Download CV button when no file is uploaded")
    hero_image = models.ImageField(upload_to="images/", blank=True)

    # About
    about_title = models.CharField(max_length=80, default="Turning Ideas Into")
    about_highlight = models.CharField(max_length=80, default="Digital Reality")
    about_text = models.TextField(default="I'm a passionate Frontend Developer dedicated to creating exceptional digital experiences.")
    about_image = models.ImageField(upload_to="images/", blank=True)

    # Section images / headings
    skills_image = models.ImageField(upload_to="images/", blank=True, help_text="Illustration shown beside the skill tiles")
    skills_subtitle = models.CharField(max_length=200, default="Technologies and tools I work with to build amazing digital experiences.")
    certificate_image = models.ImageField(upload_to="images/", blank=True)
    certificates_subtitle = models.CharField(max_length=200, default="Continuous learning is the key to growth.")
    keep_learning_text = models.CharField(max_length=40, default="Keep Learning!", blank=True, help_text="Handwritten note beside the certificate image")
    projects_label = models.CharField(max_length=40, default="My Work", blank=True)
    services_badge = models.CharField(max_length=40, default="My Work", blank=True)
    services_subtitle = models.CharField(max_length=200, default="I bring ideas to life with modern technologies and creative design.")

    # Contact
    contact_title = models.CharField(max_length=80, default="Let's Work")
    contact_highlight = models.CharField(max_length=80, default="Together")
    contact_text = models.CharField(max_length=200, default="Have a project in mind or just want to say hi? Feel free to reach out!")
    email = models.EmailField(default="hello@example.com")
    phone = models.CharField(max_length=30, blank=True)
    location = models.CharField(max_length=100, blank=True)
    contact_image = models.ImageField(upload_to="images/", blank=True)
    footer_text = models.CharField(max_length=120, default="Made with ❤ and passion.")

    class Meta:
        verbose_name = "Site settings"
        verbose_name_plural = "Site settings"

    def save(self, *args, **kwargs):
        self.pk = 1  # singleton
        super().save(*args, **kwargs)

    def __str__(self):
        return "Site settings"


class TypingText(models.Model):
    """Words that are typed one after another in the hero (Frontend Developer -> UI/UX Designer ...)."""
    site = models.ForeignKey(SiteSettings, related_name="typing_texts", on_delete=models.CASCADE, default=1)
    text = models.CharField(max_length=60)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.text


class SocialLink(models.Model):
    PLATFORMS = [("instagram", "Instagram"), ("tiktok", "TikTok"), ("github", "GitHub"),
                 ("youtube", "YouTube"), ("linkedin", "LinkedIn"), ("twitter-x", "X / Twitter"),
                 ("facebook", "Facebook"), ("dribbble", "Dribbble"), ("behance", "Behance")]
    platform = models.CharField(max_length=20, choices=PLATFORMS)
    url = models.URLField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.get_platform_display()


class Skill(models.Model):
    name = models.CharField(max_length=50)
    percent = models.PositiveIntegerField(default=80, help_text="0 - 100")
    icon_image = models.ImageField(upload_to="skills/", blank=True, help_text="Logo image (best). Leave empty to use the icon class below")
    icon = models.CharField(max_length=40, default="bi-code-slash", help_text="Bootstrap Icons class, e.g. bi-filetype-js, bi-figma, bi-wind")
    color = models.CharField(max_length=7, default="#38bdf8", help_text="Icon / glow colour, e.g. #38bdf8")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.name} ({self.percent}%)"


class Certificate(models.Model):
    title = models.CharField(max_length=100, help_text="e.g. Digital Skills Certificate")
    issuer = models.CharField(max_length=100, help_text="e.g. Google")
    logo = models.ImageField(upload_to="certificates/", blank=True, help_text="Issuer logo. Leave empty to use the icon class below")
    logo_icon = models.CharField(max_length=40, default="bi-award-fill", help_text="Bootstrap Icons class, e.g. bi-google, bi-microsoft")
    status = models.CharField(max_length=30, default="Completed")
    year = models.CharField(max_length=4, blank=True)
    verify_url = models.URLField(blank=True, help_text="Opens when the card is clicked")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.issuer} - {self.title}"


class Project(models.Model):
    CATEGORIES = [
        ("fullstack", "Full Stack Development"), ("frontend", "Frontend Development"),
        ("backend", "Backend Development"), ("ai_ml", "AI / Machine Learning"),
        ("uiux", "UI/UX Design"), ("mobile", "Mobile Applications"), ("other", "Other Projects"),
    ]
    STATUSES = [("completed", "Completed"), ("in_progress", "In Progress"), ("planned", "Planned")]
    # key, model field, visibility switch, button label, icon, button style
    LINK_DEFS = [
        ("live", "link", "show_live", "Live Demo", "bi-box-arrow-up-right", "primary"),
        ("github", "github_url", "show_github", "GitHub", "bi-github", "outline"),
        ("behance", "behance_url", "show_behance", "Case Study", "bi-behance", "outline"),
        ("figma", "figma_url", "show_figma", "View Design", "bi-figma", "outline"),
        ("video", "video_url", "show_video", "Watch Demo", "bi-play-circle", "outline"),
        ("docs", "docs_url", "show_docs", "Documentation", "bi-journal-text", "outline"),
    ]

    # Card info
    title = models.CharField(max_length=100)
    description = models.CharField("Short description", max_length=200, blank=True)
    image = models.ImageField("Cover image", upload_to="projects/", blank=True)
    category = models.CharField(max_length=20, choices=CATEGORIES, default="fullstack")
    status = models.CharField("Completion status", max_length=20, choices=STATUSES, default="completed")
    is_featured = models.BooleanField("Featured project", default=False)
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers are shown first")
    # Case study
    role_in_project = models.CharField(max_length=80, blank=True, help_text="e.g. Designer & Developer")
    year = models.CharField(max_length=10, blank=True)
    tech_stack = models.CharField(max_length=200, blank=True, help_text="Comma separated: React, Tailwind, Django")
    problem_statement = models.TextField(blank=True, help_text="What problem does this project solve?")
    solution = models.TextField(blank=True, help_text="How did you solve it?")
    responsibilities = models.TextField("My responsibilities", blank=True, help_text="What you personally did. One point per line works well.")
    development_process = models.TextField(blank=True, help_text="How the project was built, step by step. One step per line works well.")
    challenges_solutions = models.TextField("Challenges & solutions", blank=True)
    outcome = models.TextField("Outcome / results", blank=True)
    # Links (all optional, each with its own on/off switch)
    link = models.URLField("Live demo URL", max_length=500, blank=True, validators=[validate_http_url])
    github_url = models.URLField("GitHub URL", max_length=500, blank=True, validators=[validate_http_url])
    behance_url = models.URLField("Behance case study URL", max_length=500, blank=True, validators=[validate_behance_url],
                                  help_text="Exact project page, e.g. https://www.behance.net/gallery/123456/Name")
    figma_url = models.URLField("Figma design URL", max_length=500, blank=True, validators=[validate_figma_url])
    video_url = models.URLField("Demo video URL", max_length=500, blank=True, validators=[validate_http_url],
                                help_text="YouTube, Vimeo or any video link")
    docs_url = models.URLField("Documentation URL", max_length=500, blank=True, validators=[validate_http_url])
    show_live = models.BooleanField("Show Live Demo button", default=True)
    show_github = models.BooleanField("Show GitHub button", default=True)
    show_behance = models.BooleanField("Show Case Study button", default=True)
    show_figma = models.BooleanField("Show View Design button", default=True)
    show_video = models.BooleanField("Show Watch Demo button", default=True)
    show_docs = models.BooleanField("Show Documentation button", default=True)
    # User flow: optional full diagram image (the numbered boxes below it are optional too)
    flow_image = models.ImageField("User flow diagram image", upload_to="projects/flow/", blank=True,
                                   validators=[validate_image_size],
<<<<<<< HEAD
                                   help_text="Optional. Upload a complete user-flow diagram (PNG/JPG/WebP, max 4 MB).")
=======
                                   help_text="Optional. Upload a complete user-flow diagram (PNG/JPG/WebP, max 5 MB).")
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("project_detail", args=[self.pk])

    @property
    def tech_list(self):
        return [x.strip() for x in self.tech_stack.split(",") if x.strip()]

    @property
    def tech_data(self):
        return "|".join(t.lower() for t in self.tech_list)

    @staticmethod
    def _lines(text):
        return [ln.strip(" \t-•") for ln in (text or "").splitlines() if ln.strip(" \t-•")]

    @property
    def responsibility_list(self):
        return self._lines(self.responsibilities)

    @property
    def process_steps(self):
        return self._lines(self.development_process)

    @property
    def year_number(self):
        m = re.search(r"\d{4}", self.year or "")
        return int(m.group()) if m else 0

    @property
    def action_links(self):
        """Only links that have a URL AND are switched on - empty ones never render a button."""
        out = []
        for key, field, flag, label, icon, style in self.LINK_DEFS:
            url = getattr(self, field)
            if url and getattr(self, flag):
                out.append({"key": key, "url": url, "label": label, "icon": icon, "style": style})
        return out

    @property
    def video_embed_url(self):
        """Embeddable player URL for YouTube / Vimeo links; empty for other video hosts."""
        if not (self.video_url and self.show_video):
            return ""
        u = urlparse(self.video_url)
        host = (u.hostname or "").lower().removeprefix("www.")
        parts = [x for x in u.path.split("/") if x]
        vid = ""
        if host == "youtu.be" and parts:
            vid = parts[0]
        elif host in ("youtube.com", "m.youtube.com"):
            if u.path == "/watch":
                vid = parse_qs(u.query).get("v", [""])[0]
            elif len(parts) > 1 and parts[0] in ("embed", "shorts", "live"):
                vid = parts[1]
        if vid and re.fullmatch(r"[\w-]{6,20}", vid):
            return f"https://www.youtube-nocookie.com/embed/{vid}"
        if host == "vimeo.com" and len(parts) == 1 and parts[0].isdigit():
            return f"https://player.vimeo.com/video/{parts[0]}"
        return ""


class ProjectFeature(models.Model):
    project = models.ForeignKey(Project, related_name="features", on_delete=models.CASCADE)
    title = models.CharField(max_length=80)
    description = models.CharField(max_length=200, blank=True)
    icon = models.CharField(max_length=40, default="bi-check-circle", help_text="Bootstrap Icons class")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class ProjectFlowStep(models.Model):
    """One box of the user-flow diagram. Steps are drawn in order with arrows between them."""
    TYPES = [("start", "Start"), ("process", "Step / Screen"), ("decision", "Decision"), ("end", "End")]
    project = models.ForeignKey(Project, related_name="flow_steps", on_delete=models.CASCADE)
    title = models.CharField(max_length=60)
    description = models.CharField(max_length=120, blank=True)
    step_type = models.CharField(max_length=10, choices=TYPES, default="process")
    arrow_label = models.CharField(max_length=20, blank=True, help_text="Text on the arrow coming INTO this step, e.g. Yes / No")
    image = models.ImageField("Screen image", upload_to="projects/flow/", blank=True, validators=[validate_image_size],
<<<<<<< HEAD
                              help_text="Optional screenshot / wireframe shown inside this step (max 4 MB).")
=======
                              help_text="Optional screenshot / wireframe shown inside this step (max 5 MB).")
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class ProjectCategory(models.Model):
    """A numbered block on the project page, e.g. '5. Testing & Deployment' with a list of items."""
    project = models.ForeignKey(Project, related_name="categories", on_delete=models.CASCADE)
    number = models.PositiveIntegerField(null=True, blank=True, help_text="Leave empty to auto-number 1, 2, 3...")
    title = models.CharField(max_length=100)
    items = models.TextField(help_text="One item per line. Optional description: Item title | short description")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "project categories"

    def __str__(self):
        return self.title

    @property
    def item_list(self):
        out = []
        for line in self.items.splitlines():
            if line.strip():
                title, _, desc = line.partition("|")
                out.append({"title": title.strip(), "desc": desc.strip()})
        return out


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, related_name="gallery", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="projects/gallery/")
    caption = models.CharField(max_length=100, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]


class Service(models.Model):
    title = models.CharField(max_length=80)
    description = models.CharField(max_length=200)
    icon = models.CharField(max_length=40, default="bi-code-slash",
                            help_text="Bootstrap Icons class, e.g. bi-code-slash (see icons.getbootstrap.com)")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class StoredAsset(models.Model):
    """Binary uploads stored directly in PostgreSQL."""
    name = models.CharField(max_length=255, unique=True, db_index=True)
    data = models.BinaryField()
    content_type = models.CharField(max_length=150, default="application/octet-stream")
    size = models.PositiveBigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class ContactMessage(models.Model):
    """A message sent through the public contact form. Stored in PostgreSQL."""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField(max_length=3000)
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    sender_hash = models.CharField(max_length=64, blank=True, db_index=True, editable=False,
                                   help_text="Salted hash used only for spam rate-limiting. No raw IP is stored.")
    replied_at = models.DateTimeField(null=True, blank=True)
    reply_text = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} <{self.email}>"
