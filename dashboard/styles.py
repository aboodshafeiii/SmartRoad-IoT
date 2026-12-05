
"""
SmartRoad AIoT - Dashboard Design System
Author: Abd Alkareem Shafie
"""

import streamlit as st


THEMES = {
    "Light": {
        "background": "#F5F4EF",
        "surface": "#FFFFFF",
        "sidebar": "#EAEDE4",
        "primary": "#294C3B",
        "accent": "#87967D",
        "text": "#303630",
        "muted": "#656E63",
        "border": "#DDE1D8",
    },
    "Dark": {
        "background": "#202620",
        "surface": "#303930",
        "sidebar": "#252D25",
        "primary": "#B4C7A6",
        "accent": "#81967B",
        "text": "#E8EBE4",
        "muted": "#B0BBAE",
        "border": "#465046",
    },
}


RISK_COLORS = {
    "LOW": "#527B58",
    "MODERATE": "#C4A04A",
    "HIGH": "#C77835",
    "CRITICAL": "#B94B4B",
    "UNKNOWN": "#92978F",
}


def apply_theme(mode="Light"):

    theme = THEMES.get(mode, THEMES["Light"])

    st.markdown(
        f"""
        <style>

        /* Application */

        .stApp {{
            background-color: {theme['background']} !important;
            color: {theme['text']} !important;
            color-scheme: {"dark" if mode == "Dark" else "light"};
        }}

        [data-testid="stHeader"] {{
            background: {theme['background']} !important;
        }}

        .block-container {{
            max-width: 1500px;
            padding-top: 1.8rem;
            padding-bottom: 2rem;
        }}

        /* Typography */

        h1, h2, h3, h4 {{
            color: {theme['primary']} !important;
            font-weight: 650 !important;
            letter-spacing: -0.5px;
        }}

        .stMarkdown p,
        .stMarkdown li,
        .stWidgetLabel,
        .stWidgetLabel p,
        [data-testid="stMetricLabel"] p {{
            color: {theme['text']} !important;
        }}

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {{
            color: {theme['muted']} !important;
        }}

        /* Sidebar */

        [data-testid="stSidebar"],
        [data-testid="stSidebarContent"] {{
            background-color: {theme['sidebar']} !important;
            color: {theme['text']} !important;
        }}

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] label div {{
            color: {theme['text']} !important;
        }}

        [data-testid="stSidebar"] svg {{
            color: {theme['primary']} !important;
        }}

        /* Radio buttons */

        [data-testid="stRadio"] label,
        [data-testid="stRadio"] label p,
        [data-baseweb="radio"] label,
        [data-baseweb="radio"] span {{
            color: {theme['text']} !important;
        }}

        [data-baseweb="radio"] > div:first-child {{
            border-color: {theme['accent']} !important;
        }}

        [data-baseweb="radio"]:has(input:checked) > div:first-child {{
            background-color: {theme['primary']} !important;
            border-color: {theme['primary']} !important;
        }}

        /* Select boxes and inputs */

        [data-baseweb="select"] > div,
        [data-baseweb="input"],
        [data-baseweb="base-input"],
        [data-baseweb="textarea"] {{
            background: {theme['surface']} !important;
            color: {theme['text']} !important;
            border-color: {theme['border']} !important;
            border-radius: 8px !important;
        }}

        [data-baseweb="select"] span,
        [data-baseweb="select"] input,
        [data-baseweb="select"] svg,
        [data-baseweb="input"] input {{
            color: {theme['text']} !important;
        }}

        [data-baseweb="popover"],
        [data-baseweb="menu"],
        [role="listbox"] {{
            background: {theme['surface']} !important;
            color: {theme['text']} !important;
        }}

        [role="option"],
        [role="option"] span,
        [role="option"] div {{
            background: {theme['surface']} !important;
            color: {theme['text']} !important;
        }}

        [role="option"]:hover {{
            background: {theme['sidebar']} !important;
        }}

        /* Toggle and slider */

        [data-testid="stToggle"] label,
        [data-testid="stToggle"] p,
        [data-testid="stSlider"] label,
        [data-testid="stSlider"] p,
        [data-testid="stSlider"] span {{
            color: {theme['text']} !important;
        }}

        [data-baseweb="slider"] [role="slider"] {{
            background: {theme['primary']} !important;
            border-color: {theme['primary']} !important;
        }}

        [data-testid="stSliderThumbValue"] {{
            color: {theme['primary']} !important;
        }}

        /* Metric cards */

        [data-testid="stMetric"] {{
            background: {theme['surface']} !important;
            border: 1px solid {theme['border']};
            padding: 18px 20px;
            border-radius: 12px;
        }}

        [data-testid="stMetricValue"] {{
            color: {theme['primary']} !important;
            font-weight: 650;
        }}

        /* Buttons */

        .stButton > button {{
            background: {theme['surface']} !important;
            color: {theme['text']} !important;
            border: 1px solid {theme['border']} !important;
            border-radius: 8px;
            font-weight: 500;
        }}

        .stButton > button p {{
            color: {theme['text']} !important;
        }}

        .stButton > button:hover {{
            background: {theme['sidebar']} !important;
            border-color: {theme['primary']} !important;
        }}

        /* Alerts */

        [data-testid="stAlert"] {{
            background: {theme['surface']} !important;
            border: 1px solid {theme['border']};
            border-left: 4px solid #C4A04A;
            border-radius: 8px;
        }}

        [data-testid="stAlert"] p {{
            color: {theme['text']} !important;
        }}

        /* Containers */

        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-color: {theme['border']} !important;
            border-radius: 12px;
        }}

        hr {{
            border-color: {theme['border']} !important;
        }}

        footer {{
            visibility: hidden;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )

    return theme
