from datetime import datetime
from zoneinfo import ZoneInfo
from geopy.geocoders import Nominatim
from geopy.location import Location
from timezonefinder import TimezoneFinder
import swisseph as swe

geolocator = Nominatim(user_agent="astrochat_engine") # free geocoding client
tf = TimezoneFinder() # works offline using polygon boundaries on earth to map

def get_coordinates_and_tz(place: str) -> tuple[float, float, str]:
    """Convert a city/place name into (latitude, longitude, IANA timezone)."""
    location = geolocator.geocode(place)
    if not isinstance(location, Location):
        raise ValueError(f"Could not find location: {place}")

    lat, lon = float(location.latitude), float(location.longitude)
    tz_name = tf.timezone_at(lat=lat, lng=lon) # IANA timezone
    if not tz_name:
        raise ValueError(f"Could not determine timezone for: {place}")

    return lat, lon, tz_name

def to_julian_day_ut(date_str: str, time_str: str, tz_name: str) -> tuple[float, datetime]:
    """
    Convert local date ('DD/MM/YYYY') and time ('HH:MM') into:
    - Julian Day in Universal Time (needed by Swiss Ephemeris)
    - UTC datetime object (for debugging/logging)
    """
    local_dt = datetime.strptime(f"{date_str} {time_str}", "%d/%m/%Y %H:%M")
    local_dt = local_dt.replace(tzinfo=ZoneInfo(tz_name))
    utc_dt = local_dt.astimezone(ZoneInfo("UTC")) # 6th April 2006 : 18:35 UTC

    decimal_hour = utc_dt.hour + (utc_dt.minute / 60.0) + (utc_dt.second / 3600.0)
    jd_ut = swe.julday(utc_dt.year, utc_dt.month, utc_dt.day, decimal_hour)
    return jd_ut, utc_dt