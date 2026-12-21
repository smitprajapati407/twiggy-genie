from .models import Restaurant, Dish

def search_restaurants(city=None, cuisine=None, veg=False, max_price=None, min_rating=None):
    
    queryset = Restaurant.objects.all()

    if city:
        queryset = queryset.filter(city__iexact=city)
    if cuisine:
        queryset = queryset.filter(cuisine__iexact=cuisine)
    if min_rating is not None:
            queryset = queryset.filter(rating__gte=min_rating)    
    if veg or max_price is not None:
        dishes = Dish.objects.all()
        if veg:
            dishes = dishes.filter(veg_type=Dish.VegType.VEG)
        if max_price is not None:
            dishes = dishes.filter(price__lte=max_price) 
        queryset = queryset.filter(id__in=dishes.values("restaurant_id"))       
    
        
    
    return queryset.order_by('-rating','id')