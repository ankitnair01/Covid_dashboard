import streamlit as st
import pandas as pd
import plotly.express as px
import os

# PAGE CONFIG

st.set_page_config(
    page_title="COVID-19 Healthcare Readiness Dashboard",
    layout="wide"
)

st.title("COVID-19 Healthcare Readiness Dashboard")
st.markdown("Interactive self-service analytics dashboard for comparing COVID-19 outcomes and healthcare readiness across countries.")

# LOAD DATA

@st.cache_data
def load_data():
    file_path = "covid_data.xlsx"

    if not os.path.exists(file_path):
        st.error(f"Missing file: {file_path}")
        st.stop()

    # Read Excel sheets
    summary = pd.read_excel(file_path, sheet_name="Summary Data")
    daily = pd.read_excel(file_path, sheet_name="Daily Data")

    # Clean column names
    summary.columns = summary.columns.str.strip()
    daily.columns = daily.columns.str.strip()

    # Rename possible mismatched columns
    daily = daily.rename(columns={
        "daily_new_case": "daily_new_cases",
        "active_case": "active_cases"
    })

    summary = summary.rename(columns={
        "RecoveryRat": "RecoveryRate"
    })

    # Fix date column
    daily["date"] = pd.to_datetime(daily["date"], errors="coerce")

    return summary, daily

summary_df, daily_df = load_data()

# SIDEBAR FILTERS

st.sidebar.header("Filters")

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=sorted(summary_df["country"].dropna().unique()),
    default=sorted(summary_df["country"].dropna().unique())[:5]
)

vaccination_range = st.sidebar.slider(
    "Vaccination Rate Range",
    float(summary_df["vaccination_rate"].min()),
    float(summary_df["vaccination_rate"].max()),
    (
        float(summary_df["vaccination_rate"].min()),
        float(summary_df["vaccination_rate"].max())
    )
)

healthcare_range = st.sidebar.slider(
    "Healthcare Access Score Range",
    float(summary_df["healthcare_access_score"].min()),
    float(summary_df["healthcare_access_score"].max()),
    (
        float(summary_df["healthcare_access_score"].min()),
        float(summary_df["healthcare_access_score"].max())
    )
)

# FILTER DATA

filtered_summary = summary_df[
    (summary_df["country"].isin(selected_countries)) &
    (summary_df["vaccination_rate"].between(vaccination_range[0], vaccination_range[1])) &
    (summary_df["healthcare_access_score"].between(healthcare_range[0], healthcare_range[1]))
]

filtered_daily = daily_df[daily_df["country"].isin(filtered_summary["country"])]


# KPI SECTION

st.subheader("Executive Overview")

col1, col2, col3, col4, col5, col6 = st.columns(6)

col1.metric("Total Confirmed", f"{int(filtered_summary['total_confirmed'].sum()):,}")
col2.metric("Total Deaths", f"{int(filtered_summary['total_deaths'].sum()):,}")
col3.metric("Total Recovered", f"{int(filtered_summary['total_recovered'].sum()):,}")
col4.metric("Active Cases", f"{int(filtered_summary['active_cases'].sum()):,}")
col5.metric("Avg Vaccination Rate", f"{filtered_summary['vaccination_rate'].mean():.2f}%")
col6.metric("Avg Healthcare Access", f"{filtered_summary['healthcare_access_score'].mean():.2f}")


# PAGE 1 CHARTS

st.markdown("---")
colA, colB = st.columns(2)

with colA:
    top_cases = filtered_summary.nlargest(10, "total_confirmed")
    fig_cases = px.bar(
        top_cases,
        x="country",
        y="total_confirmed",
        title="Top 10 Countries by Total Confirmed Cases"
    )
    st.plotly_chart(fig_cases, use_container_width=True)

with colB:
    top_deaths = filtered_summary.nlargest(10, "total_deaths")
    fig_deaths = px.bar(
        top_deaths,
        x="country",
        y="total_deaths",
        title="Top 10 Countries by Total Deaths"
    )
    st.plotly_chart(fig_deaths, use_container_width=True)

fig_scatter = px.scatter(
    filtered_summary,
    x="vaccination_rate",
    y="DeathRate",
    size="population",
    hover_name="country",
    title="Vaccination Rate vs Death Rate"
)
st.plotly_chart(fig_scatter, use_container_width=True)


# PAGE 2 - HEALTHCARE ANALYSIS

st.markdown("---")
st.subheader("Healthcare Capacity & Outcome Analysis")

colC, colD = st.columns(2)

with colC:
    fig_capacity = px.scatter(
        filtered_summary,
        x="hospital_capacity_index",
        y="RecoveryRate",
        size="population",
        hover_name="country",
        title="Hospital Capacity vs Recovery Rate"
    )
    st.plotly_chart(fig_capacity, use_container_width=True)

with colD:
    fig_spending = px.scatter(
        filtered_summary,
        x="public_health_spending_per_capita",
        y="DeathRate",
        size="population",
        hover_name="country",
        title="Public Health Spending vs Death Rate"
    )
    st.plotly_chart(fig_spending, use_container_width=True)

fig_active = px.bar(
    filtered_summary.sort_values("active_cases", ascending=False).head(10),
    x="country",
    y="active_cases",
    title="Top 10 Countries by Active Cases"
)
st.plotly_chart(fig_active, use_container_width=True)

st.dataframe(
    filtered_summary[[
        "country",
        "vaccination_rate",
        "hospital_capacity_index",
        "healthcare_access_score",
        "DeathRate",
        "RecoveryRate"
    ]].sort_values("DeathRate", ascending=False),
    use_container_width=True
)

# PAGE 3 - TIME SERIES

st.markdown("---")
st.subheader("Trend Analysis")

fig_cases_trend = px.line(
    filtered_daily,
    x="date",
    y="daily_new_cases",
    color="country",
    title="Daily New Cases Over Time"
)
st.plotly_chart(fig_cases_trend, use_container_width=True)

fig_deaths_trend = px.line(
    filtered_daily,
    x="date",
    y="daily_new_deaths",
    color="country",
    title="Daily New Deaths Over Time"
)
st.plotly_chart(fig_deaths_trend, use_container_width=True)

fig_active_trend = px.line(
    filtered_daily,
    x="date",
    y="active_cases",
    color="country",
    title="Active Cases Over Time"
)
st.plotly_chart(fig_active_trend, use_container_width=True)

st.markdown("---")
st.caption("Made by Ankit Nair, Built with Python, Streamlit, Pandas, and Plotly.")
