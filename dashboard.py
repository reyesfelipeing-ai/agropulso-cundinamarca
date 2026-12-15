import base64
from datetime import date, datetime
import math
import os
import time
from config_nube import supabase
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Agro Pulso | Red UDVTA Cundinamarca • By REYXA", page_icon="🌱", layout="wide", initial_sidebar_state="expanded")


@st.cache_data(ttl=300)
def cargar_fondo():
    for nombre in ["fondo_agropulso", "Gemini_Generated_Image_wt3mplwt3mplwt3m"]:
        for carpeta in ["", "assets/", "img/"]:
            for ext in ["", ".jpeg", ".jpg", ".png", ".webp", ".JPEG", ".JPG", ".PNG"]:
                ruta = f"{carpeta}{nombre}{ext}"
                if os.path.isfile(ruta):
                    with open(ruta, "rb") as f:
                        b64 = base64.b64encode(f.read()).decode()
                    mime = "image/jpeg" if ruta.lower().endswith((".jpg", ".jpeg")) else "image/png"
                    return (
                        f'.stApp {{ background-color:#F4F9F6 !important; '
                        f'background-image:linear-gradient(rgba(244,249,246,0.83), rgba(244,249,246,0.86)), url("data:{mime};base64,{b64}") !important; '
                        f'background-size:100% 100% !important; background-attachment:fixed !important; }}'
                    )
    return ".stApp { background-color:#F2F6F4 !important; }"


st.markdown(
    f"""<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
    html, body, [class*="css"] {{ font-family:'Plus Jakarta Sans',sans-serif; }}
    {cargar_fondo()}
    [data-testid="stHeader"] {{ background:transparent !important; }}
    .block-container {{ padding-top:2.4rem !important; padding-bottom:2.4rem !important; max-width:1360px; }}

    [data-testid="stSidebar"] {{ background:rgba(15,41,30,0.96) !important; border-right:1px solid #234E3B; }}
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] .stMarkdown {{ color:#ECFDF5 !important; }}
    [data-testid="stSidebar"] div[data-baseweb="select"] > div {{ background:#1D4634 !important; border-color:#34D399 !important; color:#FFFFFF !important; border-radius:8px !important; }}
    [data-testid="stSidebar"] div[data-baseweb="select"] span {{ color:#FFFFFF !important; font-weight:600 !important; }}
    [data-baseweb="popover"] li, [data-baseweb="menu"] li {{ color:#0F291E !important; background:#FFFFFF !important; font-weight:600 !important; }}
    [data-baseweb="popover"] li:hover, [data-baseweb="menu"] li:hover {{ background:#DCFCE7 !important; }}
    [data-testid="stSidebar"] div.stButton > button {{ background:rgba(255,255,255,0.07) !important; color:#ECFDF5 !important; width:100% !important; text-align:left !important; border:1px solid rgba(255,255,255,0.12) !important; border-radius:8px !important; }}
    [data-testid="stSidebar"] div.stButton > button:hover {{ background:#1E7E48 !important; color:#FFFFFF !important; }}

    div[data-testid="stMetric"] {{ background:rgba(255,255,255,0.97) !important; border:1px solid #CBD5E1; border-top:4px solid #1E7E48; padding:14px 16px; border-radius:12px; box-shadow:0 4px 12px rgba(15,41,30,0.05); }}
    div[data-testid="stMetric"] label {{ color:#475569 !important; font-weight:600 !important; font-size:0.82rem !important; }}
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{ color:#0F291E !important; font-weight:800 !important; font-size:1.55rem !important; }}
    .main div.stButton > button, div.stFormSubmitButton > button, div.stDownloadButton > button {{ background:linear-gradient(135deg,#1E7E48,#155E35) !important; color:#FFF !important; border-radius:8px !important; border:none !important; font-weight:600 !important; }}
    div[data-testid="stForm"] {{ background:rgba(255,255,255,0.97) !important; border-radius:14px; padding:24px; border:1px solid #CBD5E1 !important; border-top:4px solid #1E7E48 !important; }}
</style>""",
    unsafe_allow_html=True,
)

USUARIOS = {
    "coordinacion@agropulso.org": ("agropulso2026", "Ing. Felipe Reyes", "ADMIN", None, "Red UDVTA Cundinamarca"),
    "admin@reyxa.co": ("agropulso2026", "Ing. Felipe Reyes", "ADMIN", None, "Red UDVTA Cundinamarca"),
    "sopo": ("sopo2026", "Encargado Finca Sopó", "FINCA", "UDVTA-SOP-16", "Finca Piloto Sopó"),
    "ubate": ("ubate2026", "Encargado Finca Ubaté", "FINCA", "UDVTA-UBA-12", "Finca Piloto Ubaté"),
}

SEDES = [
    ("UDVTA-SOP-16", "Sabana Centro", "Sopó (Piloto 1)", "25758", 2580, "Pastos / Ganadería / Hortalizas", "Kit Suelo + Kit Aire", 4.9089, -73.9389),
    ("UDVTA-UBA-12", "Ubaté", "Ubaté (Piloto 2)", "25843", 2556, "Pastos / Ganadería de Leche", "Kit Suelo + Kit Aire", 5.3094, -73.8144),
    ("UDVTA-FAC-01", "Sabana Occidente", "Facatativá", "25269", 2586, "Fresa / Hortalizas", "Gestión climática y adaptación", 4.8143, -74.3547),
    ("UDVTA-MOS-02", "Sabana Occidente", "Mosquera", "25473", 2516, "Lechuga / Espinaca", "Productividad y evidencia", 4.7059, -74.2302),
    ("UDVTA-MAD-03", "Sabana Occidente", "Madrid", "25430", 2554, "Hortalizas / Flores", "Gestión climática y adaptación", 4.7324, -74.2642),
    ("UDVTA-FUN-04", "Sabana Occidente", "Funza", "25286", 2548, "Hortalizas de Hoja", "Salud del suelo y bioeconomía", 4.7164, -74.2119),
    ("UDVTA-TEN-05", "Sabana Centro", "Tenjo", "25799", 2587, "Hortalizas / Ganadería", "Gestión climática y adaptación", 4.8717, -74.1436),
    ("UDVTA-ZIP-06", "Sabana Centro", "Zipaquirá", "25899", 2650, "Papa Criolla / Arveja", "Salud del suelo y bioeconomía", 5.0221, -74.0048),
    ("UDVTA-CHI-07", "Sabana Centro", "Chía", "25175", 2564, "Hortalizas Orgánicas", "Salud del suelo y bioeconomía", 4.8616, -74.0325),
    ("UDVTA-FUS-08", "Sumapaz", "Fusagasugá", "25290", 1728, "Mora / Tomate de Árbol", "Productividad y evidencia", 4.3365, -74.3638),
    ("UDVTA-SIL-09", "Sumapaz", "Silvania", "25743", 1470, "Aguacate / Cítricos", "Salud del suelo y bioeconomía", 4.4033, -74.3881),
    ("UDVTA-CAQ-10", "Oriente", "Cáqueza", "25151", 1746, "Habichuela / Tomate", "Gestión climática y adaptación", 4.4058, -73.9486),
    ("UDVTA-CHP-11", "Oriente", "Chipaque", "25178", 2400, "Papa / Cebolla de Bulbo", "Salud del suelo y bioeconomía", 4.4425, -74.0453),
    ("UDVTA-VIL-13", "Gualivá", "Villeta", "25875", 850, "Caña Panelera / Cítricos", "Salud del suelo y bioeconomía", 5.0124, -74.4731),
    ("UDVTA-LMV-14", "Tequendama", "La Mesa", "25386", 1200, "Mango / Café", "Productividad y evidencia", 4.6331, -74.4628),
    ("UDVTA-CHO-15", "Almeidas", "Chocontá", "25183", 2689, "Papa / Fresa", "Gestión climática y adaptación", 5.1456, -73.6853),
]
COLS_SEDES = ["codigo", "provincia", "municipio", "codigo_dane", "altitud_msnm", "cultivo_piloto", "paquete_tecnologico", "lat", "lon"]


@st.cache_data(ttl=60)
def cargar_sedes():
    df_base = pd.DataFrame(SEDES, columns=COLS_SEDES)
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


def leer_tabla(tabla, limite=50, est=None):
    for col in ["created_at", "id"]:
        try:
            q = supabase.table(tabla).select("*")
            if est:
                q = q.eq("estacion_codigo", est)
            r = q.order(col, desc=True).limit(limite).execute()
            if r.data:
                return pd.DataFrame(r.data)
        except Exception:
            continue
    return pd.DataFrame()


def vpd_kpa(t_aire, h_aire):
    es = 0.6108 * math.exp((17.27 * t_aire) / (t_aire + 237.3))
    return round(max(0.0, es - es * (h_aire / 100.0)), 2)


def semaforo(t_aire, h_suelo, ph, vpd, cultivo):
    if t_aire <= 4.0:
        return "#B91C1C", "rgba(254,242,242,0.97)", "🔴 SEMÁFORO ROJO — ALERTA DE HELADA (KIT AIRE)", f"Temperatura ambiente en {t_aire:.1f} °C con riesgo térmico para {cultivo}. Instalar cobertura térmica preventiva."
    if h_suelo < 35.0:
        return "#B91C1C", "rgba(254,242,242,0.97)", "🔴 SEMÁFORO ROJO — DÉFICIT HÍDRICO (KIT SUELO)", f"Humedad de suelo en {h_suelo:.1f}% (< 35%). Programar aporte de agua y cobertura vegetal (mulch)."
    if h_suelo > 85.0 or vpd < 0.35 or vpd > 1.45 or not (5.5 <= ph <= 7.2):
        return "#B45309", "rgba(255,251,235,0.97)", "🟡 SEMÁFORO AMARILLO — VIGILANCIA PREVENTIVA", f"Precaución (Hum. Suelo: {h_suelo:.1f}%, VPD Aire: {vpd} kPa, pH: {ph}). Revisar drenaje, ventilación o fertilización."
    return "#15803D", "rgba(240,253,244,0.97)", "🟢 SEMÁFORO VERDE — KITS AIRE Y SUELO EN RANGO ÓPTIMO", f"Suelo ({h_suelo:.1f}% hum, pH {ph}) y Aire ({t_aire:.1f} °C, VPD {vpd} kPa) estables para {cultivo}."


if "perfil" not in st.session_state:
    st.session_state.perfil = None

if not st.session_state.perfil:
    _, c2, _ = st.columns([1, 1.35, 1])
    with c2:
        st.write("<br>", unsafe_allow_html=True)
        st.markdown(
            """<div style="background:rgba(255,255,255,0.97); border-radius:16px; padding:22px 24px 18px 24px;
                border:1px solid #CBD5E1; border-top:6px solid #1E7E48; text-align:center; margin-bottom:10px; box-shadow:0 8px 24px rgba(15,41,30,0.08);">
                <span style="background:#DCFCE7; color:#166534; padding:4px 14px; border-radius:20px; font-weight:700; font-size:0.75rem;">🌱 ESTRATEGIA AGRO PULSO • KITS AIRE & SUELO</span>
                <h2 style="color:#0F291E; font-weight:800; font-size:1.55rem; margin:10px 0 4px 0;">Red UDVTA Cundinamarca</h2>
                <p style="color:#475569; font-size:0.88rem; margin:0 0 8px 0;">Unidades Demostrativas y de Validación Tecnológica Agropecuaria</p>
                <span style="background:#0F291E; color:#FDE047; padding:3px 12px; border-radius:12px; font-size:0.72rem; font-weight:700;">By REYXA</span>
            </div>""",
            unsafe_allow_html=True,
        )
        with st.form("login_form"):
            usr = st.text_input("Correo institucional o usuario", value="", placeholder="Ej. sopo, ubate o correo institucional")
            pwd = st.text_input("Código de Acceso", type="password", value="", placeholder="Ingresa tu contraseña")
            if st.form_submit_button("Ingresar a la Plataforma Agro Pulso", use_container_width=True):
                k = usr.strip().lower()
                if k in USUARIOS and USUARIOS[k][0] == pwd.strip():
                    _, nom, rol, est, finca = USUARIOS[k]
                    st.session_state.perfil = {"nombre": nom, "rol": rol, "estacion": est, "finca": finca}
                    st.rerun()
                else:
                    st.error("Credenciales incorrectas. Verifique con la coordinación técnica.")
        st.markdown("<div style='text-align:center; margin-top:10px; color:#334155; font-size:0.78rem;'>Extensión Digital Agropecuaria • <b>By REYXA</b></div>", unsafe_allow_html=True)
    st.stop()

df_sedes = cargar_sedes()
pf = st.session_state.perfil
rol, nombre, est_fija, finca_nom = pf["rol"], pf["nombre"], pf["estacion"], pf["finca"]
if "menu" not in st.session_state:
    st.session_state.menu = "Monitor UDVTA"

with st.sidebar:
    etiqueta_rol = "ADMINISTRADOR" if rol == "ADMIN" else "MONITOREO FINCA"
    st.markdown(
        f"<div style='text-align:center; padding:6px 0;'><h3 style='margin:0;'>🌱 AGRO PULSO</h3>"
        f"<p style='margin:2px 0 4px 0; color:#86EFAC !important; font-size:0.74rem;'>Gobernación de Cundinamarca • OEI</p>"
        f"<span style='background:rgba(255,255,255,0.12); color:#FDE047 !important; padding:1px 9px; border-radius:10px; font-size:0.68rem; font-weight:700;'>By REYXA</span><br><br>"
        f"<b>{nombre}</b><br><span style='background:rgba(234,179,8,0.2); color:#FDE047 !important; padding:2px 10px; border-radius:12px; font-size:0.7rem;'>{etiqueta_rol}</span></div><hr>",
        unsafe_allow_html=True,
    )
    if rol == "FINCA" and est_fija:
        fila = df_sedes[df_sedes["codigo"] == est_fija].iloc[0].to_dict()
        prov_sel, muni_sel, cod_est = fila["provincia"], fila["municipio"], est_fija
    else:
        prov_sel = st.selectbox("Provincia", list(df_sedes["provincia"].dropna().unique()))
        df_m = df_sedes[df_sedes["provincia"] == prov_sel]
        muni_sel = st.selectbox("Municipio", list(df_m["municipio"].dropna().unique()))
        fila = df_m[df_m["municipio"] == muni_sel].iloc[0].to_dict()
        cod_est = fila["codigo"]

    kits_activos = st.selectbox("Kits instalados en nodo", ["Kit Suelo + Kit Aire", "Solo Kit Suelo", "Solo Kit Aire"])
    st.markdown(
        f"<div style='background:rgba(255,255,255,0.09); border-left:3px solid #EAB308; padding:10px; border-radius:8px; font-size:0.79rem; margin-top:6px;'>"
        f"<b>Nodo:</b> {cod_est}<br><b>Kits activos:</b> {kits_activos}<br><b>Altitud:</b> {fila.get('altitud_msnm')} msnm<br><b>Cultivo:</b> {fila.get('cultivo_piloto')}</div><hr>",
        unsafe_allow_html=True,
    )

    if rol == "ADMIN":
        for cl, et in [("Monitor UDVTA", "📡 Monitor Kits Aire y Suelo"), ("Laboratorios y Decisiones", "🧪 Laboratorios y Decisiones"), ("Ficha Municipal Offline", "📥 Ficha Municipal Offline"), ("Mapa Red UDVTA", "🗺️ Mapa Red UDVTA"), ("Histórico Agroclimático", "📈 Histórico Agroclimático")]:
            if st.button(f"{'▸ ' if st.session_state.menu == cl else ''}{et}", use_container_width=True):
                st.session_state.menu = cl
                st.rerun()
        st.markdown("<hr>", unsafe_allow_html=True)

    auto_ref = st.checkbox("🔄 Telemetría en vivo (8s)", value=False)
    if st.button("🚪 Cerrar Sesión", use_container_width=True):
        st.session_state.perfil = None
        st.rerun()

titulo_sup = f"{finca_nom} — {muni_sel} ({cod_est})" if rol == "FINCA" else f"{st.session_state.menu} — {muni_sel} ({cod_est})"
st.markdown(
    f"""<div style="background:rgba(255,255,255,0.97); border:1px solid #CBD5E1; border-left:6px solid #1E7E48; border-radius:14px; padding:16px 22px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; box-shadow:0 4px 14px rgba(15,41,30,0.05);">
        <div><span style="background:#DCFCE7; color:#166534; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px;">🌱🌤️ {kits_activos.upper()}</span>
        <span style="background:#FEF9C3; color:#854D0E; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px; margin-left:6px;">{etiqueta_rol} • {prov_sel.upper()}</span>
        <h2 style="color:#0F291E; font-weight:800; font-size:1.42rem; margin:6px 0 2px 0;">{titulo_sup}</h2>
        <p style="color:#475569; font-size:0.84rem; margin:0;"><b>Cultivo:</b> {fila.get('cultivo_piloto')} &nbsp;|&nbsp; <b>Paquete:</b> {fila.get('paquete_tecnologico')}</p></div>
        <div style="background:#0F291E; color:#FDE047; padding:7px 14px; border-radius:10px; font-weight:800; font-size:0.8rem;">By REYXA</div>
    </div>""",
    unsafe_allow_html=True,
)

if rol == "FINCA" or st.session_state.menu == "Monitor UDVTA":
    df = leer_tabla("lecturas_sensores", 100, cod_est)
    ts_act, hs_act, ph_act, tds_act = 17.5, 58.0, 6.4, 490.0
    ta_act, ha_act, lux_act = 18.2, 64.0, 14500.0
    if df.empty:
        st.info(f"📡 **Estación {cod_est} ({muni_sel}) lista para vinculación en campo.** Mostrando valores de referencia para **{kits_activos}**.")
    else:
        u = df.iloc[0]
        try:
            ts_act = float(u.get("temp_suelo", u.get("temperatura", 17.5)))
            hs_act = float(u.get("humedad_suelo", u.get("humedad_aire", 58.0)))
            ph_act = float(u.get("ph", 6.4))
            tds_act = float(u.get("tds", 490.0))
            ta_act = float(u.get("temp_aire", ts_act))
            ha_act = float(u.get("humedad_aire", hs_act))
            lux_act = float(u.get("lux", 14500.0))
        except Exception:
            pass

    vpd = vpd_kpa(ta_act, ha_act)
    cb, cf, ts_sem, tx_sem = semaforo(ta_act, hs_act, ph_act, vpd, fila.get("cultivo_piloto", "el cultivo"))
    st.markdown(f'<div style="background:{cf}; border:1px solid {cb}33; border-left:6px solid {cb}; padding:14px 18px; border-radius:12px; margin-bottom:16px;"><b style="color:{cb};">{ts_sem}</b><br><span style="color:#1E293B; font-size:0.92rem;">{tx_sem}</span></div>', unsafe_allow_html=True)

    if "Suelo" in kits_activos:
        st.markdown(
            '<div style="background:rgba(255,255,255,0.96); border-left:5px solid #1E7E48; padding:8px 14px; border-radius:8px; margin-bottom:10px; display:flex; justify-content:space-between; align-items:center;">'
            '<span style="color:#0F291E; font-weight:800; font-size:0.95rem;">🌱 KIT SUELO — Variables Edáficas (Sonda RS485)</span>'
            '<span style="background:#DCFCE7; color:#166534; font-size:0.72rem; font-weight:700; padding:2px 10px; border-radius:12px;">INSTALADO</span></div>',
            unsafe_allow_html=True,
        )
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("🌡️ Temp. Suelo", f"{ts_act:.1f} °C")
        s2.metric("💧 Humedad Suelo", f"{hs_act:.1f} %")
        s3.metric("🧪 pH Suelo", f"{ph_act:.2f}")
        s4.metric("⚡ Conductividad (TDS)", f"{tds_act:.0f} ppm")
        st.write("")

    if "Aire" in kits_activos:
        st.markdown(
            '<div style="background:rgba(255,255,255,0.96); border-left:5px solid #0284C7; padding:8px 14px; border-radius:8px; margin-bottom:10px; display:flex; justify-content:space-between; align-items:center;">'
            '<span style="color:#0F291E; font-weight:800; font-size:0.95rem;">🌤️ KIT AIRE — Microclima y Atmósfera</span>'
            '<span style="background:#E0F2FE; color:#0369A1; font-size:0.72rem; font-weight:700; padding:2px 10px; border-radius:12px;">INSTALADO</span></div>',
            unsafe_allow_html=True,
        )
        a1, a2, a3, a4 = st.columns(4)
        a1.metric("🌡️ Temp. Ambiente", f"{ta_act:.1f} °C")
        a2.metric("💨 Humedad Relativa", f"{ha_act:.1f} %")
        a3.metric("📉 VPD Atmosférico", f"{vpd} kPa", delta="Óptimo 0.4–1.2")
        a4.metric("☀️ Luminosidad", f"{lux_act:.0f} lux")

    st.write("<br>", unsafe_allow_html=True)
    col_izq, col_der = st.columns([1.1, 2.4])
    with col_izq:
        st.markdown('<div style="background:rgba(255,255,255,0.96); padding:10px 14px; border-radius:10px; margin-bottom:8px;"><b style="color:#0F291E;">📥 Reportes y Estado del Nodo</b></div>', unsafe_allow_html=True)
        st.metric("Estado Telemetría", "En línea" if not df.empty else "En espera", delta=f"{kits_activos} • By REYXA")
        rep_txt = (
            f"INFORME AGRO PULSO - KITS AIRE Y SUELO (By REYXA)\nEstacion: {cod_est} ({muni_sel}) | Fecha: {datetime.now():%Y-%m-%d %H:%M}\n"
            f"KIT SUELO -> Temp: {ts_act:.1f} C | Humedad: {hs_act:.1f}% | pH: {ph_act:.2f} | TDS: {tds_act:.0f} ppm\n"
            f"KIT AIRE  -> Temp: {ta_act:.1f} C | Humedad Rel: {ha_act:.1f}% | VPD: {vpd} kPa | Luz: {lux_act:.0f} lux\n"
            f"{ts_sem}: {tx_sem}\n"
        )
        st.download_button("📄 Descargar Informe (.txt)", rep_txt, f"Informe_{cod_est}.txt", "text/plain", use_container_width=True)
        csv_txt = df.to_csv(index=False) if not df.empty else f"estacion_codigo,temp_suelo,humedad_suelo,ph,tds,temp_aire,humedad_aire,lux\n{cod_est},{ts_act},{hs_act},{ph_act},{tds_act},{ta_act},{ha_act},{lux_act}\n"
        st.download_button("📊 Descargar Datos (.csv)", csv_txt, f"Datos_{cod_est}.csv", "text/csv", use_container_width=True)
    with col_der:
        if rol == "FINCA" and not df.empty:
            st.markdown(f'<div style="background:rgba(255,255,255,0.96); padding:10px 14px; border-radius:10px; margin-bottom:8px;"><b style="color:#0F291E;">📈 Tendencia Kit Suelo & Kit Aire — {muni_sel}</b></div>', unsafe_allow_html=True)
            df_o = df.sort_values(by="id" if "id" in df.columns else "created_at", ascending=True).reset_index(drop=True)
            df_o["Hora"] = pd.to_datetime(df_o["created_at"]).dt.strftime("%H:%M:%S") if "created_at" in df_o.columns else df_o.index.astype(str)
            cols_g = [c for c in ["temp_suelo", "temp_aire", "humedad_suelo", "humedad_aire"] if c in df_o.columns]
            if cols_g:
                st.line_chart(df_o[["Hora"] + cols_g].set_index("Hora"))
        else:
            st.markdown(f'<div style="background:rgba(255,255,255,0.96); padding:10px 14px; border-radius:10px; margin-bottom:8px;"><b style="color:#0F291E;">📍 Georreferenciación — {muni_sel}</b></div>', unsafe_allow_html=True)
            st.map(pd.DataFrame({"lat": [float(fila["lat"])], "lon": [float(fila["lon"])]}), zoom=14, use_container_width=True)

elif st.session_state.menu == "Laboratorios y Decisiones":
    df_l, df_h = leer_tabla("laboratorios_practicos", 200), leer_tabla("hojas_decision_productores", 500)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Laboratorios", f"{len(df_l)} / 45")
    m2.metric("Productores", f"{int(df_l['participantes_total'].sum()) if (not df_l.empty and 'participantes_total' in df_l.columns) else 0} / 1,370")
    m3.metric("Mujeres Rurales", f"{int(df_l['mujeres_count'].sum()) if (not df_l.empty and 'mujeres_count' in df_l.columns) else 0}")
    m4.metric("Hojas de Decisión", f"{len(df_h)}")
    t1, t2 = st.tabs([f"📋 Laboratorio ({muni_sel})", f"📝 Hoja de Decisión ({muni_sel})"])
    with t1:
        with st.form("f_lab"):
            c1, c2, c3 = st.columns(3)
            grp, fch = c1.selectbox("Grupo", [1, 2, 3]), c1.date_input("Fecha", value=date.today())
            tot, muj = c2.number_input("Asistentes", 1, 80, 30), c2.number_input("Mujeres", 0, 80, 14)
            jov, paq = c3.number_input("Jóvenes", 0, 80, 8), c3.selectbox("Paquete", ["Gestión climática", "Salud del suelo", "Productividad basada en evidencia"])
            ret, obs = st.text_input("Reto Productivo Priorizado"), st.text_area("Observaciones")
            if st.form_submit_button("💾 Guardar Acta", use_container_width=True):
                supabase.table("laboratorios_practicos").insert({"estacion_codigo": cod_est, "numero_grupo": grp, "fecha_sesion": str(fch), "facilitador": nombre, "participantes_total": tot, "mujeres_count": muj, "jovenes_count": jov, "paquete_trabajado": paq, "reto_priorizado": ret, "observaciones": obs}).execute()
                st.success("✅ Guardado")
                time.sleep(1)
                st.rerun()
        if not df_l.empty:
            st.dataframe(df_l.drop(columns=["id"], errors="ignore"), use_container_width=True, hide_index=True)
    with t2:
        with st.form("f_hoja"):
            c1, c2 = st.columns(2)
            pn, pv, ps, pdt = c1.text_input("Productor(a)"), c1.text_input("Vereda"), c1.text_input("Sistema", value=str(fila.get("cultivo_piloto", ""))), c1.text_input("Dato Analizado")
            pr, pa, pc, pp = c2.text_input("Reto"), c2.text_input("Alternativa"), c2.text_input("Compromiso 15 días"), c2.text_input("Pareja Seguimiento")
            if st.form_submit_button("💾 Guardar Hoja", use_container_width=True) and pn.strip():
                supabase.table("hojas_decision_productores").insert({"estacion_codigo": cod_est, "nombre_productor": pn, "vereda": pv, "sistema_productivo": ps, "reto_productivo": pr, "alternativa_elegida": pa, "dato_climatico_usado": pdt, "compromiso_15_dias": pc, "pareja_compromiso": pp}).execute()
                st.success("✅ Guardada")
                time.sleep(1)
                st.rerun()
        if not df_h.empty:
            st.dataframe(df_h.drop(columns=["id"], errors="ignore"), use_container_width=True, hide_index=True)

elif st.session_state.menu == "Ficha Municipal Offline":
    st.dataframe(pd.DataFrame([{"Parámetro": "Estación", "Valor": cod_est}, {"Parámetro": "Kits", "Valor": kits_activos}, {"Parámetro": "Municipio", "Valor": f"{muni_sel} ({prov_sel})"}, {"Parámetro": "Altitud", "Valor": f"{fila.get('altitud_msnm')} msnm"}]), use_container_width=True, hide_index=True)

elif st.session_state.menu == "Mapa Red UDVTA":
    st.map(df_sedes[["lat", "lon"]], zoom=8, use_container_width=True)
    st.dataframe(df_sedes[[c for c in COLS_SEDES if c in df_sedes.columns and c not in ["lat", "lon"]]], use_container_width=True, hide_index=True)

elif st.session_state.menu == "Histórico Agroclimático":
    df_h = leer_tabla("lecturas_sensores", 100, cod_est)
    if not df_h.empty:
        df_h = df_h.sort_values(by="id" if "id" in df_h.columns else "created_at", ascending=True).reset_index(drop=True)
        df_h["Hora"] = pd.to_datetime(df_h["created_at"]).dt.strftime("%H:%M:%S") if "created_at" in df_h.columns else df_h.index.astype(str)
        cols_g = [c for c in ["temp_suelo", "temp_aire", "humedad_suelo", "humedad_aire"] if c in df_h.columns]
        if cols_g:
            st.line_chart(df_h[["Hora"] + cols_g].set_index("Hora"))
            st.dataframe(df_h[["Hora"] + cols_g].tail(10), use_container_width=True)
    else:
        st.info(f"Aún no hay serie histórica para {cod_est}.")

if auto_ref:
    time.sleep(8)
    st.rerun()
