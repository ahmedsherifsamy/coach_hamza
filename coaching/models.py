from django.db import models


class CoachProfile(models.Model):
    brand_name = models.CharField(max_length=100, default="Coach Hamza")
    hero_headline = models.CharField(
        max_length=200,
        default="رحلتك لجسم أفضل وصحة أقوى.. تبدأ من هنا.",
    )
    hero_subheadline = models.TextField(
        default="نظام غذائي مصمم مخصوص لحالتك وهدفك، مع متابعة مستمرة لحد ما توصل "
        "لجسم أحلامك وتحقق أفضل نسخة من صحتك."
    )
    hero_social_proof = models.CharField(
        max_length=150,
        default="+100 شخص غيّروا حياتهم وصحتهم مع Coach Hamza.",
    )
    hero_image = models.ImageField(upload_to="coach/", blank=True, null=True)
    about_title = models.CharField(max_length=120, default="عن Coach Hamza")
    about_description = models.TextField(blank=True)
    about_image = models.ImageField(upload_to="coach/", blank=True, null=True)
    whatsapp_number = models.CharField(
        max_length=20,
        blank=True,
        help_text="Country code + number without + or leading zeros, e.g. 2010xxxxxxxx",
    )
    instagram_url = models.URLField(blank=True)
    tiktok_url = models.URLField(blank=True)

    def __str__(self):
        return self.brand_name


class CoachCertificate(models.Model):
    coach = models.ForeignKey(
        CoachProfile,
        on_delete=models.CASCADE,
        related_name="certificates",
    )
    title = models.CharField(max_length=150)
    issuer = models.CharField(max_length=150, blank=True)
    image = models.ImageField(upload_to="certificates/")
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class CoachingPlan(models.Model):
    title = models.CharField(max_length=100)
    duration_label = models.CharField(max_length=50)
    price_egp = models.PositiveIntegerField()
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.title} - {self.price_egp} جنيه"


class PlanFeature(models.Model):
    plan = models.ForeignKey(
        CoachingPlan,
        on_delete=models.CASCADE,
        related_name="features",
    )
    text = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.text
