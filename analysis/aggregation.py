import pandas as pd
import os

# Load cleaned flight dataset
df = pd.read_csv("data/cleaned_flights.csv")

# Create output folder
os.makedirs("data/aggregated", exist_ok=True)

# Remove cancelled flights
df = df[df["CANCELLED"] == 0].copy()

# Convert departure delay into numeric format
df["DEPARTURE_DELAY"] = pd.to_numeric(
    df["DEPARTURE_DELAY"], errors="coerce"
)

# Remove missing departure delays for delay analysis
df = df.dropna(subset=["DEPARTURE_DELAY"])

# Extract scheduled departure hour
df["SCHEDULED_DEPARTURE"] = pd.to_numeric(
    df["SCHEDULED_DEPARTURE"], errors="coerce"
)

df["HOUR"] = (df["SCHEDULED_DEPARTURE"] // 100)

# Remove invalid scheduled hours
df = df[df["HOUR"].between(0, 23)].copy()
df["HOUR"] = df["HOUR"].astype(int)


# 1. AIRLINE-WISE AGGREGATION
airline_stats = df.groupby("AIRLINE").agg(
    total_flights=("DEPARTURE_DELAY", "count"),
    average_delay=("DEPARTURE_DELAY", "mean"),
    maximum_delay=("DEPARTURE_DELAY", "max"),
    delayed_flights=("DEPARTURE_DELAY",
                     lambda x: (x > 15).sum())
).reset_index()

airline_stats["delayed_percentage"] = (
    airline_stats["delayed_flights"] /
    airline_stats["total_flights"] * 100
)

airline_stats.to_csv(
    "data/aggregated/airline_stats.csv", index=False
)


# 2. AIRPORT-WISE AGGREGATION
airport_stats = df.groupby("ORIGIN_AIRPORT").agg(
    total_flights=("DEPARTURE_DELAY", "count"),
    average_delay=("DEPARTURE_DELAY", "mean"),
    maximum_delay=("DEPARTURE_DELAY", "max"),
    delayed_flights=("DEPARTURE_DELAY",
                     lambda x: (x > 15).sum())
).reset_index()

airport_stats["delayed_percentage"] = (
    airport_stats["delayed_flights"] /
    airport_stats["total_flights"] * 100
)

airport_stats.to_csv(
    "data/aggregated/airport_stats.csv", index=False
)


# 3. HOUR-WISE AGGREGATION
hour_stats = df.groupby("HOUR").agg(
    total_flights=("DEPARTURE_DELAY", "count"),
    average_delay=("DEPARTURE_DELAY", "mean"),
    maximum_delay=("DEPARTURE_DELAY", "max"),
    delayed_flights=("DEPARTURE_DELAY",
                     lambda x: (x > 15).sum())
).reset_index()

hour_stats["delayed_percentage"] = (
    hour_stats["delayed_flights"] /
    hour_stats["total_flights"] * 100
)

hour_stats.to_csv(
    "data/aggregated/hour_stats.csv", index=False
)


# 4. ROUTE-WISE AGGREGATION
route_stats = df.groupby(
    ["ORIGIN_AIRPORT", "DESTINATION_AIRPORT"]
).agg(
    total_flights=("DEPARTURE_DELAY", "count"),
    average_delay=("DEPARTURE_DELAY", "mean"),
    delayed_flights=("DEPARTURE_DELAY",
                     lambda x: (x > 15).sum())
).reset_index()

route_stats.to_csv(
    "data/aggregated/route_stats.csv", index=False
)


# Display results
print("AGGREGATION COMPLETED SUCCESSFULLY!")

print("\nAIRLINE-WISE STATISTICS")
print(airline_stats.head())

print("\nAIRPORT-WISE STATISTICS")
print(airport_stats.head())

print("\nHOUR-WISE STATISTICS")
print(hour_stats.head())

print("\nROUTE-WISE STATISTICS")
print(route_stats.head())

print("\nAll aggregation files saved successfully!")