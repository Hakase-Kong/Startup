# startup.py

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

# =====================================================
# 페이지 설정
# =====================================================

st.set_page_config(
    page_title="스타트업 투자 위험신호 대시보드",
    page_icon="🚀",
    layout="wide"
)

# =====================================================
# 데이터 생성
# =====================================================

@st.cache_data
def generate_data():

    np.random.seed(42)

    industries = [
        "AI",
        "핀테크",
        "헬스케어",
        "바이오",
        "SaaS",
        "모빌리티",
        "로보틱스",
        "커머스",
        "에듀테크",
        "클린테크",
        "게임",
        "보안"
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

        revenue_growth = np.random.normal(25, 15)
        burn_rate = np.random.randint(30, 500)
        runway = np.random.randint(3, 36)

        founder_turnover = np.random.choice(
            [0, 1],
            p=[0.9, 0.1]
        )

        follow_on_delay = np.random.choice(
            [0, 1],
            p=[0.85, 0.15]
        )

        risk_score = (
            max(0, 100 - runway * 2)
            + burn_rate / 10
            + founder_turnover * 20
            + follow_on_delay * 15
            - revenue_growth * 0.5
        )

        risk_score = int(np.clip(risk_score, 0, 100))

        startups.append({
            "기업명": f"스타트업_{i}",
            "산업": np.random.choice(industries),
            "투자단계": np.random.choice(stages),
            "매출성장률": round(revenue_growth, 1),
            "소진율": burn_rate,
            "현금보유개월": runway,
            "창업자이탈": founder_turnover,
            "후속투자지연": follow_on_delay,
            "위험도": risk_score
        })

    startup_df = pd.DataFrame(startups)

    investments = []

    for i in range(3000):

        company = startup_df.sample(1).iloc[0]

        invest_date = (
            datetime(2021, 1, 1)
            + timedelta(days=np.random.randint(0, 1800))
        )

        investments.append({
            "기업명": company["기업명"],
            "산업": company["산업"],
            "투자단계": company["투자단계"],
            "투자금액": np.random.randint(1, 100) * 1000000,
            "투자일자": invest_date
        })

    invest_df = pd.DataFrame(investments)

    return startup_df, invest_df


startup_df, invest_df = generate_data()

# =====================================================
# 위험 원인 분석
# =====================================================

def get_risk_reason(row):

    reasons = []

    if row["현금보유개월"] < 6:
        reasons.append("현금 보유기간 부족")

    if row["창업자이탈"] == 1:
        reasons.append("창업자 이탈")

    if row["후속투자지연"] == 1:
        reasons.append("후속 투자 지연")

    if row["매출성장률"] < 10:
        reasons.append("매출 성장 둔화")

    return ", ".join(reasons)


startup_df["위험원인"] = startup_df.apply(
    get_risk_reason,
    axis=1
)

# =====================================================
# 추천 등급
# =====================================================

startup_df["추천점수"] = (
    100
    - startup_df["위험도"]
    + startup_df["매출성장률"]
)

def investment_opinion(score):

    if score >= 80:
        return "🟢 강력 추천"

    elif score >= 60:
        return "🔵 추천"

    elif score >= 40:
        return "🟡 관망"

    else:
        return "🔴 투자 보류"


startup_df["투자의견"] = startup_df["추천점수"].apply(
    investment_opinion
)

# =====================================================
# 사이드바
# =====================================================

st.sidebar.title("🔍 분석 조건")

industry_filter = st.sidebar.multiselect(
    "산업 선택",
    startup_df["산업"].unique(),
    default=list(startup_df["산업"].unique())
)

filtered = startup_df[
    startup_df["산업"].isin(industry_filter)
]

# =====================================================
# 헤더
# =====================================================

st.title("🚀 스타트업 투자 위험신호 대시보드")

st.markdown(
"""
스타트업 투자 트렌드와 위험 신호를 분석하여
투자 우선순위를 도출합니다.
"""
)

# =====================================================
# KPI
# =====================================================

st.subheader("📊 핵심 지표")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "분석 기업 수",
    len(filtered)
)

col2.metric(
    "평균 위험도",
    round(filtered["위험도"].mean(), 1)
)

col3.metric(
    "총 투자 건수",
    len(invest_df)
)

col4.metric(
    "고위험 기업 수",
    len(filtered[filtered["위험도"] >= 70])
)

# =====================================================
# 투자 트렌드
# =====================================================

st.subheader("📈 월별 투자 트렌드")

trend = invest_df.copy()

trend["월"] = (
    trend["투자일자"]
    .dt.to_period("M")
    .astype(str)
)

monthly = (
    trend.groupby("월")["투자금액"]
    .sum()
    .reset_index()
)

fig = px.line(
    monthly,
    x="월",
    y="투자금액",
    markers=True
)

st.plotly_chart(fig, use_container_width=True)

# =====================================================
# 산업별 투자 현황
# =====================================================

col1, col2 = st.columns(2)

with col1:

    st.subheader("🏭 산업별 투자 규모")

    industry_stats = (
        invest_df.groupby("산업")
        ["투자금액"]
        .sum()
        .reset_index()
    )

    fig2 = px.bar(
        industry_stats,
        x="산업",
        y="투자금액",
        color="산업"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

with col2:

    st.subheader("⚠ 산업별 평균 위험도")

    industry_risk = (
        filtered.groupby("산업")
        ["위험도"]
        .mean()
        .reset_index()
        .sort_values("위험도")
    )

    fig3 = px.bar(
        industry_risk,
        x="산업",
        y="위험도",
        color="위험도"
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

# =====================================================
# 위험도 분포
# =====================================================

st.subheader("📉 위험도 분포")

fig4 = px.histogram(
    filtered,
    x="위험도",
    nbins=20
)

st.plotly_chart(
    fig4,
    use_container_width=True
)

# =====================================================
# 위험 기업 TOP20
# =====================================================

st.subheader("🚨 고위험 기업 TOP 20")

top_risk = (
    filtered
    .sort_values("위험도", ascending=False)
    .head(20)
)

st.dataframe(
    top_risk[
        [
            "기업명",
            "산업",
            "투자단계",
            "위험도",
            "위험원인"
        ]
    ],
    use_container_width=True
)

# =====================================================
# 투자 추천 TOP10
# =====================================================

st.subheader("🤖 AI 투자 추천 TOP 10")

best = (
    filtered
    .sort_values(
        "추천점수",
        ascending=False
    )
    .head(10)
)

st.dataframe(
    best[
        [
            "기업명",
            "산업",
            "투자단계",
            "매출성장률",
            "위험도",
            "추천점수",
            "투자의견"
        ]
    ],
    use_container_width=True
)

# =====================================================
# 투자 버블 탐지
# =====================================================

st.subheader("🔥 투자 과열 산업")

bubble_df = (
    invest_df.groupby("산업")
    ["투자금액"]
    .sum()
    .reset_index()
)

bubble_df = bubble_df.merge(
    industry_risk,
    on="산업"
)

bubble_df["버블지수"] = (
    bubble_df["투자금액"] /
    bubble_df["투자금액"].max() * 100
    + bubble_df["위험도"]
)

bubble_df = bubble_df.sort_values(
    "버블지수",
    ascending=False
)

st.dataframe(
    bubble_df[
        [
            "산업",
            "투자금액",
            "위험도",
            "버블지수"
        ]
    ].head(5),
    use_container_width=True
)

# =====================================================
# 투자 인사이트
# =====================================================

st.subheader("📋 오늘의 투자 인사이트")

largest_industry = (
    industry_stats.sort_values(
        "투자금액",
        ascending=False
    )
    .iloc[0]["산업"]
)

most_risky = (
    industry_risk.sort_values(
        "위험도",
        ascending=False
    )
    .iloc[0]["산업"]
)

safe_industry = (
    industry_risk.sort_values(
        "위험도"
    )
    .iloc[0]["산업"]
)

high_risk_ratio = round(
    len(filtered[filtered["위험도"] >= 70])
    / len(filtered)
    * 100,
    1
)

st.success(
f"""
• 가장 많은 투자를 받은 산업은 **{largest_industry}** 입니다.

• 평균 위험도가 가장 높은 산업은 **{most_risky}** 입니다.

• 평균 위험도가 가장 낮은 산업은 **{safe_industry}** 입니다.

• 전체 기업 중 **{high_risk_ratio}%** 가 고위험군으로 분류됩니다.

• 투자 우선 검토 산업은 **{safe_industry}**, **{largest_industry}** 입니다.
"""
)
