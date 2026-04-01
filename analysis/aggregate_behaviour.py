import pandas as pd
import numpy as np
import os
from sklearn.ensemble import IsolationForest
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

data_folder = os.path.join("..", "data")

# ------------------------------------------------
# Select session
# ------------------------------------------------

sessions = [f for f in os.listdir(data_folder) if f.endswith("_log.csv")]

if len(sessions) == 0:
    print("No session logs found.")
    exit()

print("\nAvailable Sessions:")
for i, s in enumerate(sessions):
    print(f"{i}: {s}")

choice = int(input("\nSelect session to analyse: "))

log_path = os.path.join(data_folder, sessions[choice])

# ------------------------------------------------
# Load data
# ------------------------------------------------

df = pd.read_csv(log_path, encoding="latin1")

df["timestamp"] = pd.to_numeric(df["timestamp"])
df = df.sort_values("timestamp")

# ------------------------------------------------
# Create 30-second windows
# ------------------------------------------------

window_size = 30
start_time = df["timestamp"].min()

df["window"] = ((df["timestamp"] - start_time) // window_size).astype(int)

# ------------------------------------------------
# Detect app switches
# ------------------------------------------------

df["app_switch"] = df["event_type"].str.startswith("app_switch")

# ------------------------------------------------
# Aggregate behaviour
# ------------------------------------------------

summary = df.groupby("window").agg(
    total_keypresses=("event_type", lambda x: (x == "keypress").sum()),
    total_mouse_clicks=("event_type", lambda x: (x == "mouse_click").sum()),
    total_scrolls=("event_type", lambda x: (x == "scroll").sum()),
    total_window_switches=("event_type", lambda x: (x == "window_switch").sum()),
    total_app_switches=("app_switch", "sum"),
    idle_events=("event_type", lambda x: (x == "idle").sum()),
    event_count=("event_type", "count"),
).reset_index()

# ------------------------------------------------
# Average time between events
# ------------------------------------------------

df["time_diff"] = df["timestamp"].diff()

avg_time = df.groupby("window")["time_diff"].mean().reset_index()

summary = summary.merge(avg_time, on="window", how="left")

summary.rename(columns={"time_diff": "avg_time_between_events"}, inplace=True)

summary["avg_time_between_events"] = summary["avg_time_between_events"].fillna(window_size)

# ------------------------------------------------
# Feature preparation
# ------------------------------------------------

features = summary[
    [
        "total_keypresses",
        "total_mouse_clicks",
        "total_scrolls",
        "total_window_switches",
        "total_app_switches",
        "idle_events",
        "avg_time_between_events",
    ]
]

features = features.fillna(0)

# Normalize features
scaler = StandardScaler()
X = scaler.fit_transform(features)

# ------------------------------------------------
# Model 1 — Isolation Forest
# ------------------------------------------------

iso_model = IsolationForest(contamination=0.15, random_state=42)
iso_model.fit(X)

iso_score = -iso_model.score_samples(X)

# ------------------------------------------------
# Model 2 — Gaussian Mixture Model
# ------------------------------------------------

gmm = GaussianMixture(n_components=3, random_state=42)
gmm.fit(X)

gmm_prob = gmm.score_samples(X)
gmm_score = -gmm_prob

# ------------------------------------------------
# Hybrid Cognitive Load Score
# ------------------------------------------------

summary["iso_score"] = iso_score
summary["gmm_score"] = gmm_score

summary["cognitive_load_score"] = (
    0.6 * summary["iso_score"] + 0.4 * summary["gmm_score"]
)

# ------------------------------------------------
# Overload detection
# ------------------------------------------------

threshold = summary["cognitive_load_score"].mean() + 2 * summary["cognitive_load_score"].std()

summary["overload_flag"] = (summary["cognitive_load_score"] > threshold).astype(int)

# ------------------------------------------------
# Behavior State Classification
# ------------------------------------------------

def classify_behavior(row):

    if row["idle_events"] > 3:
        return "Idle Thinking"

    if row["total_window_switches"] > 5 or row["total_app_switches"] > 5:
        return "Multitasking"

    if row["total_scrolls"] > 5:
        return "Reading"

    if row["total_mouse_clicks"] > 5:
        return "Browsing"

    if row["total_keypresses"] > 20:
        return "Focused Work"

    return "Normal"


summary["behavior_state"] = summary.apply(classify_behavior, axis=1)

# Overload overrides other states
summary.loc[summary["overload_flag"] == 1, "behavior_state"] = "overload"

# ------------------------------------------------
# Save summary
# ------------------------------------------------

summary_filename = sessions[choice].replace("_log.csv", "_summary.csv")
output_path = os.path.join(data_folder, summary_filename)

summary.to_csv(output_path, index=False)

print("\nSession analysis complete.")
print(f"Saved to: {summary_filename}")