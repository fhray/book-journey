import os

from geopy import Location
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
    geolocator = Nominatim(user_agent=user_agent)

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


# Example usage
if __name__ == "__main__":
    location_name = "Hope, Canada"
    lat, lon = find_location_by_name(location_name)
    if lat and lon:
        print(f"\nCoordinates of {location_name}: ({lat}, {lon})")
