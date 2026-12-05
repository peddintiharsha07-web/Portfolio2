from django.db import models


class Visitor(models.Model):
    """Anonymous, privacy-friendly visitor. Only a salted hash of a random cookie value is stored."""
    anon_id = models.CharField(max_length=32, unique=True)
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.label

    @property
    def label(self):
        return f"V-{self.anon_id[:8].upper()}"


class PageView(models.Model):
    visitor = models.ForeignKey(Visitor, related_name="page_views", on_delete=models.CASCADE)
    visit_id = models.CharField(max_length=32, db_index=True, help_text="Hashed per-browser-session id")
    path = models.CharField(max_length=300, db_index=True)
    device_type = models.CharField(max_length=10, default="desktop")
    browser = models.CharField(max_length=30, blank=True)
    os = models.CharField(max_length=30, blank=True)
    source_type = models.CharField(max_length=10, default="direct", db_index=True)  # direct/search/social/referral/internal
    source = models.CharField(max_length=120, blank=True)
    is_entry = models.BooleanField(default=False, help_text="First page of a visit")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]


class ClickEvent(models.Model):
    visitor = models.ForeignKey(Visitor, null=True, blank=True, related_name="clicks", on_delete=models.SET_NULL)
    project = models.ForeignKey("portfolio.Project", null=True, blank=True, related_name="clicks", on_delete=models.SET_NULL)
    project_title = models.CharField(max_length=100, blank=True)
    link_type = models.CharField(max_length=20, db_index=True)
    label = models.CharField(max_length=100, blank=True)
    url = models.CharField(max_length=500, blank=True)
    page_path = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
