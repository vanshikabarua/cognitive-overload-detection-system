import pandas as pd
import joblib

from sklearn.preprocessing import StandardScaler
from sklearn.mixture import GaussianMixture
from sklearn.ensemble import IsolationForest

# Load dataset
df = pd.read_csv("../data/master_dataset.csv")

# Feature columns (ONLY behavior features)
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

X = df[features]

# Scale features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train Gaussian Mixture Model
gmm = GaussianMixture(
    n_components=4,
    covariance_type="full",
    random_state=42
)

gmm.fit(X_scaled)

# Train Isolation Forest
iso = IsolationForest(
    contamination=0.02,
    random_state=42
)

iso.fit(X_scaled)

# Save models
joblib.dump(scaler, "scaler.pkl")
joblib.dump(gmm, "gmm.pkl")
joblib.dump(iso, "isolation_forest.pkl")

print("Models trained successfully!")