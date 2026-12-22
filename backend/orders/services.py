from django.db import transaction
from .models import Cart, CartItem
from .rules import check_dish_for_user, RuleViolation

MAX_QUANTITY = 20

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
    if new_qty > MAX_QUANTITY:
        raise RuleViolation("too_many", f"At most {MAX_QUANTITY} of one dish per order.")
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