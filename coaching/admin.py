from django.contrib import admin

from .models import CoachCertificate, CoachProfile, CoachingPlan, PlanFeature


class CoachCertificateInline(admin.TabularInline):
    model = CoachCertificate
    fields = ("title", "issuer", "image", "order")
    ordering = ("order", "pk")
    extra = 1


@admin.register(CoachProfile)
class CoachProfileAdmin(admin.ModelAdmin):
    list_display = ("brand_name",)
    search_fields = ("brand_name",)
    inlines = [CoachCertificateInline]


@admin.register(CoachCertificate)
class CoachCertificateAdmin(admin.ModelAdmin):
    list_display = ("title", "issuer", "coach", "order")
    list_filter = ("coach",)
    search_fields = ("title", "issuer")
    ordering = ("coach", "order", "title")


class PlanFeatureInline(admin.TabularInline):
    model = PlanFeature
    fields = ("text", "order")
    ordering = ("order", "pk")
    extra = 1


@admin.register(CoachingPlan)
class CoachingPlanAdmin(admin.ModelAdmin):
    list_display = ("title", "duration_label", "price_egp", "is_featured", "order")
    list_editable = ("is_featured", "order")
    list_filter = ("is_featured",)
    search_fields = ("title", "duration_label")
    ordering = ("order", "title")
    inlines = [PlanFeatureInline]
