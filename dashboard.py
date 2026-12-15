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
                    return f'.stApp {{ background-color:#F4F9F6 !important; background-image:url("data:{mime};base64,{b64}") !important; background-size:100% 100% !important; background-attachment:fixed !important; }}'
    return ".stApp { background-color:#F2F6F4 !important; }"


st.markdown(
    f"""<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
    html, body, [class*="css"] {{ font-family:'Plus Jakarta Sans',sans-serif; }}
    {cargar_fondo()}
    [data-testid="stHeader"] {{ background:transparent !important; }}
    .block-container {{ padding-top:2.6rem !important; padding-bottom:2.6rem !important; max-width:1360px; }}
    [data-testid="stSidebar"] {{ background:rgba(15,41,30,0.95) !important; border-right:1px solid #234E3B; }}
    [data-testid="stSidebar"] * {{ color:#ECFDF5 !important; }}
    [data-testid="stSidebar"] div[data-baseweb="select"] > div {{ background:#1D4634 !important; border-color:#2E6B50 !important; border-radius:8px !important; }}
    [data-testid="stSidebar"] div.stButton > button {{ background:rgba(255,255,255,0.06) !important; width:100% !important; text-align:left !important; border:1px solid rgba(255,255,255,0.1) !important; border-radius:8px !important; }}
    [data-testid="stSidebar"] div.stButton > button:hover {{ background:#1E7E48 !important; }}
    div[data-testid="stMetric"] {{ background:rgba(255,255,255,0.94) !important; border:1px solid #E2E8F0; border-top:4px solid #1E7E48; padding:15px 18px; border-radius:12px; }}
    div[data-testid="stMetric"] label {{ color:#475569 !important; font-weight:600 !important; }}
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{ color:#0F291E !important; font-weight:800 !important; }}
    .main div.stButton > button, div.stFormSubmitButton > button, div.stDownloadButton > button {{ background:linear-gradient(135deg,#1E7E48,#155E35) !important; color:#FFF !important; border-radius:8px !important; border:none !important; font-weight:600 !important; }}
    div[data-testid="stForm"] {{ background:rgba(255,255,255,0.96) !important; border-radius:14px; padding:24px; border:1px solid #CBD5E1 !important; border-top:4px solid #1E7E48 !important; }}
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
    ("UDVTA-SOP-16", "Sabana Centro", "Sopó (Piloto 1)", "25758", 2580, "Pastos / Ganadería / Hortalizas", "Monitoreo edafoclimático en finca", 4.9089, -73.9389),
    ("UDVTA-UBA-12", "Ubaté", "Ubaté (Piloto 2)", "25843", 2556, "Pastos / Ganadería de Leche", "Gestión climática y adaptación productiva", 5.3094, -73.8144),
    ("UDVTA-FAC-01", "Sabana Occidente", "Facatativá", "25269", 2586, "Fresa / Hortalizas", "Gestión climática y adaptación productiva", 4.8143, -74.3547),
    ("UDVTA-MOS-02", "Sabana Occidente", "Mosquera", "25473", 2516, "Lechuga / Espinaca", "Productividad y toma de decisiones", 4.7059, -74.2302),
    ("UDVTA-MAD-03", "Sabana Occidente", "Madrid", "25430", 2554, "Hortalizas / Flores", "Gestión climática y adaptación productiva", 4.7324, -74.2642),
    ("UDVTA-FUN-04", "Sabana Occidente", "Funza", "25286", 2548, "Hortalizas de Hoja", "Salud del suelo y bioeconomía rural", 4.7164, -74.2119),
    ("UDVTA-TEN-05", "Sabana Centro", "Tenjo", "25799", 2587, "Hortalizas / Ganadería", "Gestión climática y adaptación productiva", 4.8717, -74.1436),
    ("UDVTA-ZIP-06", "Sabana Centro", "Zipaquirá", "25899", 2650, "Papa Criolla / Arveja", "Salud del suelo y bioeconomía rural", 5.0221, -74.0048),
    ("UDVTA-CHI-07", "Sabana Centro", "Chía", "25175", 2564, "Hortalizas Orgánicas", "Salud del suelo y bioeconomía rural", 4.8616, -74.0325),
    ("UDVTA-FUS-08", "Sumapaz", "Fusagasugá", "25290", 1728, "Mora / Tomate de Árbol", "Productividad y toma de decisiones", 4.3365, -74.3638),
    ("UDVTA-SIL-09", "Sumapaz", "Silvania", "25743", 1470, "Aguacate / Cítricos", "Salud del suelo y bioeconomía rural", 4.4033, -74.3881),
    ("UDVTA-CAQ-10", "Oriente", "Cáqueza", "25151", 1746, "Habichuela / Tomate", "Gestión climática y adaptación productiva", 4.4058, -73.9486),
    ("UDVTA-CHP-11", "Oriente", "Chipaque", "25178", 2400, "Papa / Cebolla de Bulbo", "Salud del suelo y bioeconomía rural", 4.4425, -74.0453),
    ("UDVTA-VIL-13", "Gualivá", "Villeta", "25875", 850, "Caña Panelera / Cítricos", "Salud del suelo y bioeconomía rural", 5.0124, -74.4731),
    ("UDVTA-LMV-14", "Tequendama", "La Mesa", "25386", 1200, "Mango / Café", "Productividad y toma de decisiones", 4.6331, -74.4628),
    ("UDVTA-CHO-15", "Almeidas", "Chocontá", "25183", 2689, "Papa / Fresa", "Gestión climática y adaptación productiva", 5.1456, -73.6853),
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


def vpd_kpa(t, h):
    es = 0.6108 * math.exp((17.27 * t) / (t + 237.3))
    return round(max(0.0, es - es * (h / 100.0)), 2)


def semaforo(t, h, ph, vpd, cultivo):
    if t <= 4.0:
        return "#B91C1C", "rgba(254,242,242,0.95)", "🔴 SEMÁFORO ROJO — ALERTA DE HELADA", f"Temperatura en {t:.1f} °C con riesgo térmico para {cultivo}. Instalar cobertura térmica preventiva."
    if h < 35.0:
        return "#B91C1C", "rgba(254,242,242,0.95)", "🔴 SEMÁFORO ROJO — DÉFICIT HÍDRICO", f"Humedad en {h:.1f}% (< 35%). Programar aporte de agua y cobertura vegetal (mulch)."
    if h > 85.0 or vpd < 0.35 or vpd > 1.45 or not (5.5 <= ph <= 7.2):
        return "#B45309", "rgba(255,251,235,0.95)", "🟡 SEMÁFORO AMARILLO — VIGILANCIA PREVENTIVA", f"Precaución (Hum: {h:.1f}%, VPD: {vpd} kPa, pH: {ph}). Revisar drenaje, ventilación o fertilización."
    return "#15803D", "rgba(240,253,244,0.95)", "🟢 SEMÁFORO VERDE — CONDICIONES ÓPTIMAS", f"Humedad ({h:.1f}%), temperatura ({t:.1f} °C) y VPD ({vpd} kPa) estables para {cultivo}."


if "perfil" not in st.session_state:
    st.session_state.perfil = None

if not st.session_state.perfil:
    _, c2, _ = st.columns([1, 1.35, 1])
    with c2:
        st.write("<br>", unsafe_allow_html=True)
        st.markdown(
            """<div style="background:rgba(255,255,255,0.95); border-radius:16px; padding:22px 24px 18px 24px;
                border:1px solid #CBD5E1; border-top:6px solid #1E7E48; text-align:center; margin-bottom:10px;">
                <span style="background:#DCFCE7; color:#166534; padding:4px 14px; border-radius:20px; font-weight:700; font-size:0.75rem;">🌱 ESTRATEGIA AGRO PULSO • KITS</span>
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
        f"<div style='text-align:center; padding:8px 0;'><h3 style='margin:0;'>🌱 AGRO PULSO</h3>"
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

    st.markdown(f"<div style='background:rgba(255,255,255,0.08); border-left:3px solid #EAB308; padding:10px; border-radius:8px; font-size:0.79rem;'><b>Nodo:</b> {cod_est}<br><b>Altitud:</b> {fila.get('altitud_msnm')} msnm<br><b>Cultivo:</b> {fila.get('cultivo_piloto')}</div><hr>", unsafe_allow_html=True)

    if rol == "ADMIN":
        for cl, et in [("Monitor UDVTA", "📡 Monitor Kits UDVTA"), ("Laboratorios y Decisiones", "🧪 Laboratorios y Decisiones"), ("Ficha Municipal Offline", "📥 Ficha Municipal Offline"), ("Mapa Red UDVTA", "🗺️ Mapa Red UDVTA"), ("Histórico Agroclimático", "📈 Histórico Agroclimático")]:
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
    f"""<div style="background:rgba(255,255,255,0.93); border:1px solid #CBD5E1; border-left:6px solid #1E7E48; border-radius:14px; padding:16px 22px; margin-bottom:18px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
        <div><span style="background:#DCFCE7; color:#166534; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px;">🟢 KITS • MONITOREO EDAFOCLIMÁTICO</span>
        <span style="background:#FEF9C3; color:#854D0E; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px; margin-left:6px;">{etiqueta_rol} • {prov_sel.upper()}</span>
        <h2 style="color:#0F291E; font-weight:800; font-size:1.42rem; margin:6px 0 2px 0;">{titulo_sup}</h2>
        <p style="color:#475569; font-size:0.84rem; margin:0;"><b>Cultivo:</b> {fila.get('cultivo_piloto')} &nbsp;|&nbsp; <b>Paquete:</b> {fila.get('paquete_tecnologico')}</p></div>
        <div style="background:#0F291E; color:#FDE047; padding:7px 14px; border-radius:10px; font-weight:800; font-size:0.8rem;">By REYXA</div>
    </div>""",
    unsafe_allow_html=True,
)

if rol == "FINCA" or st.session_state.menu == "Monitor UDVTA":
    df = leer_tabla("lecturas_sensores", 100, cod_est)
    t_act, h_act, ph_act = 18.2, 58.0, 6.4
    if df.empty:
        st.info(f"📡 **Estación {cod_est} ({muni_sel}) lista para vinculación en campo.** Mostrando valores de referencia.")
        t_v, h_v, ph_v, tds_v = "18.2 °C", "58.0 %", "6.4", "490 ppm"
    else:
        u = df.iloc[0]
        vt, vh, vp, vtds = u.get("temp_suelo", u.get("temperatura", 18.2)), u.get("humedad_aire", u.get("humedad_suelo", 58.0)), u.get("ph", 6.5), u.get("tds", 520)
        t_v, h_v, ph_v, tds_v = f"{vt} °C", f"{vh} %", f"{vp}", f"{vtds} ppm"
        try:
            t_act, h_act, ph_act = float(vt), float(vh), float(vp)
        except Exception:
            pass

    vpd = vpd_kpa(t_act, h_act)
    cb, cf, ts, tx = semaforo(t_act, h_act, ph_act, vpd, fila.get("cultivo_piloto", "el cultivo"))
    st.markdown(f'<div style="background:{cf}; border-left:6px solid {cb}; padding:14px 18px; border-radius:12px; margin-bottom:16px;"><b style="color:{cb};">{ts}</b><br><span style="color:#1E293B; font-size:0.92rem;">{tx}</span></div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🌡️ Temp. Suelo / Ambiente", t_v)
    c2.metric("💧 Humedad Edáfica / Rel.", h_v)
    c3.metric("🧪 pH de Solución / Suelo", ph_v)
    c4.metric("⚡ Conductividad (TDS)", tds_v)
    st.write("<br>", unsafe_allow_html=True)

    col_izq, col_der = st.columns([1.1, 2.4])
    with col_izq:
        st.markdown("#### 🧠 Diagnóstico & Reporte")
        st.metric("Déficit Presión Vapor (VPD)", f"{vpd} kPa", delta="Óptimo 0.4–1.2 kPa")
        st.metric("Enlace Telemetría", "En línea" if not df.empty else "En espera", delta="Nodo IP65 • By REYXA")
        rep_txt = f"INFORME AGRO PULSO (By REYXA)\nEstacion: {cod_est} ({muni_sel})\nFecha: {datetime.now():%Y-%m-%d %H:%M}\nTemp: {t_v} | Hum: {h_v} | pH: {ph_v} | TDS: {tds_v} | VPD: {vpd} kPa\n{ts}: {tx}\n"
        st.download_button("📄 Descargar Informe (.txt)", rep_txt, f"Informe_{cod_est}.txt", "text/plain", use_container_width=True)
        csv_txt = df.to_csv(index=False) if not df.empty else f"estacion_codigo,temp_suelo,humedad_aire,ph,tds\n{cod_est},{t_act},{h_act},{ph_act},490\n"
        st.download_button("📊 Descargar Datos (.csv)", csv_txt, f"Datos_{cod_est}.csv", "text/csv", use_container_width=True)
    with col_der:
        ct = "temp_suelo" if (not df.empty and "temp_suelo" in df.columns) else "temperatura"
        ch = "humedad_aire" if (not df.empty and "humedad_aire" in df.columns) else "humedad_suelo"
        if rol == "FINCA" and not df.empty and ct in df.columns and ch in df.columns:
            st.markdown(f"#### 📈 Histórico Reciente — {muni_sel}")
            df_o = df.sort_values(by="id" if "id" in df.columns else "created_at", ascending=True).reset_index(drop=True)
            df_o["Hora"] = pd.to_datetime(df_o["created_at"]).dt.strftime("%H:%M:%S") if "created_at" in df_o.columns else df_o.index.astype(str)
            st.line_chart(df_o[["Hora", ct, ch]].rename(columns={ct: "Temp (°C)", ch: "Humedad (%)"}).set_index("Hora"), color=["#E74C3C", "#1E7E48"])
        else:
            st.markdown(f"#### 📍 Georreferenciación — {muni_sel}")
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
    st.dataframe(pd.DataFrame([{"Parámetro": "Estación", "Valor": cod_est}, {"Parámetro": "Municipio", "Valor": f"{muni_sel} ({prov_sel})"}, {"Parámetro": "Altitud", "Valor": f"{fila.get('altitud_msnm')} msnm"}, {"Parámetro": "Cultivo", "Valor": str(fila.get("cultivo_piloto"))}]), use_container_width=True, hide_index=True)

elif st.session_state.menu == "Mapa Red UDVTA":
    st.map(df_sedes[["lat", "lon"]], zoom=8, use_container_width=True)
    st.dataframe(df_sedes[[c for c in COLS_SEDES if c in df_sedes.columns and c not in ["lat", "lon"]]], use_container_width=True, hide_index=True)

elif st.session_state.menu == "Histórico Agroclimático":
    df_h = leer_tabla("lecturas_sensores", 100, cod_est)
    ct = "temp_suelo" if (not df_h.empty and "temp_suelo" in df_h.columns) else "temperatura"
    ch = "humedad_aire" if (not df_h.empty and "humedad_aire" in df_h.columns) else "humedad_suelo"
    if not df_h.empty and ct in df_h.columns and ch in df_h.columns:
        df_h = df_h.sort_values(by="id" if "id" in df_h.columns else "created_at", ascending=True).reset_index(drop=True)
        df_h["Hora"] = pd.to_datetime(df_h["created_at"]).dt.strftime("%H:%M:%S") if "created_at" in df_h.columns else df_h.index.astype(str)
        df_c = df_h[["Hora", ct, ch]].rename(columns={ct: "Temperatura (°C)", ch: "Humedad (%)"}).set_index("Hora")
        st.line_chart(df_c, color=["#E74C3C", "#1E7E48"])
        st.dataframe(df_c.tail(10), use_container_width=True)
    else:
        st.info(f"Aún no hay serie histórica para {cod_est}.")

if auto_ref:
    time.sleep(8)
    st.rerun()
