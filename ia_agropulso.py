from collections import deque
import math
import time
import numpy as np
import pandas as pd
import requests
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

# Catálogo geográfico y altitudinal de las 15 UDVTA en Cundinamarca
ESTACIONES_INFO = {
    "UDVTA-FAC-01": {"municipio": "Facatativá", "altitud": 2586, "lat": 4.8143, "lon": -74.3547},
    "UDVTA-MOS-02": {"municipio": "Mosquera",   "altitud": 2516, "lat": 4.7059, "lon": -74.2302},
    "UDVTA-MAD-03": {"municipio": "Madrid",     "altitud": 2554, "lat": 4.7324, "lon": -74.2642},
    "UDVTA-FUN-04": {"municipio": "Funza",      "altitud": 2548, "lat": 4.7164, "lon": -74.2119},
    "UDVTA-TEN-05": {"municipio": "Tenjo",      "altitud": 2587, "lat": 4.8717, "lon": -74.1436},
    "UDVTA-ZIP-06": {"municipio": "Zipaquirá",  "altitud": 2650, "lat": 5.0221, "lon": -74.0048},
    "UDVTA-CHI-07": {"municipio": "Chía",       "altitud": 2564, "lat": 4.8616, "lon": -74.0325},
    "UDVTA-FUS-08": {"municipio": "Fusagasugá", "altitud": 1728, "lat": 4.3365, "lon": -74.3638},
    "UDVTA-SIL-09": {"municipio": "Silvania",   "altitud": 1470, "lat": 4.4033, "lon": -74.3881},
    "UDVTA-CAQ-10": {"municipio": "Cáqueza",    "altitud": 1746, "lat": 4.4058, "lon": -73.9486},
    "UDVTA-CHP-11": {"municipio": "Chipaque",   "altitud": 2400, "lat": 4.4425, "lon": -74.0453},
    "UDVTA-UBA-12": {"municipio": "Ubaté",      "altitud": 2556, "lat": 5.3094, "lon": -73.8144},
    "UDVTA-VIL-13": {"municipio": "Villeta",    "altitud": 850,  "lat": 5.0124, "lon": -74.4731},
    "UDVTA-LMV-14": {"municipio": "La Mesa",    "altitud": 1200, "lat": 4.6331, "lon": -74.4628},
    "UDVTA-CHO-15": {"municipio": "Chocontá",   "altitud": 2689, "lat": 5.1456, "lon": -73.6853},
}

# Memoria deslizante por estación (últimas 12 lecturas) y caché meteorológica (15 min)
historial_estaciones = {}
_cache_clima = {}
TTL_CLIMA_SEGUNDOS = 900


def consultar_clima_estacion(estacion_codigo: str) -> float:
    """
    Consulta la precipitación acumulada esperada en las próximas 6 horas (mm)
    usando Open-Meteo con las coordenadas exactas de la estación UDVTA.
    """
    ahora = time.time()
    if estacion_codigo in _cache_clima:
        registro_cache = _cache_clima[estacion_codigo]
        if (ahora - registro_cache["timestamp"]) < TTL_CLIMA_SEGUNDOS:
            return registro_cache["lluvia_mm"]

    info = ESTACIONES_INFO.get(estacion_codigo, {"lat": 4.70, "lon": -74.23})
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={info['lat']}&longitude={info['lon']}"
        f"&hourly=precipitation&timezone=auto&forecast_days=1"
    )
    try:
        respuesta = requests.get(url, timeout=4)
        datos = respuesta.json()
        precipitacion_6h = datos["hourly"]["precipitation"][:6]
        lluvia_total = round(float(sum(precipitacion_6h)), 2)
        _cache_clima[estacion_codigo] = {"timestamp": ahora, "lluvia_mm": lluvia_total}
        return lluvia_total
    except Exception:
        return 0.0


def calcular_vpd(temp_c: float, hum_rel: float) -> float:
    """Calcula el Déficit de Presión de Vapor (kPa) mediante la ecuación de Tetens."""
    es = 0.6108 * math.exp((17.27 * temp_c) / (temp_c + 237.3))
    ea = es * (max(0.0, min(100.0, hum_rel)) / 100.0)
    return round(max(0.0, es - ea), 2)


def _construir_modelo_agroclimatico():
    """
    Clasificador Random Forest entrenado sobre perfiles edafoclimáticos de Cundinamarca.
    Clases:
      0 -> OPTIMO
      1 -> DEFICIT_HIDRICO
      2 -> ALERTA_HELADA
      3 -> ALERTA_AGRONOMICA (riesgo fúngico por VPD bajo o desbalance pH/TDS)
    """
    rng = np.random.default_rng(42)
    X_filas, y_clases = [], []

    for _ in range(250):
        t = rng.uniform(10.0, 26.0)
        h = rng.uniform(42.0, 75.0)
        ph = rng.uniform(5.8, 6.8)
        tds = rng.uniform(350.0, 750.0)
        X_filas.append([t, h, ph, tds, calcular_vpd(t, h), rng.choice([850, 1470, 1750, 2550, 2650])])
        y_clases.append(0)

    for _ in range(200):
        t = rng.uniform(16.0, 31.0)
        h = rng.uniform(18.0, 35.5)
        ph = rng.uniform(5.7, 7.0)
        tds = rng.uniform(400.0, 900.0)
        X_filas.append([t, h, ph, tds, calcular_vpd(t, h), rng.choice([850, 1200, 1728, 2516, 2586])])
        y_clases.append(1)

    for _ in range(180):
        t = rng.uniform(-1.5, 4.5)
        h = rng.uniform(65.0, 96.0)
        ph = rng.uniform(5.8, 6.8)
        tds = rng.uniform(350.0, 700.0)
        X_filas.append([t, h, ph, tds, calcular_vpd(t, h), rng.choice([2400, 2548, 2586, 2650, 2689])])
        y_clases.append(2)

    for _ in range(180):
        if rng.random() < 0.5:
            t, h = rng.uniform(12.0, 22.0), rng.uniform(84.0, 98.0)
            ph, tds = rng.uniform(5.8, 6.8), rng.uniform(400.0, 750.0)
        else:
            t, h = rng.uniform(13.0, 24.0), rng.uniform(45.0, 75.0)
            ph = rng.choice([rng.uniform(4.5, 5.4), rng.uniform(7.3, 8.5)])
            tds = rng.uniform(950.0, 1500.0)
        X_filas.append([t, h, ph, tds, calcular_vpd(t, h), rng.choice([850, 1728, 2550, 2650])])
        y_clases.append(3)

    X = np.array(X_filas, dtype=float)
    y = np.array(y_clases, dtype=int)

    scaler = StandardScaler()
    modelo = RandomForestClassifier(n_estimators=120, max_depth=8, random_state=42)
    modelo.fit(scaler.fit_transform(X), y)
    return scaler, modelo


SCALER_IA, MODELO_IA = _construir_modelo_agroclimatico()


def evaluar_estacion_ia(
    estacion_codigo: str,
    temp_c: float,
    hum_rel: float,
    ph: float = 6.5,
    tds: float = 500.0,
    usar_clima_externo: bool = True,
) -> dict:
    """
    Combina inferencia Random Forest, física atmosférica (VPD), pendiente térmica
    y pronóstico de precipitación Open-Meteo por estación UDVTA.
    """
    info = ESTACIONES_INFO.get(estacion_codigo, {"municipio": estacion_codigo, "altitud": 2550})
    altitud = info["altitud"]
    vpd = calcular_vpd(temp_c, hum_rel)

    if estacion_codigo not in historial_estaciones:
        historial_estaciones[estacion_codigo] = deque(maxlen=12)
    cola = historial_estaciones[estacion_codigo]
    cola.append({"temp": temp_c, "hum": hum_rel})

    pendiente_temp = round(cola[-1]["temp"] - cola[0]["temp"], 2) if len(cola) >= 3 else 0.0

    vector = np.array([[temp_c, hum_rel, ph, tds, vpd, altitud]], dtype=float)
    vector_norm = SCALER_IA.transform(vector)
    clase_pred = int(MODELO_IA.predict(vector_norm)[0])
    confianza = round(float(np.max(MODELO_IA.predict_proba(vector_norm)[0])) * 100.0, 1)

    # Prioridad de seguridad agronómica
    if temp_c <= 4.0 or (temp_c <= 6.0 and pendiente_temp <= -2.0 and altitud >= 2300):
        clase_final = 2
    elif hum_rel < 38.0:
        clase_final = 1
    else:
        clase_final = clase_pred

    lluvia_6h = consultar_clima_estacion(estacion_codigo) if usar_clima_externo else 0.0

    # Caso 1: Déficit hídrico con filtro de lluvia inminente (lógica rescatada de ia_modelo.py)
    if clase_final == 1:
        if lluvia_6h > 2.0:
            return {
                "estacion_codigo": estacion_codigo,
                "estado": "LLUVIA_INMINENTE_BLOQUEO",
                "activar_riego": False,
                "duracion_min": 0,
                "vpd_kpa": vpd,
                "lluvia_6h_mm": lluvia_6h,
                "confianza_pct": confianza,
                "mensaje": (
                    f"Suelo seco en {estacion_codigo} ({hum_rel:.1f}%), pero se pronostican "
                    f"{lluvia_6h:.1f} mm de lluvia en 6h. DECISIÓN: Bloquear riego preventivo."
                ),
            }
        return {
            "estacion_codigo": estacion_codigo,
            "estado": "DEFICIT_HIDRICO",
            "activar_riego": True,
            "duracion_min": 30,
            "vpd_kpa": vpd,
            "lluvia_6h_mm": lluvia_6h,
            "confianza_pct": confianza,
            "mensaje": (
                f"Déficit hídrico en {estacion_codigo} (Hum: {hum_rel:.1f}%, VPD: {vpd} kPa, "
                f"Lluvia 6h: {lluvia_6h:.1f} mm). DECISIÓN: Activar pulso de riego (30 min)."
            ),
        }

    # Caso 2: Alerta temprana de helada
    if clase_final == 2:
        return {
            "estacion_codigo": estacion_codigo,
            "estado": "ALERTA_HELADA",
            "activar_riego": True,
            "duracion_min": 15,
            "vpd_kpa": vpd,
            "lluvia_6h_mm": lluvia_6h,
            "confianza_pct": confianza,
            "mensaje": (
                f"Alerta de helada en {estacion_codigo} ({temp_c:.1f} °C, ΔT: {pendiente_temp:+.1f} °C). "
                "DECISIÓN: Activar microaspersión antihelada preventiva (15 min)."
            ),
        }

    # Caso 3: Alerta agronómica (VPD bajo / pH / TDS)
    if clase_final == 3:
        return {
            "estacion_codigo": estacion_codigo,
            "estado": "ALERTA_AGRONOMICA",
            "activar_riego": False,
            "duracion_min": 0,
            "vpd_kpa": vpd,
            "lluvia_6h_mm": lluvia_6h,
            "confianza_pct": confianza,
            "mensaje": (
                f"Alerta preventiva en {estacion_codigo}: VPD={vpd} kPa, pH={ph:.2f}, TDS={tds:.0f} ppm. "
                "Revisar ventilación/drenaje o solución nutritiva."
            ),
        }

    return {
        "estacion_codigo": estacion_codigo,
        "estado": "OPTIMO",
        "activar_riego": False,
        "duracion_min": 0,
        "vpd_kpa": vpd,
        "lluvia_6h_mm": lluvia_6h,
        "confianza_pct": confianza,
        "mensaje": (
            f"Estación {estacion_codigo} estable (Hum: {hum_rel:.1f}%, VPD: {vpd} kPa, "
            f"Lluvia 6h: {lluvia_6h:.1f} mm). Válvulas cerradas."
        ),
    }


def predecir_y_decidir(estacion_codigo: str = "UDVTA-FAC-01") -> dict:
    """Interfaz compatible con ia_modelo.py leyendo directamente desde Supabase."""
    from config_nube import supabase

    try:
        res = (
            supabase.table("lecturas_sensores")
            .select("*")
            .eq("estacion_codigo", estacion_codigo)
            .order("id", desc=True)
            .limit(10)
            .execute()
        )
        df = pd.DataFrame(res.data)
        if df.empty:
            return {
                "estado": "info",
                "mensaje": f"⚠️ Recopilando telemetría de {estacion_codigo} en Supabase...",
            }

        temp = float(df["temp_suelo"].iloc[0])
        hum = float(df["humedad_aire"].iloc[0])
        ph = float(df["ph"].iloc[0]) if "ph" in df.columns else 6.5
        tds = float(df["tds"].iloc[0]) if "tds" in df.columns else 500.0

        diag = evaluar_estacion_ia(estacion_codigo, temp, hum, ph, tds, usar_clima_externo=True)
        mapa_estado = {
            "OPTIMO": "success",
            "LLUVIA_INMINENTE_BLOQUEO": "warning",
            "ALERTA_AGRONOMICA": "warning",
            "DEFICIT_HIDRICO": "error",
            "ALERTA_HELADA": "error",
        }
        return {"estado": mapa_estado.get(diag["estado"], "info"), "mensaje": diag["mensaje"]}
    except Exception as e:
        return {"estado": "error", "mensaje": f"❌ Error en motor analítico: {e}"}


if __name__ == "__main__":
    print("🧠 Validando motor unificado Agro Pulso (ML + Open-Meteo por UDVTA)...\n")
    for est, t, h, p, tds in [
        ("UDVTA-FAC-01", 14.8, 62.0, 6.2, 540),
        ("UDVTA-MOS-02", 21.5, 31.0, 6.5, 610),
        ("UDVTA-CHO-15", 3.1, 86.0, 5.9, 490),
    ]:
        r = evaluar_estacion_ia(est, t, h, p, tds, usar_clima_externo=True)
        print(f"[{r['estado']}] {r['mensaje']}")
