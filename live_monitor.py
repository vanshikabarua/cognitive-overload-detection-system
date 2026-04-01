import pandas as pd
import joblib
import numpy as np

# Load models
scaler = joblib.load("scaler.pkl")
gmm = joblib.load("gmm.pkl")
iso = joblib.load("isolation_forest.pkl")

# Feature columns
features = [
    "total_keypresses",
    "total_mouse_clicks",
    "total_scrolls",
    "total_window_switches",
    "total_app_switches",
    "idle_events",
    "event_count",
    "avg_time_between_events"
]

def predict_cognitive_load(feature_vector):

    X = pd.DataFrame([feature_vector], columns=features)

    # Scale
    X_scaled = scaler.transform(X)

    # Isolation Forest score
    iso_score = -iso.decision_function(X_scaled)[0]

    # GMM score
    gmm_score = -gmm.score_samples(X_scaled)[0]

    # Cognitive load score
    cognitive_load = 0.6 * iso_score + 0.4 * gmm_score

    return {
        "iso_score": iso_score,
        "gmm_score": gmm_score,
        "cognitive_load": cognitive_load
    }


# Example test
example = [50,2,4,2,1,0,60,0.5]

result = predict_cognitive_load(example)

print(result)