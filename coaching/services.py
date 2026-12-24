import re
from urllib.parse import quote


def build_whatsapp_url(phone: str, plan_title: str, price_egp: int) -> str:
    clean_phone = re.sub(r"\D", "", phone)
    if not clean_phone:
        return "#"

    message = (
        f"مرحباً Coach Hamza، أود الاشتراك في خطة {plan_title} "
        f"بسعر {price_egp} جنيه مصري (EGP)."
    )
    return f"https://wa.me/{clean_phone}?text={quote(message, safe='')}"