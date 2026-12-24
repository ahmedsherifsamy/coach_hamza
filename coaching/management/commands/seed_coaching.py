from django.core.management.base import BaseCommand
from django.db import transaction

from coaching.models import CoachProfile, CoachingPlan, PlanFeature


DEFAULT_COACH_PROFILE = {
    "brand_name": "Coach Hamza",
    "hero_headline": "رحلتك لجسم أفضل وصحة أقوى.. تبدأ من هنا.",
    "hero_subheadline": (
        "نظام غذائي مصمم مخصوص لحالتك وهدفك، مع متابعة مستمرة لحد ما توصل "
        "لجسم أحلامك وتحقق أفضل نسخة من صحتك."
    ),
    "hero_social_proof": "+100 شخص غيّروا حياتهم وصحتهم مع Coach Hamza.",
    "about_title": "عن Coach Hamza",
    "about_description": (
        "كل رحلة تغيير بتبدأ بخطوة بسيطة وخطة مناسبة ليك. مع Coach Hamza "
        "هتلاقي توجيه ودعم مستمر يساعدوك تبني عادات صحية وتوصل لهدفك "
        "بطريقة واقعية تناسب حياتك."
    ),
    "whatsapp_number": "2010xxxxxxxx",
}

DEFAULT_PLANS = (
    {
        "title": "شهر",
        "duration_label": "شهر",
        "price_egp": 300,
        "is_featured": False,
        "order": 1,
    },
    {
        "title": "شهرين",
        "duration_label": "شهرين",
        "price_egp": 550,
        "is_featured": True,
        "order": 2,
    },
    {
        "title": "3 شهور",
        "duration_label": "3 شهور",
        "price_egp": 700,
        "is_featured": False,
        "order": 3,
    },
)

DEFAULT_FEATURES = (
    "تصميم خطة التمرين والنظام الغذائي بما يناسب هدفك",
    "مراجعة التقدم والأداء وتصحيح الحركة عبر الفيديو",
    "متابعة مستمرة للتغذية والنظام الغذائي",
    "فيديوهات توضيحية لشرح أداء التمارين",
)


class Command(BaseCommand):
    help = "Seed the default Coach Hamza profile, plans, and plan features."

    @transaction.atomic
    def handle(self, *args, **options):
        coach = CoachProfile.objects.order_by("pk").first()
        if coach is None:
            coach = CoachProfile.objects.create(**DEFAULT_COACH_PROFILE)
            self.stdout.write("Created the default Coach Hamza profile.")
        else:
            updated_fields = []
            for field, default_value in DEFAULT_COACH_PROFILE.items():
                current_value = getattr(coach, field)
                if not current_value.strip():
                    setattr(coach, field, default_value)
                    updated_fields.append(field)

            if updated_fields:
                coach.save(update_fields=updated_fields)
                self.stdout.write(
                    "Filled empty CoachProfile fields: "
                    + ", ".join(updated_fields)
                )
            else:
                self.stdout.write("Kept the existing CoachProfile unchanged.")

        created_plans = 0
        created_features = 0
        for plan_data in DEFAULT_PLANS:
            plan, plan_created = CoachingPlan.objects.get_or_create(
                title=plan_data["title"],
                defaults=plan_data,
            )
            created_plans += int(plan_created)

            for order, feature_text in enumerate(DEFAULT_FEATURES, start=1):
                _, feature_created = PlanFeature.objects.get_or_create(
                    plan=plan,
                    text=feature_text,
                    defaults={"order": order},
                )
                created_features += int(feature_created)

        self.stdout.write(
            self.style.SUCCESS(
                "Seeding complete: "
                f"{created_plans} plan(s) and "
                f"{created_features} feature(s) created."
            )
        )
