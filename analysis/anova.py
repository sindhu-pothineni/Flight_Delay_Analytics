import pandas as pd
from scipy.stats import f_oneway

print("Starting ANOVA Analysis...")

# Load cleaned flight dataset
df = pd.read_csv("data/cleaned_flights.csv")

# Remove cancelled flights
df = df[df["CANCELLED"] == 0].copy()

# Convert departure delay to numeric
df["DEPARTURE_DELAY"] = pd.to_numeric(
    df["DEPARTURE_DELAY"], errors="coerce"
)

# Remove missing delay values
df = df.dropna(subset=["DEPARTURE_DELAY"])

# Group departure delays by airline
airline_groups = []

for airline, group in df.groupby("AIRLINE"):

    delays = group["DEPARTURE_DELAY"]

    if len(delays) > 1:
        airline_groups.append(delays)

# Perform One-Way ANOVA
f_statistic, p_value = f_oneway(*airline_groups)

# Display results
print("\nONE-WAY ANOVA RESULTS")

print("F-statistic:", f_statistic)
print("P-value:", p_value)

# Significance level
alpha = 0.05

if p_value < alpha:
    print("\nResult: Significant difference exists.")
    print("Average departure delays differ across airlines.")
else:
    print("\nResult: No significant difference found.")
    print("Insufficient evidence that average delays differ across airlines.")

print("\nANOVA analysis completed successfully!")