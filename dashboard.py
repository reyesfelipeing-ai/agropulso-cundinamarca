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
    page_title="Agro Pulso | Gobernación de Cundinamarca • Red UDVTA",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- ESTILOS CSS INSTITUCIONALES (AGRO PULSO + GOBERNACIÓN DE CUNDINAMARCA) ---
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
        padding-top: 2.8rem !important;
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


# --- UTILIDAD PARA DETECTAR LOGOS EN CUALQUIER FORMATO (.png, .jpg, .jpeg, .webp) ---
@st.cache_data(ttl=300)
def obtener_logo_base64(nombres_base):
    carpetas = ["", "assets/", "img/", "imagenes/"]
    extensiones = [".png", ".jpg", ".jpeg", ".webp", ".PNG", ".JPG", ".JPEG"]
    for nombre in nombres_base:
        for carpeta in carpetas:
            for ext in extensiones:
                ruta = f"{carpeta}{nombre}{ext}"
                if os.path.exists(ruta):
                    with open(ruta, "rb") as f:
                        b64 = base64.b64encode(f.read()).decode()
                    ext_low = ext.lower()
                    mime = (
                        "image/jpeg"
                        if ext_low in [".jpg", ".jpeg"]
                        else ("image/webp" if ext_low == ".webp" else "image/png")
                    )
                    return b64, mime
    return None, None


LOGO_AGRO_B64, LOGO_AGRO_MIME = obtener_logo_base64(
    ["logo_agropulso", "agropulso", "logo_agro_pulso"]
)
LOGO_GOB_B64, LOGO_GOB_MIME = obtener_logo_base64(
    ["logo_gobernacion", "logo_cundinamarca", "gobernacion", "cundinamarca"]
)


def render_html_logos(altura_px=54, modo_compacto=False):
    """Genera la cabecera co-brandeada Agro Pulso + Gobernación de Cundinamarca."""
    img_agro = (
        f'<img src="data:{LOGO_AGRO_MIME};base64,{LOGO_AGRO_B64}" '
        f'style="height:{altura_px}px; width:auto; object-fit:contain;">'
        if LOGO_AGRO_B64
        else '<span style="background:#1E7E48; color:#FFF; padding:6px 12px; border-radius:8px; font-weight:800; font-size:0.85rem;">🌱 AGRO PULSO</span>'
    )

    img_gob = (
        f'<img src="data:{LOGO_GOB_MIME};base64,{LOGO_GOB_B64}" '
        f'style="height:{altura_px}px; width:auto; object-fit:contain;">'
        if LOGO_GOB_B64
        else '<span style="background:#0F291E; color:#FACC15; padding:6px 12px; border-radius:8px; font-weight:700; font-size:0.8rem; border:1px solid #FACC15;">🏛️ GOBERNACIÓN DE CUNDINAMARCA</span>'
    )

    gap = "12px" if modo_compacto else "22px"
    return (
        f'<div style="display:flex; align-items:center; justify-content:center; gap:{gap}; flex-wrap:wrap;">'
        f"{img_agro}"
        f'<div style="width:1.5px; height:{int(altura_px * 0.75)}px; background-color:#CBD5E1;"></div>'
        f"{img_gob}"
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


def evaluar_semaforo_kit_basico(temp_c, hum_rel, ph_val, vpd_val, cultivo):
    """Clasifica el estado del lote en Semáforo Verde / Amarillo / Rojo para extensión rural."""
    if temp_c <= 4.0:
        return (
            "#B91C1C",
            "#FEF2F2",
            "🔴 SEMÁFORO ROJO — ALERTA TEMPRANA DE HELADA",
            f"Temperatura en {temp_c:.1f} °C con riesgo térmico para {cultivo}. "
            "Acción sugerida: instalar cobertura térmica o barreras preventivas antes de la madrugada.",
        )
    if hum_rel < 35.0:
        return (
            "#B91C1C",
            "#FEF2F2",
            "🔴 SEMÁFORO ROJO — DÉFICIT HÍDRICO EN SUELO",
            f"Humedad edáfica en {hum_rel:.1f}% (por debajo del umbral crítico del 35%). "
            "Acción sugerida: programar aporte de agua y aplicar cobertura vegetal (mulch) para conservar humedad.",
        )
    if hum_rel > 85.0 or vpd_val < 0.35 or vpd_val > 1.45 or not (5.5 <= ph_val <= 7.2):
        return (
            "#B45309",
            "#FFFBEB",
            "🟡 SEMÁFORO AMARILLO — VIGILANCIA PREVENTIVA",
            f"Parámetros en zona de precaución (Hum: {hum_rel:.1f}%, VPD: {vpd_val} kPa, pH: {ph_val}). "
            "Acción sugerida: revisar drenaje/ventilación foliar o ajustar manejo de fertilización.",
        )
    return (
        "#15803D",
        "#F0FDF4",
        "🟢 SEMÁFORO VERDE — CONDICIONES EDAFOCLIMÁTICAS ÓPTIMAS",
        f"Humedad ({hum_rel:.1f}%), temperatura ({temp_c:.1f} °C) y VPD ({vpd_val} kPa) en rango estable para {cultivo}. "
        "Mantener monitoreo habitual en la parcela demostrativa.",
    )


# --- PANTALLA DE INICIO DE SESIÓN INSTITUCIONAL ---
if "auth" not in st.session_state:
    st.session_state.auth = False
    st.session_state.usuario_actual = None

if not st.session_state.auth:
    col1, col2, col3 = st.columns([1, 1.35, 1])
    with col2:
        st.write("<br>", unsafe_allow_html=True)

        # Tarjeta Superior Institucional con Logos de Agro Pulso y Gobernación
        st.markdown(
            f"""
            <div style="background:#FFFFFF; border-radius:16px 16px 0 0; padding:22px 24px 16px 24px;
                        border:1px solid #E2E8F0; border-bottom:none;
                        border-top:6px solid #1E7E48; box-shadow:0 8px 20px rgba(15,41,30,0.06);
                        text-align:center;">
                <div style="height:4px; width:80px; background:linear-gradient(90deg, #1E7E48, #EAB308);
                            margin:0 auto 14px auto; border-radius:4px;"></div>
                {render_html_logos(altura_px=62, modo_compacto=False)}
                <h2 style="color:#0F291E; font-weight:800; font-size:1.55rem; margin:14px 0 4px 0;">
                    Red UDVTA Cundinamarca
                </h2>
                <p style="color:#475569; font-size:0.88rem; margin:0;">
                    Unidades Demostrativas y de Validación Tecnológica Agropecuaria • <b>Kit Básico Solar</b>
                </p>
            </div>
            """,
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
                "Ingresar a la Plataforma Agro Pulso", use_container_width=True
            )

            if submit:
                user_data = iniciar_sesion(usuario, password)
                if user_data:
                    st.session_state.auth = True
                    st.session_state.usuario_actual = user_data
                    st.rerun()
                else:
                    st.error(
                        "Credenciales incorrectas. Verifique con la coordinación técnica."
                    )

        st.markdown(
            """
            <div style="text-align:center; margin-top:14px; color:#64748B; font-size:0.78rem;">
                Estrategia de Extensión Digital Agropecuaria • <b>Gobernación de Cundinamarca & OEI</b>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.stop()

# --- BLOQUE PRINCIPAL DE LA APLICACIÓN ---
try:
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

    # --- BARRA LATERAL IZQUIERDA (SIDEBAR) ---
    with st.sidebar:
        # Contenedor blanco superior para resaltar los logos institucionales
        st.markdown(
            f"""
            <div style="background:#FFFFFF; border-radius:12px; padding:12px 10px; margin-bottom:10px;
                        border-bottom:4px solid #EAB308; box-shadow:0 4px 10px rgba(0,0,0,0.18);">
                {render_html_logos(altura_px=42, modo_compacto=True)}
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"<div style='text-align:center; padding:4px 0 8px 0;'>"
            f"<span style='color:#FFFFFF; font-weight:700; font-size:0.9rem;'>{nombre_mostrar}</span><br>"
            f"<span style='background:rgba(234,179,8,0.18); color:#FDE047; padding:2px 10px; "
            f"border-radius:12px; font-size:0.7rem; font-weight:600;'>{rol_mostrar}</span></div>",
            unsafe_allow_html=True,
        )
        st.markdown("<hr style='margin:8px 0; border-color:#234E3B;'>", unsafe_allow_html=True)

        st.markdown(
            "<p style='color:#FDE047; font-size:0.72rem; font-weight:700; letter-spacing:0.6px; text-transform:uppercase; margin-bottom:6px;'>"
            "📍 Territorio UDVTA (15 Sedes)</p>",
            unsafe_allow_html=True,
        )
        provincias_disp = list(df_udvtas["provincia"].dropna().unique())
        provincia_sel = st.selectbox("Provincia", provincias_disp)

        df_munis = df_udvtas[df_udvtas["provincia"] == provincia_sel]
        municipios_disp = list(df_munis["municipio"].dropna().unique())
        municipio_sel = st.selectbox("Municipio", municipios_disp)

        fila_udvta = df_munis[df_munis["municipio"] == municipio_sel].iloc[0].to_dict()
        codigo_estacion = fila_udvta["codigo"]

        st.markdown(
            f"<div style='background-color:rgba(255,255,255,0.07); border-left:3px solid #EAB308; "
            f"padding:10px 12px; border-radius:8px; font-size:0.79rem; margin-top:6px;'>"
            f"<b>Nodo:</b> {codigo_estacion}<br>"
            f"<b>DANE / Altitud:</b> {fila_udvta.get('codigo_dane', 'N/A')} • {fila_udvta.get('altitud_msnm', 'N/A')} msnm<br>"
            f"<b>Cultivo:</b> {fila_udvta.get('cultivo_piloto', 'General')}</div>",
            unsafe_allow_html=True,
        )
        st.markdown("<hr style='margin:12px 0; border-color:#234E3B;'>", unsafe_allow_html=True)

        st.markdown(
            "<p style='color:#FDE047; font-size:0.72rem; font-weight:700; letter-spacing:0.6px; text-transform:uppercase; margin-bottom:6px;'>"
            "🧭 Módulos de Gestión</p>",
            unsafe_allow_html=True,
        )

        nav_items = [
            ("Monitor UDVTA", "📡 Monitor Kit Básico UDVTA"),
            ("Laboratorios y Decisiones", "🧪 Laboratorios y Decisiones"),
            ("Ficha Municipal Offline", "📥 Ficha Municipal Offline"),
            ("Mapa Red 15 UDVTA", "🗺️ Mapa Red 15 UDVTA"),
            ("Histórico Agroclimático", "📈 Histórico Agroclimático"),
        ]
        for clave_menu, etiqueta_btn in nav_items:
            prefijo = "▸ " if st.session_state.menu_activo == clave_menu else ""
            if st.button(f"{prefijo}{etiqueta_btn}", use_container_width=True):
                st.session_state.menu_activo = clave_menu
                st.rerun()

        st.markdown("<hr style='margin:12px 0; border-color:#234E3B;'>", unsafe_allow_html=True)
        auto_refresh = st.checkbox("🔄 Telemetría en vivo (8s)", value=False)
        if st.button("🚪 Cerrar Sesión", use_container_width=True):
            st.session_state.auth = False
            st.session_state.usuario_actual = None
            st.rerun()

    # --- BANNER SUPERIOR INSTITUCIONAL EN EL ÁREA PRINCIPAL ---
    st.markdown(
        f"""
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-left:6px solid #1E7E48;
                    border-radius:14px; padding:16px 22px; margin-bottom:18px;
                    box-shadow:0 4px 14px rgba(15,41,30,0.05);
                    display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:16px;">
            <div>
                <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px; flex-wrap:wrap;">
                    <span style="background:#DCFCE7; color:#166534; font-weight:700; font-size:0.72rem;
                                 padding:3px 10px; border-radius:20px; letter-spacing:0.4px;">
                        🟢 KIT BÁSICO SOLAR • MONITOREO EDAFOCLIMÁTICO
                    </span>
                    <span style="background:#FEF9C3; color:#854D0E; font-weight:700; font-size:0.72rem;
                                 padding:3px 10px; border-radius:20px;">
                        PROVINCIA {provincia_sel.upper()} • {fila_udvta.get('altitud_msnm', 'N/A')} MSNM
                    </span>
                </div>
                <h2 style="color:#0F291E; font-weight:800; font-size:1.45rem; margin:0 0 4px 0;">
                    {st.session_state.menu_activo} — {municipio_sel} ({codigo_estacion})
                </h2>
                <p style="color:#475569; font-size:0.84rem; margin:0;">
                    <b>Cultivo Piloto:</b> {fila_udvta.get('cultivo_piloto')} &nbsp;|&nbsp;
                    <b>Paquete:</b> {fila_udvta.get('paquete_tecnologico')}
                </p>
            </div>
            <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:10px; padding:8px 14px;">
                {render_html_logos(altura_px=44, modo_compacto=True)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ==============================================================================
    # VISTA 1: MONITOR ESTACIÓN UDVTA (KIT BÁSICO + SEMÁFORO + CÁPSULA IA)
    # ==============================================================================
    if st.session_state.menu_activo == "Monitor UDVTA":
        df = get_db_supabase("lecturas_sensores", 50, estacion_codigo=codigo_estacion)

        humedad_actual = 58.0
        temp_actual = 18.2
        ph_actual = 6.4
        tiene_datos_reales = not df.empty

        if not tiene_datos_reales:
            st.info(
                f"📡 **Estación {codigo_estacion} ({municipio_sel}) lista para vinculación en campo.** "
                "Aún no registra paquetes de telemetría propios; mostrando valores de referencia."
            )
            temp_val, hum_val, ph_val, tds_val = ("18.2 °C", "58.0 %", "6.4", "490 ppm")
        else:
            ultimo = df.iloc[0]
            val_t = ultimo.get("temp_suelo", ultimo.get("temperatura", "N/A"))
            val_h = ultimo.get("humedad_aire", ultimo.get("humedad_suelo", "N/A"))
            val_p = ultimo.get("ph", 6.5)
            val_tds = ultimo.get("tds", 520)

            temp_val = f"{val_t} °C" if val_t != "N/A" else "N/A"
            hum_val = f"{val_h} %" if val_h != "N/A" else "N/A"
            ph_val = f"{val_p}"
            tds_val = f"{val_tds} ppm"

            try:
                humedad_actual = float(val_h)
            except (ValueError, TypeError):
                humedad_actual = 58.0

            try:
                temp_actual = float(val_t)
            except (ValueError, TypeError):
                temp_actual = 18.2

            try:
                ph_actual = float(val_p)
            except (ValueError, TypeError):
                ph_actual = 6.5

        vpd_num = calcular_vpd(temp_actual, humedad_actual)
        vpd_val = f"{vpd_num} kPa"

        # SEMÁFORO AGROCLIMÁTICO Y RECOMENDACIÓN TÉCNICA
        color_borde, color_fondo, titulo_sem, texto_sem = evaluar_semaforo_kit_basico(
            temp_actual, humedad_actual, ph_actual, vpd_num, fila_udvta.get("cultivo_piloto", "el cultivo")
        )
        st.markdown(
            f"""
            <div style="background-color:{color_fondo}; border:1px solid {color_borde}33;
                        border-left:6px solid {color_borde};
                        padding:15px 20px; border-radius:12px; margin-bottom:18px;
                        box-shadow:0 3px 10px rgba(0,0,0,0.03);">
                <div style="color:{color_borde}; font-weight:800; font-size:1rem; margin-bottom:4px;">
                    {titulo_sem}
                </div>
                <div style="color:#1E293B; font-size:0.92rem; line-height:1.45;">
                    {texto_sem}
                </div>
                <div style="color:#64748B; font-size:0.78rem; margin-top:8px;">
                    <i>Nota metodológica: Herramienta de apoyo a la extensión rural; validar ajustes agronómicos con el facilitador UDVTA o asistencia técnica UMATA.</i>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("🌡️ Temp. Suelo / Ambiente", temp_val)
        c2.metric("💧 Humedad Edáfica / Rel.", hum_val)
        c3.metric("🧪 pH de Solución / Suelo", ph_val)
        c4.metric("⚡ Conductividad (TDS)", tds_val)

        st.write("<br>", unsafe_allow_html=True)
        col_s, col_m = st.columns([1.05, 2.45])
        with col_s:
            st.markdown("#### 🧠 Diagnóstico IA")
            estado_vpd = (
                "Óptimo (0.4–1.2)"
                if 0.4 <= vpd_num <= 1.2
                else ("Riesgo Fúngico (<0.4)" if vpd_num < 0.4 else "Alta Demanda (>1.2)")
            )
            st.metric("Déficit Presión Vapor (VPD)", vpd_val, delta=estado_vpd)
            st.metric(
                "Estado Enlace Telemetría",
                "En línea" if tiene_datos_reales else "En espera",
                delta="Nodo Solar IP65",
            )
        with col_m:
            st.markdown(f"#### 📍 Georreferenciación UDVTA — {municipio_sel}")
            df_mapa = pd.DataFrame({"lat": [float(fila_udvta["lat"])], "lon": [float(fila_udvta["lon"])]})
            st.map(df_mapa, zoom=14, use_container_width=True)

    # ==============================================================================
    # VISTA 2: LABORATORIOS PRÁCTICOS Y HOJAS DE DECISIÓN
    # ==============================================================================
    elif st.session_state.menu_activo == "Laboratorios y Decisiones":
        df_labs_all = get_db_supabase("laboratorios_practicos", 200)
        df_hojas_all = get_db_supabase("hojas_decision_productores", 500)

        total_labs = len(df_labs_all) if not df_labs_all.empty else 0
        total_prod = int(df_labs_all["participantes_total"].sum()) if (not df_labs_all.empty and "participantes_total" in df_labs_all.columns) else 0
        total_mujeres = int(df_labs_all["mujeres_count"].sum()) if (not df_labs_all.empty and "mujeres_count" in df_labs_all.columns) else 0
        total_hojas = len(df_hojas_all) if not df_hojas_all.empty else 0

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Laboratorios Realizados", f"{total_labs} / 45", delta=f"{round((total_labs/45)*100, 1)}% Meta")
        m2.metric("Productores Capacitados", f"{total_prod} / 1,370", delta="Cobertura Territorial")
        m3.metric("Participación Mujeres", f"{total_mujeres}", delta="Enfoque Diferencial")
        m4.metric("Hojas de Decisión", f"{total_hojas}", delta="Compromisos a 15 días")

        st.write("<br>", unsafe_allow_html=True)
        tab_lab, tab_hoja = st.tabs([
            f"📋 Registrar Laboratorio Práctico ({municipio_sel})",
            f"📝 Hoja de Decisión del Productor ({municipio_sel})"
        ])

        with tab_lab:
            with st.form("form_laboratorio_practico"):
                st.markdown(f"**Nueva Sesión de 4 Horas en {municipio_sel} ({codigo_estacion})**")
                c_l1, c_l2, c_l3 = st.columns(3)
                with c_l1:
                    num_grupo = st.selectbox("Grupo Territorial", [1, 2, 3])
                    fecha_ses = st.date_input("Fecha de la Jornada", value=date.today())
                with c_l2:
                    part_total = st.number_input("Total Productores Asistentes", min_value=1, max_value=80, value=30)
                    mujeres_cnt = st.number_input("Mujeres Rurales", min_value=0, max_value=80, value=14)
                with c_l3:
                    jovenes_cnt = st.number_input("Jóvenes Rurales (18–28 años)", min_value=0, max_value=80, value=8)
                    paquete_trab = st.selectbox(
                        "Paquete Tecnológico Trabajado",
                        [
                            "Gestión climática y adaptación productiva",
                            "Salud del suelo y bioeconomía rural",
                            "Productividad y toma de decisiones basada en evidencia",
                        ],
                    )
                reto_prio = st.text_input("Reto Productivo Priorizado por el Grupo", placeholder="Ej: Variabilidad de lluvias y manejo de humedad en fresa")
                obs_lab = st.text_area("Observaciones y Acuerdos del Taller", placeholder="Resumen de prácticas realizadas en la estación UDVTA...")

                if st.form_submit_button("💾 Guardar Acta de Laboratorio en Supabase", use_container_width=True):
                    try:
                        data_lab = {
                            "estacion_codigo": codigo_estacion,
                            "numero_grupo": num_grupo,
                            "fecha_sesion": str(fecha_ses),
                            "facilitador": nombre_mostrar,
                            "participantes_total": part_total,
                            "mujeres_count": mujeres_cnt,
                            "jovenes_count": jovenes_cnt,
                            "paquete_trabajado": paquete_trab,
                            "reto_priorizado": reto_prio.strip(),
                            "observaciones": obs_lab.strip(),
                        }
                        supabase.table("laboratorios_practicos").insert(data_lab).execute()
                        st.success("✅ Laboratorio práctico registrado exitosamente.")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error guardando laboratorio: {e}")

            st.markdown("#### Sesiones Registradas Recientemente")
            if not df_labs_all.empty:
                st.dataframe(df_labs_all.drop(columns=["id"], errors="ignore"), use_container_width=True, hide_index=True)
            else:
                st.info("Aún no hay sesiones registradas en la base de datos.")

        with tab_hoja:
            with st.form("form_hoja_decision"):
                st.markdown(f"**Hoja de Decisión Individual — {municipio_sel} ({codigo_estacion})**")
                c_h1, c_h2 = st.columns(2)
                with c_h1:
                    prod_nombre = st.text_input("Nombre del Productor(a)", placeholder="Ej: María Fernanda González")
                    prod_vereda = st.text_input("Vereda", placeholder="Ej: Vereda Pueblo Viejo")
                    prod_sistema = st.text_input("Sistema Productivo", value=str(fila_udvta.get("cultivo_piloto", "")))
                    dato_clima = st.text_input("Dato Climático / Sensor Analizado", placeholder="Ej: Humedad suelo 32% y pronóstico seco 10 días")
                with c_h2:
                    reto_prod = st.text_input("1. Reto Productivo Identificado", placeholder="Ej: Estrés hídrico en floración")
                    alt_elegida = st.text_input("2. Alternativa Tecnológica Elegida", placeholder="Ej: Cobertura vegetal (mulch) y ajuste de siembra")
                    comp_15 = st.text_input("3. Compromiso Verificable a 15 Días", placeholder="Ej: Instalar cobertura en 2 surcos y medir humedad")
                    pareja_comp = st.text_input("4. Pareja de Seguimiento (Productor Vecino)", placeholder="Ej: José Antonio Ruiz")

                if st.form_submit_button("💾 Registrar Hoja de Decisión", use_container_width=True):
                    if prod_nombre.strip() and comp_15.strip():
                        try:
                            data_hoja = {
                                "estacion_codigo": codigo_estacion,
                                "nombre_productor": prod_nombre.strip(),
                                "vereda": prod_vereda.strip(),
                                "sistema_productivo": prod_sistema.strip(),
                                "reto_productivo": reto_prod.strip(),
                                "alternativa_elegida": alt_elegida.strip(),
                                "dato_climatico_usado": dato_clima.strip(),
                                "compromiso_15_dias": comp_15.strip(),
                                "pareja_compromiso": pareja_comp.strip(),
                            }
                            supabase.table("hojas_decision_productores").insert(data_hoja).execute()
                            st.success(f"✅ Hoja de decisión guardada para {prod_nombre}.")
                            time.sleep(1)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error guardando hoja de decisión: {e}")
                    else:
                        st.warning("Completa al menos el nombre del productor y su compromiso a 15 días.")

            if not df_hojas_all.empty:
                st.markdown("#### Compromisos de Productores Registrados")
                st.dataframe(df_hojas_all.drop(columns=["id"], errors="ignore"), use_container_width=True, hide_index=True)

    # ==============================================================================
    # VISTA 3: FICHA MUNICIPAL OFFLINE
    # ==============================================================================
    elif st.session_state.menu_activo == "Ficha Municipal Offline":
        st.info(
            "💡 **Modo Respaldo Rural:** Descarga esta ficha y la plantilla CSV antes de desplazarte a veredas sin cobertura "
            "celular para guiar el laboratorio práctico y registrar compromisos localmente."
        )

        col_off1, col_off2 = st.columns([1.4, 1])
        with col_off1:
            st.markdown("#### Parámetros Agronómicos y de Referencia UDVTA")
            tabla_ficha = pd.DataFrame([
                {"Parámetro": "Código Estación UDVTA", "Valor": codigo_estacion},
                {"Parámetro": "Configuración Hardware", "Valor": "Kit Básico Solar (Solo Monitoreo)"},
                {"Parámetro": "Provincia / Municipio", "Valor": f"{provincia_sel} — {municipio_sel} (DANE {fila_udvta.get('codigo_dane')})"},
                {"Parámetro": "Altitud de Referencia", "Valor": f"{fila_udvta.get('altitud_msnm')} m.s.n.m."},
                {"Parámetro": "Sistema Productivo Piloto", "Valor": str(fila_udvta.get("cultivo_piloto"))},
                {"Parámetro": "Paquete Tecnológico Priorizado", "Valor": str(fila_udvta.get("paquete_tecnologico"))},
                {"Parámetro": "Semáforo Rojo — Humedad Suelo", "Valor": "< 35.0 % (Recomendar aporte hídrico y cobertura)"},
                {"Parámetro": "Semáforo Rojo — Alerta Helada", "Valor": "<= 4.0 °C en madrugada"},
                {"Parámetro": "Semáforo Verde — Rango Óptimo", "Valor": "VPD: 0.4 – 1.2 kPa | pH: 5.8 – 6.8"},
            ])
            st.dataframe(tabla_ficha, use_container_width=True, hide_index=True)

        with col_off2:
            st.markdown("#### Descargas para Trabajo en Campo")
            contenido_ficha_txt = (
                f"ESTRATEGIA AGRO PULSO - GOBERNACION DE CUNDINAMARCA & OEI\n"
                f"FICHA TECNICA TERRITORIAL (MODO OFFLINE)\n"
                f"=================================================================\n"
                f"Estacion: {codigo_estacion} (Kit Basico de Monitoreo Solar)\n"
                f"Municipio: {municipio_sel} ({provincia_sel}) | Codigo DANE: {fila_udvta.get('codigo_dane')}\n"
                f"Altitud: {fila_udvta.get('altitud_msnm')} msnm | Coordenadas: {fila_udvta.get('lat')}, {fila_udvta.get('lon')}\n"
                f"Cultivo Piloto: {fila_udvta.get('cultivo_piloto')}\n"
                f"Paquete Tecnologico: {fila_udvta.get('paquete_tecnologico')}\n\n"
                f"SEMAFORO AGROCLIMATICO EN CAMPO:\n"
                f"- ROJO (Humedad < 35%): Deficit hidrico -> Revisar cobertura vegetal y programar aporte de agua.\n"
                f"- ROJO (Temp <= 4.0 C): Riesgo de helada -> Implementar proteccion termica preventiva.\n"
                f"- AMARILLO (VPD > 1.2 kPa o < 0.4 kPa): Precaucion -> Ajustar horario de aplicacion o ventilacion.\n"
                f"- VERDE: Condiciones estables para el cultivo.\n\n"
                f"Nota: Validar cualquier ajuste agronomico con el facilitador UDVTA o asistencia tecnica UMATA.\n"
            )
            st.download_button(
                label="📄 Descargar Ficha Técnica Municipal (.txt)",
                data=contenido_ficha_txt,
                file_name=f"Ficha_Offline_{codigo_estacion}_{municipio_sel}.txt",
                mime="text/plain",
                use_container_width=True,
            )

            st.write("")
            plantilla_csv = (
                "estacion_codigo,nombre_productor,vereda,sistema_productivo,reto_productivo,alternativa_elegida,dato_climatico_usado,compromiso_15_dias,pareja_compromiso\n"
                f"{codigo_estacion},,,,,,,,,\n"
            )
            st.download_button(
                label="📊 Descargar Plantilla Hojas de Decisión (.csv)",
                data=plantilla_csv,
                file_name=f"Plantilla_Decisiones_{codigo_estacion}.csv",
                mime="text/csv",
                use_container_width=True,
            )

    # ==============================================================================
    # VISTA 4: MAPA RED 15 UDVTA CUNDINAMARCA
    # ==============================================================================
    elif st.session_state.menu_activo == "Mapa Red 15 UDVTA":
        st.map(df_udvtas[["lat", "lon"]], zoom=8, use_container_width=True)
        cols_red = [c for c in ["codigo", "provincia", "municipio", "codigo_dane", "altitud_msnm", "cultivo_piloto", "paquete_tecnologico"] if c in df_udvtas.columns]
        st.dataframe(df_udvtas[cols_red], use_container_width=True, hide_index=True)

    # ==============================================================================
    # VISTA 5: HISTÓRICO AGROCLIMÁTICO Y VPD
    # ==============================================================================
    elif st.session_state.menu_activo == "Histórico Agroclimático":
        df_hist = get_db_supabase("lecturas_sensores", 100, estacion_codigo=codigo_estacion)

        if not df_hist.empty:
            if "id" in df_hist.columns:
                df_hist = df_hist.sort_values(by="id", ascending=True).reset_index(drop=True)
            elif "created_at" in df_hist.columns:
                df_hist = df_hist.sort_values(by="created_at", ascending=True).reset_index(drop=True)

            if "created_at" in df_hist.columns:
                df_hist["Hora"] = pd.to_datetime(df_hist["created_at"]).dt.strftime("%H:%M:%S")
            else:
                df_hist["Hora"] = df_hist.index.astype(str)

            col_t = "temp_suelo" if "temp_suelo" in df_hist.columns else "temperatura"
            col_h = "humedad_aire" if "humedad_aire" in df_hist.columns else "humedad_suelo"

            if col_t in df_hist.columns and col_h in df_hist.columns:
                df_chart = df_hist[["Hora", col_t, col_h]].copy()
                df_chart.columns = ["Hora", "Temperatura (°C)", "Humedad (%)"]
                df_chart = df_chart.set_index("Hora")

                st.line_chart(df_chart, color=["#E74C3C", "#1E7E48"])
                st.markdown("#### Últimos 10 Muestreos Registrados")
                st.dataframe(df_chart.tail(10), use_container_width=True, hide_index=False)
            else:
                st.warning("Estructura de columnas no reconocida para generar la gráfica.")
        else:
            st.info(f"Aún no hay serie histórica registrada para {codigo_estacion}.")

    if auto_refresh and st.session_state.menu_activo == "Monitor UDVTA":
        time.sleep(8)
        st.rerun()

except Exception as e:
    st.error(f"Error al cargar el panel de Agro Pulso: {e}")
