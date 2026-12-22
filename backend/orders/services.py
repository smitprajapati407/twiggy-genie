import hashlib
import secrets
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from restaurants.utils import CITY_CENTERS, estimate_eta
from .models import Cart, CartItem, Order, OrderItem, OrderPreview
from .rules import check_dish_for_user, RuleViolation
from .simulator import advance

MAX_QTY = 20
PREVIEW_TTL_SECONDS = 300
LARGE_ORDER_LIMIT = 2000


# ---------- cart ----------

def get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


@transaction.atomic
def add_to_cart(user, dish, quantity=1):
    check_dish_for_user(user, dish)

    cart = get_cart(user)
    if cart.items.exists() and cart.restaurant_id != dish.restaurant_id:
        raise RuleViolation(
            "other_restaurant",
            "Your cart has dishes from another restaurant. Clear the cart first.",
        )

    item, _ = CartItem.objects.get_or_create(cart=cart, dish=dish, defaults={"quantity": 0})
    new_qty = item.quantity + quantity
    if new_qty > MAX_QTY:
        raise RuleViolation("too_many", f"At most {MAX_QTY} of one dish per order.")
    item.quantity = new_qty
    item.save()

    cart.restaurant = dish.restaurant
    cart.save()
    return cart


def clear_cart(user):
    cart = get_cart(user)
    cart.items.all().delete()
    cart.restaurant = None
    cart.save()
    return cart


def cart_summary(cart):
    lines = [
        {
            "dish_id": i.dish_id,
            "name": i.dish.name,
            "quantity": i.quantity,
            "unit_price": i.dish.price,
            "line_total": i.dish.price * i.quantity,
        }
        for i in cart.items.select_related("dish").order_by("dish_id")
    ]
    return {
        "restaurant_id": cart.restaurant_id,
        "items": lines,
        "total": sum(l["line_total"] for l in lines),
    }


# ---------- preview and place ----------

def cart_fingerprint(cart):
    parts = sorted(
        f"{i.dish_id}:{i.quantity}:{i.dish.price}"
        for i in cart.items.select_related("dish")
    )
    raw = f"{cart.restaurant_id}|{','.join(parts)}"
    return hashlib.sha256(raw.encode()).hexdigest()


def delivery_address_for(user):
    return user.address or f"{user.city or 'Unknown city'} (no street address on file)"


def check_cart_for_user(user, cart):
    items = list(cart.items.select_related("dish__restaurant"))
    if not items:
        raise RuleViolation("empty_cart", "Your cart is empty.")
    for item in items:
        check_dish_for_user(user, item.dish)
    return items


@transaction.atomic
def preview_order(user):
    cart = get_cart(user)
    items = check_cart_for_user(user, cart)
    summary = cart_summary(cart)
    total = summary["total"]

    eta = None
    centre = CITY_CENTERS.get((user.city or "").lower())
    if centre:
        prep = max(i.dish.prep_minutes for i in items)
        eta = estimate_eta(cart.restaurant, centre[0], centre[1], prep)

    OrderPreview.objects.filter(user=user, used=False).update(used=True)  # only the newest counts
    expires = timezone.now() + timedelta(seconds=PREVIEW_TTL_SECONDS)
    needs_extra = total > LARGE_ORDER_LIMIT
    preview = OrderPreview.objects.create(
        id="cnf_" + secrets.token_urlsafe(16),
        user=user,
        cart_hash=cart_fingerprint(cart),
        total=total,
        needs_extra_confirmation=needs_extra,
        eta_minutes=eta,
        expires_at=expires,
    )

    if needs_extra:
        message = (f"This order is above ₹{LARGE_ORDER_LIMIT}. Ask the user to confirm "
                   "the amount again, then place it with confirm_large_order=true.")
    else:
        message = "Show this to the user and place the order only after they say yes."

    return {
        "confirmation_id": preview.id,
        "expires_at": expires.isoformat(),
        "expires_in_seconds": PREVIEW_TTL_SECONDS,
        "restaurant": {"id": cart.restaurant_id, "name": cart.restaurant.name},
        "items": summary["items"],
        "total": total,
        "eta_minutes": eta,
        "delivery_address": delivery_address_for(user),
        "over_budget": total > user.budget,
        "needs_extra_confirmation": needs_extra,
        "message": message,
    }


@transaction.atomic
def place_order(user, confirmation_id, confirm_large_order=False):
    preview = (
        OrderPreview.objects.select_for_update()
        .filter(id=confirmation_id, user=user)
        .first()
    )
    if preview is None:
        raise RuleViolation(
            "invalid_confirmation", "Unknown confirmation id. Call preview_order first."
        )
    if preview.used:
        raise RuleViolation(
            "confirmation_used",
            "This confirmation was already used or replaced. Call preview_order again.",
        )
    if preview.expires_at < timezone.now():
        raise RuleViolation(
            "confirmation_expired", "This confirmation expired. Call preview_order again."
        )

    cart = get_cart(user)
    items = check_cart_for_user(user, cart)
    if cart_fingerprint(cart) != preview.cart_hash:
        raise RuleViolation(
            "cart_changed", "Your cart changed after the preview. Call preview_order again."
        )
    if preview.needs_extra_confirmation and not confirm_large_order:
        raise RuleViolation(
            "needs_extra_confirmation",
            f"This order is above ₹{LARGE_ORDER_LIMIT}. Ask the user to confirm the amount again.",
        )

    order = Order.objects.create(
        user=user,
        restaurant=cart.restaurant,
        total=preview.total,
        delivery_address=delivery_address_for(user),
        eta_minutes=preview.eta_minutes,
    )
    OrderItem.objects.bulk_create([
        OrderItem(order=order, dish=i.dish, name=i.dish.name,
                  unit_price=i.dish.price, quantity=i.quantity)
        for i in items
    ])
    preview.used = True
    preview.save()
    clear_cart(user)
    return order


# ---------- track and cancel ----------

def get_order(user, order_id):
    order = Order.objects.filter(id=order_id, user=user).select_related("restaurant").first()
    if order is None:
        raise RuleViolation("order_not_found", "No such order.")
    return advance(order)


@transaction.atomic
def cancel_order(user, order_id):
    order = get_order(user, order_id)
    if order.status not in (Order.Status.PLACED, Order.Status.ACCEPTED):
        raise RuleViolation(
            "cannot_cancel", f"The order is already {order.status} and can't be cancelled."
        )
    order.status = Order.Status.CANCELLED
    order.save(update_fields=["status", "updated_at"])
    return order


def order_summary(order):
    return {
        "order_id": order.id,
        "status": order.status,
        "restaurant": {"id": order.restaurant_id, "name": order.restaurant.name},
        "items": [
            {"dish_id": i.dish_id, "name": i.name, "quantity": i.quantity,
             "unit_price": i.unit_price, "line_total": i.unit_price * i.quantity}
            for i in order.items.all()
        ],
        "total": order.total,
        "delivery_address": order.delivery_address,
        "eta_minutes": order.eta_minutes,
        "placed_at": order.created_at.isoformat(),
    }