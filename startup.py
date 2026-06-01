# app.py

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Startup Investment Risk Dashboard",
    layout="wide"
)

# =====================================
# 가상 데이터 생성
# =====================================

@st.cache_data
def generate_data():

    np.random.seed(42)

    industries = [
        "AI","FinTech","Healthcare","BioTech",
        "SaaS","Mobility","Robotics","Commerce",
        "EdTech","CleanTech","Gaming","Security"
    ]

    stages = [
        "Seed",
        "Pre-A",
        "Series A",
        "Series B",
        "Series C",
        "Series D+"
    ]

    startups = []

    for i in range(500):

        revenue_growth = np.random.normal(25, 20)
        burn_rate = np.random.randint(30, 500)
        runway = np.random.randint(3, 36)

        founder_turnover = np.random.choice(
            [0,1],
            p=[0.9,0.1]
        )

        follow_on_delay = np.random.choice(
            [0,1],
            p=[0.85,0.15]
        )

        risk_score = (
            max(0, 100-runway*2)
            + burn_rate/10
            + founder_turnover*20
            + follow_on_delay*15
            - revenue_growth*0.5
        )

        risk_score = int(
            np.clip(risk_score,0,100)
        )

        startups.append({
            "startup_id":i,
            "startup_name":f"Startup_{i}",
            "industry":np.random.choice(industries),
            "stage":np.random.choice(stages),
            "revenue_growth":round(revenue_growth,1),
            "burn_rate":burn_rate,
            "runway_months":runway,
            "founder_turnover":founder_turnover,
            "follow_on_delay":follow_on_delay,
            "risk_score":risk_score
        })

    startups_df = pd.DataFrame(startups)

    investments = []

    for i in range(3000):

        company = startups_df.sample(1).iloc[0]

        invest_date = (
            datetime(2021,1,1)
            + timedelta(
                days=np.random.randint(0,2000)
            )
        )

        investments.append({
            "startup_name":company["startup_name"],
            "industry":company["industry"],
            "stage":company["stage"],
            "investment_amount":
                np.random.randint(1,100)*1000000,
            "investment_date":invest_date
        })

    invest_df = pd.DataFrame(investments)

    return startups_df, invest_df


startup_df, invest_df = generate_data()

# =====================================
# Sidebar
# =====================================

st.sidebar.title("Filters")

industry_filter = st.sidebar.multiselect(
    "Industry",
    startup_df["industry"].unique(),
    default=list(startup_df["industry"].unique())
)

filtered = startup_df[
    startup_df["industry"].isin(industry_filter)
]

# =====================================
# KPI
# =====================================

st.title("🚀 Startup Investment Risk Dashboard")

col1,col2,col3,col4 = st.columns(4)

col1.metric(
    "Startups",
    len(filtered)
)

col2.metric(
    "Avg Risk Score",
    round(filtered["risk_score"].mean(),1)
)

col3.metric(
    "Investment Events",
    len(invest_df)
)

col4.metric(
    "High Risk Firms",
    len(filtered[filtered["risk_score"]>=70])
)

# =====================================
# 투자 트렌드
# =====================================

st.subheader("📈 Investment Trend")

trend = invest_df.copy()

trend["month"] = trend[
    "investment_date"
].dt.to_period("M").astype(str)

monthly = (
    trend.groupby("month")
    ["investment_amount"]
    .sum()
    .reset_index()
)

fig = px.line(
    monthly,
    x="month",
    y="investment_amount",
    title="Monthly Investment Volume"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# =====================================
# 산업별 투자
# =====================================

st.subheader("🏭 Industry Analysis")

industry_stats = (
    invest_df.groupby("industry")
    ["investment_amount"]
    .sum()
    .reset_index()
)

fig2 = px.bar(
    industry_stats,
    x="industry",
    y="investment_amount",
    color="industry"
)

st.plotly_chart(
    fig2,
    use_container_width=True
)

# =====================================
# 위험도 분포
# =====================================

st.subheader("⚠️ Risk Score Distribution")

fig3 = px.histogram(
    filtered,
    x="risk_score",
    nbins=20
)

st.plotly_chart(
    fig3,
    use_container_width=True
)

# =====================================
# 위험기업 TOP20
# =====================================

st.subheader("🚨 High Risk Startups")

top_risk = (
    filtered
    .sort_values(
        "risk_score",
        ascending=False
    )
    .head(20)
)

st.dataframe(
    top_risk[
        [
            "startup_name",
            "industry",
            "stage",
            "risk_score",
            "runway_months",
            "revenue_growth"
        ]
    ]
)

# =====================================
# 투자 추천
# =====================================

st.subheader("🤖 AI Investment Recommendation")

recommend = filtered.copy()

recommend["recommendation_score"] = (
    100
    - recommend["risk_score"]
    + recommend["revenue_growth"]
)

best = (
    recommend
    .sort_values(
        "recommendation_score",
        ascending=False
    )
    .head(10)
)

st.dataframe(
    best[
        [
            "startup_name",
            "industry",
            "stage",
            "recommendation_score",
            "risk_score",
            "revenue_growth"
        ]
    ]
)