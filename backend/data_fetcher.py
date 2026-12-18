import os
import requests
import pandas as pd

OPENWEATHER_KEY = os.getenv("OPENWEATHER_KEY")
GOOGLE_KEY = os.getenv("GOOGLE_MAPS_KEY")
AGMARK_KEY = os.getenv("AGMARKNET_KEY")

def get_weather_by_latlon(lat, lon):
    """Fetch current weather + 7-day forecast from OpenWeatherMap (One Call).
    Requires OPENWEATHER_KEY in environment."""
    if not OPENWEATHER_KEY:
        raise EnvironmentError("OPENWEATHER_KEY is not set")
    url = "https://api.openweathermap.org/data/2.5/onecall"
    params = {
        "lat": lat,
        "lon": lon,
        "exclude": "minutely",
        "units": "metric",
        "appid": OPENWEATHER_KEY
    }
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    return r.json()

def geocode_place(place_name):
    """Get lat lon from Google Maps Geocoding API; requires GOOGLE_MAPS_KEY."""
    if not GOOGLE_KEY:
        raise EnvironmentError("GOOGLE_MAPS_KEY is not set")
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": place_name, "key": GOOGLE_KEY}
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    resp = r.json()
    if resp.get("results"):
        loc = resp["results"][0]["geometry"]["location"]
        return loc["lat"], loc["lng"], resp["results"][0].get("formatted_address")
    return None, None, None

def get_agmarknet_prices(market_name_or_crop, from_date=None, to_date=None):
    """Load market prices from data/market_prices.csv (local CSV)."""
    df = pd.read_csv(os.path.join(os.path.dirname(__file__), "..", "data", "market_prices.csv"), parse_dates=["date"])
    mask = df['commodity'].str.contains(market_name_or_crop, case=False, na=False) | df['market'].str.contains(market_name_or_crop, case=False, na=False)
    if from_date:
        mask &= (df.date >= pd.to_datetime(from_date))
    if to_date:
        mask &= (df.date <= pd.to_datetime(to_date))
    return df[mask].sort_values("date")
