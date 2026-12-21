from rest_framework import serializers
from .models import Restaurant, Dish


class SearchParams(serializers.Serializer):
    city = serializers.CharField(required=False)
    cuisine = serializers.CharField(required=False)
    veg = serializers.BooleanField(required=False, default=False)
    max_price = serializers.IntegerField(required=False, min_value=0)
    min_rating = serializers.FloatField(required=False)


class RestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ['id', 'name', 'city', 'cuisine', 'is_open', 'price_band', 'rating']    



class DishSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = [ "id", "name", "veg_type", "jain_friendly",
            "spice_level", "allergens", "price", "rating",]        