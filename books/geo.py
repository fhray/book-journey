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

    if town and country:
        return f"{town}, {country}"
    elif country:
        return country
    else:
        return None


def calculate_distance(point1: Point, point2: Point) -> Distance:
    return Distance(m=distance(point1, point2).meters)


# Example usage
if __name__ == "__main__":
    location_name_1 = "Dresden, Germany"
    location_1 = find_location_by_name(location_name_1)
    location_name_2 = "Paris, France"
    location_2 = find_location_by_name(location_name_2)
    if not location_1:
        print(f"Could not find location for: {location_name_1}")
        sys.exit(1)
    print(f"\nCoordinates of {location_name_1}: ({location_1.latitude}, {location_1.longitude})")
    if not location_2:
        print(f"Could not find location for: {location_name_2}")
        sys.exit(1)
    location_point_1 = Point(location_1.latitude, location_1.longitude)
    location_point_2 = Point(location_2.latitude, location_2.longitude)
    d = calculate_distance(location_point_1, location_point_2)
    print(f"Distance between {location_name_1} and {location_name_2}: {d.km:.2f} km")
