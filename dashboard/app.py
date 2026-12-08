"""
Dashboard Phân tích & Dự báo nhu cầu xe Citi Bike (New York)
Công nghệ: Streamlit + Plotly + Folium
Thiết kế: Giao diện Modern Big Data Analytics, trực quan, hỗ trợ mô phỏng điều phối và trình diễn đồ án.
"""

import os
import math
from datetime import date, datetime, timedelta
import joblib
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from folium.plugins import HeatMap
from streamlit_folium import st_folium

# ==========================================
# CẤU HÌNH TRANG WEB
# ==========================================
st.set_page_config(
    page_title="Citi Bike NYC - Big Data Forecasting Dashboard",
    page_icon="🚲",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# GIAO DIỆN HIỆN ĐẠI (CSS + HERO + KPI FUNCTIONS)
# ==========================================
def inject_css():
    st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');

    :root {
        --primary: #0B4DA2;
        --primary-dark: #073370;
        --accent: #00B3E6;
        --success: #12A150;
        --text: #0F172A;
        --muted: #64748B;
        --bg-page: #F8FAFC;
        --bg-card: #FFFFFF;
        --bg-subtle: #F1F5F9;
        --border-card: #E2E8F0;
        --shadow-card: 0 2px 10px rgba(15, 23, 42, 0.04);
        --shadow-hover: 0 8px 22px rgba(11, 77, 162, 0.10);
    }

    @media (prefers-color-scheme: dark) {
        :root {
            --text: #F8FAFC;
            --muted: #94A3B8;
            --bg-page: #0B1120;
            --bg-card: #111827;
            --bg-subtle: #1E293B;
            --border-card: #1F2937;
            --success: #22C55E;
            --shadow-card: 0 4px 14px rgba(0, 0, 0, 0.35);
            --shadow-hover: 0 10px 24px rgba(0, 179, 230, 0.15);
        }
    }

    html, body, [class*="css"] {
        font-family: 'Be Vietnam Pro', sans-serif !important;
    }

    /* Ẩn header mặc định Streamlit & giảm khoảng trống đầu trang */
    header[data-testid="stHeader"] {
        display: none !important;
    }
    .stApp {
        background-color: var(--bg-page) !important;
        color: var(--text);
    }
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
    }

    /* Hero Header - Solid Enterprise Blue (No Gradient) */
    .hero-banner {
        background: var(--primary);
        border-radius: 20px;
        padding: 20px 26px 18px 26px;
        margin-bottom: 18px;
        color: #FFFFFF;
        box-shadow: 0 8px 24px rgba(11, 77, 162, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.14);
        position: relative;
        overflow: hidden;
    }
    .hero-top-kicker {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 8px;
        flex-wrap: wrap;
        position: relative;
        z-index: 1;
    }
    .kicker-badge {
        background: #FFFFFF;
        color: var(--primary);
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.06em;
        padding: 3px 11px;
        border-radius: 999px;
        text-transform: uppercase;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.10);
    }
    .kicker-dataset {
        background: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.22);
        color: #E2F1FF;
        font-size: 12px;
        padding: 3px 12px;
        border-radius: 999px;
    }
    .kicker-dataset strong {
        color: #FFFFFF;
        font-weight: 700;
    }
    .hero-title {
        font-size: clamp(26px, 2.4vw, 38px);
        font-weight: 800;
        letter-spacing: -0.02em;
        margin: 0;
        color: #FFFFFF;
        line-height: 1.22;
        position: relative;
        z-index: 1;
    }
    .hero-subtitle {
        font-size: 15px;
        color: #F8FAFC;
        margin-top: 6px;
        margin-bottom: 14px;
        font-weight: 500;
        line-height: 1.5;
    }
    .specs-grid {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 10px;
        width: 100%;
        padding-top: 12px;
        border-top: 1px solid rgba(255, 255, 255, 0.18);
        position: relative;
        z-index: 1;
    }
    .spec-card {
        background: rgba(7, 26, 61, 0.46);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.22);
        border-top: 2px solid rgba(0, 179, 230, 0.8);
        border-radius: 12px;
        padding: 11px 13px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
        transition: transform 0.18s ease, background 0.18s ease, border-color 0.18s ease;
        display: flex;
        flex-direction: column;
        gap: 4px;
    }
    .spec-card:hover {
        background: rgba(7, 26, 61, 0.62);
        border-color: rgba(0, 179, 230, 0.95);
        transform: translateY(-2px);
    }
    .spec-head {
        display: flex;
        align-items: center;
        gap: 6px;
    }
    .spec-icon {
        font-size: 13px;
        line-height: 1;
    }
    .spec-role {
        font-size: 11px;
        font-weight: 700;
        color: #FDE047;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    .spec-tech {
        font-size: 16px;
        font-weight: 800;
        color: #FFFFFF;
        line-height: 1.25;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .spec-desc {
        font-size: 12.5px;
        color: #E2E8F0;
        line-height: 1.38;
    }

    /* Metric KPI Grid - Uniform Height & Alignment */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 14px;
        margin-bottom: 18px;
        align-items: stretch;
    }
    .kpi-card {
        background: var(--bg-card);
        border-radius: 14px;
        padding: 16px 18px;
        border: 1px solid var(--border-card);
        box-shadow: var(--shadow-card);
        transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 100%;
        box-sizing: border-box;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-hover);
        border-color: rgba(11, 77, 162, 0.35);
    }
    .kpi-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 6px;
    }
    .kpi-label {
        font-size: 11.5px;
        font-weight: 700;
        color: var(--muted);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .kpi-icon {
        width: 30px;
        height: 30px;
        border-radius: 50%;
        background: rgba(11, 77, 162, 0.08);
        color: var(--primary);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 14px;
        flex-shrink: 0;
    }
    .kpi-value {
        font-size: 32px;
        font-weight: 800;
        color: var(--text);
        line-height: 1.15;
        letter-spacing: -0.02em;
        margin: 2px 0 6px 0;
    }
    .kpi-sub {
        font-size: 12.5px;
        font-weight: 600;
        line-height: 1.35;
        display: flex;
        align-items: center;
        gap: 5px;
    }
    .kpi-sub.positive {
        color: var(--success);
    }
    .kpi-sub.neutral {
        color: var(--muted);
    }

    /* Responsive Breakpoints */
    @media (max-width: 1100px) {
        .specs-grid {
            grid-template-columns: repeat(3, minmax(0, 1fr));
        }
        .kpi-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }
    @media (max-width: 640px) {
        .specs-grid {
            grid-template-columns: 1fr;
        }
        .kpi-grid {
            grid-template-columns: 1fr;
        }
        .hero-banner {
            padding: 18px 18px 16px 18px;
        }
    }

    /* Card Box */
    .content-box {
        background: var(--bg-card);
        border-radius: 14px;
        padding: 22px;
        border: 1px solid var(--border-card);
        box-shadow: var(--shadow-card);
        margin-bottom: 20px;
    }
    .box-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: var(--text);
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    /* Alert Advice Box */
    .advice-box {
        background: #F0FDF4;
        border: 1px solid #BBF7D0;
        border-radius: 10px;
        padding: 14px 18px;
        color: #166534;
        font-size: 0.92rem;
        margin-top: 14px;
    }
    .advice-box.warning {
        background: #FEF2F2;
        border-color: #FECACA;
        color: #991B1B;
    }

    /* Pill / Segmented Control Navigation Tabs */
    div[data-testid="stTabs"] {
        width: 100% !important;
        margin-top: 4px !important;
    }
    div[data-testid="stTabs"] [role="tablist"],
    div[data-testid="stTabs"] div[data-baseweb="tab-list"] {
        display: flex !important;
        flex-direction: row !important;
        width: 100% !important;
        background: var(--bg-subtle) !important;
        border: 1px solid var(--border-card) !important;
        border-radius: 12px !important;
        padding: 5px !important;
        gap: 6px !important;
        box-sizing: border-box !important;
        overflow-x: auto !important;
    }
    div[data-testid="stTabs"] [role="tab"],
    div[data-testid="stTabs"] button[role="tab"],
    div[data-testid="stTabs"] div[role="tab"] {
        flex: 1 1 0% !important;
        width: 100% !important;
        height: 42px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
        background-color: transparent !important;
        border: 1px solid transparent !important;
        border-radius: 9px !important;
        padding: 0 12px !important;
        margin: 0 !important;
        cursor: pointer !important;
        transition: background-color 0.2s ease, color 0.2s ease, box-shadow 0.2s ease !important;
    }
    div[data-testid="stTabs"] [role="tab"] p,
    div[data-testid="stTabs"] [role="tab"] div,
    div[data-testid="stTabs"] [role="tab"] span {
        font-size: 0.88rem !important;
        font-weight: 600 !important;
        color: var(--muted) !important;
        margin: 0 !important;
        white-space: nowrap !important;
        transition: color 0.2s ease !important;
    }
    div[data-testid="stTabs"] [role="tab"]:hover {
        background-color: rgba(11, 77, 162, 0.08) !important;
    }
    div[data-testid="stTabs"] [role="tab"]:hover p,
    div[data-testid="stTabs"] [role="tab"]:hover span {
        color: var(--text) !important;
    }
    div[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
        background-color: var(--primary) !important;
        border-color: var(--primary) !important;
        box-shadow: 0 2px 8px rgba(11, 77, 162, 0.25) !important;
    }
    div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p,
    div[data-testid="stTabs"] [role="tab"][aria-selected="true"] span,
    div[data-testid="stTabs"] [role="tab"][aria-selected="true"] div {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }
    /* Hide default red highlight bar / border */
    div[data-testid="stTabs"] [role="tab"] > div:nth-child(2) {
        display: none !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
    div[data-testid="stTabs"] [data-baseweb="tab-border"] {
        display: none !important;
        height: 0 !important;
        width: 0 !important;
    }
    /* Benchmark Leaderboard Table */
    .benchmark-table-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
        margin: 14px 0 22px 0;
    }
    .benchmark-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.88rem;
        color: #1E293B;
    }
    .benchmark-table thead th {
        background: #0F172A;
        color: #F8FAFC;
        padding: 13px 16px;
        font-weight: 700;
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        border: none;
        text-align: left;
    }
    .benchmark-table thead th.text-right {
        text-align: right;
    }
    .benchmark-table tbody td {
        padding: 12px 16px;
        border-bottom: 1px solid #F1F5F9;
        vertical-align: middle;
        font-size: 0.88rem;
    }
    .benchmark-table tbody tr:last-child td {
        border-bottom: none;
    }
    .benchmark-table tbody tr:hover {
        background-color: #F8FAFC;
    }
    .benchmark-table tr.row-champion {
        background-color: #F0FDF4;
        border-left: 4px solid #10B981;
    }
    .benchmark-table tr.row-baseline {
        background-color: #FAFAFA;
        color: #64748B;
    }
    .rank-pill {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-width: 28px;
        height: 24px;
        padding: 0 6px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 800;
    }
    .rank-pill.rank-1 {
        background: #FEF3C7;
        color: #B45309;
        border: 1px solid #FDE68A;
    }
    .rank-pill.rank-2 {
        background: #E2E8F0;
        color: #334155;
        border: 1px solid #CBD5E1;
    }
    .rank-pill.rank-3 {
        background: #FFEDD5;
        color: #C2410C;
        border: 1px solid #FED7AA;
    }
    .rank-pill.rank-other {
        background: #F1F5F9;
        color: #64748B;
        border: 1px solid #E2E8F0;
    }
    .rank-pill.rank-base {
        background: #F1F5F9;
        color: #94A3B8;
        font-size: 0.68rem;
        font-weight: 700;
    }
    .tag-model-type {
        display: inline-block;
        font-size: 0.70rem;
        font-weight: 600;
        padding: 2px 7px;
        border-radius: 4px;
        margin-left: 6px;
    }
    .tag-tree { background: #EDE9FE; color: #6D28D9; border: 1px solid #DDD6FE; }
    .tag-linear { background: #E0F2FE; color: #0284C7; border: 1px solid #BAE6FD; }
    .tag-base { background: #F1F5F9; color: #64748B; border: 1px solid #E2E8F0; }
    .badge-champion {
        background: #10B981;
        color: #FFFFFF;
        font-size: 0.68rem;
        font-weight: 800;
        padding: 2px 7px;
        border-radius: 4px;
        margin-left: 6px;
        letter-spacing: 0.04em;
    }
    .val-best {
        color: #047857;
        font-weight: 800;
    }
    .improve-chip {
        display: inline-block;
        background: #DCFCE7;
        color: #15803D;
        font-size: 0.72rem;
        font-weight: 700;
        padding: 1px 6px;
        border-radius: 4px;
    }
    .text-right {
        text-align: right;
    }

    /* Primary Button Style - Professional Blue instead of red */
    div.stButton > button[kind="primary"],
    div.stButton > button[data-testid="baseButton-primary"] {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        padding: 10px 24px !important;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.25) !important;
        transition: all 0.2s ease !important;
    }
    div.stButton > button[kind="primary"]:hover,
    div.stButton > button[data-testid="baseButton-primary"]:hover {
        background: linear-gradient(135deg, #1D4ED8 0%, #1E40AF 100%) !important;
        box-shadow: 0 6px 18px rgba(37, 99, 235, 0.4) !important;
        transform: translateY(-1px) !important;
    }
    
    /* Streamlit Slider Blue Track */
    div[data-testid="stSlider"] div[data-baseweb="slider"] div[style*="background-color: rgb(255, 75, 75)"],
    div[data-testid="stSlider"] div[data-baseweb="slider"] div[style*="background-color:#ff4b4b"] {
        background-color: #2563EB !important;
    }
    div[data-testid="stSlider"] [role="slider"] {
        border-color: #2563EB !important;
    }

    /* Simulation Component Styles */
    .sim-panel {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 22px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        margin-bottom: 20px;
    }
    .sim-header {
        font-size: 1.05rem;
        font-weight: 700;
        color: #0F172A;
        padding-bottom: 12px;
        margin-bottom: 16px;
        border-bottom: 1px solid #F1F5F9;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .sim-tag-live {
        font-size: 0.72rem;
        background: #EFF6FF;
        color: #2563EB;
        font-weight: 700;
        padding: 3px 8px;
        border-radius: 6px;
        border: 1px solid #BFDBFE;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }
    .sim-kpi-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 12px;
        margin-bottom: 16px;
    }
    .sim-kpi-box {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 12px 14px;
        text-align: left;
    }
    .sim-kpi-title {
        font-size: 0.73rem;
        color: #64748B;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .sim-kpi-num {
        font-size: 1.6rem;
        font-weight: 800;
        color: #0F172A;
        margin: 2px 0;
    }
    .sim-kpi-sub {
        font-size: 0.74rem;
        font-weight: 600;
    }
    .sim-kpi-sub.up { color: #DC2626; }
    .sim-kpi-sub.down { color: #16A34A; }
    .sim-kpi-sub.stable { color: #2563EB; }
    
    /* Streamlit Metric Value font size */
    div[data-testid="stMetricValue"] {
        font-size: 1.45rem !important;
        font-weight: 800 !important;
    }
    div[data-testid="stMetricValue"] > div {
        font-size: 1.45rem !important;
        white-space: normal !important;
        line-height: 1.25 !important;
    }
    div[data-testid="stMetricLabel"] p {
        font-size: 0.80rem !important;
        font-weight: 600 !important;
        color: #64748B !important;
        text-transform: uppercase !important;
    }
    div[data-testid="stMetricDelta"] {
        font-size: 0.76rem !important;
        font-weight: 600 !important;
    }
    
    .dispatch-ticket {
        border-radius: 12px;
        padding: 18px 20px;
        margin-top: 14px;
        border: 1px solid transparent;
    }
    .dispatch-ticket.overload {
        background: #FEF2F2;
        border-color: #FECACA;
        color: #991B1B;
    }
    .dispatch-ticket.normal {
        background: #F0F9FF;
        border-color: #BAE6FD;
        color: #0369A1;
    }
    .dispatch-ticket.low {
        background: #F0FDF4;
        border-color: #BBF7D0;
        color: #166534;
    }
    .ticket-badge {
        display: inline-block;
        font-size: 0.70rem;
        font-weight: 800;
        padding: 3px 8px;
        border-radius: 5px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
    }
    .ticket-badge.overload { background: #DC2626; color: #FFFFFF; }
    .ticket-badge.normal { background: #0284C7; color: #FFFFFF; }
    .ticket-badge.low { background: #16A34A; color: #FFFFFF; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# NẠP DỮ LIỆU TẦNG SERVING
# ==========================================
DATA_DIRS = [
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "serving"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
]

@st.cache_data
def load_data(file_name):
    for d in DATA_DIRS:
        path = os.path.join(d, file_name)
        if os.path.exists(path):
            return pd.read_parquet(path)
    return None

df_hour = load_data("by_hour.parquet")
df_dow = load_data("by_dow.parquet")
df_month = load_data("by_month.parquet")
df_heat = load_data("heat.parquet")
df_station = load_data("by_station.parquet")
df_map = load_data("station_hour_avg.parquet")
df_metrics = load_data("metrics.parquet")
df_test_sample = load_data("test_sample.parquet")

@st.cache_resource
def load_serving_model():
    for d in DATA_DIRS:
        model_path = os.path.join(d, "rf_serving_model.joblib")
        if os.path.exists(model_path):
            try:
                return joblib.load(model_path)
            except Exception:
                pass
    return None

model_artifact = load_serving_model()

def render_hero(hero_cfg):
    cards_html = "".join(
        f'<div class="spec-card">'
        f'<div class="spec-head"><span class="spec-icon">{c["icon"]}</span><span class="spec-role">{c["role"]}</span></div>'
        f'<div class="spec-tech">{c["tech"]}</div>'
        f'<div class="spec-desc">{c["desc"]}</div>'
        f'</div>'
        for c in hero_cfg["cards"]
    )
    st.markdown(
        f'<div class="hero-banner">'
        f'<div class="hero-top-kicker">'
        f'<span class="kicker-badge">{hero_cfg["badge"]}</span>'
        f'<span class="kicker-dataset">{hero_cfg["dataset_label"]}</span>'
        f'</div>'
        f'<div class="hero-title">{hero_cfg["title"]}</div>'
        f'<div class="hero-subtitle">{hero_cfg["subtitle"]}</div>'
        f'<div class="specs-grid">{cards_html}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


def render_kpis(kpi_items):
    cards_html = "".join(
        f'<div class="kpi-card">'
        f'<div>'
        f'<div class="kpi-top">'
        f'<span class="kpi-label">{item["label"]}</span>'
        f'<span class="kpi-icon">{item["icon"]}</span>'
        f'</div>'
        f'<div class="kpi-value">{item["value"]}</div>'
        f'</div>'
        f'<div class="kpi-sub {item["tone"]}">{item["sub"]}</div>'
        f'</div>'
        for item in kpi_items
    )
    st.markdown(f'<div class="kpi-grid">{cards_html}</div>', unsafe_allow_html=True)


inject_css()

HERO_DATA = {
    "badge": "ĐỒ ÁN BIG DATA",
    "dataset_label": "Dữ liệu: <strong>Citi Bike NYC 2024</strong> (4 mùa • 14,98 triệu chuyến đi)",
    "title": "Phân tích và dự báo nhu cầu sử dụng xe công cộng",
    "subtitle": "Khai phá quy luật nhu cầu theo không gian – thời gian và dự báo lưu lượng thuê xe từng trạm bằng Hadoop HDFS &amp; Apache Spark.",
    "cards": [
        {"icon": "🗄️", "role": "Lưu trữ phân tán", "tech": "Hadoop HDFS 3.3.6", "desc": "5 tầng dữ liệu, Parquet nén Snappy, nhân bản ×2"},
        {"icon": "⚡", "role": "Xử lý dữ liệu lớn", "tech": "Apache Spark 3.5.1", "desc": "Làm sạch 98,87% &amp; lưới Zero-filling 1,15M dòng"},
        {"icon": "🌲", "role": "Mô hình dự báo", "tech": "Spark MLlib • RF", "desc": "So sánh 8 mô hình, Random Forest hạng #1"},
        {"icon": "🛡️", "role": "Chống rò rỉ dữ liệu", "tech": "Time-based Split", "desc": "Chia theo ngày, 16 đặc trưng, đóng băng Train"},
        {"icon": "⏱️", "role": "Ứng dụng điều phối", "tech": "Chân trời h = 1 giờ", "desc": "Đối chứng Test &amp; dự báo 24h toàn mạng lưới"},
    ]
}

# ==========================================
# RENDER HERO BANNER & KPI METRICS CARDS
# ==========================================
render_hero(HERO_DATA)

best_rmse = df_metrics['rmse'].min() if df_metrics is not None else 2.733
KPI_ITEMS = [
    {
        "icon": "📊",
        "label": "Tổng lượt thuê nạp",
        "value": "14,978,098",
        "sub": "✓ Tỷ lệ sạch 98.87% (14.8M hợp lệ)",
        "tone": "positive"
    },
    {
        "icon": "📍",
        "label": "Quy mô phân tích",
        "value": "Top 400 Trạm",
        "sub": "Bận rộn nhất khu vực NYC (46.91% lưu lượng)",
        "tone": "neutral"
    },
    {
        "icon": "🚲",
        "label": "Loại phương tiện",
        "value": "48.8%",
        "sub": "Xe đạp điện (Classic bike 51.2%)",
        "tone": "positive"
    },
    {
        "icon": "🏆",
        "label": "Mô hình tốt nhất",
        "value": f"{best_rmse:.2f}",
        "sub": "✓ Random Forest (Giảm 28% RMSE)",
        "tone": "positive"
    },
]
render_kpis(KPI_ITEMS)

# ==========================================
# CÁC TAB CHỨC NĂNG CHÍNH
# ==========================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. Xu hướng Chuỗi thời gian",
    "2. Bản đồ Điều phối Trực quan",
    "3. Điểm nóng Trạm (Hotspots)",
    "4. Đấu trường Mô hình (Benchmark)",
    "5. Trình giả lập Dự báo 1 Giờ Tới"
])

# ----------------------------------------------------
# TAB 1: XU HƯỚNG CHUỖI THỜI GIAN
# ----------------------------------------------------
with tab1:
    st.markdown('<div class="box-title">Đặc trưng Nhu cầu Không gian - Thời gian</div>', unsafe_allow_html=True)
    
    col_t1_a, col_t1_b = st.columns([3, 2], gap="medium")
    with col_t1_a:
        if df_hour is not None:
            max_y = float(df_hour['avg_trips'].max()) if len(df_hour) > 0 else 10.0
            fig_hour = px.line(
                df_hour, x='h', y='avg_trips', color='day_type',
                labels={'h': 'Khung giờ trong ngày (0h - 23h)', 'avg_trips': 'Số lượt thuê trung bình / trạm', 'day_type': 'Loại ngày'},
                title="<b>Phân bố nhu cầu 24 giờ: Ngày thường vs Cuối tuần</b>",
                color_discrete_map={'Ngày thường': '#2563EB', 'Cuối tuần': '#F59E0B'},
                markers=True
            )
            # Rút gọn tooltip hover tinh tế, hiển thị số làm tròn 2 chữ số thập phân
            fig_hour.update_traces(
                hovertemplate="%{y:.2f} lượt/trạm",
                line=dict(width=2.5),
                marker=dict(size=6)
            )
            fig_hour.update_layout(
                plot_bgcolor='white',
                hovermode="x unified",
                # Đặt legend ở trên cùng bên phải, bỏ tiêu đề rườm rà để không đè vào đỉnh chiều
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1.0,
                    title_text=""
                ),
                xaxis=dict(
                    tickmode='linear',
                    tick0=0,
                    dtick=2,
                    showgrid=True,
                    gridcolor="#F1F5F9"
                ),
                yaxis=dict(
                    range=[0, max_y * 1.25], # Mở rộng trần Y để text annotation không bị đè vào đỉnh
                    showgrid=True,
                    gridcolor="#F1F5F9"
                ),
                margin=dict(l=50, r=20, t=65, b=45),
                height=390,
                hoverlabel=dict(bgcolor="white", font_size=12)
            )
            fig_hour.add_vrect(
                x0=7, x1=9, fillcolor="#3B82F6", opacity=0.08, line_width=0,
                annotation_text="🌅 Cao điểm sáng (8h)",
                annotation_position="top left",
                annotation_font=dict(size=11, color="#1E40AF")
            )
            fig_hour.add_vrect(
                x0=17, x1=19, fillcolor="#3B82F6", opacity=0.08, line_width=0,
                annotation_text="🌆 Cao điểm chiều (17-18h)",
                annotation_position="top left",
                annotation_font=dict(size=11, color="#1E40AF")
            )
            st.plotly_chart(fig_hour, use_container_width=True)
        else:
            st.info("Chưa có dữ liệu `by_hour.parquet`.")

    with col_t1_b:
        if df_dow is not None:
            fig_dow = px.bar(
                df_dow, x='dow_name', y='avg_trips',
                labels={'dow_name': 'Thứ trong tuần', 'avg_trips': 'Lượt thuê TB'},
                title="<b>Nhu cầu theo các Thứ trong tuần</b>",
                color='avg_trips',
                color_continuous_scale=['#93C5FD', '#1E40AF']
            )
            fig_dow.update_traces(
                hovertemplate="<b>%{x}</b>: %{y:.2f} lượt/trạm<extra></extra>"
            )
            fig_dow.update_layout(
                plot_bgcolor='white',
                coloraxis_showscale=False,
                height=390,
                margin=dict(l=40, r=20, t=65, b=45),
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor="#F1F5F9")
            )
            st.plotly_chart(fig_dow, use_container_width=True)

    st.markdown("---")
    
    col_t1_c, col_t1_d = st.columns([3, 2])
    with col_t1_c:
        if df_heat is not None:
            pivot_heat = df_heat.pivot(index='dow_name', columns='h', values='avg_trips')
            dow_order = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ nhật']
            pivot_heat = pivot_heat.reindex([d for d in dow_order if d in pivot_heat.index])
            
            fig_heat = px.imshow(
                pivot_heat,
                labels=dict(x="Giờ trong ngày", y="Thứ trong tuần", color="Lượt thuê"),
                color_continuous_scale="Plasma",
                aspect="auto",
                title="<b>Ma trận Nhiệt (Heatmap) Mật độ Nhu cầu: Thứ × Giờ</b>"
            )
            fig_heat.update_layout(height=340)
            st.plotly_chart(fig_heat, use_container_width=True)
    with col_t1_d:
        st.markdown("""
        <div class="content-box">
            <div style="font-weight: 700; font-size: 1.05rem; color: #1E293B; margin-bottom: 10px;">💡 Quy luật rút ra từ dữ liệu Big Data:</div>
            <ul style="color: #475569; font-size: 0.9rem; line-height: 1.6; padding-left: 20px;">
                <li><b>Chu kỳ 2 đỉnh rõ rệt:</b> Ngày làm việc (Thứ 2 - Thứ 6) bùng nổ vào <b>8h sáng</b> (đi làm) và <b>17h-18h chiều</b> (tan tầm).</li>
                <li><b>Hành vi cuối tuần:</b> Không có đỉnh giờ cao điểm; nhu cầu tăng đều từ 11h trưa đến 16h chiều (phục vụ du lịch, dạo mát).</li>
                <li><b>Giá trị cho đặc trưng Machine Learning:</b> Việc bổ sung biến chu kỳ <code>sin/cos</code> và nhãn <code>is_peak</code> giúp các mô hình MLlib bắt trọn vẹn quy luật phi tuyến tính này.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# ----------------------------------------------------
# TAB 2: BẢN ĐỒ ĐIỀU PHỐI TRỰC QUAN
# ----------------------------------------------------
with tab2:
    st.markdown('<div class="box-title">Bản đồ Nhiệt & Cảnh báo Điều phối Rebalancing theo Giờ</div>', unsafe_allow_html=True)
    st.markdown('<div style="color: #64748B; font-size: 0.92rem; margin-top: -8px; margin-bottom: 16px;">Mô phỏng không gian địa lý lưu lượng xe tại các trạm trọng điểm theo khung giờ, hỗ trợ phát hiện điểm nóng quá tải và điều phối tái cân bằng xe (Rebalancing).</div>', unsafe_allow_html=True)
    
    if df_map is not None:
        # Bộ điều khiển và lọc trực quan
        c_filter1, c_filter2, c_filter3, c_filter4 = st.columns([2.5, 1.8, 1.8, 1.8])
        with c_filter1:
            h_val = st.slider("Khung giờ mô phỏng (0h - 23h):", 0, 23, 8, format="%d:00")
        with c_filter2:
            alert_filter = st.selectbox(
                "Lọc mức cảnh báo:",
                ["Tất cả trạm", "Nguy cơ quá tải (>= 15 lượt/h)", "Lưu lượng bận rộn (7-15 lượt/h)", "Lưu lượng ổn định (< 7 lượt/h)"]
            )
        with c_filter3:
            map_style = st.selectbox(
                "Kiểu bản đồ thực tế:",
                [
                    "🗺️ Bản đồ phố OpenStreetMap",
                    "🛰️ Ảnh vệ tinh thực tế Esri",
                    "🛣️ Bản đồ giao thông Esri",
                    "🌆 Bản đồ đô thị Carto Voyager"
                ]
            )
        with c_filter4:
            view_mode = st.selectbox(
                "Chế độ trực quan hóa:",
                [
                    "🔥 + 📍 Kết hợp (Nhiệt + Trạm)",
                    "🔥 Chỉ Bản đồ nhiệt (Heatmap)",
                    "📍 Chỉ Điểm trạm (Markers)"
                ]
            )

        data_hour = df_map[df_map['h'] == h_val].copy()
        
        if alert_filter == "Nguy cơ quá tải (>= 15 lượt/h)":
            data_hour = data_hour[data_hour['avg_trips'] >= 15]
        elif alert_filter == "Lưu lượng bận rộn (7-15 lượt/h)":
            data_hour = data_hour[(data_hour['avg_trips'] >= 7) & (data_hour['avg_trips'] < 15)]
        elif alert_filter == "Lưu lượng ổn định (< 7 lượt/h)":
            data_hour = data_hour[data_hour['avg_trips'] < 7]

        # Thống kê nhanh theo khung giờ
        hour_all = df_map[df_map['h'] == h_val]
        total_st = len(data_hour)
        overload_cnt = len(hour_all[hour_all['avg_trips'] >= 15])
        busy_cnt = len(hour_all[(hour_all['avg_trips'] >= 7) & (hour_all['avg_trips'] < 15)])
        top_station = data_hour.sort_values('avg_trips', ascending=False).iloc[0] if len(data_hour) > 0 else None

        # Nhãn giai đoạn nhịp điệu đô thị
        if 7 <= h_val <= 9:
            period_badge = "🔥 Cao điểm sáng (Triều dâng vào Manhattan)"
        elif 17 <= h_val <= 19:
            period_badge = "🌇 Cao điểm chiều (Đảo chiều về khu dân cư)"
        elif 0 <= h_val <= 5:
            period_badge = "🌙 Ban đêm (Nhu cầu thấp, thời điểm Rebalance lý tưởng)"
        else:
            period_badge = "☀️ Ban ngày (Lưu lượng di chuyển ổn định)"

        # Thẻ thông tin nhanh (KPI Cards)
        kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
        with kpi_col1:
            st.markdown(f"""
            <div style="background: white; border-radius: 10px; padding: 12px 16px; border: 1px solid #E2E8F0; box-shadow: 0 2px 6px rgba(0,0,0,0.03);">
                <div style="font-size: 0.72rem; color: #64748B; font-weight: 700; text-transform: uppercase;">Khung giờ & Nhịp độ</div>
                <div style="font-size: 1.35rem; font-weight: 800; color: #0F172A; margin: 2px 0;">{h_val:02d}:00 - {h_val:02d}:59</div>
                <div style="font-size: 0.75rem; color: #2563EB; font-weight: 600;">{period_badge}</div>
            </div>
            """, unsafe_allow_html=True)
        with kpi_col2:
            st.markdown(f"""
            <div style="background: white; border-radius: 10px; padding: 12px 16px; border: 1px solid #E2E8F0; box-shadow: 0 2px 6px rgba(0,0,0,0.03);">
                <div style="font-size: 0.72rem; color: #64748B; font-weight: 700; text-transform: uppercase;">Trạm đang hiển thị</div>
                <div style="font-size: 1.35rem; font-weight: 800; color: #0F172A; margin: 2px 0;">{total_st} <span style="font-size: 0.85rem; font-weight: 600; color: #64748B;">/ 400 trạm</span></div>
                <div style="font-size: 0.75rem; color: #059669; font-weight: 600;">Toàn khu Manhattan & Brooklyn</div>
            </div>
            """, unsafe_allow_html=True)
        with kpi_col3:
            st.markdown(f"""
            <div style="background: #FEF2F2; border-radius: 10px; padding: 12px 16px; border: 1px solid #FECACA; box-shadow: 0 2px 6px rgba(0,0,0,0.03);">
                <div style="font-size: 0.72rem; color: #991B1B; font-weight: 700; text-transform: uppercase;">Cảnh báo quá tải (&ge; 15 lượt/h)</div>
                <div style="font-size: 1.35rem; font-weight: 800; color: #DC2626; margin: 2px 0;">{overload_cnt} <span style="font-size: 0.85rem; font-weight: 600; color: #991B1B;">trạm khẩn cấp</span></div>
                <div style="font-size: 0.75rem; color: #B91C1C; font-weight: 600;">Cần xe tải điều phối tiếp tế xe</div>
            </div>
            """, unsafe_allow_html=True)
        with kpi_col4:
            top_name = top_station['station_name'] if top_station is not None else "N/A"
            top_val = top_station['avg_trips'] if top_station is not None else 0
            top_name_short = (top_name[:22] + "...") if len(top_name) > 24 else top_name
            st.markdown(f"""
            <div style="background: white; border-radius: 10px; padding: 12px 16px; border: 1px solid #E2E8F0; box-shadow: 0 2px 6px rgba(0,0,0,0.03);">
                <div style="font-size: 0.72rem; color: #64748B; font-weight: 700; text-transform: uppercase;">Điểm nóng số 1</div>
                <div style="font-size: 1.35rem; font-weight: 800; color: #D97706; margin: 2px 0;">{top_val:.1f} <span style="font-size: 0.85rem; font-weight: 600; color: #64748B;">lượt/h</span></div>
                <div style="font-size: 0.75rem; color: #475569; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;" title="{top_name}">{top_name_short}</div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")

        # Khởi tạo bản đồ Folium theo lựa chọn
        if map_style == "🗺️ Bản đồ phố OpenStreetMap":
            m = folium.Map(location=[40.738, -73.985], zoom_start=13, tiles="OpenStreetMap")
        elif map_style == "🛰️ Ảnh vệ tinh thực tế Esri":
            m = folium.Map(location=[40.738, -73.985], zoom_start=13, tiles=None)
            folium.TileLayer(
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                attr="Esri World Imagery",
                name="Ảnh Vệ Tinh (Esri)"
            ).add_to(m)
            folium.TileLayer(
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
                attr="Esri Labels",
                name="Địa danh & Tên đường",
                overlay=True
            ).add_to(m)
        elif map_style == "🛣️ Bản đồ giao thông Esri":
            m = folium.Map(location=[40.738, -73.985], zoom_start=13, tiles=None)
            folium.TileLayer(
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
                attr="Esri World Street Map",
                name="Bản đồ Giao thông Esri"
            ).add_to(m)
        else:
            m = folium.Map(location=[40.738, -73.985], zoom_start=13, tiles=None)
            folium.TileLayer(
                tiles="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png",
                attr="&copy; OpenStreetMap &copy; CARTO",
                name="Carto Voyager"
            ).add_to(m)

        show_heat = "Nhiệt" in view_mode
        show_markers = "Trạm" in view_mode

        # 1. LỚP BẢN ĐỒ NHIỆT MẬT ĐỘ (HEATMAP)
        if show_heat and len(data_hour) > 0:
            heat_data = [[float(r.lat), float(r.lng), float(r.avg_trips)] for r in data_hour.itertuples()]
            HeatMap(
                heat_data,
                radius=22,
                blur=16,
                min_opacity=0.4,
                max_zoom=15,
                gradient={0.2: '#2563EB', 0.45: '#10B981', 0.70: '#F59E0B', 0.88: '#EF4444', 1.0: '#B91C1C'},
                name="Bản đồ nhiệt mật độ (Heatmap)"
            ).add_to(m)

        # 2. LỚP ĐIỂM TRẠM CHI TIẾT (MARKERS)
        if show_markers and len(data_hour) > 0:
            max_trips = max(1.0, data_hour['avg_trips'].max())
            for r in data_hour.itertuples():
                if r.avg_trips >= 15:
                    border_color = "#DC2626"
                    fill_color = "#EF4444"
                    status_txt = "🚨 NGUY CƠ CHÁY XE (QUÁ TẢI)"
                elif r.avg_trips >= 7:
                    border_color = "#D97706"
                    fill_color = "#F59E0B"
                    status_txt = "⚠️ LƯU LƯỢNG BẬN RỘN"
                else:
                    border_color = "#2563EB"
                    fill_color = "#3B82F6"
                    status_txt = "✅ HOẠT ĐỘNG ỔN ĐỊNH"

                # Kích thước bán kính tỷ lệ theo mật độ
                radius = 4.0 + (float(r.avg_trips) / max_trips) * 8.0

                popup_html = f"""
                <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; font-size: 12px; width: 230px; line-height: 1.45;">
                    <div style="font-weight: 800; color: #0F172A; font-size: 13px; margin-bottom: 2px;">{r.station_name}</div>
                    <div style="color: #64748B; font-size: 11px;">Mã trạm: <b>{r.station_id}</b> | Tọa độ: {r.lat:.4f}, {r.lng:.4f}</div>
                    <hr style="margin: 6px 0; border: none; border-top: 1px solid #E2E8F0;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                        <span style="color: #475569;">Nhu cầu dự kiến:</span>
                        <span style="font-size: 14px; font-weight: 800; color: {fill_color};">{r.avg_trips:.1f} lượt/h</span>
                    </div>
                    <div style="background: {fill_color}18; color: {border_color}; padding: 4px 8px; border-radius: 6px; font-weight: 700; font-size: 11px; text-align: center;">
                        {status_txt}
                    </div>
                </div>
                """

                folium.CircleMarker(
                    location=[r.lat, r.lng],
                    radius=radius,
                    popup=folium.Popup(popup_html, max_width=260),
                    tooltip=f"📍 {r.station_name} ({r.avg_trips:.1f} lượt/h)",
                    color=border_color,
                    fill=True,
                    fill_color=fill_color,
                    fill_opacity=0.72 if show_heat else 0.88,
                    weight=1.5
                ).add_to(m)

        folium.LayerControl(position="topright", collapsed=True).add_to(m)

        st_folium(m, use_container_width=True, height=640, returned_objects=[])

        # Chú thích bản đồ & Hướng dẫn tương tác
        st.markdown("""
        <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px 18px; margin-top: 12px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
            <div style="display: flex; gap: 20px; font-size: 0.86rem; color: #334155;">
                <span style="display: inline-flex; align-items: center; gap: 6px;"><span style="display: inline-block; width: 12px; height: 12px; border-radius: 50%; background: #EF4444; border: 2px solid #DC2626;"></span> <b>Đỏ:</b> Quá tải / Cháy xe (&ge; 15 lượt/h)</span>
                <span style="display: inline-flex; align-items: center; gap: 6px;"><span style="display: inline-block; width: 12px; height: 12px; border-radius: 50%; background: #F59E0B; border: 2px solid #D97706;"></span> <b>Cam:</b> Bận rộn (7 - 15 lượt/h)</span>
                <span style="display: inline-flex; align-items: center; gap: 6px;"><span style="display: inline-block; width: 12px; height: 12px; border-radius: 50%; background: #3B82F6; border: 2px solid #2563EB;"></span> <b>Xanh:</b> Ổn định (&lt; 7 lượt/h)</span>
                <span style="display: inline-flex; align-items: center; gap: 6px;"><span style="display: inline-block; width: 24px; height: 12px; border-radius: 3px; background: linear-gradient(90deg, #2563EB, #10B981, #F59E0B, #EF4444);"></span> <b>Heatmap:</b> Mật độ dòng xe</span>
            </div>
            <div style="font-size: 0.80rem; color: #64748B;">
                💡 <i>Mẹo: Nhấp vào từng điểm trạm để xem chi tiết số liệu, hoặc phóng to / thu nhỏ để quan sát các tuyến đường, cầu và công viên New York.</i>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.warning("Chưa có dữ liệu `station_hour_avg.parquet`.")

# ----------------------------------------------------
# TAB 3: ĐIỂM NÓNG TRẠM (HOTSPOTS)
# ----------------------------------------------------
with tab3:
    st.markdown('<div class="box-title">Phân tích Top Trạm Trọng điểm & Điểm nóng Giao thông</div>', unsafe_allow_html=True)
    
    if df_station is not None:
        col_s1, col_s2 = st.columns([3, 2])
        with col_s1:
            with st.container(border=True):
                df_bar_plot = df_station.sort_values('total_trips', ascending=True).reset_index(drop=True)
                n_bars = len(df_bar_plot)
                bar_palette = []
                for i_b in range(n_bars):
                    rank_from_top = n_bars - i_b
                    if rank_from_top == 1:
                        bar_palette.append('#DC2626')
                    elif rank_from_top <= 3:
                        bar_palette.append('#EA580C')
                    elif rank_from_top <= 10:
                        bar_palette.append('#0B4DA2')
                    else:
                        bar_palette.append('#3B82F6')

                fig_bar_st = go.Figure(go.Bar(
                    x=df_bar_plot['total_trips'],
                    y=df_bar_plot['station_name'],
                    orientation='h',
                    marker=dict(color=bar_palette, line=dict(width=0)),
                    text=[f"<b>{int(v):,}</b>" for v in df_bar_plot['total_trips']],
                    textposition='outside',
                    textfont=dict(size=11.5, color='#0F172A'),
                    hovertemplate='<b>%{y}</b><br>Tổng lượt thuê: %{x:,}<extra></extra>'
                ))
                max_x_val = float(df_bar_plot['total_trips'].max()) if n_bars > 0 else 1000.0
                fig_bar_st.update_layout(
                    title=dict(
                        text='<b>Top 20 Trạm có lượt thuê lớn nhất toàn hệ thống</b>',
                        font=dict(size=15, color='#0F172A'),
                        x=0
                    ),
                    plot_bgcolor='#FFFFFF',
                    paper_bgcolor='#FFFFFF',
                    height=585,
                    margin=dict(l=10, r=55, t=42, b=15),
                    xaxis=dict(
                        title=dict(text='Tổng lượt thuê', font=dict(size=12.5, color='#1E293B')),
                        tickfont=dict(size=11.5, color='#1E293B'),
                        showgrid=True,
                        gridcolor='#E2E8F0',
                        zeroline=False,
                        range=[0, max_x_val * 1.14]
                    ),
                    yaxis=dict(
                        title='',
                        tickfont=dict(size=12, color='#0F172A'),
                        showgrid=False
                    )
                )
                st.plotly_chart(fig_bar_st, use_container_width=True)

        with col_s2:
            df_st_sorted = df_station.sort_values('total_trips', ascending=False).reset_index(drop=True)
            max_st_trips = float(df_st_sorted['total_trips'].max()) if len(df_st_sorted) > 0 else 1.0

            st_rows_html = []
            for idx_s, row_s in df_st_sorted.iterrows():
                rank_num = idx_s + 1
                trips_val = int(row_s['total_trips'])
                pct_w = min(100.0, (trips_val / max_st_trips) * 100.0)
                if rank_num == 1:
                    rank_badge = '<span style="background:#FEF3C7;color:#B45309;padding:3px 8px;border-radius:999px;font-weight:800;font-size:0.76rem;">🥇 #1</span>'
                    bar_col = '#DC2626'
                elif rank_num == 2:
                    rank_badge = '<span style="background:#F1F5F9;color:#334155;padding:3px 8px;border-radius:999px;font-weight:800;font-size:0.76rem;">🥈 #2</span>'
                    bar_col = '#EA580C'
                elif rank_num == 3:
                    rank_badge = '<span style="background:#FFEDD5;color:#9A3412;padding:3px 8px;border-radius:999px;font-weight:800;font-size:0.76rem;">🥉 #3</span>'
                    bar_col = '#D97706'
                else:
                    rank_badge = f'<span style="color:#64748B;font-weight:700;font-size:0.80rem;">#{rank_num}</span>'
                    bar_col = '#0B4DA2' if rank_num <= 10 else '#64748B'

                row_bg = '#FFFBEB' if rank_num == 1 else ('#FFFFFF' if idx_s % 2 == 0 else '#F8FAFC')
                st_rows_html.append(
                    f'<tr style="background:{row_bg};border-bottom:1px solid #E2E8F0;">'
                    f'<td style="padding:10px 10px;text-align:center;white-space:nowrap;">{rank_badge}</td>'
                    f'<td style="padding:10px 10px;">'
                    f'<div style="font-weight:700;color:#0F172A;font-size:0.86rem;line-height:1.25;">{row_s["station_name"]}</div>'
                    f'<div style="font-size:0.73rem;color:#64748B;margin-top:2px;">ID: {row_s["station_id"]} • {float(row_s["lat"]):.4f}, {float(row_s["lng"]):.4f}</div>'
                    f'</td>'
                    f'<td style="padding:10px 12px;text-align:right;min-width:110px;">'
                    f'<div style="font-weight:800;color:#0F172A;font-size:0.88rem;">{trips_val:,}</div>'
                    f'<div style="width:100%;height:5px;background:#E2E8F0;border-radius:999px;margin-top:4px;overflow:hidden;">'
                    f'<div style="width:{pct_w:.1f}%;height:100%;background:{bar_col};border-radius:999px;"></div>'
                    f'</div>'
                    f'</td>'
                    f'</tr>'
                )

            st_table_html = (
                '<div style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:14px;box-shadow:0 4px 14px rgba(15,23,42,0.04);overflow:hidden;">'
                '<div style="display:flex;align-items:center;justify-content:space-between;padding:12px 16px;background:#0F172A;color:#FFFFFF;">'
                '<span style="font-weight:700;font-size:0.92rem;">📍 Bảng xếp hạng Top 20 Trạm</span>'
                '<span style="background:rgba(255,255,255,0.14);color:#E2E8F0;font-size:0.72rem;font-weight:700;padding:3px 9px;border-radius:999px;">NYC HOTSPOTS</span>'
                '</div>'
                '<div style="max-height:535px;overflow-y:auto;">'
                '<table style="width:100%;border-collapse:collapse;">'
                '<thead style="position:sticky;top:0;z-index:2;background:#F1F5F9;border-bottom:1px solid #CBD5E1;">'
                '<tr style="color:#475569;font-size:0.74rem;text-transform:uppercase;letter-spacing:0.04em;">'
                '<th style="padding:8px 10px;text-align:center;width:62px;">Hạng</th>'
                '<th style="padding:8px 10px;text-align:left;">Trạm &amp; Tọa độ GPS</th>'
                '<th style="padding:8px 12px;text-align:right;">Tổng lượt</th>'
                '</tr></thead>'
                '<tbody>' + "".join(st_rows_html) + '</tbody>'
                '</table></div></div>'
            )
            st.markdown(st_table_html, unsafe_allow_html=True)
    else:
        st.info("Chưa có dữ liệu `by_station.parquet`.")

# ----------------------------------------------------
# TAB 4: ĐẤU TRƯỜNG MÔ HÌNH (BENCHMARK)
# ----------------------------------------------------
with tab4:
    st.markdown('<div class="box-title">Bảng Xếp hạng & Đánh giá Hiệu năng Mô hình Máy học (Spark MLlib)</div>', unsafe_allow_html=True)
    
    # Bổ sung 2 mô hình cơ sở vào bảng so sánh
    base_rows = [
        {'model': 'Seasonal Naive (lag168)', 'params': "h=168h", 'mae': 2.391, 'rmse': 3.791, 'r2': 0.3256, 'wmape': 60.69, 'fit_time_s': 0.0},
        {'model': 'Historical Mean', 'params': "Trạm x Thứ x Giờ", 'mae': 2.109, 'rmse': 3.350, 'r2': 0.4734, 'wmape': 53.53, 'fit_time_s': 0.0}
    ]
    
    if df_metrics is not None:
        combined_metrics = pd.concat([pd.DataFrame(base_rows), df_metrics], ignore_index=True)
    else:
        combined_metrics = pd.DataFrame(base_rows)

    combined_metrics = combined_metrics.sort_values('rmse', ascending=True)

    col_m1, col_m2 = st.columns([3, 2])
    with col_m1:
        fig_rmse = px.bar(
            combined_metrics, x='model', y='rmse',
            color='model',
            title="<b>So sánh Sai số RMSE giữa các Mô hình (Càng thấp càng chuẩn xác)</b>",
            labels={'model': 'Thuật toán', 'rmse': 'RMSE (Lượt xe)'},
            text_auto='.3f'
        )
        fig_rmse.update_layout(plot_bgcolor='white', showlegend=False, height=380)
        fig_rmse.add_hline(y=3.791, line_dash="dash", line_color="#EF4444", annotation_text="Mốc Seasonal Naive (3.791)")
        st.plotly_chart(fig_rmse, use_container_width=True)

    with col_m2:
        fig_r2 = px.bar(
            combined_metrics, x='model', y='r2',
            color='model',
            title="<b>Hệ số Xác định R² (Khả năng giải thích quy luật)</b>",
            labels={'model': 'Thuật toán', 'r2': 'R²'},
            text_auto='.3f'
        )
        fig_r2.update_layout(plot_bgcolor='white', showlegend=False, height=380)
        st.plotly_chart(fig_r2, use_container_width=True)

    st.markdown("---")
    st.markdown('<div class="box-title" style="font-size: 1.05rem;">Bảng Đấu trường Hiệu năng Mô hình (Leaderboard Benchmark - Validation Set):</div>', unsafe_allow_html=True)
    
    # Chuẩn bị HTML render bảng thẩm mỹ cao phong cách Enterprise Leaderboard
    df_table = combined_metrics.sort_values('rmse', ascending=True).reset_index(drop=True)
    naive_rmse = 3.791
    
    table_rows = []
    for idx, r in df_table.iterrows():
        m_name = str(r['model'])
        mae_v = f"{float(r['mae']):.3f}"
        rmse_v = f"{float(r['rmse']):.3f}"
        r2_v = f"{float(r['r2']):.4f}"
        wmape_v = f"{float(r['wmape']):.2f}%"
        fit_v = f"{float(r['fit_time_s']):.1f}s"
        
        is_champion = (idx == 0)
        is_baseline = "Seasonal Naive" in m_name or "Historical Mean" in m_name
        
        row_class = "row-champion" if is_champion else ("row-baseline" if is_baseline else "")
        
        # Rank pill logic
        if is_champion:
            rank_badge = '<span class="rank-pill rank-1">#1</span>'
        elif not is_baseline:
            model_rank = idx + 1
            if model_rank == 2:
                rank_badge = '<span class="rank-pill rank-2">#2</span>'
            elif model_rank == 3:
                rank_badge = '<span class="rank-pill rank-3">#3</span>'
            else:
                rank_badge = f'<span class="rank-pill rank-other">#{model_rank}</span>'
        else:
            rank_badge = '<span class="rank-pill rank-base">MỐC</span>'
            
        # Model tags
        if "Random Forest" in m_name:
            tag_markup = '<span class="tag-model-type tag-tree">Tree Ensemble</span><span class="badge-champion">CHAMPION</span>'
        elif "GBT" in m_name:
            tag_markup = '<span class="tag-model-type tag-tree">Gradient Boosting</span>'
        elif "Decision Tree" in m_name:
            tag_markup = '<span class="tag-model-type tag-tree">Decision Tree</span>'
        elif "Lasso" in m_name:
            tag_markup = '<span class="tag-model-type tag-linear">Hồi quy L1</span>'
        elif "Ridge" in m_name:
            tag_markup = '<span class="tag-model-type tag-linear">Hồi quy L2</span>'
        elif "Linear" in m_name:
            tag_markup = '<span class="tag-model-type tag-linear">Hồi quy Tuyến tính OLS</span>'
        elif "Seasonal Naive" in m_name:
            tag_markup = '<span class="tag-model-type tag-base">Baseline Naive (lag168)</span>'
        else:
            tag_markup = '<span class="tag-model-type tag-base">Baseline Thống kê</span>'
            
        # So sánh cải thiện sai số với mô hình gốc
        pct_diff = (1.0 - (float(r['rmse']) / naive_rmse)) * 100
        if is_champion:
            imp_badge = f'<span class="improve-chip">-{pct_diff:.1f}%</span>'
            rmse_display = f'<span class="val-best">{rmse_v}</span>'
            mae_display = f'<span class="val-best">{mae_v}</span>'
        elif not is_baseline:
            imp_badge = f'<span style="color: #16A34A; font-size: 0.82rem; font-weight: 700;">-{pct_diff:.1f}%</span>'
            rmse_display = f'<b>{rmse_v}</b>'
            mae_display = f'{mae_v}'
        else:
            imp_badge = '<span style="color: #94A3B8; font-size: 0.78rem;">Chuẩn gốc</span>' if "Seasonal Naive" in m_name else f'<span style="color: #64748B; font-size: 0.8rem;">-{pct_diff:.1f}%</span>'
            rmse_display = f'{rmse_v}'
            mae_display = f'{mae_v}'
            
        row_str = (
            f'<tr class="{row_class}">'
            f'<td style="text-align: center;">{rank_badge}</td>'
            f'<td><b>{m_name}</b> {tag_markup}</td>'
            f'<td class="text-right">{mae_display}</td>'
            f'<td class="text-right">{rmse_display}</td>'
            f'<td class="text-right">{imp_badge}</td>'
            f'<td class="text-right"><b>{r2_v}</b></td>'
            f'<td class="text-right">{wmape_v}</td>'
            f'<td class="text-right" style="color: #64748B; font-size: 0.82rem;">{fit_v}</td>'
            f'</tr>'
        )
        table_rows.append(row_str)
        
    table_header = (
        '<div class="benchmark-table-card">'
        '<table class="benchmark-table">'
        '<thead><tr>'
        '<th style="width: 65px; text-align: center;">Hạng</th>'
        '<th>Thuật toán Mô hình</th>'
        '<th class="text-right">MAE <span style="font-weight: 400; opacity: 0.8; font-size: 0.7rem;">(Lượt)</span></th>'
        '<th class="text-right">RMSE <span style="font-weight: 400; opacity: 0.8; font-size: 0.7rem;">(Lượt)</span></th>'
        '<th class="text-right">Cải thiện RMSE</th>'
        '<th class="text-right">R² <span style="font-weight: 400; opacity: 0.8; font-size: 0.7rem;">(Độ khớp)</span></th>'
        '<th class="text-right">WMAPE</th>'
        '<th class="text-right">Thời gian Fit</th>'
        '</tr></thead>'
        '<tbody>'
    )
    table_footer = '</tbody></table></div>'
    table_html = table_header + "".join(table_rows) + table_footer
    st.markdown(table_html, unsafe_allow_html=True)

    # Explainable AI: Feature Importance của Random Forest (đặt trên phần Tổng kết & Kết luận)
    if model_artifact is not None and 'model' in model_artifact and hasattr(model_artifact['model'], 'feature_importances_'):
        st.markdown('<div style="margin-top: 16px;"></div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(
                '<div class="sim-header"><span>🔍 Giải thích Mô hình (Explainable AI) — Mức độ Quan trọng của 16 Đặc trưng</span>'
                '<span class="sim-tag-live">Random Forest Feature Importance</span></div>',
                unsafe_allow_html=True
            )
            feat_labels = {
                'lag_1': 'lag_1 • 1 giờ trước',
                'roll_mean_3': 'roll_mean_3 • TB 3 giờ gần nhất',
                'station_mean': 'station_mean • TB lịch sử trạm',
                'lag_24': 'lag_24 • Cùng giờ hôm trước',
                'lag_168': 'lag_168 • Cùng giờ tuần trước',
                'hour_sin': 'hour_sin • Chu kỳ giờ (Sin)',
                'hour_cos': 'hour_cos • Chu kỳ giờ (Cos)',
                'hour': 'hour • Khung giờ (0-23)',
                'is_peak': 'is_peak • Giờ cao điểm',
                'dow_sin': 'dow_sin • Chu kỳ thứ (Sin)',
                'dow_cos': 'dow_cos • Chu kỳ thứ (Cos)',
                'dow': 'dow • Thứ trong tuần',
                'is_weekend': 'is_weekend • Cuối tuần',
                'lat': 'lat • Vĩ độ trạm',
                'lng': 'lng • Kinh độ trạm',
                'month': 'month • Tháng trong năm'
            }
            feat_groups = {
                'lag_1': 'Biến trễ & trượt', 'lag_24': 'Biến trễ & trượt',
                'lag_168': 'Biến trễ & trượt', 'roll_mean_3': 'Biến trễ & trượt',
                'hour_sin': 'Chu kỳ Sin/Cos', 'hour_cos': 'Chu kỳ Sin/Cos',
                'dow_sin': 'Chu kỳ Sin/Cos', 'dow_cos': 'Chu kỳ Sin/Cos',
                'hour': 'Biến lịch', 'dow': 'Biến lịch', 'month': 'Biến lịch',
                'is_weekend': 'Biến lịch', 'is_peak': 'Biến lịch',
                'lat': 'Không gian & trạm', 'lng': 'Không gian & trạm', 'station_mean': 'Không gian & trạm'
            }
            rf_feats = model_artifact.get('features', [])
            rf_imps = model_artifact['model'].feature_importances_ * 100.0
            df_imp_all = pd.DataFrame({
                'raw': rf_feats,
                'Đặc trưng': [feat_labels.get(f, f) for f in rf_feats],
                'Nhóm': [feat_groups.get(f, 'Khác') for f in rf_feats],
                'Tầm quan trọng (%)': rf_imps
            }).sort_values('Tầm quan trọng (%)', ascending=False).reset_index(drop=True)

            col_fi_bar, col_fi_donut = st.columns([7, 5], gap="large")

            with col_fi_bar:
                df_top8 = df_imp_all.head(8).iloc[::-1].reset_index(drop=True)
                bar_colors = ['#94A3B8', '#94A3B8', '#64748B', '#64748B', '#38BDF8', '#0EA5E9', '#2563EB', '#1E3A8A']
                fig_imp = go.Figure(go.Bar(
                    x=df_top8['Tầm quan trọng (%)'],
                    y=df_top8['Đặc trưng'],
                    orientation='h',
                    marker=dict(color=bar_colors[:len(df_top8)], line=dict(width=0)),
                    text=[f"<b>{v:.1f}%</b>" for v in df_top8['Tầm quan trọng (%)']],
                    textposition='outside',
                    textfont=dict(size=12, color='#0F172A'),
                    hovertemplate='<b>%{y}</b><br>Đóng góp: %{x:.2f}%<extra></extra>'
                ))
                fig_imp.update_layout(
                    title=dict(text='Top 8 Đặc trưng Ảnh hưởng Mạnh nhất', font=dict(size=13, color='#334155'), x=0),
                    height=330,
                    margin=dict(l=10, r=55, t=35, b=15),
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    xaxis=dict(
                        showgrid=True, gridcolor='#F1F5F9', zeroline=False,
                        range=[0, max(62, float(df_top8['Tầm quan trọng (%)'].max()) + 10)],
                        title=dict(text='Tỷ trọng đóng góp (%)', font=dict(size=11, color='#64748B')),
                        tickfont=dict(size=11, color='#64748B')
                    ),
                    yaxis=dict(showgrid=False, tickfont=dict(size=12, color='#1E293B'))
                )
                st.plotly_chart(fig_imp, use_container_width=True)

            with col_fi_donut:
                df_grp = df_imp_all.groupby('Nhóm', as_index=False)['Tầm quan trọng (%)'].sum().sort_values('Tầm quan trọng (%)', ascending=False)
                grp_color_map = {
                    'Biến trễ & trượt': '#2563EB',
                    'Chu kỳ Sin/Cos': '#7C3AED',
                    'Biến lịch': '#F59E0B',
                    'Không gian & trạm': '#10B981'
                }
                fig_grp = go.Figure(go.Pie(
                    labels=df_grp['Nhóm'],
                    values=df_grp['Tầm quan trọng (%)'],
                    hole=0.60,
                    marker=dict(colors=[grp_color_map.get(g, '#94A3B8') for g in df_grp['Nhóm']], line=dict(color='white', width=2)),
                    textinfo='percent',
                    textposition='outside',
                    textfont=dict(size=11, color='#1E293B'),
                    hovertemplate='<b>%{label}</b><br>Tổng đóng góp: %{value:.1f}%<extra></extra>'
                ))
                top3_sum = float(df_imp_all.head(3)['Tầm quan trọng (%)'].sum())
                fig_grp.update_layout(
                    title=dict(text='Phân bổ theo 4 Nhóm Đặc trưng', font=dict(size=13, color='#334155'), x=0.5),
                    height=225,
                    margin=dict(l=10, r=10, t=35, b=5),
                    showlegend=True,
                    legend=dict(orientation='h', yanchor='bottom', y=-0.22, xanchor='center', x=0.5, font=dict(size=10.5)),
                    annotations=[dict(text=f"<b>{top3_sum:.1f}%</b><br><span style='font-size:10px;color:#64748B'>Top 3 Lags</span>", x=0.5, y=0.5, font_size=15, font_color='#1E3A8A', showarrow=False)]
                )
                st.plotly_chart(fig_grp, use_container_width=True)
                st.markdown(
                    f'<div style="background:#EFF6FF;border-left:4px solid #2563EB;border-radius:8px;padding:10px 12px;font-size:0.82rem;color:#1E3A8A;line-height:1.45;margin-top:4px;">'
                    f'<b>💡 Nhận định XAI:</b> Ba biến trễ (<b>lag_1</b>, <b>lag_168</b>, <b>lag_24</b>) chi phối <b>{top3_sum:.1f}%</b> quyết định dự báo, khẳng định tính quán tính ngắn hạn và chu kỳ tuần hoàn mạnh mẽ của nhu cầu thuê xe đô thị.'
                    f'</div>',
                    unsafe_allow_html=True
                )

    st.markdown("""
    <div class="content-box" style="border: 1px solid #E2E8F0; background: #FFFFFF; border-radius: 14px; padding: 22px 24px; box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04); margin-top: 16px;">
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; border-bottom: 1px solid #F1F5F9; padding-bottom: 10px;">
            <div style="font-size: 1.05rem; font-weight: 800; color: #0F172A; display: flex; align-items: center; gap: 8px;">
                <span style="font-size: 1.2rem;">📌</span> Tổng kết & Kết luận Rút ra từ Thực nghiệm Mô hình hóa
            </div>
            <span style="background: #EFF6FF; color: #2563EB; font-size: 0.74rem; font-weight: 700; padding: 4px 10px; border-radius: 6px; border: 1px solid #BFDBFE;">EXECUTIVE SUMMARY</span>
        </div>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;">
            <div style="background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 10px; padding: 14px 16px;">
                <div style="font-weight: 800; color: #166534; font-size: 0.92rem; margin-bottom: 6px; display: flex; align-items: center; gap: 6px;">
                    <span>🏆</span> 1. Random Forest - Mô hình Quán quân Toàn diện
                </div>
                <div style="color: #14532D; font-size: 0.86rem; line-height: 1.45;">
                    Đạt sai số thấp nhất toàn hệ thống với <b>RMSE = 2.733</b> lượt/h và <b>MAE = 1.774</b> lượt/h, giúp giảm tới <b>28.0% sai số</b> so với mô hình cơ sở Seasonal Naive và giảm <b>18.4%</b> so với Historical Mean. Hệ số <b>R² = 0.65+</b> khẳng định khả năng khớp dữ liệu tối ưu trên tập kiểm thử độc lập.
                </div>
            </div>
            <div style="background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 10px; padding: 14px 16px;">
                <div style="font-weight: 800; color: #1E40AF; font-size: 0.92rem; margin-bottom: 6px; display: flex; align-items: center; gap: 6px;">
                    <span>📈</span> 2. Bản chất Phi tuyến tính của Nhu cầu Đô thị
                </div>
                <div style="color: #1E3A8A; font-size: 0.86rem; line-height: 1.45;">
                    Nhu cầu thuê xe biến thiên nhảy bậc tại các ngưỡng cao điểm sáng/chiều và thời tiết cực đoan. Các thuật toán nhóm cây (<b>Random Forest & GBT</b>) phân nhánh nhị phân động và biểu quyết quần thể, vượt trội hoàn toàn các mô hình hồi quy tuyến tính (Linear/Lasso/Ridge) vốn bị giới hạn bởi giả định quan hệ phẳng.
                </div>
            </div>
            <div style="background: #FAF5FF; border: 1px solid #E9D5FF; border-radius: 10px; padding: 14px 16px;">
                <div style="font-weight: 800; color: #6B21A8; font-size: 0.92rem; margin-bottom: 6px; display: flex; align-items: center; gap: 6px;">
                    <span>🛡️</span> 3. Đảm bảo Tính khách quan & Chống rò rỉ Dữ liệu
                </div>
                <div style="color: #581C87; font-size: 0.86rem; line-height: 1.45;">
                    Việc tuân thủ nghiêm ngặt kỹ thuật <b>Time-based Split</b> (huấn luyện trên các tháng trước, kiểm thử trên tháng sau) triệt tiêu hoàn toàn rủi ro <i>Data Leakage</i>, bảo đảm mô hình không bị học vẹt hay "nhìn trước tương lai", mang lại độ tin cậy tuyệt đối khi triển khai.
                </div>
            </div>
            <div style="background: #FFFBEB; border: 1px solid #FDE68A; border-radius: 10px; padding: 14px 16px;">
                <div style="font-weight: 800; color: #92400E; font-size: 0.92rem; margin-bottom: 6px; display: flex; align-items: center; gap: 6px;">
                    <span>🚀</span> 4. Khuyến nghị Vận hành Thực tế (Production Ready)
                </div>
                <div style="color: #78350F; font-size: 0.86rem; line-height: 1.45;">
                    Lựa chọn <b>Random Forest</b> làm động cơ dự báo thời gian thực trước 1 giờ (Horizon <i>h = 1</i>). Thời gian suy luận cực nhanh (Inference &lt; 50ms) cho phép tích hợp trực tiếp vào hệ thống sinh lệnh điều phối xe tải cân bằng trạm (Rebalancing Dispatcher) một cách chủ động.
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ----------------------------------------------------
# TAB 5: MÔ PHỎNG DỰ BÁO VÀ HỖ TRỢ ĐIỀU PHỐI (TEST INFERENCE & FUTURE FORECASTING)
# ----------------------------------------------------
with tab5:
    st.markdown('<div class="box-title">Hệ thống Dự báo Nhu cầu & Hỗ trợ Ra quyết định Điều phối (Smart Dispatch Cockpit)</div>', unsafe_allow_html=True)
    st.markdown('<div style="color: #64748B; font-size: 0.92rem; margin-top: -6px; margin-bottom: 16px;">Ứng dụng mô hình Machine Learning phân tán Random Forest (16 đặc trưng chuẩn) phục vụ cả 2 mục đích: Kiểm thử nghiệm thu trên tập Test và Dự báo vận hành trong tương lai.</div>', unsafe_allow_html=True)

    mode_sim = st.radio(
        "Lựa chọn Chế độ Hoạt động:",
        ["🎯 Kiểm thử & Đối chứng Thực nghiệm (Tập Test)", "🔮 Dự báo Vận hành Tương lai (Tùy chọn Ngày & Giờ)"],
        horizontal=True,
        index=0
    )

    col_sim_in, col_sim_out = st.columns([5, 7], gap="large")

    FEATURES = [
        'hour', 'dow', 'month', 'is_weekend', 'is_peak',
        'hour_sin', 'hour_cos', 'dow_sin', 'dow_cos',
        'lag_1', 'lag_24', 'lag_168', 'roll_mean_3',
        'lat', 'lng', 'station_mean'
    ]

    if mode_sim == "🎯 Kiểm thử & Đối chứng Thực nghiệm (Tập Test)":
        with col_sim_in:
            with st.container(border=True):
                st.markdown('<div class="sim-header"><span>Chọn Kịch bản Kiểm thử Thực tế</span><span class="sim-tag-live">Tập Test (Ngày 26-hết tháng)</span></div>', unsafe_allow_html=True)
                
                if df_test_sample is not None and len(df_test_sample) > 0:
                    station_names = sorted(df_test_sample['station_name'].unique().tolist())
                    sel_station = st.selectbox("1. Chọn trạm xe kiểm thử:", station_names, index=0)
                    
                    st_subset = df_test_sample[df_test_sample['station_name'] == sel_station]
                    time_list = st_subset['hour_ts'].tolist()
                    sel_time = st.selectbox("2. Chọn mốc thời gian (Năm-Tháng-Ngày Giờ):", time_list, index=0)
                    
                    row_data = st_subset[st_subset['hour_ts'] == sel_time].iloc[0]
                    
                    c_sub1, c_sub2 = st.columns(2)
                    with c_sub1:
                        st.metric("Khung giờ (h)", f"{int(row_data['hour'])}:00")
                    with c_sub2:
                        st.metric("Thứ trong tuần", f"Thứ {int(row_data['dow'])}" if row_data['dow'] > 1 else "Chủ nhật")

                    c_sub3, c_sub4 = st.columns(2)
                    with c_sub3:
                        st.metric("Lag 1 (1h trước)", f"{int(row_data['lag_1'])} xe")
                    with c_sub4:
                        st.metric("Lag 24 (24h trước)", f"{int(row_data['lag_24'])} xe")

                    c_sub5, c_sub6 = st.columns(2)
                    with c_sub5:
                        st.metric("Lag 168 (1 tuần trước)", f"{int(row_data['lag_168'])} xe")
                    with c_sub6:
                        st.metric("Rolling Mean 3h", f"{row_data['roll_mean_3']:.1f} xe")

                    actual_trips = int(row_data['trips'])
                    sel_hour = int(row_data['hour'])
                    sel_lag1 = int(row_data['lag_1'])
                    
                    feature_vector = pd.DataFrame([row_data[FEATURES].to_dict()])
                    
                    vec_html = (
                        '<div style="background: #F8FAFC; border: 1px dashed #CBD5E1; border-radius: 8px; padding: 10px 12px; margin-top: 10px; font-size: 0.8rem; color: #475569;">'
                        f'<b>Vector 16 đặc trưng chuẩn:</b> Trạm [{sel_station[:18]}...] • {sel_time}:00 • '
                        f'Lag1={int(row_data["lag_1"])} • Lag24={int(row_data["lag_24"])} • Lag168={int(row_data["lag_168"])} • StationMean={row_data["station_mean"]:.1f}'
                        '</div>'
                    )
                    st.markdown(vec_html, unsafe_allow_html=True)
                else:
                    st.warning("Chưa tìm thấy tập mẫu test_sample.parquet. Vui lòng chạy jobs/export_serving_model.py")
                    feature_vector = None
                    actual_trips = 0
                    sel_hour = 9
                    sel_lag1 = 0
                    sel_station = "Chưa nạp dữ liệu"

        # Gọi mô hình Random Forest
        if model_artifact is not None and 'model' in model_artifact and feature_vector is not None:
            model = model_artifact['model']
            raw_pred = model.predict(feature_vector)[0]
            pred_demand = max(0, int(round(raw_pred)))
            test_rmse = model_artifact.get('test_metrics', {}).get('rmse', 3.966)
            model_sub = f"✓ RMSE Test: {test_rmse:.3f}"
        else:
            pred_demand = 0
            model_sub = "N/A"

        with col_sim_out:
            with st.container(border=True):
                st.markdown('<div class="sim-header"><span>Kết quả Suy luận & Đối chiếu Thực tế</span><span class="sim-tag-live">Chân trời h = 1 Giờ</span></div>', unsafe_allow_html=True)
                
                # Đánh giá cảnh báo
                if pred_demand >= 18:
                    status_title = "CẢNH BÁO NHU CẦU CAO"
                    status_desc = "Nguy cơ thiếu xe tại trạm"
                    status_color = "#DC2626"
                elif pred_demand <= 3:
                    status_title = "NHU CẦU THẤP"
                    status_desc = "Trạm vắng khách"
                    status_color = "#16A34A"
                else:
                    status_title = "NHU CẦU TRUNG BÌNH"
                    status_desc = "Vận hành ổn định"
                    status_color = "#0284C7"

                k1, k2, k3, k4 = st.columns(4)
                with k1:
                    st.metric(
                        label="Mô hình Dự báo",
                        value=f"{pred_demand} xe",
                        delta=f"{pred_demand - sel_lag1:+d} so với 1h trước"
                    )
                with k2:
                    err_diff = pred_demand - actual_trips
                    st.metric(
                        label="Thực tế ghi nhận",
                        value=f"{actual_trips} xe",
                        delta=f"Lệch: {err_diff:+d} xe",
                        delta_color="off" if abs(err_diff) <= 2 else "inverse"
                    )
                with k3:
                    st.metric(
                        label="Mức độ Nhu cầu",
                        value=status_title,
                        delta=status_desc,
                        delta_color="off"
                    )
                with k4:
                    st.metric(
                        label="Mô hình Thực thi",
                        value="Random Forest",
                        delta=model_sub,
                        delta_color="normal"
                    )
                
                # Biểu đồ Plotly so sánh 1h trước vs Dự báo vs Thực tế vs Ngưỡng
                df_chart = pd.DataFrame({
                    'Giai đoạn': ['1h trước (Lag 1)', f'Dự báo ({sel_hour}h)', f'Thực tế ({sel_hour}h)', 'Ngưỡng cảnh báo cao'],
                    'Số lượt xe': [sel_lag1, pred_demand, actual_trips, 18],
                })
                
                fig_sim = px.bar(
                    df_chart, x='Số lượt xe', y='Giai đoạn',
                    orientation='h',
                    color='Giai đoạn',
                    color_discrete_map={
                        '1h trước (Lag 1)': '#94A3B8',
                        f'Dự báo ({sel_hour}h)': status_color,
                        f'Thực tế ({sel_hour}h)': '#10B981',
                        'Ngưỡng cảnh báo cao': '#FCA5A5'
                    },
                    text='Số lượt xe'
                )
                fig_sim.update_layout(
                    height=180,
                    margin=dict(l=10, r=20, t=10, b=10),
                    plot_bgcolor='white',
                    showlegend=False,
                    xaxis=dict(showgrid=True, gridcolor="#F1F5F9", range=[0, max(28, pred_demand + 8, actual_trips + 8, sel_lag1 + 8)]),
                    yaxis=dict(showgrid=False)
                )
                fig_sim.update_traces(textposition='outside', textfont=dict(weight="bold"))
                st.plotly_chart(fig_sim, use_container_width=True)
                
                # Phiếu khuyến nghị điều phối
                deadline_hour = sel_hour - 1 if sel_hour > 0 else 23
                if pred_demand >= 18:
                    ticket_html = (
                        f'<div class="dispatch-ticket overload">'
                        f'<span class="ticket-badge overload">LỆNH ĐIỀU PHỐI KHẨN CẤP • MÃ: DISPATCH-NYC-{sel_hour:02d}</span>'
                        f'<div style="font-weight: 700; font-size: 0.96rem; margin-bottom: 6px;">Cảnh báo Cháy xe tại trạm: {sel_station}</div>'
                        f'<div style="font-size: 0.86rem; line-height: 1.5;">'
                        f'• <b>Nguy cơ tác nghiệp:</b> Dự kiến có <b>{pred_demand} lượt lấy xe</b> trong giờ tới (Thực tế: {actual_trips} lượt), vượt ngưỡng cao (18 lượt).<br>'
                        f'• <b>Chỉ thị điều xe:</b> Đề xuất xe tải chuyên dụng bốc chuyển <b>15 - 20 xe</b> từ trạm lân cận sang trước <b>{deadline_hour:02d}:45</b>.<br>'
                        f'• <b>Ưu tiên:</b> Cấp độ 1 (Khẩn cấp phục vụ khung giờ cao điểm).'
                        f'</div></div>'
                    )
                elif pred_demand <= 3:
                    ticket_html = (
                        f'<div class="dispatch-ticket low">'
                        f'<span class="ticket-badge low">THÔNG BÁO TỐI ƯU BÃI CẮM • MÃ: CAPACITY-NYC-{sel_hour:02d}</span>'
                        f'<div style="font-weight: 700; font-size: 0.96rem; margin-bottom: 6px;">Trạm lưu lượng thấp / Sẵn sàng tiếp nhận xe: {sel_station}</div>'
                        f'<div style="font-size: 0.86rem; line-height: 1.5;">'
                        f'• <b>Tình trạng:</b> Dự kiến nhu cầu chỉ khoảng <b>{pred_demand} lượt thuê</b>. Bãi đỗ có nguy cơ bị đầy cắm nếu nhiều khách trả xe về.<br>'
                        f'• <b>Chỉ thị điều xe:</b> Đảm bảo trạm duy trì tối thiểu <b>8 - 10 ổ cắm trống</b> để đón người dùng trả xe, hoặc có thể điều chuyển bớt xe từ trạm này sang các trạm thiếu xe.<br>'
                        f'• <b>Ưu tiên:</b> Cấp độ 3 (Giám sát tự động).'
                        f'</div></div>'
                    )
                else:
                    ticket_html = (
                        f'<div class="dispatch-ticket normal">'
                        f'<span class="ticket-badge normal">TRẠNG THÁI BÌNH THƯỜNG • MÃ: BALANCED-NYC-{sel_hour:02d}</span>'
                        f'<div style="font-weight: 700; font-size: 0.96rem; margin-bottom: 6px;">Trạm vận hành cân bằng: {sel_station}</div>'
                        f'<div style="font-size: 0.86rem; line-height: 1.5;">'
                        f'• <b>Tình trạng:</b> Nhu cầu dự báo đạt <b>{pred_demand} lượt xe</b>, nằm hoàn toàn trong ngưỡng cân bằng tự nhiên của hệ thống.<br>'
                        f'• <b>Chỉ thị điều xe:</b> <b>Không cần can thiệp xe tải vận chuyển</b>. Hệ thống tiếp tục thu thập dữ liệu và cập nhật chu kỳ dự báo cho giờ tiếp theo.<br>'
                        f'• <b>Ưu tiên:</b> Cấp độ 4 (Bình thường).'
                        f'</div></div>'
                    )
                st.markdown(ticket_html, unsafe_allow_html=True)

    else:
        # CHẾ ĐỘ 2: DỰ BÁO VẬN HÀNH TƯƠNG LAI
        with col_sim_in:
            with st.container(border=True):
                st.markdown('<div class="sim-header"><span>Thiết lập Kịch bản Vận hành Tương lai</span><span class="sim-tag-live">Dự báo Chủ động</span></div>', unsafe_allow_html=True)
                
                # Danh sách trạm
                if df_station is not None and len(df_station) > 0:
                    station_options = df_station['station_name'].tolist()
                elif df_test_sample is not None and len(df_test_sample) > 0:
                    station_options = sorted(df_test_sample['station_name'].unique().tolist())
                else:
                    station_options = ["W 21 St & 6 Ave", "1 Ave & E 68 St", "Broadway & E 14 St"]
                
                sel_future_station = st.selectbox("1. Chọn trạm xe cần lập kế hoạch:", station_options, index=0)
                
                # Metadata trạm
                if df_station is not None and sel_future_station in df_station['station_name'].values:
                    st_info = df_station[df_station['station_name'] == sel_future_station].iloc[0]
                    st_lat = float(st_info['lat'])
                    st_lng = float(st_info['lng'])
                elif df_test_sample is not None and sel_future_station in df_test_sample['station_name'].values:
                    st_info = df_test_sample[df_test_sample['station_name'] == sel_future_station].iloc[0]
                    st_lat = float(st_info['lat'])
                    st_lng = float(st_info['lng'])
                else:
                    st_lat, st_lng = 40.7417, -73.9941
                
                # Station mean
                if df_test_sample is not None and sel_future_station in df_test_sample['station_name'].values:
                    st_mean = float(df_test_sample[df_test_sample['station_name'] == sel_future_station]['station_mean'].mean())
                elif df_map is not None and sel_future_station in df_map['station_name'].values:
                    st_mean = float(df_map[df_map['station_name'] == sel_future_station]['avg_trips'].mean())
                else:
                    st_mean = 7.5

                col_fdate, col_fhour = st.columns(2)
                with col_fdate:
                    future_date = st.date_input("2. Chọn ngày dự báo:", value=date.today() + timedelta(days=1))
                with col_fhour:
                    future_hour = st.slider("3. Chọn khung giờ (h):", 0, 23, 17, format="%d:00")
                
                # Tự động tính toán các biến lịch
                f_dow = future_date.weekday() + 1 # 1: Thứ 2, ..., 6: T7, 7: CN
                f_month = future_date.month
                f_is_weekend = 1 if f_dow in [6, 7] else 0
                f_is_peak = 1 if (f_is_weekend == 0 and future_hour in [7, 8, 9, 17, 18, 19]) else 0
                
                # Gợi ý quán tính ngắn hạn
                default_lag1 = max(1, int(round(st_mean * (1.5 if f_is_peak else 0.8))))
                user_lag1 = st.slider("4. Lượt xe 1 giờ trước đó (Quán tính ngắn hạn):", 0, 40, default_lag1, help="Số lượng xe đã được lấy đi trong 1 giờ liền trước đó.")
                
                # Trích xuất vector 16 đặc trưng chuẩn
                f_hour_sin = np.sin(2 * np.pi * future_hour / 24.0)
                f_hour_cos = np.cos(2 * np.pi * future_hour / 24.0)
                f_dow_sin = np.sin(2 * np.pi * (f_dow - 1) / 7.0)
                f_dow_cos = np.cos(2 * np.pi * (f_dow - 1) / 7.0)
                
                f_lag24 = int(round(st_mean * 1.1)) if f_is_peak else int(round(st_mean * 0.9))
                f_lag168 = int(round(st_mean * 1.15)) if f_is_peak else int(round(st_mean * 0.85))
                f_roll3 = (user_lag1 + f_lag24 + f_lag168) / 3.0

                future_vector_dict = {
                    'hour': future_hour, 'dow': f_dow, 'month': f_month,
                    'is_weekend': f_is_weekend, 'is_peak': f_is_peak,
                    'hour_sin': f_hour_sin, 'hour_cos': f_hour_cos,
                    'dow_sin': f_dow_sin, 'dow_cos': f_dow_cos,
                    'lag_1': user_lag1, 'lag_24': f_lag24, 'lag_168': f_lag168,
                    'roll_mean_3': f_roll3,
                    'lat': st_lat, 'lng': st_lng, 'station_mean': st_mean
                }
                feature_vector_future = pd.DataFrame([future_vector_dict])[FEATURES]

                dow_names = ["", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
                vec_f_html = (
                    '<div style="background: #F0FDF4; border: 1px dashed #86EFAC; border-radius: 8px; padding: 10px 12px; margin-top: 10px; font-size: 0.8rem; color: #166534;">'
                    f'<b>Thông số bối cảnh tương lai:</b> {future_date.strftime("%d/%m/%Y")} ({dow_names[f_dow]}) • {future_hour:02d}:00 • '
                    f'{"🔴 Giờ cao điểm" if f_is_peak else "🟢 Bình thường"} • {"Cuối tuần" if f_is_weekend else "Ngày trong tuần"} • Mean Trạm={st_mean:.1f}'
                    '</div>'
                )
                st.markdown(vec_f_html, unsafe_allow_html=True)

        # Gọi mô hình dự báo tương lai
        if model_artifact is not None and 'model' in model_artifact:
            model = model_artifact['model']
            raw_future_pred = model.predict(feature_vector_future)[0]
            future_demand = max(0, int(round(raw_future_pred)))
            test_rmse = model_artifact.get('test_metrics', {}).get('rmse', 3.966)
            model_sub_f = f"Random Forest (RMSE Test: {test_rmse:.3f})"
        else:
            future_demand = 0
            model_sub_f = "Chưa nạp model"

        with col_sim_out:
            with st.container(border=True):
                st.markdown('<div class="sim-header"><span>Dự báo Nhu cầu & Chỉ thị Điều phối Tương lai</span><span class="sim-tag-live">Chân trời h = 1 Giờ</span></div>', unsafe_allow_html=True)
                
                if future_demand >= 18:
                    f_status_title = "CẢNH BÁO CHÁY XE"
                    f_status_desc = "Cần xe tải chở thêm xe đến bù"
                    f_status_color = "#DC2626"
                elif future_demand <= 3:
                    f_status_title = "NHU CẦU THẤP"
                    f_status_desc = "Cần giữ chỗ trống nhận xe trả"
                    f_status_color = "#16A34A"
                else:
                    f_status_title = "VẬN HÀNH CÂN BẰNG"
                    f_status_desc = "Lưu lượng tự nhiên ổn định"
                    f_status_color = "#0284C7"

                kf1, kf2, kf3 = st.columns(3)
                with kf1:
                    st.metric(
                        label=f"Dự báo lúc {future_hour}:00",
                        value=f"{future_demand} xe",
                        delta=f"{future_demand - user_lag1:+d} so với 1h trước"
                    )
                with kf2:
                    st.metric(
                        label="Quán tính 1h trước",
                        value=f"{user_lag1} xe",
                        delta="Đầu vào suy luận"
                    )
                with kf3:
                    st.metric(
                        label="Trạng thái Dự kiến",
                        value=f_status_title,
                        delta=f_status_desc,
                        delta_color="off"
                    )
                
                # Biểu đồ so sánh
                df_fchart = pd.DataFrame({
                    'Giai đoạn': ['1h trước (Quán tính)', f'Dự báo tương lai ({future_hour}h)', 'Ngưỡng cảnh báo cao'],
                    'Số lượt xe': [user_lag1, future_demand, 18],
                })
                fig_fsim = px.bar(
                    df_fchart, x='Số lượt xe', y='Giai đoạn',
                    orientation='h',
                    color='Giai đoạn',
                    color_discrete_map={
                        '1h trước (Quán tính)': '#94A3B8',
                        f'Dự báo tương lai ({future_hour}h)': f_status_color,
                        'Ngưỡng cảnh báo cao': '#FCA5A5'
                    },
                    text='Số lượt xe'
                )
                fig_fsim.update_layout(
                    height=180,
                    margin=dict(l=10, r=20, t=10, b=10),
                    plot_bgcolor='white',
                    showlegend=False,
                    xaxis=dict(showgrid=True, gridcolor="#F1F5F9", range=[0, max(28, future_demand + 8, user_lag1 + 8)]),
                    yaxis=dict(showgrid=False)
                )
                fig_fsim.update_traces(textposition='outside', textfont=dict(weight="bold"))
                st.plotly_chart(fig_fsim, use_container_width=True)

                # Phiếu lệnh điều phối tương lai
                f_deadline_hour = future_hour - 1 if future_hour > 0 else 23
                if future_demand >= 18:
                    f_ticket_html = (
                        f'<div class="dispatch-ticket overload">'
                        f'<span class="ticket-badge overload">KẾ HOẠCH ĐIỀU PHỐI • MÃ: FUTURE-DISPATCH-{future_hour:02d}</span>'
                        f'<div style="font-weight: 700; font-size: 0.96rem; margin-bottom: 6px;">Lập kế hoạch cấp xe cho trạm: {sel_future_station}</div>'
                        f'<div style="font-size: 0.86rem; line-height: 1.5;">'
                        f'• <b>Thời gian dự báo:</b> Khung giờ <b>{future_hour:02d}:00 ngày {future_date.strftime("%d/%m/%Y")}</b>.<br>'
                        f'• <b>Dự báo nhu cầu:</b> Sẽ có khoảng <b>{future_demand} lượt thuê xe</b> (vượt ngưỡng cảnh báo 18 xe).<br>'
                        f'• <b>Chỉ thị kế hoạch:</b> Điều phối xe tải bốc chuyển trước khoảng <b>15 - 20 xe</b> đến trạm này trước <b>{f_deadline_hour:02d}:45</b> để tránh nguy cơ cạn kiệt xe.<br>'
                        f'• <b>Mô hình thực thi:</b> {model_sub_f}.'
                        f'</div></div>'
                    )
                elif future_demand <= 3:
                    f_ticket_html = (
                        f'<div class="dispatch-ticket low">'
                        f'<span class="ticket-badge low">KẾ HOẠCH BÃI CẮM • MÃ: FUTURE-CAPACITY-{future_hour:02d}</span>'
                        f'<div style="font-weight: 700; font-size: 0.96rem; margin-bottom: 6px;">Kế hoạch tiếp nhận xe tại trạm: {sel_future_station}</div>'
                        f'<div style="font-size: 0.86rem; line-height: 1.5;">'
                        f'• <b>Thời gian dự báo:</b> Khung giờ <b>{future_hour:02d}:00 ngày {future_date.strftime("%d/%m/%Y")}</b>.<br>'
                        f'• <b>Dự báo nhu cầu:</b> Nhu cầu thấp (chỉ khoảng <b>{future_demand} lượt thuê</b>).<br>'
                        f'• <b>Chỉ thị kế hoạch:</b> Đảm bảo duy trì tối thiểu <b>8 - 10 ổ cắm trống</b> để đón người dùng trả xe, hoặc có thể điều chuyển bớt xe sang trạm thiếu.<br>'
                        f'• <b>Mô hình thực thi:</b> {model_sub_f}.'
                        f'</div></div>'
                    )
                else:
                    f_ticket_html = (
                        f'<div class="dispatch-ticket normal">'
                        f'<span class="ticket-badge normal">TRẠNG THÁI CÂN BẰNG • MÃ: FUTURE-BALANCED-{future_hour:02d}</span>'
                        f'<div style="font-weight: 700; font-size: 0.96rem; margin-bottom: 6px;">Trạm dự kiến cân bằng: {sel_future_station}</div>'
                        f'<div style="font-size: 0.86rem; line-height: 1.5;">'
                        f'• <b>Thời gian dự báo:</b> Khung giờ <b>{future_hour:02d}:00 ngày {future_date.strftime("%d/%m/%Y")}</b>.<br>'
                        f'• <b>Dự báo nhu cầu:</b> Khoảng <b>{future_demand} lượt thuê</b>, nằm trong ngưỡng vận hành bình thường.<br>'
                        f'• <b>Chỉ thị kế hoạch:</b> Duy trì vận hành tự nhiên, không cần điều xe tải chuyên dụng.<br>'
                        f'• <b>Mô hình thực thi:</b> {model_sub_f}.'
                        f'</div></div>'
                    )
                st.markdown(f_ticket_html, unsafe_allow_html=True)

        # Hàng mở rộng: Đường cong dự báo 24h & Bảng cảnh báo toàn mạng lưới
        if model_artifact is not None and 'model' in model_artifact:
            rf_model = model_artifact['model']
            col_curve, col_network = st.columns([6, 6], gap="large")

            with col_curve:
                with st.container(border=True):
                    st.markdown(
                        f'<div class="sim-header"><span>📈 Đường cong Dự báo 24 Giờ ({future_date.strftime("%d/%m/%Y")})</span>'
                        f'<span class="sim-tag-live">{sel_future_station[:22]}</span></div>',
                        unsafe_allow_html=True
                    )
                    # Lấy trung bình theo giờ của trạm nếu có trong df_map
                    st_hourly_map = {}
                    if df_map is not None and sel_future_station in df_map['station_name'].values:
                        sub_m = df_map[df_map['station_name'] == sel_future_station]
                        st_hourly_map = dict(zip(sub_m['h'].astype(int), sub_m['avg_trips'].astype(float)))

                    rows_24h = []
                    for h_i in range(24):
                        is_pk_h = 1 if (f_is_weekend == 0 and h_i in [7, 8, 9, 17, 18, 19]) else 0
                        base_h = st_hourly_map.get(h_i, st_mean * (1.25 if is_pk_h else 0.85))
                        prev_h = st_hourly_map.get((h_i - 1) % 24, st_mean * 0.9)
                        lag1_h = user_lag1 if h_i == future_hour else int(round(prev_h))
                        lag24_h = int(round(base_h))
                        lag168_h = int(round(base_h * (0.95 if f_is_weekend else 1.05)))
                        rows_24h.append({
                            'hour': h_i,
                            'dow': f_dow,
                            'month': f_month,
                            'is_weekend': f_is_weekend,
                            'is_peak': is_pk_h,
                            'hour_sin': np.sin(2 * np.pi * h_i / 24.0),
                            'hour_cos': np.cos(2 * np.pi * h_i / 24.0),
                            'dow_sin': f_dow_sin,
                            'dow_cos': f_dow_cos,
                            'lag_1': lag1_h,
                            'lag_24': lag24_h,
                            'lag_168': lag168_h,
                            'roll_mean_3': (lag1_h + lag24_h + lag168_h) / 3.0,
                            'lat': st_lat,
                            'lng': st_lng,
                            'station_mean': st_mean
                        })
                    df_24h_in = pd.DataFrame(rows_24h)[FEATURES]
                    preds_24h = np.maximum(0, np.round(rf_model.predict(df_24h_in))).astype(int)
                    preds_24h[future_hour] = future_demand

                    fig_24h = go.Figure()
                    fig_24h.add_trace(go.Scatter(
                        x=list(range(24)),
                        y=preds_24h,
                        mode='lines+markers',
                        name='Dự báo (xe/giờ)',
                        line=dict(color='#2563EB', width=3),
                        fill='tozeroy',
                        fillcolor='rgba(37, 99, 235, 0.12)',
                        marker=dict(size=6, color='#2563EB')
                    ))
                    fig_24h.add_trace(go.Scatter(
                        x=[future_hour],
                        y=[future_demand],
                        mode='markers+text',
                        name='Giờ đang chọn',
                        text=[f"{future_demand} xe"],
                        textposition='top center',
                        marker=dict(size=12, color='#DC2626', line=dict(width=2, color='white'))
                    ))
                    fig_24h.add_hline(
                        y=18,
                        line_dash='dash',
                        line_color='#EF4444',
                        annotation_text='Ngưỡng cảnh báo (18 xe)',
                        annotation_position='top left'
                    )
                    fig_24h.update_layout(
                        height=280,
                        margin=dict(l=10, r=15, t=25, b=10),
                        plot_bgcolor='white',
                        showlegend=False,
                        xaxis=dict(title='Khung giờ trong ngày (0h - 23h)', dtick=3, showgrid=True, gridcolor='#F1F5F9'),
                        yaxis=dict(title='Số lượt dự báo', showgrid=True, gridcolor='#F1F5F9', rangemode='tozero')
                    )
                    st.plotly_chart(fig_24h, use_container_width=True)

            with col_network:
                with st.container(border=True):
                    st.markdown(
                        f'<div class="sim-header"><span>🚨 Cảnh báo Điều phối Toàn mạng lưới ({future_hour:02d}:00)</span>'
                        f'<span class="sim-tag-live">Top 5 Trạm Rủi ro Cao nhất</span></div>',
                        unsafe_allow_html=True
                    )
                    net_stations = df_station if (df_station is not None and len(df_station) > 0) else None
                    if net_stations is not None:
                        net_rows = []
                        net_names = []
                        for _, s_row in net_stations.iterrows():
                            s_name = s_row['station_name']
                            s_lat_i = float(s_row['lat'])
                            s_lng_i = float(s_row['lng'])
                            if df_test_sample is not None and s_name in df_test_sample['station_name'].values:
                                s_mean_i = float(df_test_sample[df_test_sample['station_name'] == s_name]['station_mean'].mean())
                            elif df_map is not None and s_name in df_map['station_name'].values:
                                s_mean_i = float(df_map[df_map['station_name'] == s_name]['avg_trips'].mean())
                            else:
                                s_mean_i = 7.5

                            if df_map is not None and s_name in df_map['station_name'].values:
                                sub_s = df_map[df_map['station_name'] == s_name]
                                s_h_map = dict(zip(sub_s['h'].astype(int), sub_s['avg_trips'].astype(float)))
                                l1_i = user_lag1 if s_name == sel_future_station else int(round(s_h_map.get((future_hour - 1) % 24, s_mean_i)))
                                l24_i = int(round(s_h_map.get(future_hour, s_mean_i)))
                            else:
                                l1_i = user_lag1 if s_name == sel_future_station else int(round(s_mean_i * (1.3 if f_is_peak else 0.85)))
                                l24_i = int(round(s_mean_i * (1.2 if f_is_peak else 0.9)))
                            l168_i = int(round(l24_i * 1.05))
                            net_names.append(s_name)
                            net_rows.append({
                                'hour': future_hour, 'dow': f_dow, 'month': f_month,
                                'is_weekend': f_is_weekend, 'is_peak': f_is_peak,
                                'hour_sin': f_hour_sin, 'hour_cos': f_hour_cos,
                                'dow_sin': f_dow_sin, 'dow_cos': f_dow_cos,
                                'lag_1': l1_i, 'lag_24': l24_i, 'lag_168': l168_i,
                                'roll_mean_3': (l1_i + l24_i + l168_i) / 3.0,
                                'lat': s_lat_i, 'lng': s_lng_i, 'station_mean': s_mean_i
                            })
                        df_net_in = pd.DataFrame(net_rows)[FEATURES]
                        net_preds = np.maximum(0, np.round(rf_model.predict(df_net_in))).astype(int)
                        df_net_res = pd.DataFrame({
                            'Trạm': net_names,
                            'Dự báo': net_preds
                        }).sort_values('Dự báo', ascending=False).head(5).reset_index(drop=True)

                        net_html_rows = []
                        for idx_n, r_n in df_net_res.iterrows():
                            val_p = int(r_n['Dự báo'])
                            if val_p >= 18:
                                badge_n = '<span style="background:#FEE2E2;color:#DC2626;padding:2px 8px;border-radius:6px;font-weight:700;font-size:0.75rem;">🔴 CẦN CẤP XE</span>'
                                act_n = f"Bù +{max(10, val_p - 5)} xe"
                            elif val_p >= 12:
                                badge_n = '<span style="background:#FEF3C7;color:#D97706;padding:2px 8px;border-radius:6px;font-weight:700;font-size:0.75rem;">🟡 THEO DÕI</span>'
                                act_n = "Dự phòng 5-8 xe"
                            else:
                                badge_n = '<span style="background:#DCFCE7;color:#16A34A;padding:2px 8px;border-radius:6px;font-weight:700;font-size:0.75rem;">🟢 CÂN BẰNG</span>'
                                act_n = "Ổn định"
                            net_html_rows.append(
                                f'<tr style="border-bottom:1px solid #F1F5F9;">'
                                f'<td style="padding:8px 6px;font-weight:700;color:#475569;">#{idx_n+1}</td>'
                                f'<td style="padding:8px 6px;font-weight:600;color:#0F172A;">{r_n["Trạm"]}</td>'
                                f'<td style="padding:8px 6px;text-align:right;font-weight:800;color:#1E293B;">{val_p} xe</td>'
                                f'<td style="padding:8px 6px;text-align:center;">{badge_n}</td>'
                                f'<td style="padding:8px 6px;text-align:right;font-size:0.8rem;color:#475569;">{act_n}</td>'
                                f'</tr>'
                            )
                        net_table_html = (
                            '<table style="width:100%;border-collapse:collapse;font-size:0.85rem;margin-top:6px;">'
                            '<thead><tr style="border-bottom:2px solid #E2E8F0;color:#64748B;font-size:0.76rem;text-transform:uppercase;">'
                            '<th style="padding:6px;text-align:left;">Top</th>'
                            '<th style="padding:6px;text-align:left;">Tên trạm</th>'
                            '<th style="padding:6px;text-align:right;">Dự báo</th>'
                            '<th style="padding:6px;text-align:center;">Trạng thái</th>'
                            '<th style="padding:6px;text-align:right;">Khuyến nghị</th>'
                            '</tr></thead><tbody>' + "".join(net_html_rows) + '</tbody></table>'
                            '<div style="margin-top:10px;font-size:0.78rem;color:#64748B;">⚡ Chạy suy luận đồng thời trên Top 20 trạm bận nhất NYC bằng Random Forest (&lt; 20ms).</div>'
                        )
                        st.markdown(net_table_html, unsafe_allow_html=True)
                    else:
                        st.info("Chưa có dữ liệu Top 20 trạm (by_station.parquet).")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #94A3B8; font-size: 0.85rem; padding-bottom: 20px;">
    Đồ án môn Big Data: Phân tích & Dự báo nhu cầu xe đạp công cộng Citi Bike New York • Thực hiện bởi Nhóm Đồ án
</div>
""", unsafe_allow_html=True)
