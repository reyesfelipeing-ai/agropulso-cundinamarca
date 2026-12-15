import json
import random
import time
import paho.mqtt.client as mqtt

# ==========================================
# CONFIGURACIÓN DE HIVEMQ CLOUD
# ==========================================
MQTT_BROKER = "e14d1d760b304e20be109e4686f8d3a4.s1.eu.hivemq.cloud"
MQTT_PUERTO = 8883
MQTT_USUARIO = "admin"
MQTT_PASSWORD = "reyxa2026"

# Perfiles climáticos base para las 15 UDVTA de Cundinamarca
ESTACIONES_UDVTA = [
    {"codigo": "UDVTA-FAC-01", "temp_base": 14.5, "hum_base": 62.0, "ph_base": 6.2, "tds_base": 540},
    {"codigo": "UDVTA-MOS-02", "temp_base": 15.2, "hum_base": 58.0, "ph_base": 6.5, "tds_base": 610},
    {"codigo": "UDVTA-MAD-03", "temp_base": 15.0, "hum_base": 60.0, "ph_base": 6.4, "tds_base": 580},
    {"codigo": "UDVTA-FUN-04", "temp_base": 15.4, "hum_base": 56.0, "ph_base": 6.6, "tds_base": 595},
    {"codigo": "UDVTA-TEN-05", "temp_base": 14.2, "hum_base": 64.0, "ph_base": 6.3, "tds_base": 510},
    {"codigo": "UDVTA-ZIP-06", "temp_base": 13.8, "hum_base": 66.0, "ph_base": 5.9, "tds_base": 490},
    {"codigo": "UDVTA-CHI-07", "temp_base": 14.6, "hum_base": 61.0, "ph_base": 6.4, "tds_base": 530},
    {"codigo": "UDVTA-FUS-08", "temp_base": 20.5, "hum_base": 54.0, "ph_base": 6.1, "tds_base": 470},
    {"codigo": "UDVTA-SIL-09", "temp_base": 22.0, "hum_base": 52.0, "ph_base": 6.0, "tds_base": 450},
    {"codigo": "UDVTA-CAQ-10", "temp_base": 19.8, "hum_base": 57.0, "ph_base": 6.3, "tds_base": 485},
    {"codigo": "UDVTA-CHP-11", "temp_base": 15.8, "hum_base": 63.0, "ph_base": 6.1, "tds_base": 505},
    {"codigo": "UDVTA-UBA-12", "temp_base": 14.0, "hum_base": 68.0, "ph_base": 6.2, "tds_base": 520},
    {"codigo": "UDVTA-VIL-13", "temp_base": 26.5, "hum_base": 48.0, "ph_base": 6.4, "tds_base": 440},
    {"codigo": "UDVTA-LMV-14", "temp_base": 24.0, "hum_base": 50.0, "ph_base": 6.2, "tds_base": 460},
    {"codigo": "UDVTA-CHO-15", "temp_base": 13.2, "hum_base": 70.0, "ph_base": 5.8, "tds_base": 480},
]


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("✅ [SIMULADOR UDVTA] Conectado a HiveMQ Cloud.")
    else:
        print(f"❌ Error de conexión: {reason_code}")


if __name__ == "__main__":
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="simulador_15_udvta")
    client.username_pw_set(MQTT_USUARIO, MQTT_PASSWORD)
    client.tls_set()
    client.on_connect = on_connect

    client.connect(MQTT_BROKER, MQTT_PUERTO, 60)
    client.loop_start()

    print("🚀 Enviando telemetría de las 15 estaciones UDVTA... (Ctrl+C para detener)")

    try:
        while True:
            for est in ESTACIONES_UDVTA:
                codigo = est["codigo"]
                topico = f"agropulso/cundinamarca/{codigo}/sensores"

                payload = {
                    "estacion_codigo": codigo,
                    "temp_suelo": round(est["temp_base"] + random.uniform(-0.8, 0.8), 2),
                    "humedad_aire": round(est["hum_base"] + random.uniform(-2.5, 2.5), 2),
                    "ph": round(est["ph_base"] + random.uniform(-0.15, 0.15), 2),
                    "tds": round(est["tds_base"] + random.uniform(-15, 15), 1),
                    "timestamp": int(time.time()),
                }

                client.publish(topico, json.dumps(payload))
                print(f"📤 [{codigo}] -> {payload['temp_suelo']}°C | {payload['humedad_aire']}%")
                time.sleep(0.5)

            print("--- Ronda completa de 15 estaciones enviada. Esperando 10 segundos ---\n")
            time.sleep(10)

    except KeyboardInterrupt:
        print("\nSimulación detenida.")
        client.loop_stop()
        client.disconnect()
