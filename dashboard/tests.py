import io
import time
from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from analytics.models import ClickEvent, PageView, Visitor
from portfolio.models import ContactMessage, Project, Service, SiteSettings, Skill, StoredAsset

UA_DESKTOP = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
UA_PHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"


def png(name="a.png", size=(40, 40)):
    b = io.BytesIO()
    Image.new("RGB", size, (200, 30, 60)).save(b, "PNG")
    return SimpleUploadedFile(name, b.getvalue(), content_type="image/png")


class DatabaseTests(TestCase):
    def test_only_postgresql(self):
        self.assertEqual(connection.vendor, "postgresql")
        self.assertIn("postgresql", settings.DATABASES["default"]["ENGINE"])
        self.assertEqual(len(settings.DATABASES), 1)


class AuthTests(TestCase):
    def setUp(self):
        cache.clear()
        U = get_user_model()
        self.admin = U.objects.create_user("boss", "b@x.com", "S3cure-pass!", is_staff=True)
        self.plain = U.objects.create_user("plain", "p@x.com", "S3cure-pass!")

    def test_anonymous_redirected_everywhere(self):
        for name in ("home", "portfolio", "settings", "profile", "messages", "visitors", "clicks", "api_stats"):
            r = self.client.get(reverse(f"dashboard:{name}"))
            self.assertEqual(r.status_code, 302, name)
<<<<<<< HEAD
            self.assertIn("/admin/login/", r["Location"])
=======
            self.assertIn("/dashboard/login/", r["Location"])
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
        for key in ("projects", "skills", "certificates", "services", "socials"):
            self.assertEqual(self.client.get(reverse("dashboard:list", args=[key])).status_code, 302)
            self.assertEqual(self.client.post(reverse("dashboard:create", args=[key])).status_code, 302)

    def test_non_staff_cannot_log_in_or_enter(self):
        r = self.client.post(reverse("dashboard:login"), {"username": "plain", "password": "S3cure-pass!"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "does not have dashboard access")
        self.client.force_login(self.plain)
        self.assertEqual(self.client.get(reverse("dashboard:home")).status_code, 302)

    def test_login_logout(self):
        r = self.client.post(reverse("dashboard:login"), {"username": "boss", "password": "S3cure-pass!"})
        self.assertRedirects(r, reverse("dashboard:home"))
        self.assertEqual(self.client.get(reverse("dashboard:home")).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:logout")).status_code, 405)  # POST only
        self.client.post(reverse("dashboard:logout"))
        self.assertEqual(self.client.get(reverse("dashboard:home")).status_code, 302)

    def test_open_redirect_blocked(self):
        r = self.client.post(reverse("dashboard:login") + "?next=https://evil.example/", {"username": "boss", "password": "S3cure-pass!"})
        self.assertRedirects(r, reverse("dashboard:home"))

    def test_brute_force_lockout(self):
        for _ in range(5):
            self.client.post(reverse("dashboard:login"), {"username": "boss", "password": "wrong"})
        r = self.client.post(reverse("dashboard:login"), {"username": "boss", "password": "S3cure-pass!"})
        self.assertContains(r, "Too many failed attempts")

<<<<<<< HEAD
    def test_dashboard_lives_at_admin_url(self):
        self.assertEqual(reverse("dashboard:home"), "/admin/")
        r = self.client.get("/admin/")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/admin/login/", r["Location"])
        old = self.client.get("/dashboard/messages/?status=unread")      # old links redirect to the new place
        self.assertRedirects(old, "/admin/messages/?status=unread", fetch_redirect_response=False)
=======
    def test_django_admin_is_gone(self):
        self.assertEqual(self.client.get("/admin/").status_code, 404)
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a

    def test_csrf_enforced_on_dashboard_posts(self):
        c = Client(enforce_csrf_checks=True)
        c.force_login(self.admin)
        self.assertEqual(c.post(reverse("dashboard:create", args=["skills"]), {"name": "x"}).status_code, 403)


class DashboardCrudTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_user("boss", "b@x.com", "S3cure-pass!", is_staff=True)
        self.client.force_login(self.admin)

    def test_all_pages_render(self):
        SiteSettings.objects.get_or_create(pk=1)
        Project.objects.create(title="P", tech_stack="Django")
        ContactMessage.objects.create(name="A", email="a@x.com", message="hello there")
        for name in ("home", "portfolio", "settings", "profile", "messages", "visitors", "clicks"):
            self.assertEqual(self.client.get(reverse(f"dashboard:{name}")).status_code, 200, name)
        for key in ("projects", "skills", "certificates", "services", "socials"):
            self.assertEqual(self.client.get(reverse("dashboard:list", args=[key])).status_code, 200, key)
            self.assertEqual(self.client.get(reverse("dashboard:create", args=[key])).status_code, 200, key)
        for rng in ("today", "7", "30", "90", "all"):
            self.assertEqual(self.client.get(reverse("dashboard:visitors"), {"range": rng}).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:visitors"), {"from": "2025-01-01", "to": "2025-02-01"}).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:visitors"), {"from": "garbage"}).status_code, 200)

    def test_skill_crud(self):
        r = self.client.post(reverse("dashboard:create", args=["skills"]), {"name": "Django", "percent": 90, "icon": "bi-code", "color": "#112233", "order": 1})
        self.assertRedirects(r, reverse("dashboard:list", args=["skills"]))
        s = Skill.objects.get(name="Django")
        r = self.client.post(reverse("dashboard:edit", args=["skills", s.pk]), {"name": "Django 6", "percent": 95, "icon": "bi-code", "color": "#112233", "order": 1})
        s.refresh_from_db()
        self.assertEqual((s.name, s.percent), ("Django 6", 95))
        self.assertContains(self.client.get(reverse("dashboard:list", args=["skills"]), {"q": "django"}), "Django 6")
        self.assertNotContains(self.client.get(reverse("dashboard:list", args=["skills"]), {"q": "zzz"}), "Django 6")
        self.assertEqual(self.client.get(reverse("dashboard:delete", args=["skills", s.pk])).status_code, 200)
        self.client.post(reverse("dashboard:delete", args=["skills", s.pk]))
        self.assertFalse(Skill.objects.exists())

    def test_invalid_input_rejected(self):
        r = self.client.post(reverse("dashboard:create", args=["skills"]), {"name": "", "percent": "x"})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Skill.objects.exists())

    def _project_post(self, **extra):
        data = {"title": "Shop", "description": "d", "category": "frontend", "status": "completed", "order": 0,
                "tech_stack": "React", "link": "https://live.example.com", "github_url": "https://github.com/me/shop",
                "behance_url": "https://www.behance.net/gallery/1/Shop", "show_live": "on", "show_github": "on", "show_behance": "on",
                "show_figma": "on", "show_video": "on", "show_docs": "on"}
        for p in ("categories", "features", "flow", "gallery"):
            data.update({f"{p}-TOTAL_FORMS": 0, f"{p}-INITIAL_FORMS": 0, f"{p}-MIN_NUM_FORMS": 0, f"{p}-MAX_NUM_FORMS": 1000})
        data.update(extra)
        return data

    def test_project_crud_with_image_and_inlines(self):
        data = self._project_post(image=png(), **{"features-TOTAL_FORMS": 1, "features-0-title": "Fast", "features-0-icon": "bi-bolt", "features-0-order": 0})
        r = self.client.post(reverse("dashboard:create", args=["projects"]), data)
        self.assertRedirects(r, reverse("dashboard:list", args=["projects"]))
        p = Project.objects.get(title="Shop")
        self.assertEqual(p.features.count(), 1)
        old_name = p.image.name
        self.assertTrue(StoredAsset.objects.filter(name=old_name).exists())      # image lives in PostgreSQL
        self.assertEqual(self.client.get(p.image.url).status_code, 200)
        # replace image: old asset is removed
        data = self._project_post(image=png("b.png"), **{"features-TOTAL_FORMS": 1, "features-INITIAL_FORMS": 1, "features-0-id": p.features.first().pk,
                                                        "features-0-project": p.pk, "features-0-title": "Faster", "features-0-icon": "bi-bolt", "features-0-order": 0})
        self.client.post(reverse("dashboard:edit", args=["projects", p.pk]), data)
        p.refresh_from_db()
        self.assertNotEqual(p.image.name, old_name)
        self.assertFalse(StoredAsset.objects.filter(name=old_name).exists())
        self.assertEqual(p.features.get().title, "Faster")
        # public site shows it, with the correct case-study link
        home = Client().get("/")
        self.assertContains(home, "Shop")
        self.assertContains(home, 'href="https://www.behance.net/gallery/1/Shop"')
        # delete cleans up image
        name = p.image.name
        self.client.post(reverse("dashboard:delete", args=["projects", p.pk]))
        self.assertFalse(Project.objects.exists())
        self.assertFalse(StoredAsset.objects.filter(name=name).exists())

    def test_upload_validation(self):
        bad = SimpleUploadedFile("evil.svg", b"<svg onload=alert(1)/>", content_type="image/svg+xml")
        r = self.client.post(reverse("dashboard:create", args=["projects"]), self._project_post(image=bad))
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Project.objects.exists())
        fake = SimpleUploadedFile("x.png", b"not really an image", content_type="image/png")
        r = self.client.post(reverse("dashboard:create", args=["projects"]), self._project_post(image=fake))
        self.assertFalse(Project.objects.exists())
        big = SimpleUploadedFile("big.png", png(size=(10, 10)).read() + b"0" * (5 * 1024 * 1024), content_type="image/png")
        self.client.post(reverse("dashboard:create", args=["projects"]), self._project_post(image=big))
        self.assertFalse(Project.objects.exists())

    def test_behance_validator_applies(self):
        r = self.client.post(reverse("dashboard:create", args=["projects"]), self._project_post(behance_url="https://example.com/x"))
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Project.objects.exists())

    def test_website_settings_and_portfolio_content_reflect_on_site(self):
        Form_data = {"site_title": "Jane | Dev", "logo_text": "JD", "seo_title": "Jane SEO", "meta_description": "Great dev",
                     "resume_url": "https://example.com/cv.pdf", "email": "jane@example.com", "phone": "123", "location": "Pune",
                     "default_mode": "dark", "default_color": "blue", "show_mode_toggle": "on"}
        r = self.client.post(reverse("dashboard:settings"), Form_data)
        self.assertRedirects(r, reverse("dashboard:settings"))
        home = Client().get("/").content.decode()
        self.assertIn("<title>Jane SEO</title>", home)
        self.assertIn("jane@example.com", home)
        self.assertIn("https://example.com/cv.pdf", home)
        data = {"name": "Jane", "role": "Dev", "intro": "Hi", "years_experience": "3", "projects_done": "5", "happy_clients": "2",
                "about_title": "A", "about_highlight": "B", "about_text": "About jane text", "skills_title": "My", "skills_highlight": "Skills",
                "skills_subtitle": "s", "certificates_title": "My", "certificates_highlight": "C", "certificates_subtitle": "c",
                "projects_title": "My", "projects_highlight": "P", "services_title": "S", "services_highlight": "H", "services_subtitle": "x",
                "contact_title": "Let's", "contact_highlight": "Talk", "contact_text": "ct", "footer_text": "ft", "show_about": "on",
                "typing-TOTAL_FORMS": 1, "typing-INITIAL_FORMS": 0, "typing-MIN_NUM_FORMS": 0, "typing-MAX_NUM_FORMS": 1000, "typing-0-text": "Builder", "typing-0-order": 0}
        self.client.post(reverse("dashboard:portfolio"), data)
        self.assertIn("About jane text", Client().get("/").content.decode())
        self.assertEqual(SiteSettings.objects.get(pk=1).typing_texts.get().text, "Builder")

    def test_resume_file_validation(self):
        base = {"site_title": "t", "logo_text": "JD", "email": "a@b.co", "default_mode": "dark", "default_color": "red"}
        bad = SimpleUploadedFile("cv.exe", b"MZ...", content_type="application/pdf")
        self.client.post(reverse("dashboard:settings"), {**base, "cv_file": bad})
        self.assertFalse(SiteSettings.objects.get(pk=1).cv_file)
        ok = SimpleUploadedFile("cv.pdf", b"%PDF-1.4 test", content_type="application/pdf")
        self.client.post(reverse("dashboard:settings"), {**base, "cv_file": ok})
        self.assertTrue(SiteSettings.objects.get(pk=1).cv_file)

    def test_profile_and_password(self):
        self.client.post(reverse("dashboard:profile"), {"action": "profile", "first_name": "Bo", "last_name": "Ss", "email": "new@x.com"})
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.email, "new@x.com")
        r = self.client.post(reverse("dashboard:profile"), {"action": "password", "old_password": "S3cure-pass!", "new_password1": "Another-Str0ng-1", "new_password2": "Another-Str0ng-1"})
        self.assertRedirects(r, reverse("dashboard:profile"))
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.check_password("Another-Str0ng-1"))
        self.assertEqual(self.client.get(reverse("dashboard:home")).status_code, 200)   # session survived


class AnalyticsTests(TestCase):
    def visit(self, client, path="/", ua=UA_DESKTOP, **kw):
        return client.get(path, HTTP_USER_AGENT=ua, **kw)

    def test_page_view_tracking_and_unique_visitors(self):
        a, b = Client(), Client()
        self.visit(a, HTTP_REFERER="https://www.google.com/search?q=x")
        self.visit(b, ua=UA_PHONE, HTTP_REFERER="https://www.linkedin.com/in/me")
        self.assertEqual(PageView.objects.count(), 2)
        self.assertEqual(Visitor.objects.count(), 2)
        pv = PageView.objects.get(device_type="desktop")
        self.assertEqual((pv.source_type, pv.source, pv.browser, pv.os), ("search", "google.com", "Chrome", "Windows"))
        mob = PageView.objects.get(device_type="mobile")
        self.assertEqual((mob.source_type, mob.os), ("social", "iOS"))
        self.assertTrue(pv.is_entry)
        # reload within 30s is not a duplicate; a different page is a new view of the same visit/visitor
        self.visit(a)
        self.assertEqual(PageView.objects.count(), 2)
        p = Project.objects.create(title="T")
        self.visit(a, p.get_absolute_url())
        self.assertEqual(PageView.objects.count(), 3)
        self.assertEqual(Visitor.objects.count(), 2)
        self.assertEqual(PageView.objects.values("visit_id").distinct().count(), 2)
        self.assertFalse(PageView.objects.filter(path=p.get_absolute_url()).first().is_entry)

    def test_no_raw_ip_or_cookie_value_stored(self):
        c = Client()
        self.visit(c, REMOTE_ADDR="203.0.113.77")
        raw = c.cookies["pf_vid"].value
        v = Visitor.objects.get()
        self.assertNotIn(raw, v.anon_id)
        self.assertNotIn("203.0.113.77", str(list(PageView.objects.values())) + str(list(Visitor.objects.values())))
        self.assertTrue(c.cookies["pf_vid"]["httponly"])

    def test_admins_bots_and_non_pages_excluded(self):
        admin = get_user_model().objects.create_user("boss", "b@x.com", "pw12345!x", is_staff=True)
        c = Client()
        c.force_login(admin)
        self.visit(c)
        self.visit(Client(), ua="Googlebot/2.1 (+http://www.google.com/bot.html)")
        self.visit(Client(), ua="")
<<<<<<< HEAD
        Client().get("/admin/login/", HTTP_USER_AGENT=UA_DESKTOP)
=======
        Client().get("/dashboard/login/", HTTP_USER_AGENT=UA_DESKTOP)
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
        Client().get("/nope/", HTTP_USER_AGENT=UA_DESKTOP)
        self.assertEqual(PageView.objects.count(), 0)

    def test_click_tracking(self):
        p = Project.objects.create(title="Shop", link="https://live.example.com")
        c = Client()
        self.visit(c)
        r = c.post("/track/click/", {"link_type": "live", "label": "Live Demo", "url": "https://live.example.com", "project_id": p.pk, "page": "/"},
                   HTTP_USER_AGENT=UA_DESKTOP, HTTP_ORIGIN="http://testserver")
        self.assertEqual(r.status_code, 204)
        e = ClickEvent.objects.get()
        self.assertEqual((e.project_id, e.link_type, e.project_title), (p.pk, "live", "Shop"))
        self.assertIsNotNone(e.visitor)
        # junk is sanitised / foreign origins ignored / js: urls ignored
        c.post("/track/click/", {"link_type": "<script>", "url": "javascript:alert(1)"}, HTTP_USER_AGENT=UA_DESKTOP, HTTP_ORIGIN="http://testserver")
        c.post("/track/click/", {"link_type": "live", "url": "https://x.example"}, HTTP_USER_AGENT=UA_DESKTOP, HTTP_ORIGIN="https://evil.example")
        self.assertEqual(ClickEvent.objects.count(), 1)
        self.assertEqual(c.get("/track/click/").status_code, 405)
        # admin clicks excluded
        admin = get_user_model().objects.create_user("boss", "b@x.com", "pw12345!x", is_staff=True)
        c2 = Client()
        c2.force_login(admin)
        c2.post("/track/click/", {"link_type": "live", "url": "https://x.example"}, HTTP_USER_AGENT=UA_DESKTOP, HTTP_ORIGIN="http://testserver")
        self.assertEqual(ClickEvent.objects.count(), 1)

    def test_dashboard_numbers_are_real(self):
        for _ in range(3):
            self.visit(Client())
        c = Client()
        self.visit(c)
        self.visit(c, "/project/1/")  # 404 -> not tracked
        p = Project.objects.create(title="Z")
        self.visit(c, p.get_absolute_url())
        from analytics import stats
        o = stats.overview()
        self.assertEqual((o["total_visitors"], o["unique_visitors"], o["page_views"], o["today"], o["month"]), (4, 4, 5, 4, 4))
        admin = get_user_model().objects.create_user("boss", "b@x.com", "pw12345!x", is_staff=True)
        d = Client()
        d.force_login(admin)
        j = d.get(reverse("dashboard:api_stats")).json()
        self.assertEqual(j["stats"]["page_views"], 5)
        self.assertEqual(sum(j["series"]["views"]), 5)
        page = d.get(reverse("dashboard:visitors"), {"range": "today"})
        self.assertContains(page, "V-")
        self.assertContains(d.get(reverse("dashboard:visitors"), {"device": "mobile"}), "No visits recorded")


class ContactTests(TestCase):
    def post(self, client=None, **over):
        c = client or Client()
        home = c.get("/")
        ts = home.context["form_ts"]
        data = {"name": "Ann", "email": "ann@example.com", "message": "Hello, I love your work!", "website": "", "ts": ts}
        data.update(over)
        return c.post("/contact/send/", data, headers={"X-Requested-With": "XMLHttpRequest"})

    def test_submit_saves_message(self):
        with mock.patch("portfolio.views.MIN_FILL_SECONDS", 0):
            r = self.post()
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["ok"])
        m = ContactMessage.objects.get()
        self.assertEqual((m.name, m.email, m.is_read), ("Ann", "ann@example.com", False))
        self.assertNotIn("127.0.0.1", m.sender_hash)

    def test_validation_errors(self):
        with mock.patch("portfolio.views.MIN_FILL_SECONDS", 0):
            r = self.post(name="", email="not-an-email", message="")
        self.assertEqual(r.status_code, 400)
        errs = r.json()["errors"]
        self.assertEqual(set(errs), {"name", "email", "message"})
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_honeypot_silently_discards(self):
        with mock.patch("portfolio.views.MIN_FILL_SECONDS", 0):
            r = self.post(website="http://spam.example")
        self.assertTrue(r.json()["ok"])
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_too_fast_and_bad_token_rejected(self):
        self.assertEqual(self.post().status_code, 429)
        with mock.patch("portfolio.views.MIN_FILL_SECONDS", 0):
            self.assertEqual(self.post(ts="forged").status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_rate_limit(self):
        with mock.patch("portfolio.views.MIN_FILL_SECONDS", 0):
            c = Client()
            codes = [self.post(c, message=f"Message number {i} here").status_code for i in range(5)]
        self.assertEqual(codes, [200, 200, 200, 429, 429])
        self.assertEqual(ContactMessage.objects.count(), 3)

    def test_csrf_protected(self):
        c = Client(enforce_csrf_checks=True)
        self.assertEqual(c.post("/contact/send/", {"name": "a", "email": "a@b.co", "message": "hello world"}).status_code, 403)

    def test_form_is_on_the_public_page(self):
        html = Client().get("/").content.decode()
        for needle in ('name="name"', 'name="email"', 'name="message"', "Send Message", "csrfmiddlewaretoken"):
            self.assertIn(needle, html)


class MessageAdminTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_user("boss", "b@x.com", "S3cure-pass!", is_staff=True)
        self.client.force_login(self.admin)
        self.m = ContactMessage.objects.create(name="Ann", email="ann@example.com", message="Please call me about a project")
        ContactMessage.objects.create(name="Bob", email="bob@example.com", message="Other thing", is_read=True)

    def test_unread_count_search_filter(self):
        r = self.client.get(reverse("dashboard:home"))
        self.assertEqual(r.context["s"]["unread"], 1)
        self.assertContains(self.client.get(reverse("dashboard:messages"), {"status": "unread"}), "Ann")
        self.assertNotContains(self.client.get(reverse("dashboard:messages"), {"status": "unread"}), "Bob")
        self.assertContains(self.client.get(reverse("dashboard:messages"), {"q": "bob@"}), "Bob")

    def test_open_marks_read_and_toggle_delete(self):
        self.client.get(reverse("dashboard:message", args=[self.m.pk]))
        self.m.refresh_from_db()
        self.assertTrue(self.m.is_read)
        self.client.post(reverse("dashboard:message_toggle", args=[self.m.pk]))
        self.m.refresh_from_db()
        self.assertFalse(self.m.is_read)
        self.client.post(reverse("dashboard:message_delete", args=[self.m.pk]))
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(self.client.get(reverse("dashboard:message_toggle", args=[999])).status_code, 405)

    def test_reply_without_email_config_shows_clear_error(self):
        with override_settings(EMAIL_CONFIGURED=False):
            r = self.client.post(reverse("dashboard:message", args=[self.m.pk]), {"subject": "Re", "body": "Hi"})
        self.assertContains(r, "Email is not configured")
        self.m.refresh_from_db()
        self.assertIsNone(self.m.replied_at)

    @override_settings(EMAIL_CONFIGURED=True, DEFAULT_FROM_EMAIL="me@site.com", EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_reply_sends_email(self):
        r = self.client.post(reverse("dashboard:message", args=[self.m.pk]), {"subject": "Re: hello", "body": "Thanks Ann!"})
        self.assertRedirects(r, reverse("dashboard:message", args=[self.m.pk]))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["ann@example.com"])
        self.assertEqual(mail.outbox[0].from_email, "me@site.com")
        self.m.refresh_from_db()
        self.assertIsNotNone(self.m.replied_at)

    @override_settings(EMAIL_CONFIGURED=True, DEFAULT_FROM_EMAIL="me@site.com", EMAIL_HOST="127.0.0.1", EMAIL_PORT=1, EMAIL_TIMEOUT=2,
                   EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend")
    def test_smtp_failure_reported_not_crashing(self):
        r = self.client.post(reverse("dashboard:message", args=[self.m.pk]), {"subject": "Re", "body": "Hi"})
        self.assertContains(r, "could not be sent")
        self.m.refresh_from_db()
        self.assertIsNone(self.m.replied_at)


class PublicSiteTests(TestCase):
    def test_home_and_project_detail_still_work(self):
        p = Project.objects.create(title="Alpha", tech_stack="Django", link="https://a.example.com")
        Service.objects.create(title="Web", description="d")
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get(p.get_absolute_url()).status_code, 200)
        self.assertContains(self.client.get(p.get_absolute_url()), 'data-project-id="%d"' % p.pk)
        from django.contrib.staticfiles import finders
        self.assertTrue(finders.find("portfolio/js/track.js"))

    def test_tracking_script_hidden_from_admin(self):
        self.assertContains(self.client.get("/"), "track.js")
        admin = get_user_model().objects.create_user("boss", "b@x.com", "pw12345!x", is_staff=True)
        self.client.force_login(admin)
        self.assertNotContains(self.client.get("/"), "track.js")
