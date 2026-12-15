import base64
from datetime import date, datetime
import math
import os
import time

from auth import iniciar_sesion
from config_nube import supabase
import pandas as pd
import streamlit as st

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Agro Pulso | Red UDVTA Cundinamarca",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- ESTILOS CSS INSTITUCIONALES (AGRO PULSO) ---
st.markdown(
    """<style>
    .stApp { background-color: #EFF4F0 !important; }
    /* Margen superior ampliado para evitar recorte con la barra de Streamlit */
    .block-container { padding-top: 3.4rem !important; padding-bottom: 2rem !important; }

    /* BANNER IZQUIERDO INSTITUCIONAL */
    [data-testid="stSidebar"] { background-color: #16281E !important; }

    /* TEXTO CLARO LEGIBLE EN TODA LA BARRA LATERAL */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {
        color: #E8F1EC !important;
    }

    /* BOTONES DEL SIDEBAR PLANOS */
    [data-testid="stSidebar"] div.stButton > button {
        background-color: transparent !important;
        color: #CBD5E1 !important;
        width: 100% !important;
        text-align: left !important;
        border: none !important;
        box-shadow: none !important;
        border-radius: 6px !important;
        padding: 8px 10px !important;
    }
    [data-testid="stSidebar"] div.stButton > button:hover {
        background-color: #243E30 !important;
        color: #FFFFFF !important;
    }

    /* TARJETAS KPI */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border-left: 5px solid #1E7E48;
        padding: 15px;
        border-radius: 8px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }

    /* BOTONES VERDES INSTITUCIONALES */
    .main div.stButton > button, div.stFormSubmitButton > button, div.stDownloadButton > button {
        background-color: #1E7E48 !important;
        color: white !important;
        border-radius: 6px !important;
        border: none !important;
        font-weight: 600 !important;
    }
    .main div.stButton > button:hover, div.stFormSubmitButton > button:hover, div.stDownloadButton > button:hover {
        background-color: #145A32 !important;
        color: white !important;
    }

    div[data-testid="stForm"] {
        background-color: #FFFFFF !important;
        border-radius: 12px;
        padding: 24px;
        border-top: 5px solid #1E7E48 !important;
        box-shadow: 0 4px 14px rgba(0,0,0,0.06);
    }
</style>""",
    unsafe_allow_html=True,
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
def cargar_estaciones_udvta():
    try:
        res = supabase.table("udvta_estaciones").select("*").order("id", desc=False).execute()
        if res.data and len(res.data) > 0:
            return pd.DataFrame(res.data)
    except Exception:
        pass
    return pd.DataFrame(CATALOGO_RESPALDO)


def get_db_supabase(tabla, limite=50, estacion_codigo=None):
    try:
        query = supabase.table(tabla).select("*")
        if estacion_codigo:
            query = query.eq("estacion_codigo", estacion_codigo)
        response = query.order("created_at", desc=True).limit(limite).execute()
        if response.data:
            return pd.DataFrame(response.data)
    except Exception:
        pass

    try:
        query = supabase.table(tabla).select("*")
        if estacion_codigo:
            query = query.eq("estacion_codigo", estacion_codigo)
        response = query.order("id", desc=True).limit(limite).execute()
        if response.data:
            return pd.DataFrame(response.data)
    except Exception:
        pass

    return pd.DataFrame()


def calcular_vpd(temp_c, hum_rel):
    """Calcula el Déficit de Presión de Vapor (kPa) mediante la ecuación de Tetens."""
    es = 0.6108 * math.exp((17.27 * temp_c) / (temp_c + 237.3))
    ea = es * (hum_rel / 100.0)
    return round(max(0.0, es - ea), 2)


# --- AUTENTICACIÓN (LOGIN) ---
if "auth" not in st.session_state:
    st.session_state.auth = False
    st.session_state.usuario_actual = None

login_container = st.empty()

if not st.session_state.auth:
    with login_container.container():
        col1, col2, col3 = st.columns([1, 1.2, 1])
        with col2:
            st.write("<br>", unsafe_allow_html=True)

            if os.path.exists("logo_agropulso.png"):
                with open("logo_agropulso.png", "rb") as f:
                    encoded_logo = base64.b64encode(f.read()).decode()
                st.markdown(
                    '<div style="text-align: center; margin-bottom: 12px;">'
                    f'<img src="data:image/png;base64,{encoded_logo}" width="160"'
                    ' style="display: block; margin: 0 auto; border-radius: 10px;">'
                    "</div>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    """
                    <div style="text-align: center; margin-bottom: 8px;">
                        <span style="background-color: #1E7E48; color: white; padding: 6px 16px;
                        border-radius: 20px; font-weight: 700; font-size: 0.85rem; letter-spacing: 1px;">
                        🌱 ESTRATEGIA AGRO PULSO
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown(
                "<h2 style='text-align: center; color: #16281E; margin-bottom: 4px;'>Red UDVTA Cundinamarca</h2>",
                unsafe_allow_html=True,
            )
            st.markdown(
                "<p style='text-align: center; color: #475569; font-size: 0.92rem;'>"
                "Unidades Demostrativas y de Validación Tecnológica Agropecuaria • Extensión Digital</p>",
                unsafe_allow_html=True,
            )

            with st.form("form_login"):
                usuario = st.text_input(
                    "Correo institucional o usuario", value="coordinacion@agropulso.org"
                )
                password = st.text_input(
                    "Código de Acceso", type="password", value="agropulso2026"
                )
                submit = st.form_submit_button(
                    "Ingresar a Agro Pulso", use_container_width=True
                )

                if submit:
                    user_data = iniciar_sesion(usuario, password)
                    if user_data:
                        st.session_state.auth = True
                        st.session_state.usuario_actual = user_data

                        if user_data.get("tipo_cliente") in ["GOBERNACION_B2G", "ASOCIATIVO"]:
                            st.session_state["modo_operacion"] = "🤝 Gestión Hídrica Asociativa"
                        else:
                            st.session_state["modo_operacion"] = "🌱 Estación UDVTA (Parcela)"

                        st.success("¡Acceso concedido! Cargando plataforma Agro Pulso...")
                        st.rerun()
                    else:
                        st.error(
                            "Credenciales incorrectas. Verifique con la coordinación técnica."
                        )

            st.markdown(
                "<p style='text-align: center; color: #64748B; font-size: 0.78rem; margin-top: 12px;'>"
                "Convenio de Cooperación • OEI & Gobernación de Cundinamarca</p>",
                unsafe_allow_html=True,
            )
    st.stop()
else:
    login_container.empty()

# --- CARGA DE LAS 15 UDVTA DESDE SUPABASE ---
df_udvtas = cargar_estaciones_udvta()

if "menu_activo" not in st.session_state:
    st.session_state.menu_activo = "Monitor UDVTA"

usuario_actual = st.session_state.get("usuario_actual") or {}
if isinstance(usuario_actual, dict):
    nombre_mostrar = usuario_actual.get("nombre_completo") or usuario_actual.get("email", "Facilitador")
    rol_mostrar = usuario_actual.get("rol", "FACILITADOR_UDVTA")
else:
    nombre_mostrar = "Facilitador Agro Pulso"
    rol_mostrar = "FACILITADOR_UDVTA"
