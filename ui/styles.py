"""
Custom CSS styles for the Finance Sales Automation Dashboard.
Provides a dark theme with professional styling for Streamlit apps.
"""

import streamlit as st


def apply_custom_css():
    """
    Inject custom CSS for a professional dark theme with:
    - Deep navy background (#0e1117) and slate-grey cards
    - Metric cards with subtle borders and glow effects
    - Integrated, professional sidebar
    - Clean Sans-Serif font (Inter/Roboto)
    """
    
    st.markdown("""
        <style>
        /* ===== IMPORT GOOGLE FONTS ===== */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        /* ===== GLOBAL STYLES ===== */
        html, body, [class*="css"] {
            font-family: 'Inter', 'Roboto', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        
        /* ===== DARK THEME BACKGROUND ===== */
        .stApp {
            background-color: #0e1117;
            color: #fafafa;
        }
        
        /* Main content area */
        .main .block-container {
            background-color: #0e1117;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        
        /* ===== SIDEBAR STYLING ===== */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #161b22 0%, #0e1117 100%);
            border-right: 1px solid rgba(99, 110, 123, 0.2);
        }
        
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
            color: #c9d1d9;
        }
        
        [data-testid="stSidebar"] .stSelectbox label,
        [data-testid="stSidebar"] .stMultiSelect label,
        [data-testid="stSidebar"] .stDateInput label,
        [data-testid="stSidebar"] .stTextInput label {
            color: #8b949e !important;
            font-weight: 500;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        /* Sidebar navigation items */
        [data-testid="stSidebar"] .stRadio > div {
            background-color: transparent;
        }
        
        [data-testid="stSidebar"] .stRadio > div > label {
            background-color: rgba(45, 51, 59, 0.5);
            border-radius: 8px;
            padding: 0.5rem 1rem;
            margin-bottom: 0.25rem;
            transition: all 0.2s ease;
        }
        
        [data-testid="stSidebar"] .stRadio > div > label:hover {
            background-color: rgba(56, 139, 253, 0.15);
            border-left: 3px solid #388bfd;
        }
        
        /* ===== METRIC CARDS ===== */
        [data-testid="stMetric"] {
            background: linear-gradient(135deg, #1c2128 0%, #21262d 100%);
            border: 1px solid rgba(99, 110, 123, 0.3);
            border-radius: 12px;
            padding: 1.25rem;
            box-shadow: 
                0 0 20px rgba(56, 139, 253, 0.05),
                0 4px 6px rgba(0, 0, 0, 0.3);
            transition: all 0.3s ease;
        }
        
        [data-testid="stMetric"]:hover {
            border-color: rgba(56, 139, 253, 0.5);
            box-shadow: 
                0 0 30px rgba(56, 139, 253, 0.15),
                0 8px 16px rgba(0, 0, 0, 0.4);
            transform: translateY(-2px);
        }
        
        [data-testid="stMetric"] label {
            color: #8b949e !important;
            font-weight: 500;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        [data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: #f0f6fc !important;
            font-weight: 700;
            font-size: 1.75rem;
        }
        
        [data-testid="stMetric"] [data-testid="stMetricDelta"] {
            font-weight: 500;
        }
        
        /* Positive delta (green glow) */
        [data-testid="stMetric"] [data-testid="stMetricDelta"] svg[fill="green"] ~ span,
        [data-testid="stMetric"] [data-testid="stMetricDelta"]:has(svg[fill="green"]) {
            color: #3fb950 !important;
        }
        
        /* Negative delta (red glow) */
        [data-testid="stMetric"] [data-testid="stMetricDelta"] svg[fill="red"] ~ span,
        [data-testid="stMetric"] [data-testid="stMetricDelta"]:has(svg[fill="red"]) {
            color: #f85149 !important;
        }
        
        /* ===== GENERAL CARD/CONTAINER STYLING ===== */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #161b22;
            border-radius: 10px;
            padding: 0.25rem;
            gap: 0.5rem;
        }
        
        .stTabs [data-baseweb="tab"] {
            background-color: transparent;
            color: #8b949e;
            border-radius: 8px;
            padding: 0.5rem 1rem;
            font-weight: 500;
        }
        
        .stTabs [aria-selected="true"] {
            background-color: #21262d !important;
            color: #f0f6fc !important;
        }
        
        /* ===== DATA FRAMES & TABLES ===== */
        .stDataFrame {
            background-color: #161b22;
            border-radius: 10px;
            border: 1px solid rgba(99, 110, 123, 0.2);
        }
        
        .stDataFrame [data-testid="stDataFrameResizable"] {
            background-color: #161b22;
        }
        
        /* ===== BUTTONS ===== */
        .stButton > button {
            background: linear-gradient(135deg, #238636 0%, #2ea043 100%);
            color: #ffffff;
            border: none;
            border-radius: 8px;
            padding: 0.5rem 1.5rem;
            font-weight: 600;
            font-family: 'Inter', sans-serif;
            transition: all 0.2s ease;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
        }
        
        .stButton > button:hover {
            background: linear-gradient(135deg, #2ea043 0%, #3fb950 100%);
            box-shadow: 0 4px 12px rgba(46, 160, 67, 0.4);
            transform: translateY(-1px);
        }
        
        .stButton > button:active {
            transform: translateY(0);
        }
        
        /* Secondary buttons */
        .stButton > button[kind="secondary"] {
            background: linear-gradient(135deg, #21262d 0%, #30363d 100%);
            border: 1px solid rgba(99, 110, 123, 0.4);
        }
        
        /* ===== INPUT FIELDS ===== */
        .stTextInput > div > div > input,
        .stNumberInput > div > div > input,
        .stDateInput > div > div > input {
            background-color: #161b22 !important;
            border: 1px solid rgba(99, 110, 123, 0.3) !important;
            border-radius: 8px !important;
            color: #c9d1d9 !important;
            font-family: 'Inter', sans-serif !important;
        }
        
        .stTextInput > div > div > input:focus,
        .stNumberInput > div > div > input:focus {
            border-color: #388bfd !important;
            box-shadow: 0 0 0 3px rgba(56, 139, 253, 0.2) !important;
        }
        
        /* ===== SELECT BOXES ===== */
        .stSelectbox > div > div,
        .stMultiSelect > div > div {
            background-color: #161b22 !important;
            border: 1px solid rgba(99, 110, 123, 0.3) !important;
            border-radius: 8px !important;
        }
        
        /* ===== EXPANDERS ===== */
        .streamlit-expanderHeader {
            background-color: #161b22 !important;
            border: 1px solid rgba(99, 110, 123, 0.2) !important;
            border-radius: 10px !important;
            color: #c9d1d9 !important;
            font-weight: 500;
        }
        
        .streamlit-expanderContent {
            background-color: #0d1117 !important;
            border: 1px solid rgba(99, 110, 123, 0.2) !important;
            border-top: none !important;
            border-radius: 0 0 10px 10px !important;
        }
        
        /* ===== HEADERS & TEXT ===== */
        h1, h2, h3, h4, h5, h6 {
            color: #f0f6fc !important;
            font-family: 'Inter', sans-serif !important;
            font-weight: 600;
        }
        
        h1 {
            font-size: 2.25rem !important;
            letter-spacing: -0.5px;
        }
        
        h2 {
            font-size: 1.75rem !important;
            border-bottom: 1px solid rgba(99, 110, 123, 0.2);
            padding-bottom: 0.5rem;
            margin-bottom: 1rem;
        }
        
        h3 {
            font-size: 1.25rem !important;
            color: #8b949e !important;
        }
        
        p, span, div {
            color: #c9d1d9;
        }
        
        /* ===== PLOTLY CHARTS ===== */
        .js-plotly-plot .plotly .modebar {
            background-color: rgba(22, 27, 34, 0.8) !important;
            border-radius: 6px;
        }
        
        /* ===== SCROLLBAR ===== */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: #0e1117;
        }
        
        ::-webkit-scrollbar-thumb {
            background: #30363d;
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: #484f58;
        }
        
        /* ===== DIVIDERS ===== */
        hr {
            border-color: rgba(99, 110, 123, 0.2) !important;
        }
        
        /* ===== ALERTS & INFO BOXES ===== */
        .stAlert {
            background-color: #161b22 !important;
            border-radius: 10px !important;
            border-left-width: 4px !important;
        }
        
        /* Success */
        .stAlert[data-baseweb="notification"] {
            background-color: rgba(46, 160, 67, 0.1) !important;
            border-left-color: #2ea043 !important;
        }
        
        /* ===== PROGRESS BAR ===== */
        .stProgress > div > div > div {
            background: linear-gradient(90deg, #388bfd 0%, #58a6ff 100%);
            border-radius: 10px;
        }
        
        .stProgress > div > div {
            background-color: #21262d;
            border-radius: 10px;
        }
        
        /* ===== TOOLTIPS ===== */
        [data-baseweb="tooltip"] {
            background-color: #21262d !important;
            border: 1px solid rgba(99, 110, 123, 0.3) !important;
            border-radius: 8px !important;
        }
        
        </style>
    """, unsafe_allow_html=True)


def get_plotly_theme():
    """
    Returns a Plotly layout configuration that matches the dark theme.
    Use this when creating Plotly charts for consistent styling.
    """
    return {
        "template": "plotly_dark",
        "paper_bgcolor": "#0e1117",
        "plot_bgcolor": "#161b22",
        "font": {
            "family": "Inter, Roboto, sans-serif",
            "color": "#c9d1d9"
        },
        "title": {
            "font": {
                "size": 18,
                "color": "#f0f6fc"
            }
        },
        "xaxis": {
            "gridcolor": "rgba(99, 110, 123, 0.2)",
            "linecolor": "rgba(99, 110, 123, 0.3)"
        },
        "yaxis": {
            "gridcolor": "rgba(99, 110, 123, 0.2)",
            "linecolor": "rgba(99, 110, 123, 0.3)"
        },
        "colorway": ["#388bfd", "#3fb950", "#f85149", "#a371f7", "#f0883e", "#58a6ff"]
    }
