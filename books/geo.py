import os
import sys

from django.contrib.gis.geos import Point
from django.contrib.gis.measure import Distance
from geopy import Location
from geopy.distance import distance
from geopy.geocoders import Nominatim


def find_location_by_name(location_name) -> Location | None:
    """
    Finds the geolocation for a given location name.

    Args:
        location_name (str): The name of the location (e.g., "Eiffel Tower, Paris").

    Returns:
        Location object or None if not found.
    """
    # Initialize Nominatim API with a specific user_agent
    user_agent = os.getenv("GEOPY_USER_AGENT", "my_location_finder_app")
    geolocator = Nominatim(user_agent=user_agent, timeout=10)

    try:
        location = geolocator.geocode(location_name, language="en", addressdetails=True)

        if location:
            print(f"Address: {location.address}")
            print(f"Latitude: {location.latitude}")
            print(f"Longitude: {location.longitude}")
            return location
        else:
            print(f"Could not find location for: {location_name}")
            return None

    except Exception as e:
        print(f"A Geopy error occurred: {e}")
        return None


def get_town_and_country_str(location: Location) -> str | None:
    """Extract town and country from a geopy Location object."""
    if not location.raw or "address" not in location.raw:
        return None

    address = location.raw["address"]
    town = address.get("city") or address.get("town") or address.get("village") or ""
    country = address.get("country", "")
    hamlet = address.get("hamlet", "")
    county = address.get("county", "")

    if town and country:
        return f"{town}, {country}"
    elif hamlet and county:
        return f"{hamlet}, {county}, {country}"
    elif country:
        return country
    else:
        return None


# Postgis saves Points as (lon, lat) but geopy uses (alt, lon).
def calculate_distance(point1: Point, point2: Point) -> Distance:
    geopy_point1 = point_to_latlon(point1)
    geopy_point2 = point_to_latlon(point2)
    return Distance(m=distance(geopy_point1, geopy_point2).meters)


def point_to_latlon(p: Point) -> tuple[float, float]:
    """convert a geos Point (lon, lat) to a geopy (lat, lon) tuple"""
    return (p.y, p.x)


def get_map_boundaries(points: list[Point]) -> tuple[Point, Point]:
    """Calculate the bounding box for a list of geos Points."""
    if not points:
        return None, None

    min_lon = min(p.x for p in points)
    max_lon = max(p.x for p in points)
    min_lat = min(p.y for p in points)
    max_lat = max(p.y for p in points)

    bound_min_lon = 0.9 * min_lon if min_lon > 0 else 1.1 * min_lon
    bound_max_lon = 1.1 * max_lon if max_lon > 0 else 0.9 * max_lon
    bound_min_lat = 0.8 * min_lat if min_lat > 0 else 1.2 * min_lat
    bound_max_lat = 1.2 * max_lat if max_lat > 0 else 0.8 * max_lat
    return Point(bound_min_lon, bound_min_lat), Point(bound_max_lon, bound_max_lat)


# Example usage
if __name__ == "__main__":
    location_name_1 = "Manning Park, BC Canada"
    location_1 = find_location_by_name(location_name_1)
    location_name_2 = "Hope BC Canada"
    location_2 = find_location_by_name(location_name_2)
    if not location_1:
        print(f"Could not find location for: {location_name_1}")
        sys.exit(1)
    print(f"\nCoordinates of {location_name_1}: ({location_1.latitude}, {location_1.longitude})")
    if not location_2:
        print(f"Could not find location for: {location_name_2}")
        sys.exit(1)
    location_point_1 = Point(location_1.longitude, location_1.latitude)
    location_point_2 = Point(location_2.longitude, location_2.latitude)
    d = calculate_distance(location_point_1, location_point_2)
    print(f"Distance between {location_name_1} and {location_name_2}: {d.km:.2f} km")
