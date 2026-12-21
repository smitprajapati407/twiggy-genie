from datetime import time
from math import radians, cos, sin, asin, sqrt, ceil

from django.utils import timezone

CITY_CENTERS = {
    "bengaluru": (12.9716, 77.5946),
    "mumbai": (19.0760, 72.8777),
    "delhi": (28.6139, 77.2090),
    "hyderabad": (17.3850, 78.4867),
    "chennai": (13.0827, 80.2707),
    "pune": (18.5204, 73.8567),
}

SPEED_KMPH = 25   #avg speed of delivery in km/h

def is_open_now(restaurant, now=None):
    if not restaurant.is_open:
        return False
    now = (now or timezone.localtime()).time()
    start, end = (time.fromisoformat(t) for t in restaurant.open_hours.split('-'))
    if start <= end:
        return start <= now <= end
    else:
        return now >= start or now <= end

def distance_km(lat1, lng1, lat2, lng2):
    lat1, lng1, lat2, lng2 = map(radians, [lat1, lng1, lat2, lng2])
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(a))

def estimate_eta(restaurant, lat, lng, prep_minutes):
    travel = distance_km(restaurant.lat, restaurant.lng, lat, lng) / SPEED_KMPH * 60
    return ceil(prep_minutes + travel)
