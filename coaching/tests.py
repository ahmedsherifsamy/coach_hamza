import re
from importlib import reload
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from PIL import Image

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import clear_url_caches, reverse

from .models import CoachCertificate, CoachProfile, CoachingPlan, PlanFeature
from .services import build_whatsapp_url


class WhatsAppUrlTests(TestCase):
    def test_builds_encoded_url_and_strips_non_digits_from_phone(self):
        url = build_whatsapp_url("+20 (10) 1234-5678", "الخطة الأولى", 500)

        self.assertTrue(url.startswith("https://wa.me/201012345678?text="))
        self.assertIn("%D9%85%D8%B1%D8%AD%D8%A8%D8%A7%D9%8B", url)
        self.assertIn("%D8%A7%D9%84%D8%AE%D8%B7%D8%A9", url)
        self.assertIn("500", url)

    def test_returns_placeholder_when_phone_has_no_digits(self):
        self.assertEqual(build_whatsapp_url("()+ -", "Plan", 500), "#")


class LandingPageTests(TestCase):
    def setUp(self):
        self.coach = CoachProfile.objects.create(whatsapp_number="201012345678")

    def test_landing_page_prefers_featured_plan_and_prefetches_features(self):
        first_plan = CoachingPlan.objects.create(
            title="First", duration_label="شهر", price_egp=100, order=1
        )
        featured_plan = CoachingPlan.objects.create(
            title="Featured",
            duration_label="شهران",
            price_egp=200,
            is_featured=True,
            order=2,
        )
        feature = PlanFeature.objects.create(plan=featured_plan, text="متابعة")

        response = self.client.get(reverse("coaching:landing"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["coach"], self.coach)
        self.assertEqual(len(response.context["plans_with_links"]), 2)
        self.assertEqual(
            response.context["default_whatsapp_url"],
            response.context["plans_with_links"][1]["whatsapp_url"],
        )
        self.assertEqual(
            list(response.context["plans_with_links"][1]["plan"].features.all()),
            [feature],
        )
        self.assertEqual(response.context["plans_with_links"][0]["plan"], first_plan)

    def test_landing_page_uses_second_plan_then_first_plan_as_fallback(self):
        CoachingPlan.objects.create(
            title="First", duration_label="شهر", price_egp=100, order=1
        )
        CoachingPlan.objects.create(
            title="Second", duration_label="شهران", price_egp=200, order=2
        )
        response = self.client.get(reverse("coaching:landing"))
        self.assertEqual(
            response.context["default_whatsapp_url"],
            response.context["plans_with_links"][1]["whatsapp_url"],
        )

        CoachingPlan.objects.filter(title="Second").delete()
        response = self.client.get(reverse("coaching:landing"))
        self.assertEqual(
            response.context["default_whatsapp_url"],
            response.context["plans_with_links"][0]["whatsapp_url"],
        )

    def test_plan_cards_link_directly_to_their_whatsapp_urls(self):
        CoachingPlan.objects.create(
            title="Custom plan",
            duration_label="شهر",
            price_egp=450,
        )

        response = self.client.get(reverse("coaching:landing"))
        plan_url = response.context["plans_with_links"][0]["whatsapp_url"]
        html = response.content.decode()

        normalized_html = re.sub(r"\s+", " ", html)
        self.assertIn(
            f'<a class="plan-card" href="{plan_url}"',
            normalized_html,
        )
        self.assertIn('target="_blank"', html)
        self.assertIn('rel="noopener noreferrer"', html)

    def test_landing_page_without_plans_or_coach_uses_placeholder_link(self):
        self.coach.delete()

        response = self.client.get(reverse("coaching:landing"))

        self.assertEqual(response.context["coach"], None)
        self.assertEqual(response.context["certificates"], [])
        self.assertEqual(response.context["plans_with_links"], [])
        self.assertEqual(response.context["default_whatsapp_url"], "#")

    def test_empty_plan_list_shows_fallback_tiers_with_plan_specific_links(self):
        response = self.client.get(reverse("coaching:landing"))

        fallback_plans = response.context["fallback_plans_with_links"]
        self.assertEqual([plan["price_egp"] for plan in fallback_plans], [300, 550, 700])
        self.assertEqual(len({plan["whatsapp_url"] for plan in fallback_plans}), 3)
        self.assertTrue(fallback_plans[1]["is_featured"])


class SeedCoachingCommandTests(TestCase):
    def test_seed_command_is_idempotent_and_preserves_profile_edits(self):
        call_command("seed_coaching", verbosity=0)

        coach = CoachProfile.objects.get()
        coach.brand_name = "My Coaching Brand"
        coach.about_description = "Custom about copy"
        coach.whatsapp_number = "201122233344"
        coach.save()

        call_command("seed_coaching", verbosity=0)

        coach.refresh_from_db()
        self.assertEqual(coach.brand_name, "My Coaching Brand")
        self.assertEqual(coach.about_description, "Custom about copy")
        self.assertEqual(coach.whatsapp_number, "201122233344")
        self.assertEqual(CoachingPlan.objects.count(), 3)
        self.assertEqual(PlanFeature.objects.count(), 12)

    def test_seed_command_fills_only_empty_profile_fields(self):
        CoachProfile.objects.create(
            brand_name="",
            hero_headline="My custom headline",
            about_description="",
            whatsapp_number="",
        )

        call_command("seed_coaching", verbosity=0)

        coach = CoachProfile.objects.get()
        self.assertEqual(coach.brand_name, "Coach Hamza")
        self.assertEqual(coach.hero_headline, "My custom headline")
        self.assertTrue(coach.about_description)
        self.assertEqual(coach.whatsapp_number, "2010xxxxxxxx")


class MediaUploadTests(TestCase):
    @override_settings(DEBUG=True)
    def test_uploaded_coach_images_render_and_serve_in_debug(self):
        image_buffer = BytesIO()
        Image.new("RGB", (1, 1), color="red").save(image_buffer, format="PNG")
        image_content = image_buffer.getvalue()
        hero_name = f"{uuid4().hex}.png"
        about_name = f"{uuid4().hex}.png"
        certificate_name = f"{uuid4().hex}.png"
        image_paths = [
            Path(settings.MEDIA_ROOT) / "coach" / hero_name,
            Path(settings.MEDIA_ROOT) / "coach" / about_name,
            Path(settings.MEDIA_ROOT) / "certificates" / certificate_name,
        ]
        import config.urls as project_urls

        original_urlpatterns = project_urls.urlpatterns

        try:
            reload(project_urls)
            clear_url_caches()
            coach = CoachProfile.objects.create(
                hero_image=SimpleUploadedFile(
                    hero_name,
                    image_content,
                    content_type="image/png",
                ),
                about_image=SimpleUploadedFile(
                    about_name,
                    image_content,
                    content_type="image/png",
                ),
            )
            certificate = CoachCertificate.objects.create(
                coach=coach,
                title="شهادة تدريب",
                issuer="جهة اعتماد",
                image=SimpleUploadedFile(
                    certificate_name,
                    image_content,
                    content_type="image/png",
                ),
            )

            response = self.client.get(reverse("coaching:landing"))

            self.assertContains(response, coach.hero_image.url)
            self.assertContains(response, coach.about_image.url)
            self.assertContains(response, certificate.image.url)
            self.assertEqual(list(response.context["certificates"]), [certificate])
            for image_url in (
                coach.hero_image.url,
                coach.about_image.url,
                certificate.image.url,
            ):
                image_response = self.client.get(image_url)
                try:
                    self.assertEqual(image_response.status_code, 200)
                    self.assertEqual(
                        b"".join(image_response.streaming_content),
                        image_content,
                    )
                finally:
                    image_response.close()
        finally:
            project_urls.urlpatterns = original_urlpatterns
            clear_url_caches()
            for image_path in image_paths:
                if image_path.exists():
                    image_path.unlink()
