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
                        f'background-image:linear-gradient(rgba(244,249,246,0.84), rgba(244,249,246,0.87)), url("data:{mime};base64,{b64}") !important; '
                        f'background-size:100% 100% !important; background-attachment:fixed !important; }}'
                    )
    return ".stApp { background-color:#F2F6F4 !important; }"


st.markdown(
    f"""<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
    html, body, [class*="css"] {{ font-family:'Plus Jakarta Sans',sans-serif; }}
    {cargar_fondo()}
    [data-testid="stHeader"] {{ background:transparent !important; }}
    .block-container {{ padding-top:2.3rem !important; padding-bottom:2.5rem !important; max-width:1360px; }}
    [data-testid="stSidebar"] {{ background:rgba(15,41,30,0.96) !important; border-right:1px solid #234E3B; }}
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] .stMarkdown {{ color:#ECFDF5 !important; }}
    [data-testid="stSidebar"] div[data-baseweb="select"] > div {{ background:#1D4634 !important; border-color:#34D399 !important; color:#FFFFFF !important; border-radius:8px !important; }}
    [data-testid="stSidebar"] div[data-baseweb="select"] span {{ color:#FFFFFF !important; font-weight:600 !important; }}
    [data-baseweb="popover"] li, [data-baseweb="menu"] li {{ color:#0F291E !important; background:#FFFFFF !important; font-weight:600 !important; }}
    [data-baseweb="popover"] li:hover, [data-baseweb="menu"] li:hover {{ background:#DCFCE7 !important; }}
    [data-testid="stSidebar"] div.stButton > button {{ background:rgba(255,255,255,0.07) !important; color:#ECFDF5 !important; width:100% !important; text-align:left !important; border:1px solid rgba(255,255,255,0.12) !important; border-radius:8px !important; }}
    [data-testid="stSidebar"] div.stButton > button:hover {{ background:#1E7E48 !important; color:#FFFFFF !important; }}
    div[data-testid="stMetric"] {{ background:rgba(255,255,255,0.97) !important; border:1px solid #CBD5E1; border-top:4px solid #1E7E48; padding:13px 15px; border-radius:12px; box-shadow:0 4px 12px rgba(15,41,30,0.05); }}
    div[data-testid="stMetric"] label {{ color:#475569 !important; font-weight:600 !important; font-size:0.81rem !important; }}
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{ color:#0F291E !important; font-weight:800 !important; font-size:1.48rem !important; }}
    .main div.stButton > button, div.stFormSubmitButton > button, div.stDownloadButton > button {{ background:linear-gradient(135deg,#1E7E48,#155E35) !important; color:#FFF !important; border-radius:8px !important; border:none !important; font-weight:700 !important; }}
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


def escenario_taller_svg(ta, hs, ph, tds):
    """Genera el Espejo del Potrero (SVG ligero + explicación didáctica para productores)."""
    if ta <= 4.0:
        cielo, suelo, pasto1, pasto2, borde, fondo = "#1E3A8A", "#334155", "#BAE6FD", "#E0F2FE", "#1D4ED8", "#EFF6FF"
        icono, titulo = "❄️ ESCARCHA EN POTRERO (KIT AIRE ≤ 4 °C)", "Alerta Temprana de Helada"
        explicacion = "El aire frío está congelando el agua dentro de las hojas. El pasto se quema por frío y frena su rebrote durante semanas."
        accion = "Acción práctica: Activar barreras vivas, riego antihelada en madrugada o cobertura protectora."
        extra = '<circle cx="80" cy="40" r="4" fill="#FFF"/><circle cx="190" cy="30" r="5" fill="#FFF"/><circle cx="310" cy="48" r="4" fill="#FFF"/><text x="210" y="55" font-size="22" text-anchor="middle" fill="#FFF" font-weight="bold">❄️ 2.5°C RIESGO TÉRMICO</text>'
    elif tds > 1200:
        cielo, suelo, pasto1, pasto2, borde, fondo = "#FEF3C7", "#78350F", "#D97706", "#92400E", "#B45309", "#FFFBEB"
        icono, titulo = "🔥 PASTIZAL QUEMADO POR EXCESO DE SALES (TDS > 1.200 ppm)", "Saturación Salina / Sobrefertilización"
        explicacion = "Hay demasiadas sales disueltas en la zona de la raíz. En lugar de hidratar, el suelo 'chupa' el agua de la raíz y quema las puntas."
        accion = "Acción práctica: Fraccionar el abono, aplicar materia orgánica y hacer lavado hídrico controlado."
        extra = '<path d="M55 125 L62 102 L70 125 Z" fill="#7C2D12"/><path d="M165 125 L173 98 L182 125 Z" fill="#7C2D12"/><path d="M285 125 L293 100 L302 125 Z" fill="#7C2D12"/><text x="210" y="48" font-size="14" text-anchor="middle" fill="#92400E" font-weight="bold">⚡ PUNTAS QUEMADAS POR SALES</text>'
    elif ph < 5.5:
        cielo, suelo, pasto1, pasto2, borde, fondo = "#ECFCCB", "#713F12", "#CA8A04", "#EAB308", "#CA8A04", "#FEFCE8"
        icono, titulo = "🔒 CANDADO ÁCIDO EN RAÍZ (PEACHÍMETRO pH < 5.5)", "Nutrientes Bloqueados por Acidez"
        explicacion = "Aunque eches bultos de abono, la acidez cierra la puerta de la raíz. El pasto se pone amarillento y se pierde dinero en fertilizante."
        accion = "Acción práctica: Aplicar enmienda calcárea (cal agrícola/dolomita) antes de volver a fertilizar."
        extra = '<rect x="175" y="142" width="70" height="32" rx="8" fill="#B91C1C"/><text x="210" y="163" font-size="13" text-anchor="middle" fill="#FFF" font-weight="bold">🔒 N-P-K CERRADO</text>'
    elif ph > 7.5:
        cielo, suelo, pasto1, pasto2, borde, fondo = "#F1F5F9", "#64748B", "#A3E635", "#BEF264", "#475569", "#F8FAFC"
        icono, titulo = "🧪 SUELO ALCALINO (PEACHÍMETRO pH > 7.5)", "Bloqueo de Hierro y Micronutrientes"
        explicacion = "El pH alto impide que la planta tome hierro y zinc; las hojas nuevas salen pálidas aunque haya humedad."
        accion = "Acción práctica: Incorporar compost, humus o fertilizantes de reacción ácida."
        extra = '<rect x="170" y="142" width="80" height="32" rx="8" fill="#475569"/><text x="210" y="163" font-size="12" text-anchor="middle" fill="#FFF" font-weight="bold">🔒 Fe / Zn BLOQUEADO</text>'
    elif hs < 35.0:
        cielo, suelo, pasto1, pasto2, borde, fondo = "#FFEDD5", "#9A3412", "#D97706", "#B45309", "#C2410C", "#FFF7ED"
        icono, titulo = "🏜️ POTRERO SEDIENTO Y AGRIETADO (HUMEDAD < 35%)", "Déficit Hídrico Crítico"
        explicacion = "La tierra perdió su reserva de agua. La planta cierra sus poros para no morir y detiene por completo la producción de hoja."
        accion = "Acción práctica: Programar riego urgente y dejar cobertura vegetal (mulch) para frenar evaporación."
        extra = '<path d="M90 130 L105 155 L95 175 M250 130 L238 158 L248 178" stroke="#451A03" stroke-width="3" fill="none"/><text x="210" y="48" font-size="14" text-anchor="middle" fill="#9A3412" font-weight="bold">☀️ SUELO SECO • CRECIMIENTO DETENIDO</text>'
    elif hs > 85.0:
        cielo, suelo, pasto1, pasto2, borde, fondo = "#E0F2FE", "#1E3A8A", "#15803D", "#0284C7", "#0369A1", "#F0F9FF"
        icono, titulo = "🌊 SUELO ENCHARCADO SIN OXÍGENO (HUMEDAD > 85%)", "Asfixia Radicular y Riesgo de Hongos"
        explicacion = "El exceso de agua desplazó el aire del suelo. Las raíces se ahogan, dejan de absorber nutrientes y aparecen pudriciones."
        accion = "Acción práctica: Revisar zanjas de drenaje, evitar pisoteo de ganado y suspender aportes de agua."
        extra = '<rect x="0" y="122" width="420" height="14" fill="#38BDF8" opacity="0.75"/><text x="210" y="48" font-size="14" text-anchor="middle" fill="#0369A1" font-weight="bold">💧 RAÍZ SIN OXÍGENO</text>'
    else:
        cielo, suelo, pasto1, pasto2, borde, fondo = "#DCFCE7", "#5C4033", "#16A34A", "#22C55E", "#15803D", "#F0FDF4"
        icono, titulo = "🌿 LOTE VERDE VIGOROSO (KITS AIRE Y SUELO EN EQUILIBRIO)", "Condiciones Óptimas de Producción"
        explicacion = "La raíz tiene agua, oxígeno y pH abierto para comer todo el abono, mientras el aire mantiene el cultivo transpirando sin estrés."
        accion = "Acción práctica: Mantener plan de manejo actual y registrar muestra como referencia de finca."
        extra = '<circle cx="365" cy="36" r="18" fill="#FACC15"/><text x="210" y="162" font-size="13" text-anchor="middle" fill="#DCFCE7" font-weight="bold">✅ ABSORCIÓN ACTIVA DE NUTRIENTES</text>'

    svg = (
        f'<svg viewBox="0 0 420 185" style="width:100%; height:195px; border-radius:12px; border:2px solid {borde};">'
        f'<rect width="420" height="130" fill="{cielo}"/>'
        f'<rect y="130" width="420" height="55" fill="{suelo}"/>'
        f'<path d="M25 130 Q35 72 45 130 M50 130 Q62 65 72 130 M85 130 Q95 78 105 130 M120 130 Q132 62 145 130 M160 130 Q172 74 185 130 M205 130 Q218 60 230 130 M250 130 Q262 72 275 130 M295 130 Q308 64 320 130 M340 130 Q352 75 365 130 M380 130 Q392 68 402 130" stroke="{pasto1}" stroke-width="7" fill="none" stroke-linecap="round"/>'
        f'<path d="M38 130 Q48 84 58 130 M75 130 Q86 80 96 130 M142 130 Q152 82 162 130 M228 130 Q238 78 248 130 M318 130 Q328 84 338 130" stroke="{pasto2}" stroke-width="5" fill="none" stroke-linecap="round"/>'
        f'{extra}</svg>'
    )
    return borde, fondo, icono, titulo, explicacion, accion, svg


if "perfil" not in st.session_state:
    st.session_state.perfil = None
if "modo_taller" not in st.session_state:
    st.session_state.modo_taller = False
if "muestras_taller" not in st.session_state:
    st.session_state.muestras_taller = []

if not st.session_state.perfil:
    _, c2, _ = st.columns([1, 1.35, 1])
    with c2:
        st.write("<br>", unsafe_allow_html=True)
        st.markdown(
            '<div style="background:rgba(255,255,255,0.97); border-radius:16px; padding:22px 24px 18px 24px; border:1px solid #CBD5E1; border-top:6px solid #1E7E48; text-align:center; margin-bottom:10px; box-shadow:0 8px 24px rgba(15,41,30,0.08);">'
            '<span style="background:#DCFCE7; color:#166534; padding:4px 14px; border-radius:20px; font-weight:700; font-size:0.75rem;">🌱 ESTRATEGIA AGRO PULSO • KITS AIRE & SUELO</span>'
            '<h2 style="color:#0F291E; font-weight:800; font-size:1.55rem; margin:10px 0 4px 0;">Red UDVTA Cundinamarca</h2>'
            '<p style="color:#475569; font-size:0.88rem; margin:0 0 8px 0;">Unidades Demostrativas y de Validación Tecnológica Agropecuaria</p>'
            '<span style="background:#0F291E; color:#FDE047; padding:3px 12px; border-radius:12px; font-size:0.72rem; font-weight:700;">By REYXA</span></div>',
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
    st.markdown(f"<div style='background:rgba(255,255,255,0.09); border-left:3px solid #EAB308; padding:10px; border-radius:8px; font-size:0.79rem; margin-top:6px;'><b>Nodo:</b> {cod_est}<br><b>Kits:</b> {kits_activos}<br><b>Altitud:</b> {fila.get('altitud_msnm')} msnm</div><hr>", unsafe_allow_html=True)

    if rol == "ADMIN":
        for cl, et in [("Monitor UDVTA", "📡 Monitor Kits Aire y Suelo"), ("Laboratorios y Decisiones", "🧪 Laboratorios y Decisiones"), ("Ficha Municipal Offline", "📥 Ficha Municipal Offline"), ("Mapa Red UDVTA", "🗺️ Mapa Red UDVTA"), ("Histórico Agroclimático", "📈 Histórico Agroclimático")]:
            if st.button(f"{'▸ ' if st.session_state.menu == cl else ''}{et}", use_container_width=True):
                st.session_state.menu = cl
                st.session_state.modo_taller = False
                st.rerun()
        st.markdown("<hr>", unsafe_allow_html=True)

    auto_ref = st.checkbox("🔄 Telemetría en vivo (8s)", value=False)
    if st.button("🚪 Cerrar Sesión", use_container_width=True):
        st.session_state.perfil = None
        st.session_state.modo_taller = False
        st.rerun()

# --- CABECERA PRINCIPAL CON ACCESO DIRECTO AL MODO TALLER EN VIVO ---
col_head, col_btn_taller = st.columns([3.3, 1.1])
titulo_sup = "🎓 Taller Demostrativo en Finca" if st.session_state.modo_taller else (f"{finca_nom} — {muni_sel}" if rol == "FINCA" else f"{st.session_state.menu} — {muni_sel}")
with col_head:
    st.markdown(
        f'<div style="background:rgba(255,255,255,0.97); border:1px solid #CBD5E1; border-left:6px solid #1E7E48; border-radius:14px; padding:14px 20px; margin-bottom:14px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">'
        f'<div><span style="background:#DCFCE7; color:#166534; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px;">🌱🌤️ {kits_activos.upper()}</span>'
        f'<span style="background:#FEF9C3; color:#854D0E; font-weight:700; font-size:0.72rem; padding:3px 10px; border-radius:20px; margin-left:6px;">{cod_est} • {prov_sel.upper()}</span>'
        f'<h2 style="color:#0F291E; font-weight:800; font-size:1.38rem; margin:6px 0 2px 0;">{titulo_sup}</h2>'
        f'<p style="color:#475569; font-size:0.82rem; margin:0;"><b>Cultivo:</b> {fila.get("cultivo_piloto")} &nbsp;|&nbsp; <b>By REYXA</b></p></div></div>',
        unsafe_allow_html=True,
    )
with col_btn_taller:
    st.write("")
    etiqueta_taller = "📊 Volver a Vista Técnica" if st.session_state.modo_taller else "🎓 Modo Taller en Vivo"
    if st.button(etiqueta_taller, use_container_width=True):
        st.session_state.modo_taller = not st.session_state.modo_taller
        st.rerun()

# --- LECTURA DE SENSORES (COMÚN PARA MODO TALLER Y MONITOR) ---
df = leer_tabla("lecturas_sensores", 100, cod_est)
ts_act, hs_act, ph_act, tds_act = 17.5, 58.0, 6.4, 490.0
ta_act, ha_act, lux_act = 18.2, 64.0, 14500.0
if not df.empty:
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

# ==============================================================================
# VISTA DIDÁCTICA: MODO TALLER EN VIVO (PARA PROYECTAR EN LA FINCA)
# ==============================================================================
if st.session_state.modo_taller:
    st.markdown(
        '<div style="background:rgba(15,41,30,0.95); color:#ECFDF5; border-radius:12px; padding:12px 18px; margin-bottom:14px; display:flex; justify-content:space-around; flex-wrap:wrap; gap:10px; font-size:0.82rem;">'
        '<span><b style="color:#FDE047;">1. CONOCE LOS KITS:</b> Aire (hoja) y Suelo (raíz)</span>'
        '<span><b style="color:#FDE047;">2. PRUEBA TESTIGO:</b> Agua limpia vs. ácida vs. salina</span>'
        '<span><b style="color:#FDE047;">3. TU MUESTRA EN VIVO:</b> Diagnóstico de tu tierra</span>'
        '<span><b style="color:#FDE047;">4. ACCIÓN EN FINCA:</b> Decisión agronómica</span></div>',
        unsafe_allow_html=True,
    )

    usar_sim_taller = st.toggle("🎛️ Activar Simulador de Escenarios en Vivo (para demostración sin esperar clima)", value=False)
    if usar_sim_taller:
        b1, b2, b3, b4, b5, b6 = st.columns(6)
        if b1.button("🌿 Lote Óptimo", use_container_width=True):
            st.session_state.sim_vals = (6.5, 480, 62.0, 18.5)
        if b2.button("🔒 Suelo Ácido", use_container_width=True):
            st.session_state.sim_vals = (4.6, 520, 58.0, 17.5)
        if b3.button("🔥 Exceso Sales", use_container_width=True):
            st.session_state.sim_vals = (6.3, 1480, 52.0, 19.0)
        if b4.button("🏜️ Sequía", use_container_width=True):
            st.session_state.sim_vals = (6.4, 610, 24.0, 22.0)
        if b5.button("🌊 Encharcado", use_container_width=True):
            st.session_state.sim_vals = (6.1, 410, 91.0, 15.0)
        if b6.button("❄️ Helada", use_container_width=True):
            st.session_state.sim_vals = (6.4, 490, 65.0, 2.5)

        def_ph, def_tds, def_hs, def_ta = st.session_state.get("sim_vals", (ph_act, int(tds_act), hs_act, ta_act))
        sc1, sc2, sc3, sc4 = st.columns(4)
        ph_act = sc1.slider("🧪 Peachímetro (pH)", 3.5, 9.0, float(def_ph), 0.1)
        tds_act = float(sc2.slider("⚡ Sales / Abono (TDS ppm)", 50, 2000, int(def_tds), 25))
        hs_act = sc3.slider("💧 Humedad Suelo (%)", 10.0, 100.0, float(def_hs), 1.0)
        ta_act = sc4.slider("🌡️ Temp. Aire (°C)", 0.0, 35.0, float(def_ta), 0.5)

    vpd = vpd_kpa(ta_act, ha_act)
    borde, fondo, icono_esc, tit_esc, exp_esc, acc_esc, svg_potrero = escenario_taller_svg(ta_act, hs_act, ph_act, tds_act)

    col_svg, col_diag = st.columns([1.25, 1.55])
    with col_svg:
        st.markdown(svg_potrero, unsafe_allow_html=True)
    with col_diag:
        st.markdown(
            f'<div style="background:{fondo}; border:1px solid {borde}55; border-left:7px solid {borde}; border-radius:14px; padding:18px 20px; height:195px; display:flex; flex-direction:column; justify-content:center;">'
            f'<div style="color:{borde}; font-weight:800; font-size:0.82rem; letter-spacing:0.4px;">{icono_esc}</div>'
            f'<h3 style="color:#0F291E; font-weight:800; font-size:1.35rem; margin:4px 0 8px 0;">{tit_esc}</h3>'
            f'<p style="color:#1E293B; font-size:0.92rem; margin:0 0 8px 0; line-height:1.4;">{exp_esc}</p>'
            f'<div style="background:rgba(255,255,255,0.85); padding:6px 10px; border-radius:8px; color:#0F291E; font-size:0.84rem; font-weight:700;">👉 {acc_esc}</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("🧪 Peachímetro (pH)", f"{ph_act:.2f}", delta="Ácido" if ph_act < 5.5 else ("Alcalino" if ph_act > 7.5 else "Óptimo"))
    k2.metric("⚡ Sales (TDS)", f"{tds_act:.0f} ppm", delta="Alto" if tds_act > 1200 else "Normal")
    k3.metric("💧 Humedad Suelo", f"{hs_act:.1f} %", delta="Seco" if hs_act < 35 else ("Saturado" if hs_act > 85 else "Óptima"))
    k4.metric("🌡️ Temp. Aire", f"{ta_act:.1f} °C", delta="Helada" if ta_act <= 4 else "Estable")
    k5.metric("📉 VPD Aire", f"{vpd} kPa", delta="0.4–1.2 ideal")

    st.markdown("---")
    st.markdown("#### 🆚 Comparador en Vivo: Muestras de los Productores Asistentes")
    cc1, cc2, cc3 = st.columns([2.2, 1.1, 0.8])
    nom_muestra = cc1.text_input("Nombre del Productor / Lote (ej. Don Carlos - Potrero Norte)", value="", placeholder="Escribe el nombre antes de capturar la lectura...")
    if cc2.button("📸 Capturar Muestra Actual", use_container_width=True):
        etiqueta_m = nom_muestra.strip() or f"Muestra #{len(st.session_state.muestras_taller) + 1}"
        st.session_state.muestras_taller.append({
            "Productor / Lote": etiqueta_m,
            "Diagnóstico": tit_esc,
            "pH": round(ph_act, 2),
            "TDS (ppm)": int(tds_act),
            "Hum. Suelo (%)": round(hs_act, 1),
            "Temp. Aire (°C)": round(ta_act, 1),
            "VPD (kPa)": vpd,
        })
        st.rerun()
    if cc3.button("🗑️ Limpiar", use_container_width=True):
        st.session_state.muestras_taller = []
        st.rerun()

    if st.session_state.muestras_taller:
        ultimas = st.session_state.muestras_taller[-4:]
        cols_m = st.columns(len(ultimas))
        for idx, m in enumerate(ultimas):
            with cols_m[idx]:
                st.markdown(
                    f'<div style="background:rgba(255,255,255,0.97); border:1px solid #CBD5E1; border-top:4px solid #1E7E48; border-radius:12px; padding:12px 14px;">'
                    f'<b style="color:#0F291E; font-size:0.95rem;">{m["Productor / Lote"]}</b><br>'
                    f'<span style="color:#15803D; font-size:0.78rem; font-weight:700;">{m["Diagnóstico"]}</span><hr style="margin:6px 0;">'
                    f'<span style="font-size:0.82rem; color:#334155;">🧪 <b>pH:</b> {m["pH"]} &nbsp;|&nbsp; ⚡ <b>TDS:</b> {m["TDS (ppm)"]} ppm<br>'
                    f'💧 <b>Hum:</b> {m["Hum. Suelo (%)"]}% &nbsp;|&nbsp; 🌡️ <b>Aire:</b> {m["Temp. Aire (°C)"]}°C</span></div>',
                    unsafe_allow_html=True,
                )
        st.write("")
        df_muestras = pd.DataFrame(st.session_state.muestras_taller)
        st.dataframe(df_muestras, use_container_width=True, hide_index=True)
        st.download_button("📥 Descargar Tabla Comparativa del Taller (.csv)", df_muestras.to_csv(index=False), f"Taller_Muestras_{cod_est}_{date.today()}.csv", "text/csv")
    else:
        st.info("💡 Sumerge las sondas en la muestra de un productor y presiona **📸 Capturar Muestra Actual** para ir armando la tabla comparativa frente al grupo.")

# ==============================================================================
# VISTA TÉCNICA ESTÁNDAR (MONITOREO KITS AIRE Y SUELO + MÓDULOS)
# ==============================================================================
elif rol == "FINCA" or st.session_state.menu == "Monitor UDVTA":
    if df.empty:
        st.info(f"📡 **Estación {cod_est} ({muni_sel}) lista para vinculación en campo.** Mostrando valores de referencia para **{kits_activos}**.")

    vpd = vpd_kpa(ta_act, ha_act)
    cb, cf, ts_sem, tx_sem = semaforo(ta_act, hs_act, ph_act, vpd, fila.get("cultivo_piloto", "el cultivo"))
    st.markdown(f'<div style="background:{cf}; border:1px solid {cb}33; border-left:6px solid {cb}; padding:14px 18px; border-radius:12px; margin-bottom:16px;"><b style="color:{cb};">{ts_sem}</b><br><span style="color:#1E293B; font-size:0.92rem;">{tx_sem}</span></div>', unsafe_allow_html=True)

    if "Suelo" in kits_activos:
        st.markdown('<div style="background:rgba(255,255,255,0.96); border-left:5px solid #1E7E48; padding:8px 14px; border-radius:8px; margin-bottom:10px; display:flex; justify-content:space-between;"><b style="color:#0F291E;">🌱 KIT SUELO — Variables Edáficas (Sonda RS485)</b><span style="background:#DCFCE7; color:#166534; font-size:0.72rem; font-weight:700; padding:2px 10px; border-radius:12px;">INSTALADO</span></div>', unsafe_allow_html=True)
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("🌡️ Temp. Suelo", f"{ts_act:.1f} °C")
        s2.metric("💧 Humedad Suelo", f"{hs_act:.1f} %")
        s3.metric("🧪 pH Suelo", f"{ph_act:.2f}")
        s4.metric("⚡ Conductividad (TDS)", f"{tds_act:.0f} ppm")
        st.write("")

    if "Aire" in kits_activos:
        st.markdown('<div style="background:rgba(255,255,255,0.96); border-left:5px solid #0284C7; padding:8px 14px; border-radius:8px; margin-bottom:10px; display:flex; justify-content:space-between;"><b style="color:#0F291E;">🌤️ KIT AIRE — Microclima y Atmósfera</b><span style="background:#E0F2FE; color:#0369A1; font-size:0.72rem; font-weight:700; padding:2px 10px; border-radius:12px;">INSTALADO</span></div>', unsafe_allow_html=True)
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
        rep_txt = f"INFORME AGRO PULSO (By REYXA)\nEstacion: {cod_est} ({muni_sel}) | Fecha: {datetime.now():%Y-%m-%d %H:%M}\nSUELO: {ts_act:.1f}C, {hs_act:.1f}%, pH {ph_act:.2f}, TDS {tds_act:.0f}ppm\nAIRE: {ta_act:.1f}C, {ha_act:.1f}%, VPD {vpd}kPa, {lux_act:.0f}lux\n{ts_sem}: {tx_sem}\n"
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
