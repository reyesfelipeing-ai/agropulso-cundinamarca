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
    page_title="Agro Pulso | Red UDVTA Cundinamarca",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- ESTILOS CSS INSTITUCIONALES (AGRO PULSO) ---
st.markdown(
    """<style>
    .stApp { background-color: #EFF4F0 !important; }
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


# --- AUTENTICACIÓN (LOGIN DIRECTO SIN CONTENEDOR VACÍO) ---
if "auth" not in st.session_state:
    st.session_state.auth = False
    st.session_state.usuario_actual = None

if not st.session_state.auth:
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

# --- BLOQUE PRINCIPAL PROTEGIDO CONTRA ERRORES SILENCIOSOS ---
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

    # --- BANNER IZQUIERDO INSTITUCIONAL (SIDEBAR) ---
    with st.sidebar:
        if os.path.exists("logo_agropulso.png"):
            st.image("logo_agropulso.png", width=150)
        else:
            st.markdown(
                "<h2 style='text-align: center; color: #FFFFFF; margin-bottom: 0;'>🌱 AGRO PULSO</h2>"
                "<p style='text-align: center; color: #86EFAC; font-size: 0.75rem;'>CUNDINAMARCA • OEI</p>",
                unsafe_allow_html=True,
            )

        st.markdown(
            f"<p style='text-align: center; color: #A7F3D0; font-size: 0.85rem; margin-top: 8px;'>"
            f"<b>{nombre_mostrar}</b><br><span style='font-size: 0.75rem;'>{rol_mostrar}</span></p>",
            unsafe_allow_html=True,
        )
        st.markdown("---")

        st.markdown(
            "<p style='color: #86EFAC; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;'>"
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
            f"<div style='background-color: #243E30; padding: 10px; border-radius: 6px; font-size: 0.8rem;'>"
            f"<b>Estación:</b> {codigo_estacion}<br>"
            f"<b>DANE / Altitud:</b> {fila_udvta.get('codigo_dane', 'N/A')} • {fila_udvta.get('altitud_msnm', 'N/A')} msnm<br>"
            f"<b>Cultivo:</b> {fila_udvta.get('cultivo_piloto', 'General')}</div>",
            unsafe_allow_html=True,
        )
        st.markdown("---")

        st.markdown(
            "<p style='color: #86EFAC; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;'>"
            "⚙️ Enfoque de Gestión</p>",
            unsafe_allow_html=True,
        )

        modo_defecto = (
            1
            if st.session_state.get("modo_operacion") == "🤝 Gestión Hídrica Asociativa"
            else 0
        )
        modo_sel = st.radio(
            "Modo de Vista:",
            ["🌱 Estación UDVTA (Parcela)", "🤝 Gestión Hídrica Asociativa"],
            index=modo_defecto,
            key="modo_operacion",
            label_visibility="collapsed",
        )
        st.markdown("---")

        st.markdown(
            "<p style='color: #86EFAC; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;'>"
            "🧭 Módulos Agro Pulso</p>",
            unsafe_allow_html=True,
        )
        if st.button("📡 Monitor Estación UDVTA", use_container_width=True):
            st.session_state.menu_activo = "Monitor UDVTA"
            st.rerun()
        if st.button("🧪 Laboratorios y Decisiones", use_container_width=True):
            st.session_state.menu_activo = "Laboratorios y Decisiones"
            st.rerun()
        if st.button("📥 Ficha Municipal Offline", use_container_width=True):
            st.session_state.menu_activo = "Ficha Municipal Offline"
            st.rerun()
        if st.button("🗺️ Mapa Red 15 UDVTA", use_container_width=True):
            st.session_state.menu_activo = "Mapa Red 15 UDVTA"
            st.rerun()
        if st.button("📊 Balance Hídrico e Impacto", use_container_width=True):
            st.session_state.menu_activo = "Balance Hídrico e Impacto"
            st.rerun()
        if st.button("📋 Bitácora de Actuaciones", use_container_width=True):
            st.session_state.menu_activo = "Bitácora de Actuaciones"
            st.rerun()

        st.markdown("---")
        auto_refresh = st.checkbox("🔄 Telemetría en vivo (8s)", value=False)
        if st.button("🚪 Cerrar Sesión", use_container_width=True):
            st.session_state.auth = False
            st.session_state.usuario_actual = None
            st.rerun()

    # --- CONSULTA DE ESTADO DE VÁLVULA ---
    def obtener_estado_valvula(estacion):
        try:
            res = (
                supabase.table("comandos_riego")
                .select("*")
                .eq("dispositivo", estacion)
                .order("id", desc=True)
                .limit(1)
                .execute()
            )
            if res.data and len(res.data) > 0:
                return res.data[0]
        except Exception:
            pass
        return None

    cmd_ultimo = obtener_estado_valvula(codigo_estacion)
    estado_valvula = "CERRADA"
    if (
        cmd_ultimo
        and cmd_ultimo.get("accion") == "ABRIR_RIEGO"
        and cmd_ultimo.get("estado") == "EJECUTADO"
    ):
        estado_valvula = "ABIERTA"

    # --- ENCABEZADO Y CONTROL REMOTO ---
    es_asociativo = st.session_state.get("modo_operacion") == "🤝 Gestión Hídrica Asociativa"
    col_head1, col_head2 = st.columns([2.5, 1.5])

    with col_head1:
        titulo_modulo = (
            f"Distrito Hídrico Asociativo — {municipio_sel}"
            if es_asociativo and st.session_state.menu_activo == "Monitor UDVTA"
            else f"{st.session_state.menu_activo} — {municipio_sel} ({codigo_estacion})"
        )
        st.markdown(
            f"<h2 style='color: #16281E; margin-bottom: 2px;'>{titulo_modulo}</h2>",
            unsafe_allow_html=True,
        )
        st.caption(
            f"Provincia: {provincia_sel} | Cultivo: {fila_udvta.get('cultivo_piloto')} | "
            f"Paquete: {fila_udvta.get('paquete_tecnologico')}"
        )
        if estado_valvula == "ABIERTA":
            st.markdown(
                "<b>Actuador Hidráulico:</b> <span style='color: #1E7E48; font-weight: bold;'>🟢 RIEGO ACTIVO (VÁLVULA ABIERTA)</span>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                "<b>Actuador Hidráulico:</b> <span style='color: #64748B; font-weight: bold;'>🔴 EN ESPERA (VÁLVULA CERRADA)</span>",
                unsafe_allow_html=True,
            )

    with col_head2:
        col_b1, col_b2 = st.columns(2)
        with col_b1:
            if st.button("⚡ ACTIVAR RIEGO", use_container_width=True):
                try:
                    comando_data = {
                        "dispositivo": f"ASOC_{municipio_sel.upper()}" if es_asociativo else codigo_estacion,
                        "accion": "ABRIR_RIEGO",
                        "duracion_min": 30,
                        "estado": "PENDIENTE",
                        "usuario_solicitante": (
                            usuario_actual.get("email", "coordinacion@agropulso.org")
                            if isinstance(usuario_actual, dict)
                            else "coordinacion@agropulso.org"
                        ),
                    }
                    supabase.table("comandos_riego").insert(comando_data).execute()
                    st.success(f"Orden enviada a {codigo_estacion}.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

        with col_b2:
            if st.button("🔒 DETENER RIEGO", use_container_width=True):
                try:
                    comando_data = {
                        "dispositivo": f"ASOC_{municipio_sel.upper()}" if es_asociativo else codigo_estacion,
                        "accion": "CERRAR_RIEGO",
                        "duracion_min": 0,
                        "estado": "PENDIENTE",
                        "usuario_solicitante": (
                            usuario_actual.get("email", "coordinacion@agropulso.org")
                            if isinstance(usuario_actual, dict)
                            else "coordinacion@agropulso.org"
                        ),
                    }
                    supabase.table("comandos_riego").insert(comando_data).execute()
                    st.warning(f"Orden de cierre enviada a {codigo_estacion}.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    st.markdown("---")

    # ==============================================================================
    # VISTA 1: MONITOR ESTACIÓN UDVTA
    # ==============================================================================
    if st.session_state.menu_activo == "Monitor UDVTA":
        if es_asociativo:
            kpi1, kpi2, kpi3, kpi4 = st.columns(4)
            kpi1.metric("💧 Vol. Reservorio", "4,250 m³", delta="85% Capacidad")
            kpi2.metric("👨‍🌾 Familias Beneficiadas", "12 Predios", delta=municipio_sel)
            kpi3.metric("⛽ Combustible Evitado", "320 Galones", delta="Bombeo Solar")
            kpi4.metric("⚡ Generación Nodo", "18.5 kWh/día", delta="100% Fotovoltaico")

            st.write("<br>", unsafe_allow_html=True)
            col_turnos, col_mapa_b2g = st.columns([1.5, 1])

            with col_turnos:
                st.markdown(f"### 📋 Turnos Hídricos Asociativos — {municipio_sel}")

                with st.expander("➕ Asignar Nuevo Turno en Laboratorio Práctico", expanded=False):
                    with st.form("form_nuevo_turno"):
                        col_f1, col_f2 = st.columns(2)
                        with col_f1:
                            familia_predio = st.text_input("Predio / Productor", placeholder="Ej: Finca La Esperanza")
                            vereda = st.text_input("Vereda / Sector", value="Sector Central")
                        with col_f2:
                            volumen_m3 = st.number_input("Cuota Asignada (m³)", min_value=5, max_value=200, value=35)
                            estado_inicial = st.selectbox("Estado del Turno", ["PROGRAMADO", "EN_CURSO", "FINALIZADO"])

                        btn_guardar_turno = st.form_submit_button("💾 Registrar Turno en Nube", use_container_width=True)

                        if btn_guardar_turno:
                            if familia_predio.strip():
                                try:
                                    nuevo_turno = {
                                        "familia_predio": familia_predio.strip(),
                                        "vereda": vereda.strip(),
                                        "volumen_m3_asignado": volumen_m3,
                                        "volumen_m3_usado": 0.0,
                                        "estado": estado_inicial,
                                        "finca_id": codigo_estacion,
                                    }
                                    supabase.table("turnos_riego").insert(nuevo_turno).execute()
                                    st.success(f"¡Turno guardado para {familia_predio}!")
                                    time.sleep(1)
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error guardando turno: {e}")
                            else:
                                st.warning("Por favor ingresa el nombre del predio o productor.")

                df_turnos = get_db_supabase("turnos_riego", 50)
                if not df_turnos.empty and "finca_id" in df_turnos.columns:
                    df_turnos_est = df_turnos[df_turnos["finca_id"] == codigo_estacion]
                else:
                    df_turnos_est = df_turnos

                if not df_turnos_est.empty and "familia_predio" in df_turnos_est.columns:
                    cols_turnos = [
                        c for c in ["familia_predio", "vereda", "volumen_m3_asignado", "volumen_m3_usado", "estado"]
                        if c in df_turnos_est.columns
                    ]
                    df_mostrar = df_turnos_est[cols_turnos].rename(columns={
                        "familia_predio": "Predio / Productor",
                        "vereda": "Vereda",
                        "volumen_m3_asignado": "Cuota (m³)",
                        "volumen_m3_usado": "Usado (m³)",
                        "estado": "Estado",
                    })
                    st.dataframe(df_mostrar, use_container_width=True, hide_index=True)
                else:
                    st.info(f"Aún no hay turnos registrados para {codigo_estacion}. Usa el formulario superior para crear el primero.")

            with col_mapa_b2g:
                st.markdown(f"### 🗺️ Ubicación {municipio_sel}")
                df_mapa = pd.DataFrame({
                    "lat": [float(fila_udvta["lat"]), float(fila_udvta["lat"]) + 0.003],
                    "lon": [float(fila_udvta["lon"]), float(fila_udvta["lon"]) + 0.003],
                })
                st.map(df_mapa, zoom=13, use_container_width=True)

        else:
            df = get_db_supabase("lecturas_sensores", 50, estacion_codigo=codigo_estacion)

            humedad_actual = 58.0
            temp_actual = 18.2

            if df.empty:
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

            vpd_num = calcular_vpd(temp_actual, humedad_actual)
            vpd_val = f"{vpd_num} kPa"

            if temp_actual <= 4.0:
                st.warning(
                    f"❄️ **ALERTA TEMPRANA DE HELADA ({temp_actual:.1f} °C):** Riesgo térmico en {municipio_sel} "
                    f"para {fila_udvta.get('cultivo_piloto')}. Se recomienda activar microaspersión antihelada."
                )

            if humedad_actual < 35.0:
                st.error(
                    f"⚠️ **CÁPSULA IA — DÉFICIT HÍDRICO DETECTADO:** Humedad edáfica en {humedad_actual:.1f}% "
                    f"en {codigo_estacion}. Recomendación: pulso de riego de 30 minutos."
                )
                if st.button("🤖 EJECUTAR RECOMENDACIÓN IA (30 MIN)", use_container_width=True):
                    try:
                        comando_autonomo = {
                            "dispositivo": codigo_estacion,
                            "accion": "ABRIR_RIEGO",
                            "duracion_min": 30,
                            "estado": "PENDIENTE",
                            "usuario_solicitante": "IA_AGROPULSO_AUTONOMA",
                        }
                        supabase.table("comandos_riego").insert(comando_autonomo).execute()
                        st.success("🤖 Orden autónoma de Agro Pulso enviada a la estación.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al enviar orden autónoma: {e}")

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Temp. Suelo / Ambiente", temp_val)
            c2.metric("Humedad Edáfica / Rel.", hum_val)
            c3.metric("pH de Solución", ph_val)
            c4.metric("Conductividad (TDS)", tds_val)

            st.write("<br>", unsafe_allow_html=True)
            col_s, col_m = st.columns([1, 2.5])
            with col_s:
                st.markdown(f"**Diagnóstico IA — {codigo_estacion}**")
                estado_vpd = "Óptimo (0.4–1.2)" if 0.4 <= vpd_num <= 1.2 else ("Riesgo Fúngico (<0.4)" if vpd_num < 0.4 else "Estrés Hídrico (>1.2)")
                st.metric("Déficit Presión Vapor (VPD)", vpd_val, delta=estado_vpd)
                st.metric("Conductividad (CE)", "1.2 dS/m", delta="Nodo Solar IP65")
            with col_m:
                st.markdown(f"**Georreferenciación UDVTA ({municipio_sel}, {provincia_sel})**")
                df_mapa = pd.DataFrame({"lat": [float(fila_udvta["lat"])], "lon": [float(fila_udvta["lon"])]})
                st.map(df_mapa, zoom=14, use_container_width=True)

    # ==============================================================================
    # VISTA 2: LABORATORIOS PRÁCTICOS Y HOJAS DE DECISIÓN
    # ==============================================================================
    elif st.session_state.menu_activo == "Laboratorios y Decisiones":
        st.markdown("### 🧪 Seguimiento de Laboratorios Prácticos y Hojas de Decisión")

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
                    alt_elegida = st.text_input("2. Alternativa Tecnológica Elegida", placeholder="Ej: Riego por pulsos + cobertura vegetal (mulch)")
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
        st.markdown(f"### 📥 Ficha Técnica Territorial Offline — {municipio_sel} ({codigo_estacion})")
        st.info(
            "💡 **Modo Respaldo Rural:** Descarga esta ficha y la plantilla CSV antes de desplazarte a veredas sin cobertura "
            "celular para guiar el laboratorio práctico y registrar compromisos localmente."
        )

        col_off1, col_off2 = st.columns([1.4, 1])
        with col_off1:
            st.markdown("#### Parámetros Agronómicos y de Referencia UDVTA")
            tabla_ficha = pd.DataFrame([
                {"Parámetro": "Código Estación UDVTA", "Valor": codigo_estacion},
                {"Parámetro": "Provincia / Municipio", "Valor": f"{provincia_sel} — {municipio_sel} (DANE {fila_udvta.get('codigo_dane')})"},
                {"Parámetro": "Altitud de Referencia", "Valor": f"{fila_udvta.get('altitud_msnm')} m.s.n.m."},
                {"Parámetro": "Sistema Productivo Piloto", "Valor": str(fila_udvta.get("cultivo_piloto"))},
                {"Parámetro": "Paquete Tecnológico Priorizado", "Valor": str(fila_udvta.get("paquete_tecnologico"))},
                {"Parámetro": "Umbral Crítico Humedad Suelo", "Valor": "< 35.0 % (Activar pulso de riego)"},
                {"Parámetro": "Umbral Alerta Temprana Helada", "Valor": "<= 4.0 °C en madrugada"},
                {"Parámetro": "Rango Óptimo VPD / pH Suelo", "Valor": "VPD: 0.4 – 1.2 kPa | pH: 5.8 – 6.8"},
            ])
            st.dataframe(tabla_ficha, use_container_width=True, hide_index=True)

        with col_off2:
            st.markdown("#### Descargas para Trabajo en Campo")
            contenido_ficha_txt = (
                f"ESTRATEGIA AGRO PULSO - FICHA TECNICA TERRITORIAL (MODO OFFLINE)\n"
                f"=================================================================\n"
                f"Estacion: {codigo_estacion}\n"
                f"Municipio: {municipio_sel} ({provincia_sel}) | Codigo DANE: {fila_udvta.get('codigo_dane')}\n"
                f"Altitud: {fila_udvta.get('altitud_msnm')} msnm | Coordenadas: {fila_udvta.get('lat')}, {fila_udvta.get('lon')}\n"
                f"Cultivo Piloto: {fila_udvta.get('cultivo_piloto')}\n"
                f"Paquete Tecnologico: {fila_udvta.get('paquete_tecnologico')}\n\n"
                f"UMBRALES DE DECISION EN CAMPO:\n"
                f"- Humedad Edafica < 35%: Deficit hidrico -> Aplicar pulso de riego de 30 min y revisar cobertura.\n"
                f"- Temperatura <= 4.0 C: Riesgo de helada -> Activar microaspersion preventiva en madrugada.\n"
                f"- VPD > 1.2 kPa: Alta demanda atmosferica -> Evitar aplicaciones foliares en horas pico.\n"
                f"- pH fuera de 5.8 - 6.8: Ajustar enmienda o fertilizacion segun analisis.\n"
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
        st.markdown("### 🗺️ Red Departamental de 15 Unidades Demostrativas (UDVTA) — Cundinamarca")
        st.map(df_udvtas[["lat", "lon"]], zoom=8, use_container_width=True)
        cols_red = [c for c in ["codigo", "provincia", "municipio", "codigo_dane", "altitud_msnm", "cultivo_piloto", "paquete_tecnologico"] if c in df_udvtas.columns]
        st.dataframe(df_udvtas[cols_red], use_container_width=True, hide_index=True)

    # ==============================================================================
    # VISTA 5: BALANCE HÍDRICO E IMPACTO
    # ==============================================================================
    elif st.session_state.menu_activo == "Balance Hídrico e Impacto":
        st.markdown(f"### 📊 Indicadores de Eficiencia Hídrica y Energética — {municipio_sel} ({codigo_estacion})")

        df_cmds = get_db_supabase("comandos_riego", 100)
        riegos_ejecutados = 0
        if not df_cmds.empty and "estado" in df_cmds.columns:
            riegos_ejecutados = len(df_cmds[df_cmds["estado"] == "EJECUTADO"])

        litros_ahorrados = riegos_ejecutados * 450
        gasolina_ahorrada_gal = riegos_ejecutados * 0.4
        pesos_ahorrados = gasolina_ahorrada_gal * 15500

        kpi1, kpi2, kpi3 = st.columns(3)
        kpi1.metric("Agua Optimizada", f"{litros_ahorrados:,} L", delta="Riego de Precisión")
        kpi2.metric("Combustible Evitado", f"{gasolina_ahorrada_gal:.1f} Gal", delta="100% Solar")
        kpi3.metric("Ahorro Estimado ($)", f"${pesos_ahorrados:,.0f} COP", delta="Sostenibilidad Rural")

        st.write("<br>", unsafe_allow_html=True)
        st.markdown(f"### Serie Temporal de Telemetría — {codigo_estacion}")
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

    # ==============================================================================
    # VISTA 6: BITÁCORA DE ACTUACIONES
    # ==============================================================================
    elif st.session_state.menu_activo == "Bitácora de Actuaciones":
        st.markdown("### 📋 Auditoría de Órdenes Remotas y Decisiones Autónomas IA")
        df_ev = get_db_supabase("comandos_riego", 30)

        if not df_ev.empty:
            cols_mostrar = [
                c for c in [
                    "created_at",
                    "dispositivo",
                    "accion",
                    "duracion_min",
                    "estado",
                    "usuario_solicitante",
                ] if c in df_ev.columns
            ]
            df_vista = df_ev[cols_mostrar].copy()

            if "created_at" in df_vista.columns:
                df_vista["created_at"] = pd.to_datetime(df_vista["created_at"]).dt.strftime("%Y-%m-%d %H:%M:%S")
                df_vista.rename(columns={"created_at": "Fecha / Hora"}, inplace=True)

            st.dataframe(df_vista, use_container_width=True, hide_index=True)
        else:
            st.info("No hay eventos ni órdenes registradas en la nube todavía.")

    if auto_refresh and st.session_state.menu_activo == "Monitor UDVTA":
        time.sleep(8)
        st.rerun()

except Exception as e:
    st.error(f"Error al cargar el panel de Agro Pulso: {e}")
