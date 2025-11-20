import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ---- PAGE CONFIG ----
st.set_page_config(page_title="HR Skills Dashboard", layout="wide", page_icon="📊")

# ---- CUSTOM CSS for Dark Mode + Effects ----
st.markdown("""
    <style>
    body, .main, .sidebar-content {
        background: linear-gradient(135deg, #0f172a 0%, #232946 100%) !important;
        color: #fafcff !important;
        font-family: 'Inter', sans-serif !important;
    }
    .css-1v0mbdj, .css-1d391kg, .stApp {
        backdrop-filter: blur(14px);
        background: rgba(22, 24, 38, 0.7) !important;
        border-radius: 24px !important;
        box-shadow: 0 6px 32px rgba(44, 98, 224, 0.12), 0 1.5px 6px rgba(170, 54, 124, 0.06);
    }
    div[data-testid="metric"], .css-qbe2hs {
        background: rgba(52,55,85,0.44);
        border-radius: 18px !important;
    }
    .sidebar .sidebar-content {
        background: rgba(30,31,43,0.5) !important;
        border-radius: 18px;
        color: #e3eafc;
    }
    .stButton > button {
        background: linear-gradient(90deg,#6366f1,#9f42cd,#10b981,#f43f5e) !important;
        border-radius: 8px;
        color: #fff;
        font-weight: 700;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(24,30,54,0.7) !important;
        color: #f5f8fe !important;
    }
    </style>
""", unsafe_allow_html=True)

# ---- SIDEBAR FEATURE ----
st.sidebar.title("🔎 Filters & Upload")
uploaded_file = st.sidebar.file_uploader("📁 Upload Excel", type=["xlsx"])
category_filter = st.sidebar.selectbox("📦 Category", ["All", "IT", "Finance", "Sales", "HR", "Others"])
search_text = st.sidebar.text_input("🔎 Search Skills")
top_n = st.sidebar.slider("Show Top N Skills", min_value=5, max_value=25, value=8)

# ---- DATA LOADING ----
def load_data(file):
    return pd.read_excel(file)

if uploaded_file:
    df = load_data(uploaded_file)
else:
    # DEMO DATA
    np.random.seed(1)
    demo_skills = ['Python', 'SQL', 'Excel', 'Communication', 'Azure', 'Power BI', 'Java', 'Leadership', 'Cloud', 'Sales']
    demo_cats = ['IT', 'Finance', 'Sales', 'HR', 'IT', 'IT', 'IT', 'HR', 'IT', 'Sales']
    df = pd.DataFrame({
        'Skill': demo_skills,
        'Category': demo_cats,
        'Demand': np.random.randint(50, 200, len(demo_skills)),
        'Supply': np.random.randint(20, 160, len(demo_skills))
    })

# ---- DATA PREP ----
gap = df['Demand'] - df['Supply']
df['Gap'] = gap
df['Shortfall'] = df['Gap'].apply(lambda x: 'Shortage' if x > 0 else ('Surplus' if x < 0 else 'Balanced'))

if category_filter != "All":
    df = df[df['Category'] == category_filter]
if search_text:
    df = df[df['Skill'].str.contains(search_text, case=False)]

# ---- KPIs ----
total_skills = df['Skill'].nunique()
total_demand = df['Demand'].sum()
total_supply = df['Supply'].sum()
total_gap = df['Gap'].sum()

with st.container():
    st.markdown("<h1 style='text-align:center;font-weight:800;'>🚀 Workforce Analytics Dashboard</h1>", unsafe_allow_html=True)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Skills", total_skills)
    k2.metric("Total Demand", total_demand)
    k3.metric("Total Supply", total_supply)
    k4.metric("Demand-Supply Gap", total_gap, delta_color="inverse")

# ---- TABS ----
tab_overview, tab_topskills, tab_shortages, tab_categories, tab_trends = st.tabs([
    "Overview", "Top Skills", "Shortages", "Categories", "Trends"
])

with tab_overview:
    st.subheader("Main Comparison: Demand vs Supply")
    fig = px.bar(df, x="Skill", y=["Demand", "Supply"], barmode="group", color_discrete_map={'Demand':'#a78bfa', 'Supply':'#10b981'})
    fig.update_layout(template='plotly_dark')
    st.plotly_chart(fig, use_container_width=True)

with tab_topskills:
    st.subheader("🔥 Top In-Demand Skills")
    top_df = df.sort_values("Demand", ascending=False).head(top_n)
    for i, row in top_df.iterrows():
        st.info(f"{row.Skill}: {row.Demand} (Demand) | {row.Supply} (Supply)", icon="📦")

    fig = px.bar(top_df, x="Skill", y="Demand", color="Demand", color_continuous_scale="Magma")
    st.plotly_chart(fig, use_container_width=True)

with tab_shortages:
    st.subheader("🚨 Skills with Highest Shortage")
    shortage_df = df.sort_values("Gap", ascending=False).head(8)
    for idx, row in shortage_df.iterrows():
        color = "#f43f5e" if row['Gap'] > 0 else "#10b981"
        st.markdown(f"<div style='padding:12px;border-radius:14px;margin-bottom:6px;background:{color};color:#fff;font-weight:700;'>"
                    f"⚠️ {row.Skill} – Shortfall: {row.Gap} </div>",
                    unsafe_allow_html=True)

with tab_categories:
    st.subheader("📦 Category Distribution")
    donut_data = df.groupby("Category").agg({"Skill":"count"}).reset_index()
    fig1 = px.pie(donut_data, names="Category", values="Skill", hole=0.35, color_discrete_sequence=px.colors.sequential.Tealgrn)
    st.plotly_chart(fig1, use_container_width=True)
    fig2 = px.bar(df, x="Category", y="Demand", color="Category", barmode="group")
    st.plotly_chart(fig2, use_container_width=True)

with tab_trends:
    st.subheader("📈 Demand-Supply Trend Over Time")
    # Demo: Trend chart (replace with time-series in your real data)
    trend_dates = pd.date_range('2025-01-01', periods=len(df), freq='M')
    dfTrend = pd.DataFrame({
        "Date": trend_dates,
        "Gap %": np.clip(df["Gap"].values / (df["Demand"].values+1), -1, 1) * 100
    })
    fig = px.line(dfTrend, x="Date", y="Gap %", markers=True, line_shape='spline', color_discrete_sequence=['#6366f1'])
    st.plotly_chart(fig, use_container_width=True)

# ---- Responsive: Hide icons/text on very small screens ----
st.markdown("""
    <style>
    @media screen and (max-width: 800px) {
        .stTabs, .stMetric, .stPlotlyChart, .stButton { font-size:14px !important; }
        h1 { font-size:22px !important; }
    }
    </style>
""", unsafe_allow_html=True)

# ---- END OF DASHBOARD ----

