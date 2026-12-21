from rest_framework.decorators import api_view
from rest_framework.response import Response    

from .serializers import SearchParams, RestaurantSerializer, DishSerializer
from .services import search_restaurants

from django.shortcuts import get_object_or_404
from .models import Restaurant

from .utils import is_open_now


@api_view(['GET'])
def restaurant_list(request):
    params = SearchParams(data=request.query_params)
    params.is_valid(raise_exception=True)
    results = search_restaurants(**params.validated_data)
    return Response(RestaurantSerializer(results[:20], many=True).data)


@api_view(['GET'])
def restaurant_menu(request, restaurant_id):
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    restaurant.open_now = is_open_now(restaurant)
    dishes = restaurant.dishes.all().order_by('id')
    return Response({"restaurant": RestaurantSerializer(restaurant).data, "dishes": DishSerializer(dishes, many=True).data })

