import base64
from datetime import date
import math
import os
import time

from auth import iniciar_sesion
from config_nube import supabase
import pandas as pd
import streamlit as st

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Agro Pulso | Gobernación de Cundinamarca & OEI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- ESTILOS CSS INSTITUCIONALES (AGRO PULSO + GOBERNACIÓN + OEI) ---
st.markdown(
    """<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .stApp {
        background-color: #F2F6F4 !important;
    }
    .block-container {
        padding-top: 2.6rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1380px;
    }

    /* BARRA LATERAL INSTITUCIONAL */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F291E 0%, #163829 100%) !important;
        border-right: 1px solid #234E3B;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {
        color: #ECFDF5 !important;
    }

    /* SELECTBOXES EN SIDEBAR */
    [data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: #1D4634 !important;
        border-color: #2E6B50 !important;
        color: #FFFFFF !important;
        border-radius: 8px !important;
    }

    /* BOTONES DEL SIDEBAR */
    [data-testid="stSidebar"] div.stButton > button {
        background-color: rgba(255, 255, 255, 0.04) !important;
        color: #D1FAE5 !important;
        width: 100% !important;
        text-align: left !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        box-shadow: none !important;
        border-radius: 8px !important;
        padding: 9px 12px !important;
        font-weight: 500 !important;
        transition: all 0.2s ease;
    }
    [data-testid="stSidebar"] div.stButton > button:hover {
        background-color: #1E7E48 !important;
        border-color: #34D399 !important;
        color: #FFFFFF !important;
        transform: translateX(2px);
    }

    /* TARJETAS KPI ELEVADAS */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #1E7E48;
        padding: 16px 18px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(15, 41, 30, 0.05);
    }
    div[data-testid="stMetric"] label {
        color: #475569 !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #0F291E !important;
        font-weight: 800 !important;
    }

    /* BOTONES PRIMARIOS */
    .main div.stButton > button, div.stFormSubmitButton > button, div.stDownloadButton > button {
        background: linear-gradient(135deg, #1E7E48 0%, #155E35 100%) !important;
        color: #FFFFFF !important;
        border-radius: 8px !important;
        border: none !important;
        font-weight: 600 !important;
        padding: 0.55rem 1.1rem !important;
        box-shadow: 0 3px 8px rgba(30, 126, 72, 0.25) !important;
        transition: all 0.2s ease;
    }
    .main div.stButton > button:hover, div.stFormSubmitButton > button:hover, div.stDownloadButton > button:hover {
        background: linear-gradient(135deg, #166534 0%, #0F3D24 100%) !important;
        box-shadow: 0 5px 14px rgba(22, 101, 52, 0.35) !important;
    }

    /* FORMULARIOS */
    div[data-testid="stForm"] {
        background-color: #FFFFFF !important;
        border-radius: 14px;
        padding: 26px;
        border: 1px solid #E2E8F0 !important;
        border-top: 5px solid #1E7E48 !important;
        box-shadow: 0 10px 25px rgba(15, 41, 30, 0.07);
    }
</style>""",
    unsafe_allow_html=True,
)


# --- DETECCIÓN AUTOMÁTICA DE LOGOS Y BANNER ---
@st.cache_data(ttl=300)
def obtener_imagen_base64(nombres_base):
    carpetas = ["", "assets/", "img/", "imagenes/"]
    extensiones = ["", ".png", ".jpg", ".jpeg", ".webp", ".PNG", ".JPG", ".JPEG"]
