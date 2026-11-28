import pandas as pd
from pathlib import Path

# Get the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Input and output file paths
input_file = BASE_DIR / "data" / "flights.csv"
output_file = BASE_DIR / "data" / "cleaned_flights.csv"

# Columns required for our project
required_columns = [
    "AIRLINE",
    "ORIGIN_AIRPORT",
    "DESTINATION_AIRPORT",
    "DEPARTURE_DELAY",
    "SCHEDULED_DEPARTURE",
    "CANCELLED",
    "MONTH",
    "DAY_OF_WEEK",
    "DISTANCE"
]

# Process large dataset in smaller chunks
chunk_size = 100000

total_rows = 0
cleaned_rows = 0

# Remove previous output if it exists
if output_file.exists():
    output_file.unlink()

print("Starting data cleaning...")

for chunk in pd.read_csv(
    input_file,
    usecols=required_columns,
    chunksize=chunk_size,
    low_memory=False
):

    total_rows += len(chunk)

    # Remove cancelled flights
    chunk = chunk[chunk["CANCELLED"] == 0].copy()

    # Remove rows with missing important values
    chunk.dropna(
        subset=[
            "AIRLINE",
            "ORIGIN_AIRPORT",
            "DESTINATION_AIRPORT",
            "DEPARTURE_DELAY",
            "SCHEDULED_DEPARTURE"
        ],
        inplace=True
    )

    # Convert scheduled departure time into numeric format
    chunk["SCHEDULED_DEPARTURE"] = pd.to_numeric(
        chunk["SCHEDULED_DEPARTURE"],
        errors="coerce"
    )

    # Remove invalid departure times
    chunk.dropna(subset=["SCHEDULED_DEPARTURE"], inplace=True)

    # Extract departure hour
    chunk["DEPARTURE_HOUR"] = (
        chunk["SCHEDULED_DEPARTURE"] // 100
    ).astype(int)

    # Keep only valid hours (0 to 23)
    chunk = chunk[
        chunk["DEPARTURE_HOUR"].between(0, 23)
    ]

    # Save cleaned data
    if not chunk.empty:
        chunk.to_csv(
            output_file,
            mode="a",
            index=False,
            header=not output_file.exists()
        )

        cleaned_rows += len(chunk)

    print(f"Processed {total_rows:,} rows")

print("\nData cleaning completed!")
print("Total rows:", total_rows)
print("Cleaned rows:", cleaned_rows)
print("Output file:", output_file)