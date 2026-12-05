from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Project, ProjectFlowStep, ProjectImage
from .validators import validate_behance_url, validate_figma_url, validate_http_url


@override_settings(MEDIA_ROOT="/tmp/pf_test_media")
class ProjectShowcaseTests(TestCase):
    def setUp(self):
        self.a = Project.objects.create(
            title="Alpha", description="First app", category="frontend", year="2024", order=0, is_featured=True,
            tech_stack="React, Tailwind", link="https://alpha.example.com", github_url="https://github.com/me/alpha",
            behance_url="https://www.behance.net/gallery/111/Alpha", figma_url="https://www.figma.com/design/abc/Alpha",
            video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ", docs_url="https://docs.example.com/alpha")
        self.b = Project.objects.create(title="Beta", category="backend", year="2025", order=1, tech_stack="Django")

    def test_buttons_use_each_projects_own_urls(self):
        labels = {l["label"]: l["url"] for l in self.a.action_links}
        self.assertEqual(labels, {
            "Live Demo": "https://alpha.example.com", "GitHub": "https://github.com/me/alpha",
            "Case Study": "https://www.behance.net/gallery/111/Alpha", "View Design": "https://www.figma.com/design/abc/Alpha",
            "Watch Demo": "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "Documentation": "https://docs.example.com/alpha"})
        self.assertEqual(self.b.action_links, [])

    def test_empty_and_disabled_links_are_hidden(self):
        self.a.show_behance = False
        self.a.figma_url = ""
        self.assertNotIn("Case Study", [l["label"] for l in self.a.action_links])
        self.assertNotIn("View Design", [l["label"] for l in self.a.action_links])

    def test_home_renders_cards_and_only_real_links(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn("https://www.behance.net/gallery/111/Alpha", html)
        self.assertEqual(html.count('class="pc-link behance"'), 1)  # Beta has none -> no empty button
        self.assertEqual(html.count('class="pcard"'), 2)
        self.assertIn('data-cat="frontend"', html)
        self.assertIn('data-tech="react|tailwind"', html)
        self.assertIn('rel="noopener noreferrer"', html)
        self.assertNotIn('href=""', html)

    def test_detail_page(self):
        self.a.responsibilities = "Design\nBuild"
        self.a.development_process = "Research\nWireframe"
        self.a.challenges_solutions = "Perf"
        self.a.save()
        r = self.client.get(self.a.get_absolute_url())
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        for needle in ["Technologies", "responsibilities", "Development process", "Challenges", "youtube-nocookie.com/embed/dQw4w9WgXcQ", "Project <span"]:
            self.assertIn(needle, html)
        self.assertEqual(self.client.get(self.b.get_absolute_url()).status_code, 200)

    def test_url_validation(self):
        validate_http_url("https://ok.example.com/x")
        for bad in ["ftp://x.com/a", "javascript:alert(1)", "notaurl"]:
            with self.assertRaises(ValidationError):
                validate_http_url(bad)
        validate_behance_url("https://www.behance.net/gallery/1/x")
        for bad in ["https://www.behance.net/", "https://example.com/gallery/1", "https://behance.net.evil.com/gallery/1"]:
            with self.assertRaises(ValidationError):
                validate_behance_url(bad)
        validate_figma_url("https://www.figma.com/proto/abc")
        with self.assertRaises(ValidationError):
            validate_figma_url("https://notfigma.com/x")

    def test_optional_fields_stay_optional(self):
        p = Project(title="Minimal")
        p.full_clean()  # no URLs, no image, nothing else required
        p.save()
        self.assertEqual(self.client.get(p.get_absolute_url()).status_code, 200)

    def test_dashboard_crud_and_uploads(self):
        User = get_user_model()
        User.objects.create_user("admin", "a@a.com", "pw12345!", is_staff=True)
        self.client.login(username="admin", password="pw12345!")
        self.assertEqual(self.client.get(reverse("dashboard:list", args=["projects"])).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:edit", args=["projects", self.a.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:create", args=["projects"])).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:list", args=["projects"]), {"category": "frontend", "q": "alpha"}).status_code, 200)

        def inline_mgmt(prefix, n=0):
            return {f"{prefix}-TOTAL_FORMS": n, f"{prefix}-INITIAL_FORMS": 0, f"{prefix}-MIN_NUM_FORMS": 0, f"{prefix}-MAX_NUM_FORMS": 1000}
        import io
        from PIL import Image
        buf = io.BytesIO(); Image.new("RGB", (8, 8), "red").save(buf, "PNG")
        img = SimpleUploadedFile("c.png", buf.getvalue(), content_type="image/png")
        data = {"title": "Gamma", "description": "d", "category": "uiux", "status": "in_progress", "order": 5, "image": img,
                "link": "https://gamma.example.com", "behance_url": "https://www.behance.net/gallery/9/Gamma", "show_live": "on", "show_behance": "on",
                **{k: "" for k in ["role_in_project", "year", "tech_stack", "problem_statement", "solution", "responsibilities",
                                   "development_process", "challenges_solutions", "outcome", "github_url", "figma_url", "video_url", "docs_url"]}}
        for pre in ["categories", "features", "flow", "gallery"]:
            data.update(inline_mgmt(pre))
        r = self.client.post(reverse("dashboard:create", args=["projects"]), data)
        self.assertEqual(r.status_code, 302, getattr(r, "context", None) and r.context["form"].errors)
        g = Project.objects.get(title="Gamma")
        self.assertTrue(g.image and not g.is_featured)
        self.assertTrue(g.show_live and not g.show_github)  # unticked switch = hidden link
        # bad Behance homepage is rejected
        data2 = {k: v for k, v in data.items() if k != "image"}
        data2.update(title="Bad", behance_url="https://www.behance.net/")
        r = self.client.post(reverse("dashboard:create", args=["projects"]), data2)
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Project.objects.filter(title="Bad").exists())
        ProjectImage.objects.create(project=g, image=SimpleUploadedFile("s.png", b"x", content_type="image/png"))
        self.assertEqual(g.gallery.count(), 1)
        self.client.post(reverse("dashboard:delete", args=["projects", g.pk]))
        self.assertFalse(Project.objects.filter(title__startswith="Gamma").exists())

    def test_other_sections_untouched(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        self.assertEqual(self.client.post(reverse("set_color"), {"color": "blue"}).status_code, 403)


@override_settings(MEDIA_ROOT="/tmp/pf_test_media")
class FlowImageAndLoaderTests(TestCase):
    def setUp(self):
        self.p = Project.objects.create(title="Flowy", category="uiux", flow_image="projects/flow/full.png")
        ProjectFlowStep.objects.create(project=self.p, title="Login", order=0, image="projects/flow/login.png")
        ProjectFlowStep.objects.create(project=self.p, title="Home", order=1)

    def test_flow_images_render(self):
        r = self.client.get(reverse("project_detail", args=[self.p.pk]))
        self.assertContains(r, "projects/flow/full.png")
        self.assertContains(r, "projects/flow/login.png")
        self.assertEqual(r.content.decode().count('class="flow-shot"'), 1)  # only the step that has an image

    def test_flow_section_shows_with_only_a_diagram_image(self):
        q = Project.objects.create(title="OnlyImg", flow_image="projects/flow/x.png")
        self.assertContains(self.client.get(reverse("project_detail", args=[q.pk])), "User Flow")

    def test_no_flow_section_when_nothing_added(self):
        q = Project.objects.create(title="Plain")
        self.assertNotContains(self.client.get(reverse("project_detail", args=[q.pk])), "User Flow")

    def test_home_has_loader_and_project_page_does_not(self):
        self.assertContains(self.client.get(reverse("home")), 'id="loader"')
        self.assertNotContains(self.client.get(reverse("project_detail", args=[self.p.pk])), 'id="loader"')

    def test_image_size_validator(self):
        from .validators import validate_image_size
        with self.assertRaises(ValidationError):
            validate_image_size(type("F", (), {"size": 6 * 1024 * 1024})())
        validate_image_size(type("F", (), {"size": 1024})())
