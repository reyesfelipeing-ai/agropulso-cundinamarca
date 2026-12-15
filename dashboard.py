import base64
from datetime import date
import math
import os
import time

from auth import iniciar_sesion
from config_nube import supabase
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Agro Pulso | Gobernación de Cundinamarca & OEI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }
    .stApp { background-color: #F2F6F4 !important; }
    .block-container { padding-top: 2.5rem !important; padding-bottom: 2.5rem !important; max-width: 1380px; }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F291E 0%, #163829 100%) !important;
        border-right: 1px solid #234E3B;
    }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] { color: #ECFDF5 !important; }

    [data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: #1D4634 !important; border-color: #2E6B50 !important;
        color: #FFFFFF !important; border-radius: 8px !important;
    }
    [data-testid="stSidebar"] div.stButton > button {
        background-color: rgba(255,255,255,0.04) !important; color: #D1FAE5 !important;
        width: 100% !important; text-align: left !important; border: 1px solid rgba(255,255,255,0.06) !important;
        box-shadow: none !important; border-radius: 8px !important; padding: 9px 12px !important; font-weight: 500 !important;
    }
    [data-testid="stSidebar"] div.stButton > button:hover {
        background-color: #1E7E48 !important; border-color: #34D399 !important; color: #FFFFFF !important;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF; border: 1px solid #E2E8F0; border-top: 4px solid #1E7E48;
        padding: 16px 18px; border-radius: 12px; box-shadow: 0 4px 12px rgba(15,41,30,0.05);
    }
    div[data-testid="stMetric"] label { color: #475569 !important; font-weight: 600 !important; font-size: 0.85rem !important; }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] { color: #0F291E !important; font-weight: 800 !important; }

    .main div.stButton > button, div.stFormSubmitButton > button, div.stDownloadButton > button {
        background: linear-gradient(135deg, #1E7E48 0%, #155E35 100%) !important; color: #FFFFFF !important;
        border-radius: 8px !important; border: none !important; font-weight: 600 !important;
        padding: 0.55rem 1.1rem !important; box-shadow: 0 3px 8px rgba(30,126,72,0.25) !important;
    }
    div[data-testid="stForm"] {
        background-color: #FFFFFF !important; border-radius: 14px; padding: 26px;
        border: 1px solid #E2E8F0 !important; border-top: 5px solid #1E7E48 !important;
        box-shadow: 0 10px 25px rgba(15,41,30,0.07);
    }
</style>""",
    unsafe_allow_html=True,
)


@st.cache_data(ttl=300)
def obtener_imagen_base64(nombres_base):
    for nombre in nombres_base:
        for carpeta in ["", "assets/", "img/"]:
            for ext in ["", ".png", ".jpg", ".jpeg", ".webp", ".PNG", ".JPG", ".JPEG"]:
                ruta = f"{carpeta}{nombre}{ext}"
                if os.path.isfile(ruta):
                    with open(ruta, "rb") as f:
                        b64 = base64.b64encode(f.read()).decode()
                    low = ruta.lower()
                    mime = "image/jpeg" if low.endswith((".jpg", ".jpeg")) else ("image/webp" if low.endswith(".webp") else "image/png")
                    return b64, mime
    return None, None


LOGO_AGRO_B64, LOGO_AGRO_MIME = obtener_imagen_base64(["logo_agropulso", "agropulso", "Captura de pantalla 2026-12-15 094518"])
LOGO_GOB_B64, LOGO_GOB_MIME = obtener_imagen_base64(["logo_gobernacion", "logo-gobernacion", "logo_cundinamarca"])
LOGO_OEI_B64, LOGO_OEI_MIME = obtener_imagen_base64(["logo_oei", "nueva-imagen-oei", "images", "oei"])
BANNER_B64, BANNER_MIME = obtener_imagen_base64(["banner_agropulso", "Inscripciones+abiertas+para+el+campo+del+futuro+ (1)"])


def render_html_logos(altura_px=48, compacto=False):
    img_agro = (
        f'<img src="data:{LOGO_AGRO_MIME};base64,{LOGO_AGRO_B64}" style="height:{altura_px}px; width:auto; object-fit:contain; border-radius:4px;">'
        if LOGO_AGRO_B64 else '<span style="background:#1E7E48; color:#FFF; padding:5px 10px; border-radius:6px; font-weight:800; font-size:0.8rem;">🌱 AGRO PULSO</span>'
    )
    img_gob = (
        f'<img src="data:{LOGO_GOB_MIME};base64,{LOGO_GOB_B64}" style="height:{int(altura_px*0.88)}px; width:auto; object-fit:contain;">'
        if LOGO_GOB_B64 else '<span style="background:#0F291E; color:#FACC15; padding:5px 10px; border-radius:6px; font-weight:700; font-size:0.75rem;">🏛️ GOBERNACIÓN</span>'
    )
    img_oei = (
        f'<img src="data:{LOGO_OEI_MIME};base64,{LOGO_OEI_B64}" style="height:{int(altura_px*0.88)}px; width:auto; object-fit:contain;">'
        if LOGO_OEI_B64 else '<span style="background:#0284C7; color:#FFF; padding:5px 10px; border-radius:6px; font-weight:800; font-size:0.78rem;">OEI</span>'
    )
    gap = "8px" if compacto else "16px"
    sep = f'<div style="width:1.5px; height:{int(altura_px*0.68)}px; background-color:#CBD5E1;"></div>'
    return f'<div style="display:flex; align-items:center; justify-content:center; gap:{gap}; flex-wrap:wrap;">{img_agro}{sep}{img_gob}{sep}{img_oei}</div>'


_UDVTA_RAW = [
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
    ("UDVTA-UBA-12", "Ubaté", "Ubaté", "25843", 2556, "Pastos / Ganadería de Leche", "Gestión climática y adaptación productiva", 5.3094, -73.8144),
    ("UDVTA-VIL-13", "Gualivá", "Villeta", "25875", 850, "Caña Panelera / Cítricos", "Salud del suelo y bioeconomía rural", 5.0124, -74.4731),
    ("UDVTA-LMV-14", "Tequendama", "La Mesa", "25386", 1200, "Mango / Café", "Productividad y toma de decisiones basada en evidencia", 4.6331, -74.4628),
    ("UDVTA-CHO-15", "Almeidas", "Chocontá", "25183", 2689, "Papa / Fresa", "Gestión climática y adaptación productiva", 5.1456, -73.6853),
]
COLS_UDVTA = ["codigo", "provincia", "municipio", "codigo_dane", "altitud_msnm", "cultivo_piloto", "paquete_tecnologico", "lat", "lon"]


@st.cache_data(ttl=60)
def cargar_estaciones_udvta():
    try:
        res = supabase.table("udvta_estaciones").select("*").order("id", desc=False).execute()
        if res.data:
            return pd.DataFrame(res.data)
    except Exception:
        pass
    return pd.DataFrame(_UDVTA_RAW, columns=COLS_UDVTA)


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
        return ("#B91C1C", "#FEF2F2", "🔴 SEMÁFORO ROJO — ALERTA TEMPRANA DE HELADA",
                f"Temperatura en {temp_c:.1f} °C con riesgo térmico para {cultivo}. Acción sugerida: instalar cobertura térmica preventiva antes de la madrugada.")
    if hum_rel < 35.0:
        return ("#B91C1C", "#FEF2F2", "🔴 SEMÁFORO ROJO — DÉFICIT HÍDRICO EN SUELO",
                f"Humedad edáfica en {hum_rel:.1f}% (< 35%). Acción sugerida: programar aporte de agua y aplicar cobertura vegetal (mulch).")
    if hum_rel > 85.0 or vpd_val < 0.35 or vpd_val > 1.45 or not (5.5 <= ph_val <= 7.2):
        return ("#B45309", "#FFFBEB", "🟡 SEMÁFORO AMARILLO — VIGILANCIA PREVENTIVA",
                f"Parámetros en precaución (Hum: {hum_rel:.1f}%, VPD: {vpd_val} kPa, pH: {ph_val}). Acción sugerida: revisar drenaje/ventilación foliar o fertilización.")
    return ("#15803D", "#F0FDF4", "🟢 SEMÁFORO VERDE — CONDICIONES EDAFOCLIMÁTICAS ÓPTIMAS",
            f"Humedad ({hum_rel:.1f}%), temperatura ({temp_c:.1f} °C) y VPD ({vpd_val} kPa) en rango estable para {cultivo}.")


if "auth" not in st.session_state:
    st.session_state.auth = False
    st.session_state.usuario_actual = None

if not st.session_state.auth:
    _, col2, _ = st.columns([0.9, 1.5, 0.9])
    with col2:
        st.write("<br>", unsafe_allow_html=True)
        banner_html = (
            f'<img src="data:{BANNER_MIME};base64,{BANNER_B64}" style="width:100%; max-height:135px; object-fit:cover; border-radius:10px; margin-bottom:16px;">'
            if BANNER_B64 else '<div style="height:4px; width:90px; background:linear-gradient(90deg,#1E7E48,#EAB308); margin:0 auto 14px auto; border-radius:4px;"></div>'
        )
        st.markdown(
            f"""<div style="background:#FFFFFF; border-radius:16px 16px 0 0; padding:20px 24px 16px 24px;
                border:1px solid #E2E8F0; border-bottom:none; border-top:6px solid #1E7E48; text-align:center;">
                {banner_html}{render_html_logos(altura_px=52, compacto=False)}
                <h2 style="color:#0F291E; font-weight:800; font-size:1.5rem; margin:14px 0 4px 0;">Red UDVTA Cundinamarca</h2>
                <p style="color:#475569; font-size:0.88rem; margin:0;">Unidades Demostrativas y de Validación Tecnológica Agropecuaria • <b>Kit Básico Solar</b></p>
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
        st.markdown("<div style='text-align:center; margin-top:14px; color:#64748B; font-size:0.78rem;'>Estrategia de Extensión Digital Agropecuaria • <b>Gobernación de Cundinamarca & OEI</b></div>", unsafe_allow_html=True)
    st.stop()

try:
    df_udvtas = cargar_estaciones_udvta()
    if "menu_activo" not in st.session_state:
        st.session_state.menu_activo = "Monitor UDVTA"

    u_act = st.session_state.get("usuario_actual") or {}
    nombre_mostrar = u_act.get("nombre_completo") or u_act.get("email", "Facilitador") if isinstance(u_act, dict) else "Facilitador Agro Pulso"
    rol_mostrar = u_act.get("rol", "FACILITADOR_UDVTA") if isinstance(u_act, dict) else "FACILITADOR_UDVTA"

    with st.sidebar:
        st.markdown(
            f'<div style="background:#FFFFFF; border-radius:12px; padding:10px 8px; margin-bottom:10px; border-bottom:4px solid #EAB308;">{render_html_logos(altura_px=34, compacto=True)}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<div style='text-align:center; padding:4px 0 8px 0;'><span style='color:#FFFFFF; font-weight:700; font-size:0.9rem;'>{nombre_mostrar}</span><br>"
            f"<span style='background:rgba(234,179,8,0.18); color:#FDE047; padding:2px 10px; border-radius:12px; font-size:0.7rem; font-weight:600;'>{rol_mostrar}</span></div>",
            unsafe_allow_html=True,
        )
        st.markdown("<hr style='margin:8px 0; border-color:#234E3B;'>", unsafe_allow_html=True)
        st.markdown("<p style='color:#FDE047; font-size:0.72rem; font-weight:700; text-transform:uppercase;'>📍 Territorio UDVTA (15 Sedes)</p>", unsafe_allow_html=True)

        provincia_sel = st.selectbox("Provincia", list(df_udvtas["provincia"].dropna().unique()))
        df_munis = df_udvtas[df_udvtas["provincia"] == provincia_sel]
        municipio_sel = st.selectbox("Municipio", list(df_munis["municipio"].dropna().unique()))
        fila_udvta = df_munis[df_munis["municipio"] == municipio_sel].iloc[0].to_dict()
        codigo_estacion = fila_udvta["codigo"]

        st.markdown(
            f"<div style='background:rgba(255,255,255,0.07); border-left:3px solid #EAB308; padding:10px 12px; border-radius:8px; font-size:0.79rem; margin-top:6px;'>"
            f"<b>Nodo:</b> {codigo_estacion}<br><b>DANE / Altitud:</b> {fila_udvta.get('codigo_dane','N/A')} • {fila_udvta.get('altitud_msnm','N/A')} msnm<br>"
            f"<b>Cultivo:</b> {fila_udvta.get('cultivo_piloto','General')}</div>",
            unsafe_allow_html=True,
        )
        st.markdown("<hr style='margin:12px 0; border-color:#234E3B;'>", unsafe_allow_html=True)
        st.markdown("<p style='color:#FDE047; font-size:0.72rem; font-weight:700; text-transform:uppercase;'>🧭 Módulos de Gestión</p>", unsafe_allow_html=True)

        for clave, etiqueta in [
            ("Monitor UDVTA", "📡 Monitor Kit Básico UDVTA"),
            ("Laboratorios y Decisiones", "🧪 Laboratorios y Decisiones"),
            ("Ficha Municipal Offline", "📥 Ficha Municipal Offline"),
            ("Mapa Red 15 UDVTA", "🗺️ Mapa Red 15 UDVTA"),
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
        f"""<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-left:6px solid #1E7E48; border-radius:14px;
            padding:16px 22px; margin-bottom:18px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:16px;">
            <div>
                <div style="display:flex; gap:8px; margin-bottom:6px; flex-wrap:wrap;">
                    <span style="background:#DCFCE7; color:#166534; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px;">🟢 KIT BÁSICO SOLAR • MONITOREO EDAFOCLIMÁTICO</span>
                    <span style="background:#FEF9C3; color:#854D0E; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px;">PROVINCIA {provincia_sel.upper()} • {fila_udvta.get('altitud_msnm','N/A')} MSNM</span>
                </div>
                <h2 style="color:#0F291E; font-weight:800; font-size:1.45rem; margin:0 0 4px 0;">{st.session_state.menu_activo} — {municipio_sel} ({codigo_estacion})</h2>
                <p style="color:#475569; font-size:0.84rem; margin:0;"><b>Cultivo Piloto:</b> {fila_udvta.get('cultivo_piloto')} &nbsp;|&nbsp; <b>Paquete:</b> {fila_udvta.get('paquete_tecnologico')}</p>
            </div>
            <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:10px; padding:8px 14px;">{render_html_logos(altura_px=40, compacto=True)}</div>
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
            f"""<div style="background:{c_fondo}; border:1px solid {c_borde}33; border-left:6px solid {c_borde}; padding:15px 20px; border-radius:12px; margin-bottom:18px;">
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
            st.metric("Estado Enlace Telemetría", "En línea" if tiene_datos else "En espera", delta="Nodo Solar IP65")
        with col_m:
            st.markdown(f"#### 📍 Georreferenciación UDVTA — {municipio_sel}")
            st.map(pd.DataFrame({"lat": [float(fila_udvta["lat"])], "lon": [float(fila_udvta["lon"])]}), zoom=14, use_container_width=True)

    elif st.session_state.menu_activo == "Laboratorios y Decisiones":
        df_labs = get_db_supabase("laboratorios_practicos", 200)
        df_hojas = get_db_supabase("hojas_decision_productores", 500)
        t_labs = len(df_labs) if not df_labs.empty else 0
        t_prod = int(df_labs["participantes_total"].sum()) if (not df_labs.empty and "participantes_total" in df_labs.columns) else 0
        t_muj = int(df_labs["mujeres_count"].sum()) if (not df_labs.empty and "mujeres_count" in df_labs.columns) else 0
        t_hojas = len(df_hojas) if not df_hojas.empty else 0

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Laboratorios Realizados", f"{t_labs} / 45", delta=f"{round((t_labs/45)*100,1)}% Meta")
        m2.metric("Productores Capacitados", f"{t_prod} / 1,370", delta="Cobertura Territorial")
        m3.metric("Participación Mujeres", f"{t_muj}", delta="Enfoque Diferencial")
        m4.metric("Hojas de Decisión", f"{t_hojas}", delta="Compromisos a 15 días")

        st.write("<br>", unsafe_allow_html=True)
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
        st.info("💡 **Modo Respaldo Rural:** Descarga la ficha técnica y plantilla CSV antes de ir a veredas sin cobertura celular.")
        c1, c2 = st.columns([1.4, 1])
        with c1:
            st.dataframe(pd.DataFrame([
                {"Parámetro": "Estación UDVTA", "Valor": codigo_estacion},
                {"Parámetro": "Hardware", "Valor": "Kit Básico Solar (Solo Monitoreo)"},
                {"Parámetro": "Municipio / DANE", "Valor": f"{municipio_sel} ({provincia_sel}) • {fila_udvta.get('codigo_dane')}"},
                {"Parámetro": "Altitud", "Valor": f"{fila_udvta.get('altitud_msnm')} m.s.n.m."},
                {"Parámetro": "Cultivo Piloto", "Valor": str(fila_udvta.get("cultivo_piloto"))},
                {"Parámetro": "Semáforo Rojo", "Valor": "Humedad < 35% o Temp <= 4.0 °C"},
                {"Parámetro": "Semáforo Verde", "Valor": "VPD 0.4–1.2 kPa | pH 5.8–6.8"},
            ]), use_container_width=True, hide_index=True)
        with c2:
            txt_ficha = (
                f"ESTRATEGIA AGRO PULSO - GOBERNACION DE CUNDINAMARCA & OEI\nEstacion: {codigo_estacion} (Kit Basico Solar)\n"
                f"Municipio: {municipio_sel} ({provincia_sel}) | Altitud: {fila_udvta.get('altitud_msnm')} msnm\n"
                f"Cultivo: {fila_udvta.get('cultivo_piloto')}\nNota: Validar ajustes agronomicos con facilitador UDVTA o UMATA.\n"
            )
            st.download_button("📄 Descargar Ficha Municipal (.txt)", txt_ficha, f"Ficha_{codigo_estacion}.txt", "text/plain", use_container_width=True)
            csv_tpl = f"estacion_codigo,nombre_productor,vereda,sistema_productivo,reto_productivo,alternativa_elegida,dato_climatico_usado,compromiso_15_dias,pareja_compromiso\n{codigo_estacion},,,,,,,,,\n"
            st.download_button("📊 Descargar Plantilla CSV (.csv)", csv_tpl, f"Plantilla_{codigo_estacion}.csv", "text/csv", use_container_width=True)

    elif st.session_state.menu_activo == "Mapa Red 15 UDVTA":
        st.map(df_udvtas[["lat", "lon"]], zoom=8, use_container_width=True)
        cols = [c for c in ["codigo", "provincia", "municipio", "codigo_dane", "altitud_msnm", "cultivo_piloto", "paquete_tecnologico"] if c in df_udvtas.columns]
        st.dataframe(df_udvtas[cols], use_container_width=True, hide_index=True)

    elif st.session_state.menu_activo == "Histórico Agroclimático":
        df_hist = get_db_supabase("lecturas_sensores", 100, estacion_codigo=codigo_estacion)
        if not df_hist.empty:
            col_ord = "id" if "id" in df_hist.columns else "created_at"
            df_hist = df_hist.sort_values(by=col_ord, ascending=True).reset_index(drop=True)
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
