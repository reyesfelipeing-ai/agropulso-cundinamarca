import base64
from datetime import date, datetime
import math
import os
import time

from auth import iniciar_sesion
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
    f'.stApp {{ background-image: url("data:{FONDO_MIME};base64,{FONDO_B64}") !important; background-size: cover !important; background-position: center center !important; background-repeat: no-repeat !important; background-attachment: fixed !important; }}'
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


# --- PANTALLA DE INICIO DE SESIÓN (IDÉNTICA A TU DISEÑO) ---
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
                user_data = iniciar_sesion(usuario, password)
                if user_data:
                    st.session_state.auth = True
                    st.session_state.usuario_actual = user_data
                    st.rerun()
                else:
                    st.error("Credenciales incorrectas. Verifique con la coordinación técnica.")
        st.markdown("<div style='text-align:center; margin-top:10px; color:#334155; font-size:0.78rem;'>Extensión Digital Agropecuaria • <b>By REYXA</b></div>", unsafe_allow_html=True)
    st.stop()

try:
    df_udvtas = cargar_estaciones()
    u_act = st.session_state.get("usuario_actual") or {}
    rol_usuario = u_act.get("rol", "FINCA") if isinstance(u_act, dict) else "FINCA"
    nombre_mostrar = u_act.get("nombre_completo", "Usuario") if isinstance(u_act, dict) else "Usuario"
    estacion_fija = u_act.get("estacion_asignada") if isinstance(u_act, dict) else None
    finca_nombre = u_act.get("finca_nombre", "Predio") if isinstance(u_act, dict) else "Predio"

    # ==============================================================================
    # VISTA FINCA (SOPÓ / UBATÉ): MISMO DISEÑO Y FONDO, SOLO MONITOREO Y REPORTES
    # ==============================================================================
    if rol_usuario == "FINCA" and estacion_fija:
        df_match = df_udvtas[df_udvtas["codigo"] == estacion_fija]
        fila_udvta = df_match.iloc[0].to_dict() if not df_match.empty else df_udvtas.iloc[0].to_dict()
        municipio_sel = fila_udvta["municipio"]

        with st.sidebar:
            st.markdown(
                f"<div style='text-align:center; padding:8px 0;'><h3 style='margin:0; color:#FFFFFF;'>🌱 AGRO PULSO</h3>"
                f"<p style='margin:2px 0 4px 0; color:#86EFAC; font-size:0.74rem;'>Gobernación de Cundinamarca • OEI</p>"
                f"<span style='display:inline-block; background:rgba(255,255,255,0.1); color:#FDE047; padding:1px 9px; border-radius:10px; font-size:0.68rem; font-weight:700; margin-bottom:8px;'>By REYXA</span><br>"
                f"<span style='color:#FFFFFF; font-weight:700; font-size:0.9rem;'>{nombre_mostrar}</span><br>"
                f"<span style='background:rgba(234,179,8,0.2); color:#FDE047; padding:2px 10px; border-radius:12px; font-size:0.7rem;'>MONITOREO FINCA</span></div>",
                unsafe_allow_html=True,
            )
            st.markdown("<hr style='margin:10px 0; border-color:#234E3B;'>", unsafe_allow_html=True)
            st.markdown(
                f"<div style='background:rgba(255,255,255,0.08); border-left:3px solid #EAB308; padding:10px 12px; border-radius:8px; font-size:0.79rem;'>"
                f"<b>Predio:</b> {finca_nombre}<br><b>Nodo:</b> {estacion_fija}<br>"
                f"<b>Altitud:</b> {fila_udvta.get('altitud_msnm','N/A')} msnm<br><b>Cultivo:</b> {fila_udvta.get('cultivo_piloto')}</div>",
                unsafe_allow_html=True,
            )
            st.markdown("<hr style='margin:12px 0; border-color:#234E3B;'>", unsafe_allow_html=True)
            auto_refresh = st.checkbox("🔄 Telemetría en vivo (8s)", value=False)
            if st.button("🚪 Cerrar Sesión", use_container_width=True):
                st.session_state.auth = False
                st.session_state.usuario_actual = None
                st.rerun()

        st.markdown(
            f"""<div style="background:rgba(255,255,255,0.93); backdrop-filter:blur(6px); border:1px solid #CBD5E1;
                border-left:6px solid #1E7E48; border-radius:14px; padding:16px 22px; margin-bottom:18px;
                display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
                <div>
                    <span style="background:#DCFCE7; color:#166534; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px;">🟢 KITS • MONITOREO EN FINCA</span>
                    <h2 style="color:#0F291E; font-weight:800; font-size:1.45rem; margin:6px 0 4px 0;">{finca_nombre} — {municipio_sel} ({estacion_fija})</h2>
                    <p style="color:#475569; font-size:0.84rem; margin:0;"><b>Sistema Productivo:</b> {fila_udvta.get('cultivo_piloto')} &nbsp;|&nbsp; Consulta en tiempo real y descarga de informes</p>
                </div>
                <div style="background:#0F291E; color:#FDE047; padding:7px 14px; border-radius:10px; font-weight:800; font-size:0.8rem;">By REYXA</div>
            </div>""",
            unsafe_allow_html=True,
        )

        df = get_db_supabase("lecturas_sensores", 100, estacion_codigo=estacion_fija)
        humedad_actual, temp_actual, ph_actual = 58.0, 18.2, 6.4
        tiene_datos = not df.empty

        if not tiene_datos:
            st.info(f"📡 **Estación {estacion_fija} ({municipio_sel}) lista para vinculación en campo.** Mostrando valores de referencia.")
            temp_val, hum_val, ph_val, tds_val = ("18.2 °C", "58.0 %", "6.4", "490 ppm")
        else:
            ult = df.iloc[0]
            vt = ult.get("temp_suelo", ult.get("temperatura", 18.2))
            vh = ult.get("humedad_aire", ult.get("humedad_suelo", 58.0))
            vp = ult.get("ph", 6.5)
            vtds = ult.get("tds", 520)
            temp_val, hum_val, ph_val, tds_val = f"{vt} °C", f"{vh} %", f"{vp}", f"{vtds} ppm"
            try:
                temp_actual, humedad_actual, ph_actual = float(vt), float(vh), float(vp)
            except (ValueError, TypeError):
                pass

        vpd_num = calcular_vpd(temp_actual, humedad_actual)
        c_borde, c_fondo, tit_sem, txt_sem = evaluar_semaforo(temp_actual, humedad_actual, ph_actual, vpd_num, fila_udvta.get("cultivo_piloto", "el cultivo"))
        st.markdown(
            f"""<div style="background:{c_fondo}; backdrop-filter:blur(6px); border:1px solid {c_borde}44; border-left:6px solid {c_borde}; padding:15px 20px; border-radius:12px; margin-bottom:18px;">
                <div style="color:{c_borde}; font-weight:800; font-size:1rem; margin-bottom:4px;">{tit_sem}</div>
                <div style="color:#1E293B; font-size:0.92rem;">{txt_sem}</div>
            </div>""",
            unsafe_allow_html=True,
        )

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("🌡️ Temp. Suelo / Ambiente", temp_val)
        c2.metric("💧 Humedad Edáfica / Rel.", hum_val)
        c3.metric("🧪 pH de Solución / Suelo", ph_val)
        c4.metric("⚡ Conductividad (TDS)", tds_val)

        st.write("<br>", unsafe_allow_html=True)
        col_g, col_r = st.columns([2.1, 1.1])
        with col_g:
            st.markdown("#### 📈 Histórico Reciente en Finca")
            if tiene_datos:
                df_ord = df.sort_values(by="id" if "id" in df.columns else "created_at", ascending=True).reset_index(drop=True)
                df_ord["Hora"] = pd.to_datetime(df_ord["created_at"]).dt.strftime("%H:%M:%S") if "created_at" in df_ord.columns else df_ord.index.astype(str)
                ct = "temp_suelo" if "temp_suelo" in df_ord.columns else "temperatura"
                ch = "humedad_aire" if "humedad_aire" in df_ord.columns else "humedad_suelo"
                if ct in df_ord.columns and ch in df_ord.columns:
                    df_c = df_ord[["Hora", ct, ch]].rename(columns={ct: "Temperatura (°C)", ch: "Humedad (%)"}).set_index("Hora")
                    st.line_chart(df_c, color=["#E74C3C", "#1E7E48"])
            else:
                st.info("La gráfica se mostrará automáticamente cuando lleguen las lecturas del nodo.")

        with col_r:
            st.markdown("#### 📥 Descargar Informes")
            st.metric("Déficit Presión Vapor (VPD)", f"{vpd_num} kPa", delta="Óptimo 0.4–1.2 kPa")
            st.write("")
            resumen_txt = (
                f"INFORME DE FINCA - AGRO PULSO (By REYXA)\n=========================================\n"
                f"Finca: {finca_nombre} ({municipio_sel}) | Nodo: {estacion_fija}\n"
                f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                f"- Temperatura: {temp_val}\n- Humedad: {hum_val}\n- pH: {ph_val}\n- TDS: {tds_val}\n- VPD: {vpd_num} kPa\n\n"
                f"DIAGNOSTICO: {tit_sem}\n{txt_sem}\n"
            )
            st.download_button("📄 Descargar Informe del Día (.txt)", resumen_txt, f"Informe_{estacion_fija}_{date.today()}.txt", "text/plain", use_container_width=True)
            st.write("")
            csv_data = df.to_csv(index=False) if tiene_datos else f"estacion_codigo,temp_suelo,humedad_aire,ph,tds\n{estacion_fija},{temp_actual},{humedad_actual},{ph_actual},490\n"
            st.download_button("📊 Descargar Datos Históricos (.csv)", csv_data, f"Historico_{estacion_fija}_{date.today()}.csv", "text/csv", use_container_width=True)

        if auto_refresh:
            time.sleep(8)
            st.rerun()
        st.stop()

    # ==============================================================================
    # VISTA ADMINISTRADOR: MISMA INTERFAZ Y FONDO, CON CONTROL TOTAL DE DESPLIEGUE
    # ==============================================================================
    if "menu_activo" not in st.session_state:
        st.session_state.menu_activo = "Monitor UDVTA"

    with st.sidebar:
        st.markdown(
            f"<div style='text-align:center; padding:8px 0;'><h3 style='margin:0; color:#FFFFFF;'>🌱 AGRO PULSO</h3>"
            f"<p style='margin:2px 0 4px 0; color:#86EFAC; font-size:0.74rem;'>Gobernación de Cundinamarca • OEI</p>"
            f"<span style='display:inline-block; background:rgba(255,255,255,0.1); color:#FDE047; padding:1px 9px; border-radius:10px; font-size:0.68rem; font-weight:700; margin-bottom:8px;'>By REYXA</span><br>"
            f"<span style='color:#FFFFFF; font-weight:700; font-size:0.9rem;'>{nombre_mostrar}</span><br>"
            f"<span style='background:rgba(234,179,8,0.2); color:#FDE047; padding:2px 10px; border-radius:12px; font-size:0.7rem;'>ADMINISTRADOR</span></div>",
            unsafe_allow_html=True,
        )
        st.markdown("<hr style='margin:8px 0; border-color:#234E3B;'>", unsafe_allow_html=True)
        st.markdown("<p style='color:#FDE047; font-size:0.72rem; font-weight:700; text-transform:uppercase;'>📍 Territorio UDVTA (Pilotos + Red)</p>", unsafe_allow_html=True)

        provincia_sel = st.selectbox("Provincia", list(df_udvtas["provincia"].dropna().unique()))
        df_munis = df_udvtas[df_udvtas["provincia"] == provincia_sel]
        municipio_sel = st.selectbox("Municipio", list(df_munis["municipio"].dropna().unique()))
        fila_udvta = df_munis[df_munis["municipio"] == municipio_sel].iloc[0].to_dict()
        codigo_estacion = fila_udvta["codigo"]

        st.markdown(
            f"<div style='background:rgba(255,255,255,0.08); border-left:3px solid #EAB308; padding:10px 12px; border-radius:8px; font-size:0.79rem; margin-top:6px;'>"
            f"<b>Nodo:</b> {codigo_estacion}<br><b>DANE / Altitud:</b> {fila_udvta.get('codigo_dane','N/A')} • {fila_udvta.get('altitud_msnm','N/A')} msnm<br>"
            f"<b>Cultivo:</b> {fila_udvta.get('cultivo_piloto','General')}</div>",
            unsafe_allow_html=True,
        )
        st.markdown("<hr style='margin:12px 0; border-color:#234E3B;'>", unsafe_allow_html=True)
        st.markdown("<p style='color:#FDE047; font-size:0.72rem; font-weight:700; text-transform:uppercase;'>🧭 Módulos de Gestión</p>", unsafe_allow_html=True)

        for clave, etiqueta in [
            ("Monitor UDVTA", "📡 Monitor Kits UDVTA"),
            ("Laboratorios y Decisiones", "🧪 Laboratorios y Decisiones"),
            ("Ficha Municipal Offline", "📥 Ficha Municipal Offline"),
            ("Mapa Red 15 UDVTA", "🗺️ Mapa Red UDVTA"),
            ("Histórico Agroclimático", "📈 Histórico Agroclimático"),
        ]:
            pref = "▸ " if st.session_state.menu_activo == clave else ""
            if st.button(f"{pref}{etiqueta}", use_container_width=True):
                st.session_state.menu_activo = clave
                st.rerun()

        st.markdown("<hr style='margin:12px 0; border-color:#234E3B;'>", unsafe_allow_html=True)
        auto_refresh = st.checkbox("🔄 Telemetría en vivo (8s)", value=False)
        if st.button("🚪 Cerrar Sesión", use_container_width=True):
            st.session_state.auth = False
            st.session_state.usuario_actual = None
            st.rerun()

    st.markdown(
        f"""<div style="background:rgba(255,255,255,0.93); backdrop-filter:blur(6px); border:1px solid #CBD5E1;
            border-left:6px solid #1E7E48; border-radius:14px; padding:16px 22px; margin-bottom:18px;
            display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
            <div>
                <div style="display:flex; gap:8px; margin-bottom:6px; flex-wrap:wrap;">
                    <span style="background:#DCFCE7; color:#166534; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px;">🟢 KITS • MONITOREO EDAFOCLIMÁTICO</span>
                    <span style="background:#FEF9C3; color:#854D0E; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px;">ROL ADMINISTRADOR • PROVINCIA {provincia_sel.upper()}</span>
                </div>
                <h2 style="color:#0F291E; font-weight:800; font-size:1.45rem; margin:0 0 4px 0;">{st.session_state.menu_activo} — {municipio_sel} ({codigo_estacion})</h2>
                <p style="color:#475569; font-size:0.84rem; margin:0;"><b>Cultivo Piloto:</b> {fila_udvta.get('cultivo_piloto')} &nbsp;|&nbsp; <b>Paquete:</b> {fila_udvta.get('paquete_tecnologico')}</p>
            </div>
            <div style="background:#0F291E; color:#FDE047; padding:7px 14px; border-radius:10px; font-weight:800; font-size:0.8rem; letter-spacing:0.6px;">
                By REYXA
            </div>
        </div>""",
        unsafe_allow_html=True,
    )

    if st.session_state.menu_activo == "Monitor UDVTA":
        df = get_db_supabase("lecturas_sensores", 50, estacion_codigo=codigo_estacion)
        humedad_actual, temp_actual, ph_actual = 58.0, 18.2, 6.4
        tiene_datos = not df.empty

        if not tiene_datos:
            st.info(f"📡 **Estación {codigo_estacion} ({municipio_sel}) lista para vinculación en campo.** Mostrando valores de referencia.")
            temp_val, hum_val, ph_val, tds_val = ("18.2 °C", "58.0 %", "6.4", "490 ppm")
        else:
            ult = df.iloc[0]
            vt = ult.get("temp_suelo", ult.get("temperatura", 18.2))
            vh = ult.get("humedad_aire", ult.get("humedad_suelo", 58.0))
            vp = ult.get("ph", 6.5)
            vtds = ult.get("tds", 520)
            temp_val, hum_val, ph_val, tds_val = f"{vt} °C", f"{vh} %", f"{vp}", f"{vtds} ppm"
            try:
                temp_actual, humedad_actual, ph_actual = float(vt), float(vh), float(vp)
            except (ValueError, TypeError):
                pass

        vpd_num = calcular_vpd(temp_actual, humedad_actual)
        c_borde, c_fondo, tit_sem, txt_sem = evaluar_semaforo(temp_actual, humedad_actual, ph_actual, vpd_num, fila_udvta.get("cultivo_piloto", "el cultivo"))
        st.markdown(
            f"""<div style="background:{c_fondo}; backdrop-filter:blur(6px); border:1px solid {c_borde}44; border-left:6px solid {c_borde}; padding:15px 20px; border-radius:12px; margin-bottom:18px;">
                <div style="color:{c_borde}; font-weight:800; font-size:1rem; margin-bottom:4px;">{tit_sem}</div>
                <div style="color:#1E293B; font-size:0.92rem;">{txt_sem}</div>
                <div style="color:#64748B; font-size:0.78rem; margin-top:8px;"><i>Nota metodológica: Herramienta de apoyo a la extensión rural; validar ajustes agronómicos con el facilitador UDVTA o asistencia técnica UMATA.</i></div>
            </div>""",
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
            est_vpd = "Óptimo (0.4–1.2)" if 0.4 <= vpd_num <= 1.2 else ("Riesgo Fúngico (<0.4)" if vpd_num < 0.4 else "Alta Demanda (>1.2)")
            st.metric("Déficit Presión Vapor (VPD)", f"{vpd_num} kPa", delta=est_vpd)
            st.metric("Estado Enlace Telemetría", "En línea" if tiene_datos else "En espera", delta="Nodo IP65 • By REYXA")
        with col_m:
            st.markdown(f"#### 📍 Georreferenciación UDVTA — {municipio_sel}")
            st.map(pd.DataFrame({"lat": [float(fila_udvta["lat"])], "lon": [float(fila_udvta["lon"])]}), zoom=14, use_container_width=True)

    elif st.session_state.menu_activo == "Laboratorios y Decisiones":
        df_labs = get_db_supabase("laboratorios_practicos", 200)
        df_hojas = get_db_supabase("hojas_decision_productores", 500)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Laboratorios Realizados", f"{len(df_labs)} / 45")
        m2.metric("Productores Capacitados", f"{int(df_labs['participantes_total'].sum()) if (not df_labs.empty and 'participantes_total' in df_labs.columns) else 0} / 1,370")
        m3.metric("Participación Mujeres", f"{int(df_labs['mujeres_count'].sum()) if (not df_labs.empty and 'mujeres_count' in df_labs.columns) else 0}")
        m4.metric("Hojas de Decisión", f"{len(df_hojas)}")

        tab_lab, tab_hoja = st.tabs([f"📋 Registrar Laboratorio ({municipio_sel})", f"📝 Hoja de Decisión ({municipio_sel})"])
        with tab_lab:
            with st.form("form_lab"):
                c1, c2, c3 = st.columns(3)
                with c1:
                    num_grupo = st.selectbox("Grupo Territorial", [1, 2, 3])
                    fecha_ses = st.date_input("Fecha de la Jornada", value=date.today())
                with c2:
                    part_total = st.number_input("Total Productores", 1, 80, 30)
                    mujeres_cnt = st.number_input("Mujeres Rurales", 0, 80, 14)
                with c3:
                    jovenes_cnt = st.number_input("Jóvenes Rurales (18–28)", 0, 80, 8)
                    paquete_trab = st.selectbox("Paquete Tecnológico", ["Gestión climática y adaptación productiva", "Salud del suelo y bioeconomía rural", "Productividad y toma de decisiones basada en evidencia"])
                reto_prio = st.text_input("Reto Productivo Priorizado")
                obs_lab = st.text_area("Observaciones y Acuerdos")
                if st.form_submit_button("💾 Guardar Acta de Laboratorio", use_container_width=True):
                    try:
                        supabase.table("laboratorios_practicos").insert({
                            "estacion_codigo": codigo_estacion, "numero_grupo": num_grupo, "fecha_sesion": str(fecha_ses),
                            "facilitador": nombre_mostrar, "participantes_total": part_total, "mujeres_count": mujeres_cnt,
                            "jovenes_count": jovenes_cnt, "paquete_trabajado": paquete_trab,
                            "reto_priorizado": reto_prio.strip(), "observaciones": obs_lab.strip(),
                        }).execute()
                        st.success("✅ Laboratorio registrado.")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
            if not df_labs.empty:
                st.dataframe(df_labs.drop(columns=["id"], errors="ignore"), use_container_width=True, hide_index=True)

        with tab_hoja:
            with st.form("form_hoja"):
                c1, c2 = st.columns(2)
                with c1:
                    p_nom = st.text_input("Nombre del Productor(a)")
                    p_ver = st.text_input("Vereda")
                    p_sis = st.text_input("Sistema Productivo", value=str(fila_udvta.get("cultivo_piloto", "")))
                    p_dat = st.text_input("Dato Climático Analizado")
                with c2:
                    p_ret = st.text_input("1. Reto Productivo")
                    p_alt = st.text_input("2. Alternativa Tecnológica")
                    p_com = st.text_input("3. Compromiso a 15 Días")
                    p_par = st.text_input("4. Pareja de Seguimiento")
                if st.form_submit_button("💾 Registrar Hoja de Decisión", use_container_width=True):
                    if p_nom.strip() and p_com.strip():
                        try:
                            supabase.table("hojas_decision_productores").insert({
                                "estacion_codigo": codigo_estacion, "nombre_productor": p_nom.strip(), "vereda": p_ver.strip(),
                                "sistema_productivo": p_sis.strip(), "reto_productivo": p_ret.strip(), "alternativa_elegida": p_alt.strip(),
                                "dato_climatico_usado": p_dat.strip(), "compromiso_15_dias": p_com.strip(), "pareja_compromiso": p_par.strip(),
                            }).execute()
                            st.success(f"✅ Hoja guardada para {p_nom}.")
                            time.sleep(1)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
            if not df_hojas.empty:
                st.dataframe(df_hojas.drop(columns=["id"], errors="ignore"), use_container_width=True, hide_index=True)

    elif st.session_state.menu_activo == "Ficha Municipal Offline":
        c1, c2 = st.columns([1.4, 1])
        with c1:
            st.dataframe(pd.DataFrame([
                {"Parámetro": "Estación UDVTA", "Valor": codigo_estacion},
                {"Parámetro": "Hardware", "Valor": "Kits Agro Pulso • By REYXA (Solo Monitoreo)"},
                {"Parámetro": "Municipio / DANE", "Valor": f"{municipio_sel} ({provincia_sel}) • {fila_udvta.get('codigo_dane')}"},
                {"Parámetro": "Altitud", "Valor": f"{fila_udvta.get('altitud_msnm')} m.s.n.m."},
                {"Parámetro": "Cultivo Piloto", "Valor": str(fila_udvta.get("cultivo_piloto"))},
            ]), use_container_width=True, hide_index=True)
        with c2:
            txt_ficha = f"AGRO PULSO - GOBERNACION DE CUNDINAMARCA & OEI (By REYXA)\nEstacion: {codigo_estacion}\nMunicipio: {municipio_sel} ({provincia_sel})\n"
            st.download_button("📄 Descargar Ficha Municipal (.txt)", txt_ficha, f"Ficha_{codigo_estacion}.txt", "text/plain", use_container_width=True)
            csv_tpl = f"estacion_codigo,nombre_productor,vereda,sistema_productivo,reto_productivo,alternativa_elegida,dato_climatico_usado,compromiso_15_dias,pareja_compromiso\n{codigo_estacion},,,,,,,,,\n"
            st.download_button("📊 Descargar Plantilla CSV (.csv)", csv_tpl, f"Plantilla_{codigo_estacion}.csv", "text/csv", use_container_width=True)

    elif st.session_state.menu_activo == "Mapa Red 15 UDVTA":
        st.map(df_udvtas[["lat", "lon"]], zoom=8, use_container_width=True)
        cols = [c for c in ["codigo", "provincia", "municipio", "codigo_dane", "altitud_msnm", "cultivo_piloto"] if c in df_udvtas.columns]
        st.dataframe(df_udvtas[cols], use_container_width=True, hide_index=True)

    elif st.session_state.menu_activo == "Histórico Agroclimático":
        df_hist = get_db_supabase("lecturas_sensores", 100, estacion_codigo=codigo_estacion)
        if not df_hist.empty:
            df_hist = df_hist.sort_values(by="id" if "id" in df_hist.columns else "created_at", ascending=True).reset_index(drop=True)
            df_hist["Hora"] = pd.to_datetime(df_hist["created_at"]).dt.strftime("%H:%M:%S") if "created_at" in df_hist.columns else df_hist.index.astype(str)
            ct = "temp_suelo" if "temp_suelo" in df_hist.columns else "temperatura"
            ch = "humedad_aire" if "humedad_aire" in df_hist.columns else "humedad_suelo"
            if ct in df_hist.columns and ch in df_hist.columns:
                df_c = df_hist[["Hora", ct, ch]].rename(columns={ct: "Temperatura (°C)", ch: "Humedad (%)"}).set_index("Hora")
                st.line_chart(df_c, color=["#E74C3C", "#1E7E48"])
                st.dataframe(df_c.tail(10), use_container_width=True)
        else:
            st.info(f"Aún no hay serie histórica registrada para {codigo_estacion}.")

    if auto_refresh and st.session_state.menu_activo == "Monitor UDVTA":
        time.sleep(8)
        st.rerun()

except Exception as e:
    st.error(f"Error al cargar el panel de Agro Pulso: {e}")
