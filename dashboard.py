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
    for nombre in nombres_base:
        for carpeta in carpetas:
            for ext in extensiones:
                ruta = f"{carpeta}{nombre}{ext}"
                if os.path.isfile(ruta):
                    with open(ruta, "rb") as f:
                        b64 = base64.b64encode(f.read()).decode()
                    ruta_low = ruta.lower()
                    mime = (
                        "image/jpeg"
                        if ruta_low.endswith((".jpg", ".jpeg"))
                        else ("image/webp" if ruta_low.endswith(".webp") else "image/png")
                    )
                    return b64, mime
    return None, None


LOGO_AGRO_B64, LOGO_AGRO_MIME = obtener_imagen_base64(
    ["logo_agropulso", "agropulso", "Captura de pantalla 2026-12-15 094518"]
)
LOGO_GOB_B64, LOGO_GOB_MIME = obtener_imagen_base64(
    ["logo_gobernacion", "logo-gobernacion", "logo_cundinamarca", "gobernacion"]
)
LOGO_OEI_B64, LOGO_OEI_MIME = obtener_imagen_base64(
    ["logo_oei", "nueva-imagen-oei", "images", "oei"]
)
BANNER_AGRO_B64, BANNER_AGRO_MIME = obtener_imagen_base64(
    ["banner_agropulso", "Inscripciones+abiertas+para+el+campo+del+futuro+ (1)"]
)


def render_html_logos(altura_px=48, modo_compacto=False):
    """Renderiza los 3 logos oficiales: Agro Pulso + Gobernación de Cundinamarca + OEI."""
    img_agro = (
        f'<img src="data:{LOGO_AGRO_MIME};base64,{LOGO_AGRO_B64}" '
        f'style="height:{altura_px}px; width:auto; object-fit:contain; border-radius:4px;">'
        if LOGO_AGRO_B64
        else '<span style="background:#1E7E48; color:#FFF; padding:5px 10px; border-radius:6px; font-weight:800; font-size:0.8rem;">🌱 AGRO PULSO</span>'
    )

    img_gob = (
        f'<img src="data:{LOGO_GOB_MIME};base64,{LOGO_GOB_B64}" '
        f'style="height:{int(altura_px * 0.88)}px; width:auto; object-fit:contain;">'
        if LOGO_GOB_B64
        else '<span style="background:#0F291E; color:#FACC15; padding:5px 10px; border-radius:6px; font-weight:700; font-size:0.75rem;">🏛️ GOBERNACIÓN</span>'
    )

    img_oei = (
        f'<img src="data:{LOGO_OEI_MIME};base64,{LOGO_OEI_B64}" '
        f'style="height:{int(altura_px * 0.88)}px; width:auto; object-fit:contain;">'
        if LOGO_OEI_B64
        else '<span style="background:#0284C7; color:#FFF; padding:5px 10px; border-radius:6px; font-weight:800; font-size:0.78rem;">OEI</span>'
    )

    gap = "8px" if modo_compacto else "16px"
    sep_h = int(altura_px * 0.68)
    separador = f'<div style="width:1.5px; height:{sep_h}px; background-color:#CBD5E1;"></div>'

    return (
        f'<div style="display:flex; align-items:center; justify-content:center; gap:{gap}; flex-wrap:wrap;">'
        f"{img_agro}{separador}{img_gob}{separador}{img_oei}"
        f"</div>"
    )


# --- CATÁLOGO DE RESPALDO (15 UDVTA CUNDINAMARCA) ---
CATALOGO_RESPALDO = [
    {"codigo": "UDVTA-FAC-01", "provincia": "Sabana Occidente", "municipio": "Facatativá", "codigo_dane": "25269", "altitud_msnm": 2586, "cultivo_piloto": "Fresa / Hortalizas", "paquete_tecnologico": "Gestión climática y adaptación productiva", "lat": 4.8143, "lon": -74.3547, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-MOS-02", "provincia": "Sabana Occidente", "municipio": "Mosquera", "codigo_dane": "25473", "altitud_msnm": 2516, "cultivo_piloto": "Lechuga / Espinaca", "paquete_tecnologico": "Productividad y toma de decisiones basada en evidencia", "lat": 4.7059, "lon": -74.2302, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-MAD-03", "provincia": "Sabana Occidente", "municipio": "Madrid", "codigo_dane": "25430", "altitud_msnm": 2554, "cultivo_piloto": "Hortalizas / Flores", "paquete_tecnologico": "Gestión climática y adaptación productiva", "lat": 4.7324, "lon": -74.2642, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-FUN-04", "provincia": "Sabana Occidente", "municipio": "Funza", "codigo_dane": "25286", "altitud_msnm": 2548, "cultivo_piloto": "Hortalizas de Hoja", "paquete_tecnologico": "Salud del suelo y bioeconomía rural", "lat": 4.7164, "lon": -74.2119, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-TEN-05", "provincia": "Sabana Centro", "municipio": "Tenjo", "codigo_dane": "25799", "altitud_msnm": 2587, "cultivo_piloto": "Hortalizas de Hoja / Ganadería", "paquete_tecnologico": "Gestión climática y adaptación productiva", "lat": 4.8717, "lon": -74.1436, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-ZIP-06", "provincia": "Sabana Centro", "municipio": "Zipaquirá", "codigo_dane": "25899", "altitud_msnm": 2650, "cultivo_piloto": "Papa Criolla / Arveja", "paquete_tecnologico": "Salud del suelo y bioeconomía rural", "lat": 5.0221, "lon": -74.0048, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-CHI-07", "provincia": "Sabana Centro", "municipio": "Chía", "codigo_dane": "25175", "altitud_msnm": 2564, "cultivo_piloto": "Hortalizas Orgánicas", "paquete_tecnologico": "Salud del suelo y bioeconomía rural", "lat": 4.8616, "lon": -74.0325, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-FUS-08", "provincia": "Sumapaz", "municipio": "Fusagasugá", "codigo_dane": "25290", "altitud_msnm": 1728, "cultivo_piloto": "Mora / Tomate de Árbol", "paquete_tecnologico": "Productividad y toma de decisiones basada en evidencia", "lat": 4.3365, "lon": -74.3638, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-SIL-09", "provincia": "Sumapaz", "municipio": "Silvania", "codigo_dane": "25743", "altitud_msnm": 1470, "cultivo_piloto": "Aguacate / Cítricos", "paquete_tecnologico": "Salud del suelo y bioeconomía rural", "lat": 4.4033, "lon": -74.3881, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-CAQ-10", "provincia": "Oriente", "municipio": "Cáqueza", "codigo_dane": "25151", "altitud_msnm": 1746, "cultivo_piloto": "Habichuela / Tomate", "paquete_tecnologico": "Gestión climática y adaptación productiva", "lat": 4.4058, "lon": -73.9486, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-CHP-11", "provincia": "Oriente", "municipio": "Chipaque", "codigo_dane": "25178", "altitud_msnm": 2400, "cultivo_piloto": "Papa / Cebolla de Bulbo", "paquete_tecnologico": "Salud del suelo y bioeconomía rural", "lat": 4.4425, "lon": -74.0453, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-UBA-12", "provincia": "Ubaté", "municipio": "Ubaté", "codigo_dane": "25843", "altitud_msnm": 2556, "cultivo_piloto": "Pastos / Ganadería de Leche", "paquete_tecnologico": "Gestión climática y adaptación productiva", "lat": 5.3094, "lon": -73.8144, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-VIL-13", "provincia": "Gualivá", "municipio": "Villeta", "codigo_dane": "25875", "altitud_msnm": 850, "cultivo_piloto": "Caña Panelera / Cítricos", "paquete_tecnologico": "Salud del suelo y bioeconomía rural", "lat": 5.0124, "lon": -74.4731, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-LMV-14", "provincia": "Tequendama", "municipio": "La Mesa", "codigo_dane": "25386", "altitud_msnm": 1200, "cultivo_piloto": "Mango / Café", "paquete_tecnologico": "Productividad y toma de decisiones basada en evidencia", "lat": 4.6331, "lon": -74.4628, "estado_nodo": "ACTIVO"},
    {"codigo": "UDVTA-CHO-15", "provincia": "Almeidas", "municipio": "Chocontá", "codigo_dane": "25183", "altitud_msnm": 2689, "cultivo_piloto": "Papa / Fresa", "paquete_tecnologico": "Gestión climática y adaptación productiva", "lat": 5.1456, "lon": -73.6853, "estado_nodo": "ACTIVO"},
]


# --- FUNCIONES DE DATOS Y CÁLCULO AGROCLIMÁTICO ---
@st.cache_data(ttl=60)
def cargar_est
