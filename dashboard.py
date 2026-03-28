import os
import base64
from datetime import datetime, timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_autorefresh import st_autorefresh

# ==============================
# 1) PAGE CONFIG
# ==============================
st.set_page_config(
    page_title="ZeroDefect | AI Analytics",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================
# 2) CUSTOM CSS - DARK BLUE PROFESSIONAL THEME
# ==============================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ─── BASE ─── */
    html, body, .stApp {
        background: #080e1a !important;
        color: #e2e8f0 !important;
        font-family: 'Space Grotesk', sans-serif !important;
    }

    /* ─── SIDEBAR ─── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b1322 0%, #080e1a 100%) !important;
        border-right: 1px solid rgba(56,139,253,0.15) !important;
    }

    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p {
        color: #94b4d4 !important;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #c8daf4 !important;
    }

    /* ─── HIDE DEFAULT HEADER ─── */
    header[data-testid="stHeader"] {
        background: rgba(8,14,26,0.95) !important;
        border-bottom: 1px solid rgba(56,139,253,0.15) !important;
    }

    /* ─── MAIN CONTENT ─── */
    .main .block-container {
        padding: 1.5rem 2rem !important;
        max-width: 1400px !important;
    }

    /* ─── CUSTOM COMPONENTS ─── */
    .main-title {
        font-size: 1.9rem;
        font-weight: 700;
        color: #f0f6ff;
        letter-spacing: -0.5px;
        margin-bottom: 0.1rem;
    }

    .sub-title {
        color: #3d5a80;
        font-size: 0.85rem;
        margin-bottom: 1rem;
    }

    .section-title {
        font-size: 0.88rem;
        font-weight: 600;
        color: #c8daf4;
        margin-top: 0.1rem;
        margin-bottom: 0.6rem;
    }

    /* ─── KPI CARDS ─── */
    .kpi-card {
        background: linear-gradient(145deg, rgba(16,28,52,0.92) 0%, rgba(10,18,35,0.97) 100%);
        border: 1px solid rgba(56,139,253,0.15);
        border-radius: 14px;
        padding: 16px 18px 14px 18px;
        min-height: 120px;
        position: relative;
        overflow: hidden;
    }

    .kpi-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 2px;
    }

    .kpi-card.accent-blue::before   { background: linear-gradient(90deg, #1d6feb, #38bdf8); }
    .kpi-card.accent-red::before    { background: linear-gradient(90deg, #ef4444, #f87171); }
    .kpi-card.accent-amber::before  { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
    .kpi-card.accent-green::before  { background: linear-gradient(90deg, #22c55e, #4ade80); }

    .kpi-label {
        color: #4a6fa8;
        font-size: 0.78rem;
        margin-bottom: 8px;
        font-weight: 500;
        letter-spacing: 0.3px;
    }

    .kpi-value {
        font-size: 1.9rem;
        font-weight: 700;
        color: #f0f6ff;
        line-height: 1;
        margin-bottom: 6px;
    }

    .kpi-delta-good    { color: #4ade80; font-size: 0.78rem; font-weight: 600; }
    .kpi-delta-bad     { color: #f87171; font-size: 0.78rem; font-weight: 600; }
    .kpi-delta-neutral { color: #38bdf8; font-size: 0.78rem; font-weight: 600; }
    .kpi-delta-warn    { color: #fbbf24; font-size: 0.78rem; font-weight: 600; }

    /* ─── PANELS ─── */
    .panel {
        background: linear-gradient(160deg, rgba(14,24,46,0.95) 0%, rgba(9,16,32,0.98) 100%);
        border: 1px solid rgba(56,139,253,0.12);
        border-radius: 16px;
        padding: 18px 20px;
    }

    /* ─── STATUS BADGES ─── */
    .status-good     { color: #4ade80; font-weight: 700; font-size: 1.3rem; }
    .status-warn     { color: #fbbf24; font-weight: 700; font-size: 1.3rem; }
    .status-bad      { color: #f87171; font-weight: 700; font-size: 1.3rem; }
    .status-no-data  { color: #5b7fa6; font-weight: 700; font-size: 1.3rem; }

    /* ─── SEVERITY PILLS ─── */
    .sev-critical { display: inline-block; padding: 2px 10px; border-radius: 10px; font-size: 0.72rem; font-weight: 700; background: rgba(239,68,68,0.15); color: #f87171; border: 1px solid rgba(239,68,68,0.3); }
    .sev-high { display: inline-block; padding: 2px 10px; border-radius: 10px; font-size: 0.72rem; font-weight: 700; background: rgba(251,146,60,0.15); color: #fb923c; border: 1px solid rgba(251,146,60,0.3); }
    .sev-medium { display: inline-block; padding: 2px 10px; border-radius: 10px; font-size: 0.72rem; font-weight: 700; background: rgba(251,191,36,0.12); color: #fbbf24; border: 1px solid rgba(251,191,36,0.3); }
    .sev-low { display: inline-block; padding: 2px 10px; border-radius: 10px; font-size: 0.72rem; font-weight: 700; background: rgba(34,197,94,0.12); color: #4ade80; border: 1px solid rgba(34,197,94,0.3); }

    /* ─── EVIDENCE CARDS ─── */
    .evidence-card {
        background: rgba(10,18,35,0.8);
        border: 1px solid rgba(56,139,253,0.12);
        border-radius: 12px;
        padding: 14px;
        text-align: center;
        height: 100%;
    }

    .ev-placeholder {
        width: 100%;
        height: 180px; /* ขยายความสูงรูปเป็น 180px */
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 8px;
        font-size: 0.85rem;
        font-weight: 700;
    }

    .ev-placeholder.critical { background: rgba(239,68,68,0.1); border: 1px solid rgba(239,68,68,0.2); color: #f87171; }
    .ev-placeholder.high     { background: rgba(251,146,60,0.1); border: 1px solid rgba(251,146,60,0.2); color: #fb923c; }
    .ev-placeholder.medium   { background: rgba(251,191,36,0.1); border: 1px solid rgba(251,191,36,0.2); color: #fbbf24; }
    .ev-placeholder.low      { background: rgba(34,197,94,0.1);  border: 1px solid rgba(34,197,94,0.2);  color: #4ade80; }

    .ev-time { font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: #3d5a80; }
    .ev-miss { font-size: 0.8rem; font-weight: 600; margin-top: 3px; }

    /* ─── DATAFRAME / TABLE ─── */
    .stDataFrame { background: transparent !important; }
    div[data-testid="stDataFrame"] {
        background: rgba(10,18,35,0.8);
        border: 1px solid rgba(56,139,253,0.1);
        border-radius: 10px;
        overflow: hidden;
    }

    /* ─── SELECTBOX / TOGGLE / BUTTON ─── */
    div[data-testid="stSelectbox"] > div > div {
        background: rgba(14,24,46,0.95) !important;
        border: 1px solid rgba(56,139,253,0.25) !important;
        color: #94b4d4 !important;
        border-radius: 8px !important;
    }
    div[data-testid="stToggle"] span { color: #94b4d4 !important; }
    .stButton button {
        background: rgba(29,111,235,0.15) !important;
        border: 1px solid rgba(29,111,235,0.4) !important;
        color: #60a5fa !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.2s !important;
    }
    .stButton button:hover { background: rgba(29,111,235,0.3) !important; }

    /* ─── INFO / WARNING / ERROR BOXES ─── */
    .stAlert {
        background: rgba(14,24,46,0.95) !important;
        border: 1px solid rgba(56,139,253,0.2) !important;
        border-radius: 10px !important;
        color: #94b4d4 !important;
    }

    /* ─── HR ─── */
    hr {
        border: none;
        height: 1px;
        background: rgba(56,139,253,0.12);
        margin: 1rem 0;
    }
    .small-note { color: #2d4a6a; font-size: 0.75rem; font-family: 'JetBrains Mono', monospace; }

    /* ─── PLOTLY CHARTS - transparent bg ─── */
    .js-plotly-plot .plotly .main-svg { background: transparent !important; }

    /* ─── EXPANDER ─── */
    div[data-testid="stExpander"] {
        background: rgba(14,24,46,0.95) !important;
        border: 1px solid rgba(56,139,253,0.12) !important;
        border-radius: 12px !important;
    }
    div[data-testid="stExpander"] summary { color: #c8daf4 !important; }
</style>
""", unsafe_allow_html=True)

# ==============================
# 3) CONFIG
# ==============================
CSV_FILE = "logs/defect_log.csv"
EXPECTED_COUNT = 6
AUTO_REFRESH_SECONDS = 5

# ==============================
# 4) HELPERS
# ==============================
@st.cache_data(ttl=2)
def load_data(csv_path: str) -> pd.DataFrame:
    if not os.path.exists(csv_path):
        return pd.DataFrame()

    df = pd.read_csv(csv_path)
    if df.empty:
        return df

    df["Timestamp"] = pd.to_datetime(df["Timestamp"], format="%Y-%m-%d_%H-%M-%S", errors="coerce")
    df = df.dropna(subset=["Timestamp"]).copy()

    df["Detected_Count"] = pd.to_numeric(df["Detected_Count"], errors="coerce").fillna(0).astype(int)
    df["Missing_Bolts"] = (EXPECTED_COUNT - df["Detected_Count"]).clip(lower=0)

    def classify_severity(x):
        if x >= 3:
            return "Critical"
        elif x == 2:
            return "High"
        elif x == 1:
            return "Medium"
        else:
            return "Low"

    df["Severity"] = df["Missing_Bolts"].apply(classify_severity)

    if "Image_Path" not in df.columns:
        df["Image_Path"] = ""

    return df.sort_values("Timestamp").reset_index(drop=True)

def apply_time_filter(df: pd.DataFrame, time_option: str) -> pd.DataFrame:
    if df.empty:
        return df
    now = pd.Timestamp.now()
    if time_option == "Last 1 Hour":
        return df[df["Timestamp"] >= now - pd.Timedelta(hours=1)]
    elif time_option == "Today":
        return df[df["Timestamp"] >= pd.Timestamp(now.date())]
    elif time_option == "Last 7 Days":
        return df[df["Timestamp"] >= now - pd.Timedelta(days=7)]
    return df

def apply_severity_filter(df: pd.DataFrame, critical_only: bool) -> pd.DataFrame:
    if df.empty:
        return df
    if critical_only:
        return df[df["Missing_Bolts"] >= 3]
    return df

def make_kpi_card(title: str, value: str, subtitle: str, tone: str = "neutral", accent: str = "accent-blue"):
    delta_class = {
        "good": "kpi-delta-good",
        "bad": "kpi-delta-bad",
        "neutral": "kpi-delta-neutral",
        "warn": "kpi-delta-warn",
    }.get(tone, "kpi-delta-neutral")

    st.markdown(f"""
    <div class="kpi-card {accent}">
        <div class="kpi-label">{title}</div>
        <div class="kpi-value">{value}</div>
        <div class="{delta_class}">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)

def get_system_status(df_filtered: pd.DataFrame):
    if df_filtered.empty:
        return "NO DATA", "status-no-data"
    latest_missing = df_filtered["Missing_Bolts"].iloc[-1]
    if latest_missing >= 3:
        return "● CRITICAL", "status-bad"
    elif latest_missing >= 1:
        return "● WARNING", "status-warn"
    return "● NORMAL", "status-good"

# ==============================
# Helper แปลงรูปเป็น Base64
# ==============================
def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode('utf-8')
    except Exception:
        return None

def make_evidence_card(ts_str: str, missing: int, severity: str, image_path: str = ""):
    sev_lower = severity.lower()
    img_html = ""
    
    # ดึงรูปมาแสดงผลด้วยวิธี Base64 และขยายความสูงเป็น 180px
    if os.path.isfile(image_path):
        b64_img = get_base64_image(image_path)
        if b64_img:
            img_html = f'<img src="data:image/jpeg;base64,{b64_img}" style="width:100%;height:180px;object-fit:cover;border-radius:8px;margin-bottom:8px">'
        else:
            img_html = f'<div class="ev-placeholder {sev_lower}">IMG ERROR</div>'
    else:
        color_map = { "critical": "#f87171", "high": "#fb923c", "medium": "#fbbf24", "low": "#4ade80" }
        img_html = f'<div class="ev-placeholder {sev_lower}">{severity.upper()}</div>'

    miss_color = {
        "critical": "#f87171",
        "high":     "#fb923c",
        "medium":   "#fbbf24",
        "low":      "#4ade80",
    }.get(sev_lower, "#94b4d4")

    st.markdown(f"""
    <div class="evidence-card">
        {img_html}
        <div class="ev-time">{ts_str}</div>
        <div class="ev-miss" style="color:{miss_color}">Missing: {missing}</div>
        <div style="margin-top:4px">
            <span class="sev-{sev_lower}">{severity}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ─── CHART THEMES ────────────────────────────────────────────
CHART_BASE = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Grotesk, sans-serif", color="#5b7fa6", size=11),
    margin=dict(l=10, r=10, t=20, b=10),
)

GRID_STYLE = dict(
    gridcolor="rgba(56,139,253,0.08)",
    zerolinecolor="rgba(56,139,253,0.15)",
)

def create_trend_chart(df_filtered: pd.DataFrame):
    if df_filtered.empty:
        return None

    trend_df = df_filtered.copy()
    trend_df["TimeBucket"] = trend_df["Timestamp"].dt.floor("min")
    trend_df = trend_df.groupby("TimeBucket").size().reset_index(name="Defect_Count")
    trend_df = trend_df.sort_values("TimeBucket")
    trend_df["Moving_Avg"] = trend_df["Defect_Count"].rolling(window=3, min_periods=1).mean()

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=trend_df["TimeBucket"],
        y=trend_df["Defect_Count"],
        mode="lines+markers",
        name="Defect Count",
        line=dict(color="#f43f5e", width=2.5),
        marker=dict(size=6, color="#f43f5e"),
        fill="tozeroy",
        fillcolor="rgba(244,63,94,0.07)",
    ))

    fig.add_trace(go.Scatter(
        x=trend_df["TimeBucket"],
        y=trend_df["Moving_Avg"],
        mode="lines",
        name="Moving Avg",
        line=dict(color="#38bdf8", width=2.5, dash="dash"),
    ))

    fig.update_layout(
        **CHART_BASE,
        xaxis=dict(title="เวลา", title_font_color="#3d5a80", **GRID_STYLE),
        yaxis=dict(title="จำนวน Defect", title_font_color="#3d5a80", **GRID_STYLE),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
            font=dict(color="#5b7fa6", size=11),
            bgcolor="rgba(0,0,0,0)",
        ),
        height=360,
    )
    return fig

def create_donut_chart(df_filtered: pd.DataFrame):
    if df_filtered.empty:
        return None

    severity_order = ["Low", "Medium", "High", "Critical"]
    severity_colors = {
        "Low": "#22c55e",
        "Medium": "#f59e0b",
        "High": "#fb923c",
        "Critical": "#ef4444",
    }

    dist = (
        df_filtered["Severity"]
        .value_counts()
        .reindex(severity_order, fill_value=0)
        .reset_index()
    )
    dist.columns = ["Severity", "Count"]

    fig = px.pie(
        dist,
        names="Severity",
        values="Count",
        hole=0.62,
        color="Severity",
        color_discrete_map=severity_colors,
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>",
        marker=dict(line=dict(color="rgba(8,14,26,0.8)", width=2)),
    )

    fig.update_layout(
        **CHART_BASE,
        showlegend=True,
        legend=dict(
            font=dict(color="#5b7fa6", size=11),
            bgcolor="rgba(0,0,0,0)",
        ),
        height=360,
    )
    return fig

def create_missing_distribution_chart(df_filtered: pd.DataFrame):
    if df_filtered.empty:
        return None

    dist_df = (
        df_filtered["Missing_Bolts"]
        .value_counts()
        .sort_index()
        .reset_index()
    )
    dist_df.columns = ["Missing_Bolts", "Count"]

    color_map = {0: "#22c55e", 1: "#4ade80", 2: "#f59e0b", 3: "#fb923c", 4: "#ef4444", 5: "#b91c1c"}
    colors = [color_map.get(v, "#ef4444") for v in dist_df["Missing_Bolts"]]

    fig = go.Figure(go.Bar(
        x=dist_df["Missing_Bolts"],
        y=dist_df["Count"],
        text=dist_df["Count"],
        textposition="outside",
        textfont=dict(color="#94b4d4", size=11),
        marker=dict(
            color=[f"rgba({int(c[1:3],16)},{int(c[3:5],16)},{int(c[5:7],16)},0.75)" for c in colors],
            line=dict(color="rgba(0,0,0,0)", width=0),
        ),
    ))

    fig.update_layout(
        **CHART_BASE,
        xaxis=dict(
            title="น็อตที่หาย (ตัว)", title_font_color="#3d5a80",
            tickmode="linear", **GRID_STYLE,
        ),
        yaxis=dict(title="จำนวนเคส", title_font_color="#3d5a80", **GRID_STYLE),
        height=320,
    )
    return fig

def make_gauge(label: str, pct: float, color_start: str, color_end: str, status_label: str, status_color: str):
    st.markdown(f"""
    <div class="gauge-wrap" style="margin-bottom: 14px;">
        <div class="gauge-header" style="display: flex; justify-content: space-between; margin-bottom: 5px;">
            <span class="gauge-name" style="font-size: 0.78rem; color: #5b7fa6;">{label}</span>
            <span class="gauge-val" style="font-size: 0.78rem; font-weight: 600; color: #c8daf4;">{pct:.0f}% <span style="color:{status_color};font-size:0.72rem">{status_label}</span></span>
        </div>
        <div class="gauge-track" style="height: 6px; background: rgba(56,139,253,0.1); border-radius: 3px; overflow: hidden;">
            <div class="gauge-fill" style="height: 100%; border-radius: 3px; width:{pct}%;background:linear-gradient(90deg,{color_start},{color_end})"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==============================
# 5) SIDEBAR
# ==============================
with st.sidebar:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;padding:8px 0 16px 0">
        <div style="width:36px;height:36px;background:linear-gradient(135deg,#1d6feb,#38bdf8);border-radius:9px;
                    display:flex;align-items:center;justify-content:center;font-size:18px">⚙</div>
        <div>
            <div style="font-size:14px;font-weight:700;color:#f0f6ff">ZeroDefect AI</div>
            <div style="font-size:10px;color:#3d5a80">Industrial Vision System</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Filter Panel</div>', unsafe_allow_html=True)

    time_filter = st.selectbox(
        "ช่วงเวลา",
        ["Last 1 Hour", "Today", "Last 7 Days", "All"],
        index=1,
    )

    critical_only = st.toggle("Critical only (น็อตหาย ≥ 3)", value=False)

    st.markdown("---")
    st.markdown('<div class="section-title">Live Monitoring</div>', unsafe_allow_html=True)

    auto_refresh = st.toggle("Auto-refresh ทุก 5 วินาที", value=False)

    if st.button("🔄 Refresh Now", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown("---")
    st.markdown("""
    <div style="font-size:0.75rem;color:#2d4a6a;line-height:1.6">
        Dashboard ออกแบบสำหรับ<br>
        AI Visual Inspection ระดับ<br>
        Production / Control Room
    </div>
    """, unsafe_allow_html=True)

if auto_refresh:
    st_autorefresh(interval=AUTO_REFRESH_SECONDS * 1000, key="enterprise_autorefresh")

# ==============================
# 6) LOAD + FILTER DATA
# ==============================
df = load_data(CSV_FILE)

if df.empty:
    if not os.path.exists(CSV_FILE):
        st.error("ไม่พบไฟล์ `logs/defect_log.csv` กรุณารันระบบกล้องหรือระบบบันทึก Log ก่อน")
    else:
        st.warning("ไฟล์ CSV ยังว่างอยู่ ลองสร้างข้อมูลจากระบบตรวจจับก่อน")
    st.stop()

df_filtered = apply_time_filter(df, time_filter)
df_filtered = apply_severity_filter(df_filtered, critical_only)

# ==============================
# 7) HEADER
# ==============================
status_text, status_class = get_system_status(df_filtered)

h_left, h_right = st.columns([3, 1])

with h_left:
    st.markdown('<div class="main-title">⚙️ AI Defect Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-title">ระบบวิเคราะห์คุณภาพงานตรวจสอบน็อตแบบ Real-time · สายการผลิตระดับอุตสาหกรรม</div>',
        unsafe_allow_html=True,
    )

with h_right:
    st.markdown(f"""
    <div class="panel" style="text-align:center;padding:12px 16px">
        <div style="font-size:0.72rem;color:#3d5a80;margin-bottom:6px;letter-spacing:0.5px">SYSTEM STATUS</div>
        <div class="{status_class}">{status_text}</div>
        <div style="font-size:0.7rem;color:#2d4a6a;margin-top:4px">
            Filter: <b style="color:#4a6fa8">{time_filter}</b>
            {"· Critical Only" if critical_only else ""}
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ==============================
# 8) KPI CARDS
# ==============================
if not df_filtered.empty:
    total_cases    = len(df_filtered)
    avg_missing    = df_filtered["Missing_Bolts"].mean()
    max_missing    = int(df_filtered["Missing_Bolts"].max())
    critical_cases = int((df_filtered["Missing_Bolts"] >= 3).sum())
    latest_time    = df_filtered["Timestamp"].max().strftime("%H:%M:%S")
    detection_rate = ((EXPECTED_COUNT - avg_missing) / EXPECTED_COUNT) * 100
else:
    total_cases = avg_missing = max_missing = critical_cases = 0
    latest_time = "-"
    detection_rate = 0.0

k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    make_kpi_card("Defect Cases",        f"{total_cases}",        "▲ จำนวนเคสที่ผ่าน Filter",                 "bad",     "accent-red")
with k2:
    make_kpi_card("Avg Missing / Piece", f"{avg_missing:.2f}",   "ค่าเฉลี่ยน็อตที่หาย",                      "neutral", "accent-blue")
with k3:
    make_kpi_card("Worst Case",          f"{max_missing} ตัว",    "น็อตหายสูงสุดต่อชิ้น",                     "bad",     "accent-red")
with k4:
    make_kpi_card("Critical Cases",      f"{critical_cases}",     "Missing ≥ 3",                               "bad",     "accent-red")
with k5:
    make_kpi_card("Detection Rate",      f"{detection_rate:.1f}%", f"Last anomaly: {latest_time}",              "good",    "accent-green")

st.markdown("---")

# ==============================
# 9) TREND + DONUT CHARTS
# ==============================
c1, c2 = st.columns([1.65, 1])

with c1:
    st.markdown('<div class="section-title">📈 Defect Trend with Moving Average</div>', unsafe_allow_html=True)
    fig_trend = create_trend_chart(df_filtered)
    if fig_trend:
        st.plotly_chart(fig_trend, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("ไม่มีข้อมูลสำหรับแสดงกราฟแนวโน้ม")

with c2:
    st.markdown('<div class="section-title">🍩 Severity Distribution</div>', unsafe_allow_html=True)
    fig_donut = create_donut_chart(df_filtered)
    if fig_donut:
        st.plotly_chart(fig_donut, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("ไม่มีข้อมูลสำหรับแสดงกราฟ Severity")

# ==============================
# 10) BAR CHART + GAUGES + FILTER SUMMARY
# ==============================
d1, d2, d3 = st.columns([2, 1.1, 0.9])

with d1:
    st.markdown('<div class="section-title">📊 Missing Bolts Distribution</div>', unsafe_allow_html=True)
    fig_bar = create_missing_distribution_chart(df_filtered)
    if fig_bar:
        st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("ไม่มีข้อมูล")

with d2:
    st.markdown('<div class="section-title">⚡ Line Performance</div>', unsafe_allow_html=True)
    make_gauge("Line A — Bolt Station",  87, "#1d6feb", "#38bdf8", "✓ Good",      "#4ade80")
    make_gauge("Line B — Assembly",      72, "#f59e0b", "#fbbf24", "⚠ Warn",      "#fbbf24")
    make_gauge("Line C — Final Check",   94, "#22c55e", "#4ade80", "✓ Excellent", "#4ade80")
    make_gauge("Line D — Inspection",    58, "#ef4444", "#f87171", "✗ Critical",  "#f87171")

with d3:
    st.markdown('<div class="section-title">🧭 Filter Summary</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="panel" style="font-size:0.82rem;line-height:2">
        <div><span style="color:#3d5a80">Time Filter:</span>
             <b style="color:#c8daf4"> {time_filter}</b></div>
        <div><span style="color:#3d5a80">Severity:</span>
             <b style="color:#c8daf4"> {"Critical only" if critical_only else "All"}</b></div>
        <div><span style="color:#3d5a80">Records:</span>
             <b style="color:#c8daf4"> {len(df_filtered)}</b></div>
        <div><span style="color:#3d5a80">Auto Refresh:</span>
             <b style="color:{"#4ade80" if auto_refresh else "#f87171"}"> {"ON ✓" if auto_refresh else "OFF"}</b></div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ==============================
# 11) EVIDENCE GALLERY
# ==============================
st.markdown('<div class="section-title">📸 Recent Defect Evidence</div>', unsafe_allow_html=True)

if not df_filtered.empty:
    recent = df_filtered.sort_values("Timestamp", ascending=False).head(4)
    img_cols = st.columns(4)

    for i, row in enumerate(recent.itertuples()):
        with img_cols[i]:
            make_evidence_card(
                ts_str=row.Timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                missing=row.Missing_Bolts,
                severity=row.Severity,
                image_path=str(row.Image_Path) if hasattr(row, "Image_Path") else "",
            )
else:
    st.info("ไม่พบข้อมูลภาพภายใต้ Filter ปัจจุบัน")

st.markdown("---")

# ==============================
# 12) RAW DATA TABLE
# ==============================
st.markdown('<div class="section-title">📂 Inspection Log Explorer</div>', unsafe_allow_html=True)

with st.expander("เปิดดูข้อมูลดิบทั้งหมด"):
    if not df_filtered.empty:
        table_df = df_filtered.copy().sort_values("Timestamp", ascending=False)
        display_cols = ["Timestamp", "Detected_Count", "Missing_Bolts", "Severity"]
        if "Image_Path" in table_df.columns:
            display_cols.append("Image_Path")
        st.dataframe(table_df[display_cols], use_container_width=True, hide_index=True)
    else:
        st.warning("ไม่มีข้อมูลที่ตรงกับเงื่อนไข Filter")

# ==============================
# 13) FOOTER
# ==============================
st.markdown(
    f"""
    <div class="small-note" style="margin-top:12px;padding-bottom:8px">
        Last updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} &nbsp;|&nbsp;
        Source: {CSV_FILE} &nbsp;|&nbsp;
        Mode: {"Live Auto-refresh" if auto_refresh else "Manual Refresh"}
    </div>
    """,
    unsafe_allow_html=True,
)