import base64
from datetime import datetime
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
    .block-container { padding-top: 1.8rem !important; }

    /* BANNER IZQUIERDO INSTITUCIONAL */
    [data-testid="stSidebar"] { background-color: #16281E !important; }

    /* CORRECCIÓN CONTRASTE: Texto claro legible en toda la barra lateral */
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
    .main div.stButton > button, div.stFormSubmitButton > button {
        background-color: #1E7E48 !important;
        color: white !important;
        border-radius: 6px !important;
        border: none !important;
        font-weight: 600 !important;
    }
    .main div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        background-color: #145A32 !important;
        color: white !important;
    }

    div[data-testid="stForm"] {
        background-color: #FFFFFF !important;
        border-radius: 12px;
        padding: 28px;
        border-top: 5px solid #1E7E48 !important;
        box-shadow: 0 4px 14px rgba(0,0,0,0.06);
    }
</style>""",
    unsafe_allow_html=True,
)

# --- CATÁLOGO TERRITORIAL UDVTA (CUNDINAMARCA) ---
CATALOGO_UDVTA = {
    "Sabana Occidente": {
        "Facatativá": {"codigo": "UDVTA-FAC-01", "cultivo": "Fresa / Hortalizas", "lat": 4.8143, "lon": -74.3547},
        "Mosquera":   {"codigo": "UDVTA-MOS-02", "cultivo": "Lechuga / Espinaca", "lat": 4.7059, "lon": -74.2302},
        "Madrid":     {"codigo": "UDVTA-MAD-03", "cultivo": "Hortalizas / Flores", "lat": 4.7324, "lon": -74.2642},
        "Funza":      {"codigo": "UDVTA-FUN-04", "cultivo": "Hortalizas de Hoja", "lat": 4.7164, "lon": -74.2119},
    },
    "Sabana Centro": {
        "Tenjo":      {"codigo": "UDVTA-TEN-05", "cultivo": "Papa / Arveja", "lat": 4.8717, "lon": -74.1436},
        "Zipaquirá":  {"codigo": "UDVTA-ZIP-06", "cultivo": "Papa Criolla", "lat": 5.0221, "lon": -74.0048},
        "Chía":       {"codigo": "UDVTA-CHI-07", "cultivo": "Hortalizas Orgánicas", "lat": 4.8616, "lon": -74.0325},
    },
    "Sumapaz": {
        "Fusagasugá": {"codigo": "UDVTA-FUS-08", "cultivo": "Mora / Tomate de Árbol", "lat": 4.3365, "lon": -74.3638},
        "Silvania":   {"codigo": "UDVTA-SIL-09", "cultivo": "Aguacate / Cítricos", "lat": 4.4033, "lon": -74.3881},
    },
    "Oriente": {
        "Cáqueza":    {"codigo": "UDVTA-CAQ-10", "cultivo": "Habichuela / Tomate", "lat": 4.4058, "lon": -73.9486},
        "Chipaque":   {"codigo": "UDVTA-CHP-11", "cultivo": "Papa / Cebolla", "lat": 4.4425, "lon": -74.0453},
    },
}


# --- BASE DE DATOS HELPER ---
def get_db_supabase(tabla, limite=50):
    try:
        response = (
            supabase.table(tabla)
            .select("*")
            .order("created_at", desc=True)
            .limit(limite)
            .execute()
        )
        if response.data:
            return pd.DataFrame(response.data)
    except Exception:
        pass

    try:
        response = (
            supabase.table(tabla)
            .select("*")
            .order("id", desc=True)
            .limit(limite)
            .execute()
        )
        if response.data:
            return pd.DataFrame(response.data)
    except Exception:
        pass

    try:
        response = supabase.table(tabla).select("*").limit(limite).execute()
        return pd.DataFrame(response.data)
    except Exception:
        return pd.DataFrame()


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
                            st.session_state["modo_operacion"] = (
                                "🤝 Gestión Hídrica Asociativa"
                            )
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

# --- ESTADO DE NAVEGACIÓN Y USUARIO ---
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

    # SELECTOR TERRITORIAL CUNDINAMARCA
    st.markdown(
        "<p style='color: #86EFAC; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;'>"
        "📍 Territorio UDVTA</p>",
        unsafe_allow_html=True,
    )
    provincia_sel = st.selectbox("Provincia", list(CATALOGO_UDVTA.keys()))
    municipio_sel = st.selectbox("Municipio", list(CATALOGO_UDVTA[provincia_sel].keys()))
    info_udvta = CATALOGO_UDVTA[provincia_sel][municipio_sel]

    st.markdown(
        f"<div style='background-color: #243E30; padding: 10px; border-radius: 6px; font-size: 0.8rem;'>"
        f"<b>Estación:</b> {info_udvta['codigo']}<br>"
        f"<b>Cultivo Piloto:</b> {info_udvta['cultivo']}</div>",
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
    if st.button("🗺️ Mapa Territorial", use_container_width=True):
        st.session_state.menu_activo = "Mapa Territorial"
        st.rerun()
    if st.button("📊 Balance Hídrico e Impacto", use_container_width=True):
        st.session_state.menu_activo = "Balance Hídrico e Impacto"
        st.rerun()
    if st.button("📋 Bitácora de Actuaciones", use_container_width=True):
        st.session_state.menu_activo = "Bitácora de Actuaciones"
        st.rerun()

    st.markdown("---")
    auto_refresh = st.checkbox("🔄 Telemetría en vivo (5s)", value=True)
    if st.button("🚪 Cerrar Sesión", use_container_width=True):
        st.session_state.auth = False
        st.session_state.usuario_actual = None
        st.rerun()


# --- CONSULTA DE ESTADO DE VÁLVULA ---
def obtener_estado_valvula():
    try:
        res = (
            supabase.table("comandos_riego")
            .select("*")
            .order("id", desc=True)
            .limit(1)
            .execute()
        )
        if res.data and len(res.data) > 0:
            return res.data[0]
    except Exception:
        pass
    return None


cmd_ultimo = obtener_estado_valvula()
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
        else f"{st.session_state.menu_activo} — {municipio_sel} ({info_udvta['codigo']})"
    )
    st.markdown(
        f"<h2 style='color: #16281E; margin-bottom: 2px;'>{titulo_modulo}</h2>",
        unsafe_allow_html=True,
    )
    st.caption(
        f"Provincia: {provincia_sel} | Sistema Productivo: {info_udvta['cultivo']} | Nodo Solar IP65"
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
                    "dispositivo": f"ASOC_{municipio_sel.upper()}" if es_asociativo else info_udvta["codigo"],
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
                st.success(f"Orden enviada a {info_udvta['codigo']}.")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")

    with col_b2:
        if st.button("🔒 DETENER RIEGO", use_container_width=True):
            try:
                comando_data = {
                    "dispositivo": f"ASOC_{municipio_sel.upper()}" if es_asociativo else info_udvta["codigo"],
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
                st.warning(f"Orden de cierre enviada a {info_udvta['codigo']}.")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")

st.markdown("---")

# --- RENDERIZADO DINÁMICO SEGÚN EL MODO Y MENÚ ---
if st.session_state.menu_activo == "Monitor UDVTA":
    if es_asociativo:
        # === VISTA ASOCIATIVA: GESTIÓN HÍDRICA COMUNITARIA ===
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
                                    "finca_id": info_udvta["codigo"],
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

            if not df_turnos.empty and "familia_predio" in df_turnos.columns:
                cols_turnos = [
                    c for c in ["familia_predio", "vereda", "volumen_m3_asignado", "volumen_m3_usado", "estado"]
                    if c in df_turnos.columns
                ]
                df_mostrar = df_turnos[cols_turnos].rename(columns={
                    "familia_predio": "Predio / Productor",
                    "vereda": "Vereda",
                    "volumen_m3_asignado": "Cuota (m³)",
                    "volumen_m3_usado": "Usado (m³)",
                    "estado": "Estado",
                })
                st.dataframe(df_mostrar, use_container_width=True, hide_index=True)
            else:
                df_demo = pd.DataFrame([
                    {"Predio / Productor": "Parcela Demostrativa 01", "Vereda": "Zona Rural", "Cuota (m³)": 45, "Usado (m³)": 12.0, "Estado": "EN_CURSO"},
                    {"Predio / Productor": "Asociación Productores", "Vereda": "Zona Rural", "Cuota (m³)": 30, "Usado (m³)": 0.0, "Estado": "PROGRAMADO"},
                ])
                st.dataframe(df_demo, use_container_width=True, hide_index=True)

        with col_mapa_b2g:
            st.markdown(f"### 🗺️ Ubicación {municipio_sel}")
            df_mapa = pd.DataFrame({
                "lat": [info_udvta["lat"], info_udvta["lat"] + 0.003],
                "lon": [info_udvta["lon"], info_udvta["lon"] + 0.003],
            })
            st.map(df_mapa, zoom=13, use_container_width=True)

    else:
        # === VISTA PARCELA DEMOSTRATIVA UDVTA ===
        df = get_db_supabase("lecturas_sensores", 50)
        if df.empty:
            df = get_db_supabase("registro_sensores", 50)

        humedad_actual = 50.0
        temp_actual = 18.0

        if df.empty:
            temp_val, hum_val, ph_val, tds_val = ("Sin datos", "Sin datos", "6.5", "520 ppm")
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
                humedad_actual = 50.0

            try:
                temp_actual = float(val_t)
            except (ValueError, TypeError):
                temp_actual = 18.0

        # CÁPSULA DE ALERTA TEMPRANA IA (DÉFICIT HÍDRICO Y HELADAS EN CUNDINAMARCA)
        if temp_actual <= 4.0:
            st.warning(
                f"❄️ **ALERTA TEMPRANA DE HELADA ({temp_actual:.1f} °C):** Riesgo térmico en {municipio_sel} "
                f"para {info_udvta['cultivo']}. Se recomienda activar riego antihelada preventivo."
            )

        if humedad_actual < 35.0:
            st.error(
                f"⚠️ **CÁPSULA IA — DÉFICIT HÍDRICO DETECTADO:** Humedad edáfica en {humedad_actual:.1f}% "
                f"en {info_udvta['codigo']}. Recomendación: pulso de riego de 30 minutos."
            )
            col_aut1, col_aut2 = st.columns([2, 1])
            with col_aut1:
                if st.button("🤖 EJECUTAR RECOMENDACIÓN IA (30 MIN)", use_container_width=True):
                    try:
                        comando_autonomo = {
                            "dispositivo": info_udvta["codigo"],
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
        c2.metric("Humedad Edáfica", hum_val)
        c3.metric("pH de Solución", ph_val)
        c4.metric("Conductividad (TDS)", tds_val)

        st.write("<br>", unsafe_allow_html=True)
        col_s, col_m = st.columns([1, 2.5])
        with col_s:
            st.markdown(f"**Salud Nodo {info_udvta['codigo']}**")
            st.metric("Presión de Línea", "2.1 bar")
            st.metric("Conductividad (CE)", "1.2 dS/m")
        with col_m:
            st.markdown(f"**Georreferenciación UDVTA ({municipio_sel}, {provincia_sel})**")
            df_mapa = pd.DataFrame({"lat": [info_udvta["lat"]], "lon": [info_udvta["lon"]]})
            st.map(df_mapa, zoom=14, use_container_width=True)

elif st.session_state.menu_activo == "Mapa Territorial":
    st.markdown("### Red Departamental de Unidades Demostrativas (UDVTA) — Cundinamarca")
    puntos = []
    for prov, munis in CATALOGO_UDVTA.items():
        for mun, datos in munis.items():
            puntos.append({"Municipio": mun, "Provincia": prov, "Código": datos["codigo"], "Cultivo": datos["cultivo"], "lat": datos["lat"], "lon": datos["lon"]})
    df_red = pd.DataFrame(puntos)
    st.map(df_red[["lat", "lon"]], zoom=8, use_container_width=True)
    st.dataframe(df_red[["Provincia", "Municipio", "Código", "Cultivo"]], use_container_width=True, hide_index=True)

elif st.session_state.menu_activo == "Balance Hídrico e Impacto":
    st.markdown(f"### Indicadores de Eficiencia Hídrica y Energética — {municipio_sel}")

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
    st.markdown("### Serie Temporal de Telemetría (Laboratorio Práctico)")
    df_hist = get_db_supabase("lecturas_sensores", 100)
    if df_hist.empty:
        df_hist = get_db_supabase("registro_sensores", 100)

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
        st.info("No hay datos históricos registrados en la nube aún.")

elif st.session_state.menu_activo == "Bitácora de Actuaciones":
    st.markdown("### Auditoría de Órdenes Remotas y Decisiones Autónomas IA")
    df_ev = get_db_supabase("comandos_riego", 20)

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

if auto_refresh:
    time.sleep(5)
    st.rerun()
