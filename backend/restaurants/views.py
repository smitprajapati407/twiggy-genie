from rest_framework.decorators import api_view
from rest_framework.response import Response    

from .serializers import SearchParams, RestaurantSerializer
from .services import search_restaurants


@api_view(['GET'])
def restaurant_list(request):
    params = SearchParams(data=request.query_params)
    params.is_valid(raise_exception=True)
    results = search_restaurants(**params.validated_data)
    return Response(RestaurantSerializer(results[:20], many=True).data)
# Create your views here.
