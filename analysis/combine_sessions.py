import pandas as pd
import os

data_folder = os.path.join("..", "data")

files = [f for f in os.listdir(data_folder) if f.endswith("_summary.csv")]

dfs = []

for file in files:
    path = os.path.join(data_folder, file)
    df = pd.read_csv(path)
    dfs.append(df)

master_df = pd.concat(dfs, ignore_index=True)

output_path = os.path.join(data_folder, "master_dataset.csv")
master_df.to_csv(output_path, index=False)

print("Master dataset created.")
print(f"Total windows: {len(master_df)}")