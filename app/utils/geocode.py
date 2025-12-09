from geopy.geocoders import Nominatim

geolocator = Nominatim(user_agent="disaster-responder-ai")


def geocode_location(location_text: str):
    """
    Returns (lat, lon) from location text using OSM.
    Example input: "Jaflong bridge, Sylhet"
    """
    try:
        location = geolocator.geocode(location_text)
        if not location:
            return None

        return location.latitude, location.longitude
    except:
        return None
