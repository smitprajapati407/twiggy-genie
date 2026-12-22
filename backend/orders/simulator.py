from django.conf import settings
from django.utils import timezone

STAGES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"]

STAGE_START = {"ACCEPTED": 15, "PREPARING": 45, "OUT_FOR_DELIVERY": 90, "DELIVERED": 150}

def advance(order):
    if order.status in ("CANCELLED", "DELIVERED"):
        return order

    speed = getattr(settings, "SIMULATOR_SPEED", 1)
    elapsed = (timezone.now() - order.created_at).total_seconds() * speed

    new_status = "PLACED"
    for stage in STAGES[1:]:
        if elapsed >= STAGE_START[stage]:
            new_status = stage

    if new_status != order.status:
        order.status = new_status
        order.save(update_fields=["status", "updated_at"])
    return order