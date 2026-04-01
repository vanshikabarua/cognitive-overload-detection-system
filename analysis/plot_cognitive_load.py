import pandas as pd
import matplotlib.pyplot as plt
import os

data_folder = os.path.join("..", "data")

# ------------------------------------------------
# Select summary file
# ------------------------------------------------

summaries = [f for f in os.listdir(data_folder) if f.endswith("_summary.csv")]

if len(summaries) == 0:
    print("No summary files found.")
    exit()

print("\nAvailable Summaries:")
for i, s in enumerate(summaries):
    print(f"{i}: {s}")

choice = int(input("\nSelect summary to plot: "))

summary_path = os.path.join(data_folder, summaries[choice])

# ------------------------------------------------
# Load data
# ------------------------------------------------

df = pd.read_csv(summary_path)

# ------------------------------------------------
# Plot cognitive load
# ------------------------------------------------

plt.figure(figsize=(10,5))

plt.plot(
    df["window"],
    df["cognitive_load_score"],
    marker="o",
    label="Cognitive Load Score"
)

# Highlight overload points
overload = df[df["overload_flag"] == 1]

plt.scatter(
    overload["window"],
    overload["cognitive_load_score"],
    label="Overload",
    marker="x",
)

plt.xlabel("Time Window (30s)")
plt.ylabel("Cognitive Load Score")
plt.title("Cognitive Load Over Time")

plt.legend()
plt.grid(True)

plt.show()