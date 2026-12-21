from rest_framework import serializers
from .models import Restaurant, Dish
from .utils import CITY_CENTERS


class SearchParams(serializers.Serializer):
    city = serializers.CharField(required=False)
    cuisine = serializers.CharField(required=False)
    veg = serializers.BooleanField(required=False, default=False)
    max_price = serializers.IntegerField(required=False, min_value=0)
    min_rating = serializers.FloatField(required=False)
    max_eta = serializers.IntegerField(required=False, min_value=1)
    lat = serializers.FloatField(required=False)
    lng = serializers.FloatField(required=False)

    def validate(self, data):
        has_point = "lat" in data and "lng" in data
        known_city = data.get("city", "").lower() in CITY_CENTERS
        if "max_eta" in data and not (has_point or known_city):
            raise serializers.ValidationError("max_eta needs a city, or lat and lng.")
        return data

class RestaurantSerializer(serializers.ModelSerializer):
    open_now = serializers.BooleanField(read_only=True)
    eta_minutes = serializers.IntegerField(read_only=True)
    class Meta:
        model = Restaurant
        fields = ['id', 'name', 'city', 'cuisine', 'is_open', 'price_band', 'rating', 'open_now', 'eta_minutes']    



class DishSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = [ "id", "name", "veg_type", "jain_friendly",
            "spice_level", "allergens", "price", "rating",]        