import base64
import json
import random
from pathlib import Path
import numpy as np, pandas as pd, plotly.express as px, streamlit as st
from ai_agent import ask_ai_analyst, list_models

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Zippto Night Owl", layout="wide", initial_sidebar_state="auto")
BANDS = ["00-04 night", "06-12", "12-17", "17-22", "22-24"]
COLORS = {"Night": "#4C1D95", "Day": "#C4B5FD"}

def js(name):
    return json.loads((ROOT / "outputs" / name).read_text(encoding="utf-8"))

@st.cache_data
def load():
    d = pd.read_parquet(ROOT / "outputs/delivered_orders.parquet")
    for c in ["gmv", "net_gmv", "net_revenue", "rider_cost_per_order", "packaging_cost", "refunded_gmv"]:
        d[c] = d[c].astype(float)
    e = pd.read_csv(ROOT / "data/experiment_assignment.csv")[["customer_id", "experiment_group"]]
    s = pd.read_csv(ROOT / "data/stores.csv")
    d = d.merge(e, on="customer_id", how="left")
    d["week"] = pd.to_datetime(d.order_week_ist).dt.strftime("%Y-%m-%d")
    d["band"] = pd.cut(d.hour_ist, [-1, 3, 11, 16, 21, 23], labels=BANDS).astype(str)
    # Night store cost: each city-week's cost is shared by that city-week's night orders.
    night = d.is_since_launch & (d.window_type == "Night")
    weekly = s[s.night_enabled].city.value_counts() * 7 * 2300
    n = d[night].groupby(["city", "week"]).order_id.transform("size")
    d["store_cost"] = 0.0
    d.loc[night, "store_cost"] = d.loc[night, "city"].map(weekly) / n
    d["cm"] = d.net_revenue - d.rider_cost_per_order - d.packaging_cost - d.store_cost
    return d


RIDER = """<svg width="96" height="58" viewBox="0 0 98 60" aria-hidden="true">
<polygon points="78,29 98,17 98,41" fill="#FDE047" opacity="0.55"/>
<rect x="7" y="15" width="22" height="18" rx="4" fill="#FF3269" stroke="#fff" stroke-width="1.5"/>
<path d="M16 40H66L75 25H62L57 35H25Z" fill="#fff"/><circle cx="46" cy="11" r="6.5" fill="#fff"/>
<path d="M39 18L51 19L56 32L38 32Z" fill="#A855F7"/>
<g fill="#1E1B4B" stroke="#E9D5FF" stroke-width="3"><circle cx="25" cy="45" r="8"/><circle cx="66" cy="45" r="8"/></g></svg>"""
RIDER = RIDER.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ')
RIDER = f'<img alt="Delivery rider" width="96" src="data:image/svg+xml;base64,{base64.b64encode(RIDER.encode()).decode()}">'

CSS = """<style>
.block-container{padding-top:2.6rem;padding-bottom:1.5rem;max-width:1500px}
[data-testid="stHeader"]{background:transparent !important;height:2.4rem}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid #E4DEF5}
.hero{background:#2E0854;color:#fff;border-radius:14px;padding:16px 22px;display:flex;justify-content:space-between;align-items:center;overflow:hidden}
.hero h1{font-size:26px;margin:0;color:#fff;padding:0}.hero p{margin:6px 0 0;color:#FFFFFF;font-size:15px;font-weight:700;line-height:1.4}
.badge{display:inline-block;background:#FF3269;color:#fff;font-size:11px;font-weight:800;letter-spacing:0.06em;padding:2px 8px;border-radius:6px;margin-right:8px;vertical-align:middle}
.ride{animation:bob .5s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-3px)}}
[data-testid="stMetric"]{background:#fff;border-radius:12px;border:1px solid #E4DEF5;border-top:4px solid #6D28D9}
[data-testid="stVerticalBlockBorderWrapper"]{background:#fff}
.splash{position:fixed;inset:0;z-index:999999;background:#2E0854;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;animation:gone .5s 2.8s forwards}
.road{width:min(520px,90vw);height:90px;position:relative;border-bottom:4px dashed #FF3269}
.road div{position:absolute;bottom:2px;animation:go 2.8s linear forwards}
@keyframes go{from{left:0}to{left:calc(100% - 96px)}}
@keyframes gone{to{opacity:0;visibility:hidden}}
/* Mobile & tablet responsiveness */
[data-testid="stHorizontalBlock"],[data-testid="column"],[data-testid="stVerticalBlockBorderWrapper"]{min-width:0}
.stPlotlyChart,.stDataFrame{max-width:100%;overflow-x:auto}
@media (max-width:768px){
  .block-container{padding:1rem 0.75rem 1.5rem !important}
  .hero{flex-direction:column;align-items:flex-start;gap:10px;padding:14px 16px;border-radius:12px}
  .hero h1{font-size:21px;line-height:1.2}
  .hero p{font-size:13px;line-height:1.4}
  .ride{align-self:flex-end}
  .ride img{width:72px;height:auto}
  [data-testid="stMetric"]{padding:10px 12px}
  [data-testid="stMetricValue"]{font-size:1.35rem !important}
  [data-testid="stMetricLabel"]{font-size:0.8rem !important}
  button,[data-testid="stDownloadButton"] button{min-height:42px}
  .stPlotlyChart{overflow-x:auto;-webkit-overflow-scrolling:touch}
}
@media (max-width:480px){
  .block-container{padding:2.6rem 0.5rem 1.25rem !important}
  .hero h1{font-size:19px}
  .hero p{font-size:12px}
  .ride img{width:60px}
  .road{height:76px}
  [data-testid="stMetricValue"]{font-size:1.2rem !important}
}
@media (prefers-reduced-motion:reduce){.ride,.road div{animation:none}.splash{animation-delay:0s}}
</style>"""

def night_css():
    rnd = random.Random(7)
    def stars(n): return ",".join(f"{rnd.randint(0, 100)}vw {rnd.randint(0, 100)}vh #fff" for _ in range(n))
    return f"""<style>
.stApp{{background:#0F071A}}
[data-testid="stHeader"]{{background:transparent !important}}
.stApp::before,.stApp::after{{content:"";position:fixed;left:0;top:0;width:2px;height:2px;border-radius:50%;pointer-events:none;z-index:0;box-shadow:{stars(90)};animation:tw 3s ease-in-out infinite alternate}}
.stApp::after{{width:3px;height:3px;box-shadow:{stars(30)};animation-delay:1.5s}}
@keyframes tw{{from{{opacity:.25}}to{{opacity:.9}}}}
.stApp h1,.stApp h2,.stApp h3,.stApp [data-testid="stMarkdownContainer"] p,.stApp [data-testid="stMarkdownContainer"] li,.stApp label,.stApp [data-testid="stCaptionContainer"] p{{color:#EDE9FE}}
.stApp button{{background:#24144A !important;border-color:#6D4BC4 !important}}
.stApp button p{{color:#F5F3FF !important}}
.stApp [data-baseweb="select"] div,.stApp [data-baseweb="select"] input,.stApp input,[data-testid="stMultiSelect"] div,[data-testid="stSelectbox"] div{{background-color:#24144A !important;color:#F5F3FF !important;border-color:#4C2F8F !important}}
.stApp button[data-testid$="Active"]{{background:#7C3AED !important}}
[data-testid="stMetricChart"]{{filter:invert(1) sepia(1) saturate(6) hue-rotate(5deg) brightness(1.5);mix-blend-mode:lighten}}
.stApp [data-testid="stCaptionContainer"] p{{color:#DDD6FE !important;opacity:1}}
.stApp input::placeholder,.stApp [data-baseweb="select"] *{{color:#F5F3FF !important;-webkit-text-fill-color:#F5F3FF}}
[data-testid="stMetricValue"] *{{font-weight:700;color:#FFFFFF !important}}
[data-testid="stSidebar"]{{background:#1A0E2E;border-color:#3B2463}}
[data-testid="stMetric"]{{background:#1A0E2E;border-color:#3B2463;border-top-color:#C4B5FD}}
[data-testid="stMetric"] *{{color:#F5F3FF}}
[data-testid="stVerticalBlockBorderWrapper"]{{background:#1A0E2E;border-color:#3B2463}}
[data-testid="stExpander"],[data-testid="stExpander"] summary{{background:#1A0E2E}}
@media (prefers-reduced-motion:reduce){{.stApp::before,.stApp::after{{animation:none}}}}
</style>"""

def style(fig, h=300):
    fig.update_layout(height=h, margin=dict(l=56, r=24, t=48, b=36), paper_bgcolor="white", plot_bgcolor="white",
                      legend=dict(orientation="h", y=-0.22, x=0, title=""), font=dict(color="#1E1B4B"))
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    if st.session_state.get("window") == "Night":
        fig.update_layout(paper_bgcolor="#170C33", plot_bgcolor="#170C33", font=dict(color="#FFFFFF", size=14),
                          title_font=dict(color="#FFFFFF", size=17), legend_font_color="#FFFFFF",
                          colorway=["#22D3EE", "#FBBF24", "#F472B6", "#4ADE80"])
        fig.update_xaxes(gridcolor="#4C3A7A", tickfont_color="#FFFFFF", title_font_color="#FFFFFF")
        fig.update_yaxes(gridcolor="#4C3A7A", tickfont_color="#FFFFFF", title_font_color="#FFFFFF")
        bright = {"Night": "#FBBF24", "Day": "#22D3EE", "Bengaluru": "#22D3EE", "Gurugram": "#FBBF24",
                  "Hyderabad": "#F472B6", "Mumbai": "#4ADE80"}
        for n, t in enumerate(fig.data):
            if t.type == "pie":
                t.update(marker_colors=[bright.get(x, "#22D3EE") for x in t.labels], textfont_color="#10052B")
            elif t.type in ("bar", "scatter", "histogram"):
                color = bright.get(t.name, ["#22D3EE", "#FBBF24", "#F472B6"][n % 3])
                t.update(marker_color=color)
                if t.type == "scatter":
                    t.update(line_color=color, line_width=3)
    return fig

def chart(fig, h=300, key=None):
    with st.container(border=True):
        return st.plotly_chart(style(fig, h), width="stretch", key=key, theme=None)

d = load()
st.html(CSS)
if "splash" not in st.session_state:
    st.session_state.splash = True
    st.html(f'<div class="splash"><h2 style="color:#fff">Zippto Night Owl</h2><div class="road"><div>{RIDER}</div></div><p>Your dashboard is on the way</p></div>')
st.html(f'<div class="hero"><div><h1>Zippto Night Owl</h1>'
        f'<p><span class="badge">DECISION</span>End free delivery, stop night deliveries in Gurugram and Hyderabad, '
        f'and keep Bengaluru and Mumbai on a target-based trial.</p></div><div class="ride">{RIDER}</div></div>')

PAGES = ["Overview", "Night vs Day", "Drill-down", "Unit economics", "Customers", "Experiment", "Forecast and day orders",
         "12 questions", "Data quality", "CFO memo", "Documents", "Ask the data"]
with st.sidebar:
    page = st.radio("Pages", PAGES, key="page")
    st.header("Slicers")
    period = st.radio("Period", ["Since launch", "All 16 weeks"])
    city = st.pills("City", sorted(d.city.unique()), selection_mode="multi")
    window = st.segmented_control("Window (Night turns on dark mode)", ["Night", "Day"], key="window")
    band = st.multiselect("Hour band (IST)", BANDS)
    week = st.multiselect("Week starting", sorted(d.week.unique()))
    group = st.pills("Experiment group", ["control", "free_delivery"], selection_mode="multi")
    refunds = st.toggle("Deduct refunds from margin")

if window == "Night":
    st.html(night_css())

f = d[d.is_since_launch] if period == "Since launch" else d
for col, sel in [("city", city), ("band", band), ("week", week), ("experiment_group", group)]:
    if sel:
        f = f[f[col].isin(sel)]
if window:
    f = f[f.window_type == window]
if f.empty:
    st.warning("No orders match these slicers. Remove one.")
    st.stop()
f = f.assign(margin=f.cm - (f.refunded_gmv if refunds else 0))

def summary(x, by):
    g = x.groupby(by, observed=True).agg(orders=("order_id", "size"), gmv=("gmv", "sum"), aov=("gmv", "mean"),
                                         cm_per_order=("margin", "mean"), on_time=("is_on_time", "mean"))
    g["on_time"] *= 100
    return g.round(2).reset_index()

def repeat(x):
    c = x[x.window_type == "Night"].customer_id.value_counts()
    return f"{100 * (c >= 2).mean():.1f}%" if len(c) else "None"

night = f[f.window_type == "Night"]
wk = f.groupby("week").agg(orders=("order_id", "size"), gmv=("gmv", "sum"), aov=("gmv", "mean"),
                           cm=("margin", "mean"), ot=("is_on_time", "mean")).sort_index()

def kpi(col, label, value, series=None):
    value = value.replace("₹-", "−₹")
    spark = series.tolist() if series is not None and len(series) > 1 else None
    col.metric(label, value, border=True, chart_data=spark, chart_type="area")

if page in ("Overview", "Night vs Day", "Drill-down"):
    a = st.columns(4)
    kpi(a[0], "Delivered orders", f"{len(f):,}", wk.orders)
    kpi(a[1], "GMV", f"₹{f.gmv.sum() / 1e7:.2f} Cr", wk.gmv)
    kpi(a[2], "Average order value", f"₹{f.gmv.mean():.0f}", wk.aov)
    kpi(a[3], "On-time", f"{100 * f.is_on_time.mean():.1f}%", wk.ot * 100)
    b = st.columns(4)
    kpi(b[0], "CM per order", f"₹{f.margin.mean():.2f}", wk.cm)
    kpi(b[1], "Night CM per order", f"₹{night.margin.mean():.2f}" if len(night) else "No nights",
        night.groupby("week").margin.mean() if len(night) else None)
    kpi(b[2], "Total night CM", f"₹{night.margin.sum() / 1e5:.2f} L",
        night.groupby("week").margin.sum() if len(night) else None)
    kpi(b[3], "Night repeat rate", repeat(f))
    st.caption("Margin is after night store cost (₹2,300 per store per night). Small charts show the weekly trend.")
if group:
    st.warning("Store cost is shared using all users' night orders, so one group's margin is not what the business "
               "would earn if every user were in that group.")


if page == "Overview":
    w = summary(f, ["week", "window_type"])
    l, r = st.columns([3, 2])
    with l:
        chart(px.bar(w, x="week", y="orders", color="window_type", color_discrete_map=COLORS, title="Orders by week"))
    with r:
        share = summary(f, "window_type")
        chart(px.pie(share, names="window_type", values="orders", hole=.65, color="window_type", color_discrete_map=COLORS, title="Night and day share"))
    l, r = st.columns(2)
    with l:
        c = summary(f, ["city", "window_type"]).sort_values("cm_per_order")
        c["label"] = c["cm_per_order"].map(lambda v: f"₹{v:+.0f}".replace("₹-", "−₹"))
        lo, hi = float(c["cm_per_order"].min()), float(c["cm_per_order"].max())
        pad = max(14.0, (hi - lo) * 0.22)
        fig_cm = px.bar(
            c, y="city", x="cm_per_order", color="window_type", barmode="group",
            orientation="h", color_discrete_map=COLORS,
            title="CM per order by city (₹)", text="label",
            category_orders={"city": c.groupby("city")["cm_per_order"].mean().sort_values().index.tolist()},
        )
        fig_cm.update_traces(textposition="outside", cliponaxis=False)
        fig_cm.update_xaxes(range=[min(lo, 0) - pad, max(hi, 0) + pad], title="₹ per order",
                            zeroline=True, zerolinewidth=1.5, zerolinecolor="#94A3B8")
        fig_cm.update_yaxes(title="", tickfont=dict(size=13))
        chart(fig_cm, h=340)
    with r:
        chart(px.line(w, x="week", y="cm_per_order", color="window_type", markers=True, color_discrete_map=COLORS, title="CM per order by week (₹)"))
    heat = f.pivot_table(index="city", columns="band", values="margin", aggfunc="mean")
    heat = heat[[x for x in BANDS if x in heat.columns]].round(1)
    # Sort cities by overall margin so the chart reads cleanly top-to-bottom.
    heat = heat.loc[heat.mean(axis=1).sort_values(ascending=False).index]
    fig_heat = px.imshow(
        heat,
        text_auto=".1f",
        color_continuous_scale="RdYlGn",
        color_continuous_midpoint=0,
        aspect="auto",
        title="CM per order by city and hour band (₹)",
        labels=dict(x="Hour band (IST)", y="", color="₹ / order"),
    )
    fig_heat.update_traces(xgap=3, ygap=3, textfont=dict(size=13), hovertemplate="%{y} | %{x}<br>CM: ₹%{z:.1f}<extra></extra>")
    fig_heat.update_xaxes(type="category", side="bottom", tickfont=dict(size=12))
    fig_heat.update_yaxes(type="category", tickfont=dict(size=13))
    chart(fig_heat, h=340)
if page == "Drill-down":
    st.session_state.setdefault("path", [])
    path = st.session_state.path
    # Drop a drill level that the slicers have filtered out.
    if path and path[0] not in set(f.city):
        path.clear()
    if len(path) > 1 and path[1] not in set(f.store_id):
        del path[1:]
    nav = st.columns([1, 1, 6])
    if nav[0].button("Back", disabled=not path):
        path.pop(); st.rerun()
    if nav[1].button("All cities", disabled=not path):
        path.clear(); st.rerun()
    nav[2].markdown(" / ".join(["**All cities**"] + [f"**{x}**" for x in path]))
    sub = f
    if path: sub = sub[sub.city == path[0]]
    if len(path) > 1: sub = sub[sub.store_id == path[1]]
    level = ["city", "store_id", "week"][len(path)]
    measure = st.segmented_control("Measure", ["orders", "cm_per_order", "aov", "on_time"], default="orders") or "orders"
    table = summary(sub, level)
    st.caption("Click a bar to open it." if level != "week" else "Lowest level: weeks for this store.")
    fig = px.bar(table, x=level, y=measure, text_auto=".3s", color_discrete_sequence=["#6D28D9"])
    with st.container(border=True):
        event = st.plotly_chart(style(fig, 360), width="stretch", key=f"drill{len(path)}{''.join(path)}{measure}",
                                on_select="rerun", selection_mode="points", theme=None)
    points = event["selection"]["points"] if event else []
    if points and level != "week":
        path.append(points[0]["x"]); st.rerun()
    if level != "week":
        pick = st.selectbox("Or choose from a list", table[level], index=None, key=f"pick{''.join(path)}")
        if pick:
            path.append(pick); st.rerun()
    st.dataframe(table, hide_index=True, width="stretch")
if page == "Experiment":
    x = js("extra_analysis.json")
    st.caption("Full experiment, all users. Slicers do not apply here.")
    lift = pd.DataFrame(x["weekly_lift"])
    chart(px.line(lift, x="Week", y=["Lift %", "CI low %", "CI high %"], markers=True, title="Weekly lift in night orders"))
    st.dataframe(pd.DataFrame(x["experiment"]).astype(str), hide_index=True, width="stretch")
if page == "12 questions":
    Q_TEXT = {
        "Q1": "How many delivered orders are there after cleaning (all 16 weeks)?",
        "Q2": "Net GMV (GMV minus refunds) by city since launch, ranked.",
        "Q3": "Share of orders since launch that are night orders (%).",
        "Q4": "Average order value (GMV) of night and of day orders since launch.",
        "Q5": "On-time % (delivered within the promised minutes) for night and day orders since launch.",
        "Q6": "Contribution margin per order for night and day orders since launch (net revenue after discounts, minus rider, packaging and night store cost, including store-nights with no orders).",
        "Q7": "Which city has the most negative contribution margin per night order?",
        "Q8": "Night repeat rate: of customers with a night order since launch, what % placed 2 or more?",
        "Q9": "Refund rate (refunded GMV as % of GMV) for night and day orders since launch.",
        "Q10": "How many duplicate order rows did you remove?",
        "Q11": "How many raw rows have timestamps in UTC?",
        "Q12": "Experiment: night orders per assigned user in the free-delivery and control groups since launch, and the % lift.",
    }
    for q in js("12_questions.json")["questions"]:
        q_text = Q_TEXT.get(q["id"], "")
        title = f"{q['id']}: {q_text}" if q_text else q["id"]
        with st.expander(title):
            if q_text:
                st.markdown(f"**Question:** {q_text}")
            st.markdown("**SQL Query:**")
            st.code(q["sql"], language="sql")
            st.markdown("**Answer:**")
            st.json(q["result"])
if page == "CFO memo":
    st.markdown((ROOT / "docs/CFO_MEMO.md").read_text(encoding="utf-8"))
if page == "Data quality":
    q = js("data_quality_summary.json")
    c = st.columns(4)
    for col, label, k in zip(c, ["Raw rows", "UTC rows converted", "Duplicates removed", "Delivered orders"],
                             ["raw_rows", "utc_legacy_pos_rows_converted", "duplicates_removed", "final_delivered_orders"]):
        col.metric(label, f"{q[k]:,}", border=True)
    report = (ROOT / "docs/REPORT.md").read_text(encoding="utf-8")
    st.markdown(report[report.index("## M1."):report.index("## M2.")])
if page == "Unit economics":
    h = summary(f, ["hour_ist", "window_type"])
    chart(px.bar(h, x="hour_ist", y="cm_per_order", color="window_type", color_discrete_map=COLORS, title="CM per order by IST hour (₹)"), 360)
    st.subheader("Margin build-up per order (₹)")
    g = f.assign(refunds=f.refunded_gmv).groupby("window_type")[["gmv", "net_revenue", "rider_cost_per_order", "packaging_cost", "store_cost", "refunds", "margin"]].mean()
    st.dataframe(g.round(2).T, width="stretch")
    st.subheader("Break-even orders per store-night (all users, since launch)")
    st.dataframe(pd.DataFrame(js("extra_analysis.json")["breakeven"]), hide_index=True, width="stretch")
if page == "Forecast and day orders":
    st.subheader("Night orders per week, weeks 9 to 12")
    st.dataframe(pd.DataFrame(js("extra_analysis.json")["forecast"]), hide_index=True, width="stretch")
    report = (ROOT / "docs/REPORT.md").read_text(encoding="utf-8")
    st.markdown(report[report.index("## Bonus"):])
if page == "Ask the data":
    c1, c2 = st.columns(2)
    provider = c1.selectbox("Provider", ["Google Gemini", "OpenAI", "xAI Grok", "Groq"])
    key = c2.text_input("API key (kept in this session only)", type="password")
    history = st.session_state.setdefault("chat", [])
    model = None
    if key:
        key = key.strip()
        prefix = {"Google Gemini": "AI", "OpenAI": "sk-", "xAI Grok": "xai-", "Groq": "gsk_"}[provider]
        if not key.startswith(prefix):
            st.warning(f"This does not look like a {provider} key. Check the provider.")
        try:
            saved = st.session_state.get("models")
            if not saved or saved[0] != (provider, key):
                saved = st.session_state.models = ((provider, key), list_models(provider, key))
            model = st.selectbox("Model", saved[1])
        except Exception as err:
            st.error(f"Could not load models. {err}")
    ideas = ["Night orders by city since launch", "On-time % by hour", "Top 5 stores by refunded GMV"]
    pick = st.pills("Try one", ideas)
    typed = st.chat_input("Ask about the orders")
    question = typed or (pick if pick != st.session_state.get("last_pick") else None)
    st.session_state.last_pick = pick
    if question:
        if not key or not model:
            st.warning("Enter a working API key first.")
        else:
            try:
                with st.spinner("Running the query"):
                    res = ask_ai_analyst(question, provider, key, {"night_by_city": js("unit_economics.json")["night_by_city"]}, model)
                history.append((question, res))
            except Exception as err:
                st.error(f"The request failed. {err}")
    for n, (asked, res) in enumerate(history):
        st.chat_message("user").write(asked)
        with st.chat_message("assistant"):
            if res.get("sql_error"):
                st.error(f"The query failed: {res['sql_error']}")
            else:
                st.dataframe(pd.DataFrame(res["tableData"]), hide_index=True, key=f"r{n}")
            st.code(res.get("sql", ""), language="sql")
if page == "Night vs Day":
    both = summary(f, "window_type")
    cols = st.columns(2)
    titles = [("orders", "Orders"), ("aov", "Average order value (₹)"), ("cm_per_order", "CM per order (₹)"), ("on_time", "On-time %")]
    for i, (m, title) in enumerate(titles):
        with cols[i % 2]:
            chart(px.bar(both, x="window_type", y=m, color="window_type", color_discrete_map=COLORS, title=title, text_auto=".3s"), key=f"nd{m}")
    chart(px.bar(summary(f, ["hour_ist", "window_type"]), x="hour_ist", y="orders", color="window_type",
                 color_discrete_map=COLORS, title="Orders by IST hour"), key="ndhour")
if page == "Customers":
    n = night.groupby(["city", "customer_id"]).size().rename("night_orders").reset_index()
    if n.empty:
        st.info("No night orders in this selection.")
    else:
        rate = n.groupby("city").night_orders.apply(lambda x: round(100 * (x >= 2).mean(), 1)).rename("repeat_pct").reset_index()
        l, r = st.columns(2)
        with l:
            chart(px.bar(rate, x="city", y="repeat_pct", title="Night repeat rate by city (%)", text_auto=True), key="rep")
        with r:
            chart(px.histogram(n, x="night_orders", title="Night orders per customer"), key="hist")
    st.subheader("Do night users order more in the day? (full data, observational)")
    st.dataframe(pd.DataFrame(js("bonus_analyses.json")["halo_effect"]["cohorts"]), hide_index=True, width="stretch")
if page == "Documents":
    docs = [("CFO memo (PDF)", "docs/CFO_MEMO.pdf"), ("Full report (PDF)", "docs/REPORT.pdf"),
            ("CFO memo (Markdown)", "docs/CFO_MEMO.md"), ("Full report (Markdown)", "docs/REPORT.md"),
            ("12 questions with SQL", "outputs/12_questions.md"), ("Data quality summary", "outputs/data_quality_summary.json"),
            ("Cleaning pipeline", "pipeline/clean_and_analyze.py")]
    cols = st.columns(2)
    for i, (label, file) in enumerate(docs):
        if (ROOT / file).exists():
            cols[i % 2].download_button(label, (ROOT / file).read_bytes(), Path(file).name, key=file, width="stretch")
        else:
            cols[i % 2].warning(f"{label}: file missing at {file}")
    st.download_button("Current selection by week and city (CSV)",
                       summary(f, ["week", "city", "window_type"]).to_csv(index=False), "selection.csv", "text/csv")
