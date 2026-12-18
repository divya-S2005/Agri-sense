from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import pandas as pd
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
CORS(app)  # ✅ allow requests from React (port 3000)

OPENWEATHER_KEY = os.getenv("OPENWEATHER_KEY")

# ---------- Read soil.csv ----------
def get_soil_data(place_name):
    df = pd.read_csv("data/soil.csv")
    place_name = place_name.strip().lower()

    # try to match by city or district
    cols = [c.lower().strip() for c in df.columns]
    if "city" in cols:
        match = df[df["City"].str.lower().str.contains(place_name, na=False)]
    elif "district " in cols:
        match = df[df["District "].str.lower().str.contains(place_name, na=False)]
    else:
        match = pd.DataFrame()

    return match.iloc[0].to_dict() if not match.empty else df.sample(1).iloc[0].to_dict()


# ---------- API route ----------
@app.route("/api/summary", methods=["GET"])
def get_summary():
    place = request.args.get("place", "India (default)")
    print(f"📍 Fetching data for: {place}")

    # --- Get coordinates
    try:
        geo_url = f"https://nominatim.openstreetmap.org/search?q={place}&format=json"
        geo_res = requests.get(geo_url).json()
        if len(geo_res) == 0:
            lat, lon = 20.5937, 78.9629
        else:
            lat = float(geo_res[0]["lat"])
            lon = float(geo_res[0]["lon"])
    except Exception as e:
        print("❌ Geocoding error:", str(e))
        lat, lon = 20.5937, 78.9629

    # --- Dummy crop recommendations
    crop_recommendations = [
        {"crop": "Tomato", "confidence": 0.4},
        {"crop": "Wheat", "confidence": 0.3},
        {"crop": "Rice", "confidence": 0.2},
    ]

    # --- Soil info
    soil_data = get_soil_data(place)

    # --- Weather info ---
    weather_next_days = []
    try:
        print("🌦️ Fetching weather data...")
        url = (
            f"https://api.openweathermap.org/data/2.5/forecast?"
            f"lat={lat}&lon={lon}&units=metric&appid={OPENWEATHER_KEY}"
        )
        res = requests.get(url).json()
        if "list" in res:
            seen = set()
            for item in res["list"]:
                dt = datetime.fromtimestamp(item["dt"]).strftime("%a, %b %d")
                day_key = dt.split(",")[1].strip()
                if day_key not in seen:
                    temp = round(item["main"]["temp"], 1)
                    rain = item.get("rain", {}).get("3h", 0)
                    weather_next_days.append({
                        "date": dt,
                        "temperature": temp,
                        "rainfall": rain
                    })
                    seen.add(day_key)
                    if len(weather_next_days) == 7:
                        break
    except Exception as e:
        print("❌ Weather fetch error:", str(e))

    # --- Response ---
    return jsonify({
        "place": place,
        "lat": lat,
        "lon": lon,
        "soil": soil_data,
        "weather_next_days": weather_next_days,
        "crop_recommendations": crop_recommendations,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
