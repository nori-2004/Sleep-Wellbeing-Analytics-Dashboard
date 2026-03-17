# imports
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# page config
st.set_page_config(page_title="Sleep & Wellbeing Analytics", layout="wide", page_icon="🌙")


# load and clean the dataset with caching
@st.cache_data
def load_and_clean(path: str) -> pd.DataFrame:
    """
    ETL pipeline: load raw CSV, validate schema, clean types, engineer features.
    """
    # read the csv file
    df = pd.read_csv(path)

    # check that all required columns exist
    required = {
        "user_id", "age", "gender", "occupation",
        "daily_screen_time_hours", "phone_usage_before_sleep_minutes",
        "sleep_duration_hours", "sleep_quality_score",
        "stress_level", "caffeine_intake_cups",
        "physical_activity_minutes", "notifications_received_per_day",
        "mental_fatigue_score",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # remove duplicate users and rows with missing values
    df = df.drop_duplicates(subset="user_id").dropna()

    # clip outliers to valid ranges
    df["sleep_duration_hours"] = df["sleep_duration_hours"].clip(0, 24)
    df["daily_screen_time_hours"] = df["daily_screen_time_hours"].clip(0, 24)
    df["stress_level"] = df["stress_level"].clip(1, 10)

    # create sleep duration category buckets
    df["sleep_category"] = pd.cut(
        df["sleep_duration_hours"],
        bins=[0, 6, 8, 24],
        labels=["Under-slept (<6h)", "Optimal (6–8h)", "Over-slept (>8h)"],
    )

    # create age group buckets
    df["age_group"] = pd.cut(
        df["age"],
        bins=[0, 25, 35, 50, 100],
        labels=["18–25", "26–35", "36–50", "50+"],
    )

    # flag users with above-median notifications
    df["high_notifications"] = df["notifications_received_per_day"] > df["notifications_received_per_day"].median()

    return df


# load the dataset
df = load_and_clean("sleep_mobile_stress_dataset_15000.csv")


# sidebar filters
st.sidebar.header("🔍 Filters")

selected_genders = st.sidebar.multiselect(
    "Gender", options=df["gender"].unique().tolist(), default=df["gender"].unique().tolist()
)
selected_occupations = st.sidebar.multiselect(
    "Occupation", options=sorted(df["occupation"].unique().tolist()), default=df["occupation"].unique().tolist()
)
age_range = st.sidebar.slider("Age Range", int(df["age"].min()), int(df["age"].max()), (18, 65))
stress_range = st.sidebar.slider("Stress Level", 1.0, 10.0, (1.0, 10.0), 0.5)

# apply all filters to the dataframe
filtered = df[
    df["gender"].isin(selected_genders)
    & df["occupation"].isin(selected_occupations)
    & df["age"].between(*age_range)
    & df["stress_level"].between(*stress_range)
]


# page title and record count
st.title("🌙 Sleep & Wellbeing Analytics Dashboard")
st.caption(f"Showing **{len(filtered):,}** of {len(df):,} participants after filters")


# key metrics row
k1, k2, k3, k4 = st.columns(4)
k1.metric("Avg Sleep Duration", f"{filtered['sleep_duration_hours'].mean():.1f} hrs")
k2.metric("Avg Stress Level", f"{filtered['stress_level'].mean():.1f} / 10")
k3.metric("Avg Screen Time", f"{filtered['daily_screen_time_hours'].mean():.1f} hrs/day")
k4.metric("Avg Sleep Quality", f"{filtered['sleep_quality_score'].mean():.1f} / 10")

st.divider()

# first chart row
c1, c2 = st.columns(2)

with c1:
    # horizontal bar chart: average stress by occupation
    st.subheader("Stress Level by Occupation")
    occ_stress = (
        filtered.groupby("occupation")["stress_level"]
        .mean()
        .reset_index()
        .sort_values("stress_level", ascending=True)
    )
    fig1 = px.bar(
        occ_stress, x="stress_level", y="occupation", orientation="h",
        color="stress_level", color_continuous_scale="RdYlGn_r",
        labels={"stress_level": "Avg Stress Level", "occupation": ""},
        range_color=[1, 10],
    )
    fig1.update_layout(coloraxis_showscale=False, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig1, use_container_width=True)

with c2:
    # donut chart: sleep duration category breakdown
    st.subheader("Sleep Duration Distribution")
    sleep_counts = filtered["sleep_category"].value_counts().reset_index()
    sleep_counts.columns = ["category", "count"]
    fig2 = px.pie(
        sleep_counts, names="category", values="count",
        color_discrete_sequence=["#ef4444", "#22c55e", "#3b82f6"],
        hole=0.4,
    )
    fig2.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig2, use_container_width=True)


# second chart row
c3, c4 = st.columns(2)

with c3:
    # scatter plot: screen time vs sleep quality, sized by activity
    st.subheader("Screen Time vs Sleep Quality")
    sample = filtered.sample(min(1500, len(filtered)), random_state=42)
    fig3 = px.scatter(
        sample, x="daily_screen_time_hours", y="sleep_quality_score",
        color="stress_level", size="physical_activity_minutes",
        color_continuous_scale="RdYlGn_r",
        labels={
            "daily_screen_time_hours": "Daily Screen Time (hrs)",
            "sleep_quality_score": "Sleep Quality Score",
            "stress_level": "Stress",
            "physical_activity_minutes": "Activity (min)",
        },
        range_color=[1, 10], opacity=0.6,
    )
    fig3.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig3, use_container_width=True)

with c4:
    # scatter plot with trendline: phone use before sleep vs stress
    st.subheader("Phone Before Sleep vs Stress Level")
    fig4 = px.scatter(
        sample, x="phone_usage_before_sleep_minutes", y="stress_level",
        color="sleep_quality_score", trendline="ols",
        color_continuous_scale="blues",
        labels={
            "phone_usage_before_sleep_minutes": "Phone Use Before Sleep (min)",
            "stress_level": "Stress Level",
            "sleep_quality_score": "Sleep Quality",
        },
    )
    fig4.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig4, use_container_width=True)


# heatmap: stress by occupation and age group
st.subheader("Avg Stress Level — Occupation × Age Group")
heatmap_data = (
    filtered.groupby(["occupation", "age_group"], observed=True)["stress_level"]
    .mean()
    .unstack("age_group")
)
fig5 = px.imshow(
    heatmap_data, color_continuous_scale="RdYlGn_r",
    labels=dict(color="Avg Stress"),
    zmin=1, zmax=10, aspect="auto",
    text_auto=".1f",
)
fig5.update_layout(margin=dict(l=0, r=0, t=10, b=0))
st.plotly_chart(fig5, use_container_width=True)

# footer
st.caption("Built with Streamlit · Plotly · pandas | Data: Sleep & Mobile Stress Dataset (15,000 participants)")
