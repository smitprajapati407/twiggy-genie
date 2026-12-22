
from django.db.models import Min, Q

from .models import Restaurant, Dish
from .utils import (
    CITY_CENTERS,
    city_name_variants,
    normalize_city,
    is_open_now,
    estimate_eta,
)


def search_restaurants(
    city=None,
    cuisine=None,
    min_rating=None,
    veg=False,
    max_price=None,
    max_eta=None,
    lat=None,
    lng=None,
):
    qs = Restaurant.objects.all()

    # Normalize the requested city and support city aliases.
    normalized_city = normalize_city(city)

    if normalized_city:
        variants = city_name_variants(city)

        city_filter = Q()
        for variant in variants:
            city_filter |= Q(city__iexact=variant)

        qs = qs.filter(city_filter)

    if cuisine:
        qs = qs.filter(cuisine__iexact=cuisine)

    if min_rating is not None:
        qs = qs.filter(rating__gte=min_rating)

    # Find restaurants with dishes matching the food filters.
    dishes = Dish.objects.all()

    if veg:
        dishes = dishes.filter(veg_type="veg")

    if max_price is not None:
        dishes = dishes.filter(price__lte=max_price)

    fastest = dict(
        dishes.values_list("restaurant_id").annotate(
            Min("prep_minutes")
        )
    )

    # Use the normalized city's coordinates when coordinates
    # have not been explicitly supplied.
    if lat is None or lng is None:
        lat, lng = CITY_CENTERS.get(
            normalized_city,
            (None, None),
        )

    results = []

    for restaurant in qs.filter(id__in=fastest):
        restaurant.open_now = is_open_now(restaurant)
        restaurant.eta_minutes = None

        if lat is not None and lng is not None:
            restaurant.eta_minutes = estimate_eta(
                restaurant,
                lat,
                lng,
                fastest[restaurant.id],
            )

        # If ETA is unknown, do not claim it meets the limit.
        if max_eta is not None:
            if restaurant.eta_minutes is None:
                continue

            if restaurant.eta_minutes > max_eta:
                continue

        results.append(restaurant)

    results.sort(
        key=lambda r: (not r.open_now, -r.rating, r.id)
    )

    return results
