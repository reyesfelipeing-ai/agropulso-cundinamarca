import base64
from datetime import date, datetime
import math
import os
import time

from config_nube import supabase
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Agro Pulso | Red UDVTA Cundinamarca • By REYXA",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(ttl=300)
def obtener_imagen_base64(nombres_base):
    for nombre in nombres_base:
        for carpeta in ["", "assets/", "img/"]:
            for ext in ["", ".jpeg", ".jpg", ".png", ".webp", ".JPEG", ".JPG", ".PNG"]:
                ruta = f"{carpeta}{nombre}{ext}"
                if os.path.isfile(ruta):
                    with open(ruta, "rb") as f:
                        b64 = base64.b64encode(f.read()).decode()
                    low = ruta.lower()
                    mime = "image/jpeg" if low.endswith((".jpg", ".jpeg")) else ("image/webp" if low.endswith(".webp") else "image/png")
                    return b64, mime
    return None, None


FONDO_B64, FONDO_MIME = obtener_imagen_base64(["fondo_agropulso", "Gemini_Generated_Image_wt3mplwt3mplwt3m"])
CSS_FONDO = (
    f'.stApp {{ background-color: #F4F9F6 !important; background-image: url("data:{FONDO_MIME};base64,{FONDO_B64}") !important; background-size: 100% 100% !important; background-position: center center !important; background-repeat: no-repeat !important; background-attachment: fixed !important; }}'
    if FONDO_B64 else ".stApp { background-color: #F2F6F4 !important; }"
)

st.markdown(
    f"""<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] {{ font-family: 'Plus Jakarta Sans', sans-serif; }}
    {CSS_FONDO}
    [data-testid="stHeader"] {{ background: transparent !important; }}
    .block-container {{ padding-top: 2.8rem !important; padding-bottom: 2.8rem !important; max-width: 1360px; }}

    [data-testid="stSidebar"] {{ background: rgba(15, 41, 30, 0.95) !important; border-right: 1px solid #234E3B; }}
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {{ color: #ECFDF5 !important; }}

    [data-testid="stSidebar"] div[data-baseweb="select"] > div {{ background-color: #1D4634 !important; border-color: #2E6B50 !important; color: #FFFFFF !important; border-radius: 8px !important; }}
    [data-testid="stSidebar"] div.stButton > button {{ background-color: rgba(255,255,255,0.05) !important; color: #D1FAE5 !important; width: 100% !important; text-align: left !important; border: 1px solid rgba(255,255,255,0.08) !important; box-shadow: none !important; border-radius: 8px !important; padding: 9px 12px !important; }}
    [data-testid="stSidebar"] div.stButton > button:hover {{ background-color: #1E7E48 !important; border-color: #34D399 !important; color: #FFFFFF !important; }}

    div[data-testid="stMetric"] {{ background: rgba(255, 255, 255, 0.94) !important; backdrop-filter: blur(6px); border: 1px solid #E2E8F0; border-top: 4px solid #1E7E48; padding: 16px 18px; border-radius: 12px; box-shadow: 0 4px 14px rgba(15,41,30,0.07); }}
    div[data-testid="stMetric"] label {{ color: #475569 !important; font-weight: 600 !important; font-size: 0.85rem !important; }}
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{ color: #0F291E !important; font-weight: 800 !important; }}

    .main div.stButton > button, div.stFormSubmitButton > button, div.stDownloadButton > button {{ background: linear-gradient(135deg, #1E7E48 0%, #155E35 100%) !important; color: #FFFFFF !important; border-radius: 8px !important; border: none !important; font-weight: 600 !important; padding: 0.55rem 1.1rem !important; }}
    div[data-testid="stForm"] {{ background-color: rgba(255, 255, 255, 0.96) !important; backdrop-filter: blur(8px); border-radius: 14px; padding: 26px; border: 1px solid #CBD5E1 !important; border-top: 4px solid #1E7E48 !important; }}
</style>""",
    unsafe_allow_html=True,
)

# --- PERFILES DE ACCESO (ADMIN Y FINCAS PILOTO) ---
PERFILES_ACCESO = {
    "coordinacion@agropulso.org": {
        "password": "agropulso2026",
        "nombre_completo": "Ing. Felipe Reyes",
        "email": "coordinacion@agropulso.org",
        "rol": "ADMIN",
        "estacion_asignada": None,
        "finca_nombre": "Red UDVTA Cundinamarca",
    },
    "admin@reyxa.co": {
        "password": "agropulso2026",
        "nombre_completo": "Ing. Felipe Reyes",
        "email": "admin@reyxa.co",
        "rol": "ADMIN",
        "estacion_asignada": None,
        "finca_nombre": "Red UDVTA Cundinamarca",
    },
    "sopo": {
        "password": "sopo2026",
        "nombre_completo": "Encargado Finca Sopó",
        "email": "finca.sopo@agropulso.org",
        "rol": "FINCA",
        "estacion_asignada": "UDVTA-SOP-16",
        "finca_nombre": "Finca Piloto Sopó",
    },
    "ubate": {
        "password": "ubate2026",
        "nombre_completo": "Encargado Finca Ubaté",
        "email": "finca.ubate@agropulso.org",
        "rol": "FINCA",
        "estacion_asignada": "UDVTA-UBA-12",
        "finca_nombre": "Finca Piloto Ubaté",
    },
}


def validar_acceso(usuario: str, password: str):
    clave = (usuario or "").strip().lower()
    pwd = (password or "").strip()

    if clave in PERFILES_ACCESO and PERFILES_ACCESO[clave]["password"] == pwd:
        perfil = PERFILES_ACCESO[clave].copy()
        perfil.pop("password", None)
        return perfil

    try:
        from auth import iniciar_sesion
        res_auth = iniciar_sesion(clave, pwd)
        if res_auth:
            if isinstance(res_auth, dict):
                res_auth.setdefault("rol", "ADMIN")
                return res_auth
            return {"nombre_completo": "Ing. Felipe Reyes", "email": clave, "rol": "ADMIN", "estacion_asignada": None}
    except Exception:
        pass

    return None


_UDVTA_RAW = [
    ("UDVTA-SOP-16", "Sabana Centro", "Sopó (Piloto 1)", "25758", 2580, "Pastos / Ganadería / Hortalizas", "Monitoreo edafoclimático en finca", 4.9089, -73.9389),
    ("UDVTA-UBA-12", "Ubaté", "Ubaté (Piloto 2)", "25843", 2556, "Pastos / Ganadería de Leche", "Gestión climática y adaptación productiva", 5.3094, -73.8144),
    ("UDVTA-FAC-01", "Sabana Occidente", "Facatativá", "25269", 2586, "Fresa / Hortalizas", "Gestión climática y adaptación productiva", 4.8143, -74.3547),
    ("UDVTA-MOS-02", "Sabana Occidente", "Mosquera", "25473", 2516, "Lechuga / Espinaca", "Productividad y toma de decisiones basada en evidencia", 4.7059, -74.2302),
    ("UDVTA-MAD-03", "Sabana Occidente", "Madrid", "25430", 2554, "Hortalizas / Flores", "Gestión climática y adaptación productiva", 4.7324, -74.2642),
    ("UDVTA-FUN-04", "Sabana Occidente", "Funza", "25286", 2548, "Hortalizas de Hoja", "Salud del suelo y bioeconomía rural", 4.7164, -74.2119),
    ("UDVTA-TEN-05", "Sabana Centro", "Tenjo", "25799", 2587, "Hortalizas de Hoja / Ganadería", "Gestión climática y adaptación productiva", 4.8717, -74.1436),
    ("UDVTA-ZIP-06", "Sabana Centro", "Zipaquirá", "25899", 2650, "Papa Criolla / Arveja", "Salud del suelo y bioeconomía rural", 5.0221, -74.0048),
    ("UDVTA-CHI-07", "Sabana Centro", "Chía", "25175", 2564, "Hortalizas Orgánicas", "Salud del suelo y bioeconomía rural", 4.8616, -74.0325),
    ("UDVTA-FUS-08", "Sumapaz", "Fusagasugá", "25290", 1728, "Mora / Tomate de Árbol", "Productividad y toma de decisiones basada en evidencia", 4.3365, -74.3638),
    ("UDVTA-SIL-09", "Sumapaz", "Silvania", "25743", 1470, "Aguacate / Cítricos", "Salud del suelo y bioeconomía rural", 4.4033, -74.3881),
    ("UDVTA-CAQ-10", "Oriente", "Cáqueza", "25151", 1746, "Habichuela / Tomate", "Gestión climática y adaptación productiva", 4.4058, -73.9486),
    ("UDVTA-CHP-11", "Oriente", "Chipaque", "25178", 2400, "Papa / Cebolla de Bulbo", "Salud del suelo y bioeconomía rural", 4.4425, -74.0453),
    ("UDVTA-VIL-13", "Gualivá", "Villeta", "25875", 850, "Caña Panelera / Cítricos", "Salud del suelo y bioeconomía rural", 5.0124, -74.4731),
    ("UDVTA-LMV-14", "Tequendama", "La Mesa", "25386", 1200, "Mango / Café", "Productividad y toma de decisiones basada en evidencia", 4.6331, -74.4628),
    ("UDVTA-CHO-15", "Almeidas", "Chocontá", "25183", 2689, "Papa / Fresa", "Gestión climática y adaptación productiva", 5.1456, -73.6853),
]
COLS_UDVTA = ["codigo", "provincia", "municipio", "codigo_dane", "altitud_msnm", "cultivo_piloto", "paquete_tecnologico", "lat", "lon"]


@st.cache_data(ttl=60)
def cargar_estaciones():
    df_base = pd.DataFrame(_UDVTA_RAW, columns=COLS_UDVTA)
    try:
        res = supabase.table("udvta_estaciones").select("*").order("id", desc=False).execute()
        if res.data:
            df_db = pd.DataFrame(res.data)
            if "UDVTA-SOP-16" not in df_db["codigo"].values:
                df_db = pd.concat([df_base[df_base["codigo"] == "UDVTA-SOP-16"], df_db], ignore_index=True)
            return df_db
    except Exception:
        pass
    return df_base


def get_db_supabase(tabla, limite=50, estacion_codigo=None):
    for col_orden in ["created_at", "id"]:
        try:
            q = supabase.table(tabla).select("*")
            if estacion_codigo:
                q = q.eq("estacion_codigo", estacion_codigo)
            res = q.order(col_orden, desc=True).limit(limite).execute()
            if res.data:
                return pd.DataFrame(res.data)
        except Exception:
            continue
    return pd.DataFrame()


def calcular_vpd(temp_c, hum_rel):
    es = 0.6108 * math.exp((17.27 * temp_c) / (temp_c + 237.3))
    return round(max(0.0, es - es * (hum_rel / 100.0)), 2)


def evaluar_semaforo(temp_c, hum_rel, ph_val, vpd_val, cultivo):
    if temp_c <= 4.0:
        return ("#B91C1C", "rgba(254,242,242,0.95)", "🔴 SEMÁFORO ROJO — ALERTA TEMPRANA DE HELADA",
                f"Temperatura en {temp_c:.1f} °C con riesgo térmico para {cultivo}. Acción sugerida: instalar cobertura térmica preventiva antes de la madrugada.")
    if hum_rel < 35.0:
        return ("#B91C1C", "rgba(254,242,242,0.95)", "🔴 SEMÁFORO ROJO — DÉFICIT HÍDRICO EN SUELO",
                f"Humedad edáfica en {hum_rel:.1f}% (< 35%). Acción sugerida: programar aporte de agua y aplicar cobertura vegetal (mulch).")
    if hum_rel > 85.0 or vpd_val < 0.35 or vpd_val > 1.45 or not (5.5 <= ph_val <= 7.2):
        return ("#B45309", "rgba(255,251,235,0.95)", "🟡 SEMÁFORO AMARILLO — VIGILANCIA PREVENTIVA",
                f"Parámetros en precaución (Hum: {hum_rel:.1f}%, VPD: {vpd_val} kPa, pH: {ph_val}). Acción sugerida: revisar drenaje/ventilación foliar o fertilización.")
    return ("#15803D", "rgba(240,253,244,0.95)", "🟢 SEMÁFORO VERDE — CONDICIONES EDAFOCLIMÁTICAS ÓPTIMAS",
            f"Humedad ({hum_rel:.1f}%), temperatura ({temp_c:.1f} °C) y VPD ({vpd_val} kPa) en rango estable para {cultivo}.")


# --- PANTALLA DE INICIO DE SESIÓN ---
if "auth" not in st.session_state:
    st.session_state.auth = False
    st.session_state.usuario_actual = None

if not st.session_state.auth:
    _, col2, _ = st.columns([1, 1.35, 1])
    with col2:
        st.write("<br>", unsafe_allow_html=True)
        st.markdown(
            """<div style="background:rgba(255,255,255,0.95); backdrop-filter:blur(8px); border-radius:16px;
                padding:22px 24px 18px 24px; border:1px solid #CBD5E1; border-top:6px solid #1E7E48;
                box-shadow:0 8px 22px rgba(15,41,30,0.08); text-align:center; margin-bottom:10px;">
                <span style="background:#DCFCE7; color:#166534; padding:4px 14px; border-radius:20px; font-weight:700; font-size:0.75rem; letter-spacing:0.4px;">
                🌱 ESTRATEGIA AGRO PULSO • KITS</span>
                <h2 style="color:#0F291E; font-weight:800; font-size:1.55rem; margin:10px 0 4px 0;">Red UDVTA Cundinamarca</h2>
                <p style="color:#475569; font-size:0.88rem; margin:0 0 8px 0;">Unidades Demostrativas y de Validación Tecnológica Agropecuaria</p>
                <span style="display:inline-block; background:#0F291E; color:#FDE047; padding:3px 12px; border-radius:12px; font-size:0.72rem; font-weight:700; letter-spacing:0.6px;">
                By REYXA</span>
            </div>""",
            unsafe_allow_html=True,
        )
        with st.form("form_login"):
            usuario = st.text_input("Correo institucional o usuario", value="coordinacion@agropulso.org")
            password = st.text_input("Código de Acceso", type="password", value="agropulso2026")
            if st.form_submit_button("Ingresar a la Plataforma Agro Pulso", use_container_width=True):
                user_data = validar_acceso(usuario, password)
                if user_data:
                    st.session_state.auth = True
                    st.session_state.usuario
