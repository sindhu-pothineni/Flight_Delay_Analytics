import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from scipy.stats import f_oneway

# -------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="Flight Delay Analytics",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ Flight Delay Analytics Dashboard")
st.markdown(
    "### Airline, Airport, Hour and Route-wise Delay Analysis"
)

st.markdown("---")


# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

@st.cache_data
def load_data():

    df = pd.read_csv(
        BASE_DIR / "data" / "deployment_flights.csv"
    )

    required_columns = [
        "AIRLINE",
        "ORIGIN_AIRPORT",
        "DESTINATION_AIRPORT",
        "DEPARTURE_DELAY",
        "SCHEDULED_DEPARTURE",
        "CANCELLED"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            "Missing columns in dataset: " + ", ".join(missing)
        )

    # Convert numeric columns
    for col in [
        "DEPARTURE_DELAY",
        "SCHEDULED_DEPARTURE",
        "CANCELLED"
    ]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Exclude cancelled flights
    df = df[df["CANCELLED"] == 0].copy()

    # Remove missing departure delays
    df = df.dropna(
        subset=[
            "DEPARTURE_DELAY",
            "SCHEDULED_DEPARTURE"
        ]
    )

    # Derive scheduled departure hour from HHMM
    scheduled = df["SCHEDULED_DEPARTURE"]

    # Handle 2400 as midnight
    scheduled = scheduled.replace(2400, 0)

    df["DEPARTURE_HOUR"] = (
        np.floor(scheduled / 100).astype(int)
    )

    # Keep valid hours only
    df = df[
        df["DEPARTURE_HOUR"].between(0, 23)
    ]

    return df


try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()


# -------------------------------------------------
# SIDEBAR FILTERS
# -------------------------------------------------

st.sidebar.header("Dashboard Filters")

airline_options = sorted(
    df["AIRLINE"].dropna().astype(str).unique()
)

selected_airlines = st.sidebar.multiselect(
    "Select Airlines",
    airline_options,
    default=airline_options
)

airport_options = sorted(
    set(df["ORIGIN_AIRPORT"].dropna().astype(str).unique())
)

selected_airports = st.sidebar.multiselect(
    "Select Origin Airports",
    airport_options,
    default=airport_options
)

hour_options = sorted(
    df["DEPARTURE_HOUR"].unique()
)

selected_hours = st.sidebar.multiselect(
    "Select Departure Hours",
    hour_options,
    default=hour_options
)

# Apply filters
filtered_df = df[
    df["AIRLINE"].isin(selected_airlines)
    & df["ORIGIN_AIRPORT"].isin(selected_airports)
    & df["DEPARTURE_HOUR"].isin(selected_hours)
].copy()

if filtered_df.empty:
    st.warning("No flights match the selected filters.")
    st.stop()


# -------------------------------------------------
# KEY PERFORMANCE INDICATORS
# -------------------------------------------------

st.subheader("📊 Key Performance Indicators")

total_flights = len(filtered_df)

average_delay = filtered_df[
    "DEPARTURE_DELAY"
].mean()

maximum_delay = filtered_df[
    "DEPARTURE_DELAY"
].max()

delayed_flights = (
    filtered_df["DEPARTURE_DELAY"] > 15
).sum()

delay_percentage = (
    delayed_flights / total_flights
) * 100

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Flights",
    f"{total_flights:,}"
)

col2.metric(
    "Average Departure Delay",
    f"{average_delay:.2f} min"
)

col3.metric(
    "Maximum Departure Delay",
    f"{maximum_delay:.0f} min"
)

col4.metric(
    "Flights Delayed >15 min",
    f"{delay_percentage:.2f}%"
)

st.markdown("---")


# -------------------------------------------------
# AIRLINE-WISE ANALYSIS
# -------------------------------------------------

st.header("1. Airline-wise Delay Analysis")

airline_stats = (
    filtered_df.groupby("AIRLINE")
    .agg(
        Total_Flights=("DEPARTURE_DELAY", "count"),
        Average_Delay=("DEPARTURE_DELAY", "mean"),
        Maximum_Delay=("DEPARTURE_DELAY", "max")
    )
    .reset_index()
    .sort_values("Average_Delay", ascending=False)
)

fig_airline = px.bar(
    airline_stats,
    x="AIRLINE",
    y="Average_Delay",
    color="Average_Delay",
    title="Average Departure Delay by Airline",
    labels={
        "AIRLINE": "Airline",
        "Average_Delay": "Average Delay (minutes)"
    },
    hover_data=["Total_Flights", "Maximum_Delay"]
)

st.plotly_chart(
    fig_airline,
    use_container_width=True
)

st.dataframe(
    airline_stats.round(2),
    use_container_width=True
)

st.markdown("---")


# -------------------------------------------------
# AIRPORT-WISE ANALYSIS
# -------------------------------------------------

st.header("2. Airport-wise Delay Analysis")

airport_stats = (
    filtered_df.groupby("ORIGIN_AIRPORT")
    .agg(
        Total_Flights=("DEPARTURE_DELAY", "count"),
        Average_Delay=("DEPARTURE_DELAY", "mean"),
        Maximum_Delay=("DEPARTURE_DELAY", "max")
    )
    .reset_index()
    .sort_values("Average_Delay", ascending=False)
)

top_airports = airport_stats.head(15)

fig_airport = px.bar(
    top_airports,
    x="ORIGIN_AIRPORT",
    y="Average_Delay",
    color="Average_Delay",
    title="Top 15 Origin Airports by Average Departure Delay",
    labels={
        "ORIGIN_AIRPORT": "Origin Airport",
        "Average_Delay": "Average Delay (minutes)"
    },
    hover_data=["Total_Flights", "Maximum_Delay"]
)

st.plotly_chart(
    fig_airport,
    use_container_width=True
)

st.dataframe(
    airport_stats.round(2),
    use_container_width=True
)

st.markdown("---")


# -------------------------------------------------
# HOUR-WISE ANALYSIS
# -------------------------------------------------

st.header("3. Hour-wise Departure Delay Analysis")

hour_stats = (
    filtered_df.groupby("DEPARTURE_HOUR")
    .agg(
        Total_Flights=("DEPARTURE_DELAY", "count"),
        Average_Delay=("DEPARTURE_DELAY", "mean")
    )
    .reset_index()
    .sort_values("DEPARTURE_HOUR")
)

fig_hour = px.line(
    hour_stats,
    x="DEPARTURE_HOUR",
    y="Average_Delay",
    markers=True,
    title="Average Departure Delay by Scheduled Departure Hour",
    labels={
        "DEPARTURE_HOUR": "Scheduled Departure Hour",
        "Average_Delay": "Average Delay (minutes)"
    },
    hover_data=["Total_Flights"]
)

fig_hour.update_xaxes(
    tickmode="linear",
    dtick=1
)

st.plotly_chart(
    fig_hour,
    use_container_width=True
)

st.dataframe(
    hour_stats.round(2),
    use_container_width=True
)

st.markdown("---")


# -------------------------------------------------
# ROUTE-WISE ANALYSIS
# -------------------------------------------------

st.header("4. Route-wise Delay and Risk Analysis")

route_stats = (
    filtered_df.groupby(
        ["ORIGIN_AIRPORT", "DESTINATION_AIRPORT"]
    )
    .agg(
        Total_Flights=("DEPARTURE_DELAY", "count"),
        Average_Delay=("DEPARTURE_DELAY", "mean"),
        Maximum_Delay=("DEPARTURE_DELAY", "max")
    )
    .reset_index()
)

# Ignore routes with very few flights for risk ranking
minimum_flights = st.sidebar.number_input(
    "Minimum flights per route",
    min_value=1,
    max_value=1000,
    value=30
)

route_stats = route_stats[
    route_stats["Total_Flights"] >= minimum_flights
].copy()

def classify_risk(delay):
    if delay < 15:
        return "Low"
    elif delay <= 30:
        return "Medium"
    return "High"

if not route_stats.empty:

    route_stats["Risk_Level"] = (
        route_stats["Average_Delay"]
        .apply(classify_risk)
    )

    route_stats = route_stats.sort_values(
        "Average_Delay",
        ascending=False
    )

    fig_route = px.bar(
        route_stats.head(15),
        x="Average_Delay",
        y="ORIGIN_AIRPORT",
        color="Risk_Level",
        orientation="h",
        hover_data=[
            "DESTINATION_AIRPORT",
            "Total_Flights",
            "Maximum_Delay"
        ],
        title="15 Highest Average-Delay Routes",
        labels={
            "ORIGIN_AIRPORT": "Origin Airport",
            "Average_Delay": "Average Delay (minutes)"
        }
    )

    st.plotly_chart(
        fig_route,
        use_container_width=True
    )

    st.dataframe(
        route_stats.round(2),
        use_container_width=True
    )

    risk_counts = (
        route_stats["Risk_Level"]
        .value_counts()
        .rename_axis("Risk_Level")
        .reset_index(name="Number_of_Routes")
    )

    fig_risk = px.pie(
        risk_counts,
        names="Risk_Level",
        values="Number_of_Routes",
        title="Route Risk Distribution",
        hole=0.4
    )

    st.plotly_chart(
        fig_risk,
        use_container_width=True
    )

else:
    st.warning(
        "No routes meet the selected minimum flight count."
    )

st.markdown("---")


# -------------------------------------------------
# ANOVA STATISTICAL ANALYSIS
# -------------------------------------------------

st.header("5. ANOVA - Airline Delay Comparison")

st.write(
    "One-way ANOVA tests whether the mean departure delays "
    "differ across the selected airlines."
)

anova_groups = []

for airline, group in filtered_df.groupby("AIRLINE"):
    delays = group["DEPARTURE_DELAY"].dropna()

    if len(delays) > 1:
        anova_groups.append(delays)

if len(anova_groups) >= 2:

    f_statistic, p_value = f_oneway(*anova_groups)

    col1, col2 = st.columns(2)

    col1.metric(
        "F-Statistic",
        f"{f_statistic:.4f}"
    )

    col2.metric(
        "P-Value",
        f"{p_value:.6g}"
    )

    significance_level = 0.05

    if p_value < significance_level:
        st.success(
            "Result: Reject the null hypothesis. "
            "There is statistical evidence that at least "
            "one airline has a different mean departure delay."
        )
    else:
        st.info(
            "Result: Fail to reject the null hypothesis. "
            "There is insufficient statistical evidence of "
            "a difference in mean departure delays."
        )

    st.caption(
        "ANOVA assumptions include independent observations, "
        "approximately normal residuals within groups, and "
        "similar group variances. Large datasets can make "
        "small differences statistically significant."
    )

else:
    st.warning(
        "Select at least two airlines with sufficient flight records "
        "to perform ANOVA."
    )


# -------------------------------------------------
# DOWNLOAD FILTERED DATA
# -------------------------------------------------

st.markdown("---")

st.header("6. Download Analysis Data")

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Flight Data",
    data=csv_data,
    file_name="flight_delay_analysis.csv",
    mime="text/csv"
)


# -------------------------------------------------
# FOOTER
# -------------------------------------------------

st.markdown("---")

st.markdown(
    """
    **Flight Delay Analytics Project**

    Developed using Python, Pandas, NumPy, Plotly,
    SciPy and Streamlit.

    Project objective: Identify airline, airport, time-based
    and route-based patterns in flight departure delays.
    """
)