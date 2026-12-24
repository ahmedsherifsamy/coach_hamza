from django.shortcuts import render

from .models import CoachProfile, CoachingPlan
from .services import build_whatsapp_url


def landing_page(request):
    coach = CoachProfile.objects.prefetch_related("certificates").first()
    certificates = coach.certificates.all() if coach else []
    plans = list(CoachingPlan.objects.prefetch_related("features"))
    fallback_plans = (
        [
            {
                "title": "باقة الشهر",
                "duration_label": "شهر",
                "price_egp": 300,
                "is_featured": False,
            },
            {
                "title": "باقة الشهرين",
                "duration_label": "شهرين",
                "price_egp": 550,
                "is_featured": True,
            },
            {
                "title": "باقة الثلاثة شهور",
                "duration_label": "3 شهور",
                "price_egp": 700,
                "is_featured": False,
            },
        ]
        if not plans
        else []
    )
    fallback_plans_with_links = [
        {
            **plan,
            "whatsapp_url": build_whatsapp_url(
                coach.whatsapp_number if coach else "",
                plan["title"],
                plan["price_egp"],
            ),
        }
        for plan in fallback_plans
    ]
    plans_with_links = [
        {
            "plan": plan,
            "whatsapp_url": build_whatsapp_url(
                coach.whatsapp_number if coach else "",
                plan.title,
                plan.price_egp,
            ),
        }
        for plan in plans
    ]

    featured_plan = next(
        (item for item in plans_with_links if item["plan"].is_featured),
        None,
    )
    default_plan = (
        featured_plan
        or (plans_with_links[1] if len(plans_with_links) > 1 else None)
        or (plans_with_links[0] if plans_with_links else None)
    )
    default_whatsapp_url = (
        default_plan["whatsapp_url"] if default_plan else "#"
    )

    return render(
        request,
        "coaching/landing.html",
        {
            "coach": coach,
            "certificates": certificates,
            "plans_with_links": plans_with_links,
            "fallback_plans_with_links": fallback_plans_with_links,
            "default_whatsapp_url": default_whatsapp_url,
        },
    )
