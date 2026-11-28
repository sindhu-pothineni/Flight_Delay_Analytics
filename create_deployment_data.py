import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

input_file = BASE_DIR / "data" / "cleaned_flights.csv"
output_file = BASE_DIR / "data" / "deployment_flights.csv"

sample_parts = []

print("Preparing deployment dataset...")

for chunk in pd.read_csv(input_file, chunksize=100000):
    sample = chunk.sample(
        n=min(1000, len(chunk)),
        random_state=42
    )
    sample_parts.append(sample)

deployment_df = pd.concat(sample_parts, ignore_index=True)

deployment_df.to_csv(output_file, index=False)

print("Deployment dataset created successfully!")
print("Rows:", len(deployment_df))
print("File:", output_file)