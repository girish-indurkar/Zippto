import json
import time
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from ai_agent import ask_ai_analyst

st.set_page_config(
    page_title="Zippto • Executive BI Dashboard",
    page_icon="🟣",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs"


@st.cache_data
def load_json(name: str):
    with open(DATA_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


dq = load_json("data_quality_summary.json")
q12 = load_json("12_questions.json")
ue = load_json("unit_economics.json")
exp = load_json("experiment_readout.json")
bonus = load_json("bonus_analyses.json")
weekly_df = pd.DataFrame(load_json("weekly_trends.json"))
stores_df = pd.DataFrame(load_json("store_breakdown.json"))

# ---------------------------------------------------------
# 1. Animated Delivery Rider Landing Preloader (First Load)
# ---------------------------------------------------------
if "preloader_done" not in st.session_state:
    st.session_state.preloader_done = False

if not st.session_state.preloader_done:
    placeholder = st.empty()
    with placeholder.container():
        st.markdown(
            """
            <style>
            .z-loader-wrap {
                position: fixed; inset: 0; z-index: 9999;
                background: linear-gradient(135deg, #2B004D 0%, #4A0080 55%, #3B0764 100%);
                display: flex; flex-direction: column; align-items: center; justify-content: center;
                color: white; font-family: system-ui, -apple-system, sans-serif;
            }
            .z-logo-box {
                width: 64px; height: 64px; border-radius: 16px; background: #fff; color: #4A0080;
                font-weight: 900; font-size: 36px; display: flex; align-items: center; justify-content: center;
                box-shadow: 0 10px 25px rgba(0,0,0,0.3); margin-bottom: 8px;
            }
            .z-brand { font-size: 28px; font-weight: 900; letter-spacing: -0.5px; margin-bottom: 20px; }
            .z-track {
                position: relative; width: 460px; max-width: 90vw; height: 130px;
                background: #19002E; border-radius: 16px; border: 1px solid rgba(255,255,255,0.15);
                overflow: hidden; box-shadow: 0 20px 40px rgba(0,0,0,0.4);
            }
            .z-road { position: absolute; bottom: 0; left: 0; right: 0; height: 26px; background: #10001F; }
            .z-dash {
                position: absolute; bottom: 12px; left: 0; right: 0; height: 2px;
                border-bottom: 2px dashed rgba(255, 50, 105, 0.65);
                animation: dashMove 0.4s linear infinite;
            }
            .z-rider {
                position: absolute; bottom: 16px; left: 0;
                animation: rideAcross 3.2s linear forwards, bounce 0.3s ease-in-out infinite;
            }
            @keyframes rideAcross { from { left: -15%; } to { left: 78%; } }
            @keyframes bounce { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-2px); } }
            @keyframes dashMove { from { transform: translateX(0); } to { transform: translateX(-40px); } }
            .z-bar-bg {
                width: 460px; max-width: 90vw; height: 6px; background: rgba(255,255,255,0.15);
                border-radius: 99px; margin-top: 18px; overflow: hidden;
            }
            .z-bar-fill {
                height: 100%; background: linear-gradient(90deg, #FF3269, #F472B6, #FFFFFF);
                animation: fillBar 3.2s linear forwards;
            }
            @keyframes fillBar { from { width: 0%; } to { width: 100%; } }
            </style>
            <div class="z-loader-wrap">
                <div class="z-logo-box">Z</div>
                <div class="z-brand">Zippto</div>
                <div class="z-track">
                    <div class="z-road"></div>
                    <div class="z-dash"></div>
                    <div class="z-rider">
                        <svg width="90" height="54" viewBox="0 0 98 60" fill="none">
                            <polygon points="78,29 98,17 98,41" fill="#FDE047" opacity="0.55"/>
                            <rect x="7" y="15" width="22" height="18" rx="4" fill="#FF3269" stroke="#FFFFFF" stroke-width="1.5"/>
                            <text x="14" y="28" fill="#FFFFFF" font-size="11" font-weight="900">Z</text>
                            <path d="M16 40 H66 L75 25 H62 L57 35 H25 Z" fill="#FFFFFF"/>
                            <circle cx="46" cy="11" r="6.5" fill="#FFFFFF"/>
                            <path d="M39 18 L51 19 L56 32 L38 32 Z" fill="#9333EA"/>
                            <circle cx="25" cy="45" r="8" fill="#1E1B4B" stroke="#E9D5FF" stroke-width="3"/>
                            <circle cx="66" cy="45" r="8" fill="#1E1B4B" stroke="#E9D5FF" stroke-width="3"/>
                        </svg>
                    </div>
                </div>
                <div class="z-bar-bg"><div class="z-bar-fill"></div></div>
                <div style="font-size:12px; color:#E9D5FF; margin-top:8px;">Loading dashboard...</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        time.sleep(3.3)
    placeholder.empty()
    st.session_state.preloader_done = True
    st.rerun()

# ---------------------------------------------------------
# 2. Top Header + Slicers (with Night Dark-Mode Toggle)
# ---------------------------------------------------------
col_brand, col_city, col_win, col_per = st.columns([2.2, 1.2, 1.2, 1.2])
with col_brand:
    st.markdown("## **Zippto** &nbsp; `Executive BI`")
with col_city:
    selected_city = st.selectbox("City", ["All", "Bengaluru", "Mumbai", "Gurugram", "Hyderabad"])
with col_win:
    selected_window = st.radio("Window", ["All", "Night", "Day"], horizontal=True)
with col_per:
    selected_period = st.radio("Period", ["8 Wks", "16 Wks"], horizontal=True)

# Clean Zepto Violet & White Theme (Always High-Contrast)
bg_color = "#F8F7FC"
card_bg = "#FFFFFF"
text_color = "#1E1B4B"
border_color = "#EDE9FE"

st.markdown(
    f"""
    <style>
    .stApp {{ background-color: {bg_color}; color: {text_color}; }}
    div[data-testid="stMetric"] {{
        background-color: {card_bg}; border: 1px solid {border_color};
        padding: 12px 16px; border-radius: 12px;
    }}
    div[data-testid="stMetricLabel"], div[data-testid="stMetricLabel"] * {{ color: #475569 !important; }}
    div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] * {{ color: #3C006B !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# Decision Banner
st.markdown(
    """
    <div style="background: linear-gradient(90deg, #3C006B, #5B21B6, #6D28D9); color: white;
                padding: 14px 20px; border-radius: 14px; margin-bottom: 14px;">
        <span style="background:#FF3269; padding:3px 8px; border-radius:6px; font-size:11px; font-weight:700; margin-right:10px;">DECISION</span>
        <strong>Keep Bengaluru & Mumbai (Trial)</strong> • Shut down <strong style="color:#FBCFE8;">Hyderabad & Gurugram</strong> • Stop <strong>Free Delivery</strong>
    </div>
    """,
    unsafe_allow_html=True,
)

# Filter Data
df_w = weekly_df.copy()
if selected_period == "8 Wks":
    df_w = df_w[df_w["is_since_launch"] == True]
if selected_city != "All":
    df_w = df_w[df_w["city"] == selected_city]
if selected_window != "All":
    df_w = df_w[df_w["window_type"] == selected_window]

orders = int(df_w["orders"].sum())
gmv = float(df_w["gmv"].sum())
net_gmv = float(df_w["net_gmv"].sum())
net_rev = float(df_w["net_revenue"].sum())
rider_cost = float(df_w["rider_cost"].sum())
pkg_cost = float(df_w["packaging_cost"].sum())
on_time = int(df_w["on_time_orders"].sum())

aov = gmv / orders if orders > 0 else 0
on_time_pct = (on_time / orders * 100) if orders > 0 else 0
cm_per_order = (net_rev - rider_cost - pkg_cost) / orders if orders > 0 else 0

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🗄️ Data & 12 Qs", "🧪 Unit Econ & Exp", "✨ Ask the Data"])

with tab1:
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("Delivered Orders", f"{orders:,}")
    k2.metric("Net GMV", f"₹{net_gmv/1e7:.2f} Cr")
    k3.metric("Avg Order Value", f"₹{aov:.0f}")
    k4.metric("CM / Order (Pre-Store)", f"₹{cm_per_order:.1f}")
    k5.metric("On-Time %", f"{on_time_pct:.1f}%")
    repeat_rate = q12["questions"][7]["result"]["night_repeat_rate_pct"]
    k6.metric("Night Repeat Rate", f"{repeat_rate}%")

    c1, c2, c3 = st.columns(3)
    with c1:
        wk_grp = df_w.groupby(["week_start", "window_type"], as_index=False)["orders"].sum()
        fig1 = px.bar(
            wk_grp, x="week_start", y="orders", color="window_type",
            title="Weekly Orders: Night vs. Day",
            color_discrete_map={"Night": "#6D28D9", "Day": "#DDD6FE"},
        )
        fig1.update_layout(
            template="plotly_white",
            height=300, margin=dict(l=10, r=10, t=35, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=text_color), title_font=dict(color=text_color),
        )
        st.plotly_chart(fig1, use_container_width=True)

    with c2:
        city_df = pd.DataFrame(ue["night_by_city"])
        colors = ["#10B981" if v >= 0 else "#FF3269" for v in city_df["cm_per_order_excl_refunds"]]
        fig2 = go.Figure(go.Bar(
            x=city_df["cm_per_order_excl_refunds"], y=city_df["city"], orientation="h",
            marker_color=colors
        ))
        fig2.update_layout(
            template="plotly_white",
            title="Night CM / Order by City (₹)", height=300, margin=dict(l=10, r=10, t=35, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=text_color), title_font=dict(color=text_color),
        )
        st.plotly_chart(fig2, use_container_width=True)

    with c3:
        df_s = stores_df.copy()
        if selected_city != "All":
            df_s = df_s[df_s["city"] == selected_city]
        if selected_window != "All":
            df_s = df_s[df_s["window_type"] == selected_window]
        st.markdown("**Store Drill-Down**")
        st.dataframe(df_s[["store_id", "window_type", "orders", "on_time_pct"]].head(20), height=260, use_container_width=True)

with tab2:
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Raw Rows", f"{dq['raw_rows']:,}")
    d2.metric("UTC Converted", f"{dq['utc_legacy_pos_rows_converted']:,}")
    d3.metric("Duplicates Removed", f"{dq['duplicates_removed']:,}")
    d4.metric("Final Delivered", f"{dq['final_delivered_orders']:,}")

    for q in q12["questions"]:
        with st.expander(f"{q['id']} — SQL & Answer", expanded=False):
            st.code(q["sql"], language="sql")
            st.json(q["result"])

with tab3:
    hr_df = pd.DataFrame(ue["by_hour"])
    fig_hr = px.bar(hr_df, x="hour_ist", y="cm_before_store_cost", color="window_type",
                    title="Pre-Store Contribution Margin by IST Hour (₹)",
                    color_discrete_map={"Night": "#6D28D9", "Day": "#C4B5FD"})
    st.plotly_chart(fig_hr, use_container_width=True)

    nov_df = pd.DataFrame(exp["novelty_weekly"])
    fig_nov = px.line(nov_df, x="launch_week", y="lift_pct", markers=True,
                      title="Experiment Novelty Effect: Weekly Lift % (Free Delivery vs. Control)")
    fig_nov.update_traces(line_color="#FF3269")
    st.plotly_chart(fig_nov, use_container_width=True)

with tab4:
    st.subheader("Ask the Data (AI SQL Analyst)")
    provider = st.selectbox("LLM Provider", ["Google Gemini", "OpenAI", "xAI Grok", "Groq"])
    api_key = st.text_input("Enter API Key (kept in session only)", type="password")
    question = st.text_input("Ask a question", placeholder="e.g., Which city has the worst night contribution margin?")

    if st.button("Ask AI") and question:
        if not api_key:
            st.warning("Please enter an API key above.")
        else:
            try:
                res = ask_ai_analyst(
                    question=question,
                    provider=provider,
                    api_key=api_key,
                    context={"dq": dq, "ue": ue["night_by_city"], "exp": exp["itt_metrics"]},
                )
                st.write(res.get("answer", ""))
                if res.get("sql"):
                    st.code(res["sql"], language="sql")
                if res.get("tableData"):
                    st.dataframe(pd.DataFrame(res["tableData"]), use_container_width=True)
            except Exception as e:
                st.error(f"API Error: {e}")
