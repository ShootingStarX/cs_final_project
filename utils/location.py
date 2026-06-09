# utils/location.py — calculates distance between two coordinates
import math
import config

def haversine(lat1, lng1, lat2, lng2):
    # Returns distance in km between two lat/lng points using Haversine formula
    R = 6371  # Earth radius in km
    lat1, lng1, lat2, lng2 = map(math.radians, [lat1, lng1, lat2, lng2])
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
    return round(R * 2 * math.asin(math.sqrt(a)), 2)

def sort_cafes_by_distance(cafes, user_lat, user_lng):
    # Adds distance field to each cafe and sorts list by distance then rating
    for cafe in cafes:
        cafe['distance'] = haversine(user_lat, user_lng, cafe['lat'], cafe['lng'])
    return sorted(cafes, key=lambda c: (c['distance'], -c['rating']))

def filter_cafes_by_distance(cafes, user_lat, user_lng):
    # Removes cafes that are farther than MAX_DISTANCE_KM from user
    result = []
    for cafe in cafes:
        dist = haversine(user_lat, user_lng, cafe['lat'], cafe['lng'])
        if dist <= config.MAX_DISTANCE_KM:
            cafe['distance'] = dist
            result.append(cafe)
    return sorted(result, key=lambda c: (c['distance'], -c['rating']))
