"""
Apex Mobility & Engineering Ltd. - Dual-Theme UI System
Provides Institutional Light and Premium Dark Terminal themes,
responsive KPI cards, and custom Plotly financial styling.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

# Theme Palette Definitions
THEMES = {
    "Light Institutional": {
        "primary_bg": "#F5F6F8",
        "sidebar_bg": "#172B4D",
        "sidebar_text": "#F1F5F9",
        "card_bg": "#FFFFFF",
        "card_border": "#E2E8F0",
        "text_primary": "#172B4D",
        "text_secondary": "#65758B",
        "accent_primary": "#2878C8",
        "accent_gold": "#D5A63C",
        "primary": "#2878C8",
        "accent": "#2878C8",
        "gold": "#D5A63C",
        "tab_active_bg": "#2878C8",
        "tab_active_text": "#FFFFFF",
        "tab_inactive_text": "#1E293B",
        "success": "#16A34A",
        "warning": "#D97706",
        "danger": "#DC2626",
        "grid_color": "#EAEFF5",
        "table_alt_bg": "#F8FAFC",
        "table_header_bg": "#EEF2F6"
    },
    "Premium Dark Terminal": {
        "primary_bg": "#101820",
        "sidebar_bg": "#0A1016",
        "sidebar_text": "#E2E8F0",
        "card_bg": "#1C2B3A",
        "card_border": "#2A3E52",
        "text_primary": "#F1F5F9",
        "text_secondary": "#94A3B8",
        "accent_primary": "#3285D5",
        "accent_gold": "#F2C14E",
        "primary": "#3285D5",
        "accent": "#3285D5",
        "gold": "#F2C14E",
        "tab_active_bg": "#3285D5",
        "tab_active_text": "#FFFFFF",
        "tab_inactive_text": "#F1F5F9",
        "success": "#22C55E",
        "warning": "#F2C14E",
        "danger": "#EF4444",
        "grid_color": "#233547",
        "table_alt_bg": "#162330",
        "table_header_bg": "#223446"
    }
}


def get_active_theme():
    """Gets the active theme dict from session state or default."""
    theme_name = st.session_state.get("active_theme", "Premium Dark Terminal")
    return THEMES.get(theme_name, THEMES["Premium Dark Terminal"])


def apply_theme(theme_name="Premium Dark Terminal"):
    """Injects reactive CSS styling matching the chosen theme."""
    cfg = THEMES.get(theme_name, THEMES["Premium Dark Terminal"])
    
    css = f"""
    <style>
        /* Base page styling */
        .stApp {{
            background-color: {cfg["primary_bg"]};
            color: {cfg["text_primary"]};
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
        }}
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {{
            background-color: {cfg["sidebar_bg"]};
            border-right: 1px solid {cfg["card_border"]};
        }}
        [data-testid="stSidebar"] * {{
            color: {cfg["sidebar_text"]} !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] div {{
            background-color: #1E3A5F !important;
            color: #FFFFFF !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] > div {{
            border: 1px solid rgba(255, 255, 255, 0.30) !important;
        }}
        [data-testid="stSidebar"] button {{
            background-color: rgba(255, 255, 255, 0.12) !important;
            border: 1px solid rgba(255, 255, 255, 0.25) !important;
        }}
        [data-testid="stSidebar"] code {{
            background-color: rgba(255, 255, 255, 0.14) !important;
            color: #F8FAFC !important;
            padding: 2px 6px;
            border-radius: 4px;
        }}
        [data-testid="stSidebar"] hr {{
            border-color: rgba(255, 255, 255, 0.15) !important;
        }}
        
        /* Header typography */
        .term-header {{
            background-color: {cfg["card_bg"]};
            border: 1px solid {cfg["card_border"]};
            border-left: 4px solid {cfg["accent_gold"]};
            border-radius: 8px;
            padding: 1.1rem 1.4rem;
            margin-bottom: 1.2rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        }}
        .term-title {{
            font-size: 1.65rem;
            font-weight: 700;
            color: {cfg["text_primary"]};
            letter-spacing: -0.02em;
            margin: 0;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .term-subtitle {{
            font-size: 0.90rem;
            color: {cfg["text_secondary"]};
            margin-top: 0.4rem;
        }}
        .term-pill {{
            background-color: {cfg["table_header_bg"]};
            color: {cfg["accent_primary"]};
            padding: 0.2rem 0.55rem;
            border-radius: 4px;
            font-weight: 600;
            font-size: 0.82rem;
            border: 1px solid {cfg["card_border"]};
        }}
        
        /* KPI Cards */
        .kpi-card {{
            background-color: {cfg["card_bg"]};
            border: 1px solid {cfg["card_border"]};
            border-radius: 8px;
            padding: 1.0rem 1.1rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.03);
            margin-bottom: 0.8rem;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);
            border-color: {cfg["accent_primary"]};
        }}
        .kpi-title {{
            font-size: 0.76rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {cfg["text_secondary"]};
            margin-bottom: 0.35rem;
        }}
        .kpi-value {{
            font-size: 1.55rem;
            font-weight: 700;
            color: {cfg["text_primary"]};
            line-height: 1.2;
        }}
        .kpi-subtext {{
            font-size: 0.78rem;
            color: {cfg["text_secondary"]};
            margin-top: 0.35rem;
        }}
        
        /* Tabs styling - High Visibility for Terminal & Institutional */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px !important;
            border-bottom: 2px solid {cfg["card_border"]} !important;
            background-color: {cfg["card_bg"]} !important;
            padding: 8px 12px !important;
            border-radius: 8px 8px 0 0 !important;
        }}
        .stTabs [data-baseweb="tab"] {{
            padding: 9px 18px !important;
            font-size: 0.95rem !important;
            font-weight: 600 !important;
            border-radius: 6px !important;
            background-color: transparent !important;
            border: 1px solid transparent !important;
            transition: all 0.2s ease-in-out !important;
        }}
        .stTabs [data-baseweb="tab"]:hover {{
            background-color: rgba(56, 189, 248, 0.10) !important;
            border-color: {cfg["accent_primary"]} !important;
        }}
        .stTabs [data-baseweb="tab"] p, 
        .stTabs [data-baseweb="tab"] span, 
        .stTabs [data-baseweb="tab"] div {{
            color: {cfg["tab_inactive_text"]} !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            letter-spacing: 0.01em !important;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {cfg["tab_active_bg"]} !important;
            border-color: {cfg["tab_active_bg"]} !important;
            box-shadow: 0 2px 6px rgba(0,0,0,0.2) !important;
        }}
        .stTabs [aria-selected="true"] p, 
        .stTabs [aria-selected="true"] span, 
        .stTabs [aria-selected="true"] div {{
            color: {cfg["tab_active_text"]} !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
        }}
        
        /* Badges */
        .badge-pos {{ color: {cfg["success"]}; font-weight: 600; }}
        .badge-neg {{ color: {cfg["danger"]}; font-weight: 600; }}
        .badge-neutral {{ color: {cfg["text_secondary"]}; font-weight: 600; }}
        .badge-na {{
            background-color: #E2E8F0;
            color: #475569;
            font-weight: 600;
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 0.78rem;
        }}
        
        /* Data tables */
        [data-testid="stDataFrame"] {{
            border: 1px solid {cfg["card_border"]};
            border-radius: 6px;
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_terminal_header(company_name, title, basis, fiscal_year, currency="INR", unit="₹ Crore"):
    """Renders the top executive header banner."""
    cfg = get_active_theme()
    html = f"""
    <div class="term-header">
        <div class="term-title">
            <span>🏢 {company_name}</span>
            <span style="font-size: 0.95rem; font-weight: 600; color: {cfg["accent_gold"]};">⚡ {title}</span>
        </div>
        <div class="term-subtitle">
            Reporting Basis: <span class="term-pill">{basis}</span> &bull; 
            Financial Year: <span class="term-pill">{fiscal_year}</span> &bull; 
            Reporting Currency: <span class="term-pill">{currency}</span> &bull; 
            Presentation Unit: <span class="term-pill">{unit}</span> &bull; 
            Framework: <span class="term-pill">Ind AS Compliant</span>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_kpi_card(title, value, subtext="", delta=None, delta_text="YoY", is_currency=True, unit=None):
    """Renders a responsive corporate financial KPI card."""
    if is_currency and isinstance(value, (int, float)):
        mult = st.session_state.get("unit_mult", 1.0)
        u_lbl = unit or st.session_state.get("unit_short", "₹ Cr")
        formatted_val = f"{u_lbl} {value * mult:,.2f}"
    else:
        formatted_val = f"{value}"
    
    delta_html = ""
    if delta is not None:
        if delta > 0:
            delta_html = f'<span class="badge-pos">▲ +{delta:.1f}% {delta_text}</span>'
        elif delta < 0:
            delta_html = f'<span class="badge-neg">▼ {delta:.1f}% {delta_text}</span>'
        else:
            delta_html = f'<span class="badge-neutral">● {delta:.1f}% {delta_text}</span>'

    html = f"""
    <div class="kpi-card">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{formatted_val}</div>
        <div class="kpi-subtext">{delta_html} {subtext}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def format_plotly_chart(fig, title="", height=370):
    """Applies theme-aware styling, gridlines, fonts, and legend layout."""
    cfg = get_active_theme()
    fig.update_layout(
        title={
            "text": title,
            "y": 0.95,
            "x": 0.02,
            "xanchor": "left",
            "yanchor": "top",
            "font": {"size": 13, "color": cfg["text_primary"], "family": "Segoe UI, sans-serif"}
        },
        height=height,
        margin={"l": 40, "r": 20, "t": 48, "b": 35},
        paper_bgcolor=cfg["card_bg"],
        plot_bgcolor=cfg["card_bg"],
        font={"family": "Segoe UI, sans-serif", "size": 11, "color": cfg["text_secondary"]},
        hovermode="x unified",
        legend={"orientation": "h", "yanchor": "bottom", "y": -0.26, "xanchor": "center", "x": 0.5},
        xaxis={
            "showgrid": True,
            "gridcolor": cfg["grid_color"],
            "linecolor": cfg["card_border"],
            "tickfont": {"size": 11, "color": cfg["text_secondary"]}
        },
        yaxis={
            "showgrid": True,
            "gridcolor": cfg["grid_color"],
            "linecolor": cfg["card_border"],
            "tickfont": {"size": 11, "color": cfg["text_secondary"]}
        }
    )
    return fig
