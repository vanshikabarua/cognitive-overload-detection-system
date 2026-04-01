import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt
import re

# ------------------------------------------------
# Page configuration
# ------------------------------------------------

st.set_page_config(
    page_title="Cognitive Overload Monitor",
    layout="wide"
)

st.title("🧠 Cognitive Overload Monitoring System")

st.write(
    "This system analyzes user interaction behaviour (keyboard, mouse, scrolling, and window switching) "
    "to estimate cognitive load and detect potential overload events."
)

# ------------------------------------------------
# Data folder
# ------------------------------------------------

data_folder = "data"

# ------------------------------------------------
# Load master dataset for global threshold
# ------------------------------------------------

master_path = os.path.join(data_folder, "master_dataset.csv")
master_df = pd.read_csv(master_path)

threshold = (
    master_df["cognitive_load_score"].mean()
    + 2 * master_df["cognitive_load_score"].std()
)

# ------------------------------------------------
# Find and sort session files numerically
# ------------------------------------------------

summary_files = [
    f for f in os.listdir(data_folder)
    if f.endswith("_summary.csv")
]

if len(summary_files) == 0:
    st.error("No summary files found. Run aggregate_behaviour.py first.")
    st.stop()

def get_session_number(filename):
    match = re.search(r"session(\d+)", filename)
    return int(match.group(1)) if match else 0

summary_files = sorted(summary_files, key=get_session_number)

# ------------------------------------------------
# Create display labels
# ------------------------------------------------

session_labels = {
    f: f"Session {get_session_number(f)}"
    for f in summary_files
}

selected_label = st.selectbox(
    "Select Session",
    [session_labels[f] for f in summary_files]
)

selected_file = [
    f for f in summary_files
    if session_labels[f] == selected_label
][0]

data_path = os.path.join(data_folder, selected_file)

df = pd.read_csv(data_path)

# ------------------------------------------------
# Recalculate overload using global threshold
# ------------------------------------------------

overload_mask = df["cognitive_load_score"] > threshold

# ------------------------------------------------
# Session Metrics
# ------------------------------------------------

st.subheader("Session Metrics")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Current Cognitive Load",
    round(df["cognitive_load_score"].iloc[-1], 2)
)

col2.metric(
    "Peak Cognitive Load",
    round(df["cognitive_load_score"].max(), 2)
)

col3.metric(
    "Total Behaviour Windows",
    len(df)
)

col4.metric(
    "Overload Events",
    int(overload_mask.sum())
)

st.caption(f"Overload Threshold = {round(threshold,2)}")

# ------------------------------------------------
# System Status
# ------------------------------------------------

st.subheader("System Status")

if df["cognitive_load_score"].iloc[-1] > threshold:
    st.error("⚠ Cognitive Overload Detected")
else:
    st.success("✅ Cognitive State Normal")

# ------------------------------------------------
# Current Behaviour State
# ------------------------------------------------

st.subheader("Current Behaviour State")

st.write(df["behavior_state"].iloc[-1].title())

# ------------------------------------------------
# Cognitive Load Timeline
# ------------------------------------------------

st.subheader("Cognitive Load Timeline (30-Second Behaviour Windows)")

fig, ax = plt.subplots(figsize=(10,4))

# Load line
ax.plot(
    df["window"],
    df["cognitive_load_score"],
    label="Cognitive Load",
    linewidth=2
)

# Threshold
ax.axhline(
    y=threshold,
    color="orange",
    linestyle="--",
    label="Overload Threshold"
)

# Overload points (recomputed)
overload_points = df[overload_mask]

ax.scatter(
    overload_points["window"],
    overload_points["cognitive_load_score"],
    color="red",
    s=80,
    label="Overload Event",
    zorder=5
)

ax.set_xlabel("Behaviour Window")
ax.set_ylabel("Cognitive Load Score")

ax.legend()

st.pyplot(fig, use_container_width=True)

# ------------------------------------------------
# Behaviour Distribution
# ------------------------------------------------

st.subheader("Behaviour Distribution")

behavior_counts = df["behavior_state"].value_counts()

fig2, ax2 = plt.subplots(figsize=(6,3))

ax2.bar(
    behavior_counts.index,
    behavior_counts.values,
    width=0.5
)

ax2.set_ylabel("Number of Windows")
ax2.set_title("Behaviour Distribution")

plt.xticks(rotation=35)
plt.tight_layout()

st.pyplot(fig2)