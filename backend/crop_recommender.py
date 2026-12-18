import os
import joblib
import pandas as pd
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "rf_crop_model.pkl")

def load_model():
    try:
        model = joblib.load(MODEL_PATH)
        return model
    except Exception:
        return None

def predict_crop(smodel, features_df):
    if smodel is None:
        return []
    probs = smodel.predict_proba(features_df)
    classes = smodel.classes_
    top = []
    for row in probs:
        idx = np.argsort(row)[::-1][:3]
        top.append([(classes[i], float(row[i])) for i in idx])
    return top

def build_features(soil_row, weather_json):
    temps = []
    rains = []
    for d in weather_json.get('daily', [])[:7]:
        t = d.get('temp')
        if isinstance(t, dict):
            temps.append(t.get('day', None))
        else:
            temps.append(t)
        rains.append(d.get('rain', 0))
    mean_temp = float(sum([x for x in temps if x is not None]) / max(1, len([x for x in temps if x is not None])))
    total_rain = float(sum(rains))
    return pd.DataFrame([{
        "ph": soil_row.get('ph', 6.5),
        "organic_carbon": soil_row.get('organic_carbon', 0.5),
        "sand_pct": soil_row.get('sand_pct', 40),
        "clay_pct": soil_row.get('clay_pct', 20),
        "mean_temp": mean_temp,
        "total_rain_7d": total_rain
    }])
