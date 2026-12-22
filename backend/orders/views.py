from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from restaurants.models import Dish
from .rules import RuleViolation
from .serializers import AddToCartParams
from .services import add_to_cart, clear_cart, get_cart, cart_summary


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
        return Response({"error": e.code, "message": e.message}, status=409)
    return Response(cart_summary(cart_obj))