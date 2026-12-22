from rest_framework import serializers


class AddToCartParams(serializers.Serializer):
    dish_id = serializers.CharField()
    quantity = serializers.IntegerField(min_value=1, max_value=20, default=1)


class PlaceOrderParams(serializers.Serializer):
    confirmation_id = serializers.CharField()
    confirm_large_order = serializers.BooleanField(default=False)    