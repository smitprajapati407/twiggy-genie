from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from restaurants.models import Dish
from .models import Order
from .rules import RuleViolation
from .serializers import AddToCartParams, PlaceOrderParams
from .services import (
    add_to_cart, cancel_order, cart_summary, clear_cart, get_cart, get_order,
    order_summary, place_order, preview_order,
)
from .simulator import advance


def rule_error(e):
    status = 404 if e.code == "order_not_found" else 409
    return Response({"error": e.code, "message": e.message}, status=status)


# ---------- cart ----------

@api_view(["GET", "DELETE"])
@permission_classes([IsAuthenticated])
def cart(request):
    if request.method == "DELETE":
        return Response(cart_summary(clear_cart(request.user)))
    return Response(cart_summary(get_cart(request.user)))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def cart_add(request):
    params = AddToCartParams(data=request.data)
    params.is_valid(raise_exception=True)
    dish = get_object_or_404(
        Dish.objects.select_related("restaurant"), id=params.validated_data["dish_id"]
    )
    try:
        cart_obj = add_to_cart(request.user, dish, params.validated_data["quantity"])
    except RuleViolation as e:
        return rule_error(e)
    return Response(cart_summary(cart_obj))


# ---------- orders ----------

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def order_preview(request):
    try:
        return Response(preview_order(request.user))
    except RuleViolation as e:
        return rule_error(e)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def orders(request):
    if request.method == "GET":
        recent = (
            Order.objects.filter(user=request.user)
            .select_related("restaurant")
            .order_by("-id")[:20]
        )
        return Response([order_summary(advance(o)) for o in recent])

    params = PlaceOrderParams(data=request.data)
    params.is_valid(raise_exception=True)
    try:
        order = place_order(request.user, **params.validated_data)
    except RuleViolation as e:
        return rule_error(e)
    return Response(order_summary(order), status=201)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def order_detail(request, order_id):
    try:
        return Response(order_summary(get_order(request.user, order_id)))
    except RuleViolation as e:
        return rule_error(e)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def order_cancel(request, order_id):
    try:
        return Response(order_summary(cancel_order(request.user, order_id)))
    except RuleViolation as e:
        return rule_error(e)