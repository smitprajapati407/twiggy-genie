from django.db.models import Min

from .models import Restaurant, Dish
from .utils import CITY_CENTERS, is_open_now, estimate_eta


def search_restaurants(city=None, cuisine=None, min_rating=None, veg=False,
                       max_price=None, max_eta=None, lat=None, lng=None):
    qs = Restaurant.objects.all()
    if city:
        qs = qs.filter(city__iexact=city)
    if cuisine:
        qs = qs.filter(cuisine__iexact=cuisine)
    if min_rating is not None:
        qs = qs.filter(rating__gte=min_rating)

    dishes = Dish.objects.all()
    if veg:
        dishes = dishes.filter(veg_type="veg")
    if max_price is not None:
        dishes = dishes.filter(price__lte=max_price)
    
    fastest = dict(dishes.values_list("restaurant_id").annotate(Min("prep_minutes")))

    if lat is None or lng is None:
        lat, lng = CITY_CENTERS.get((city or "").lower(), (None, None))

    results = []
    for r in qs.filter(id__in=fastest):
        r.open_now = is_open_now(r)
        r.eta_minutes = None
        if lat is not None:
            r.eta_minutes = estimate_eta(r, lat, lng, fastest[r.id])
        if max_eta is not None and r.eta_minutes > max_eta:
            continue
        results.append(r)

    results.sort(key=lambda r: (not r.open_now, -r.rating, r.id))  # open ones first
    return results