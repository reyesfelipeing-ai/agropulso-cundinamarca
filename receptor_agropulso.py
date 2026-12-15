from datetime import datetime
import json
import time
import paho.mqtt.client as mqtt
from config_nube import supabase

# ==========================================
# CONFIGURACIÓN DE HIVEMQ CLOUD (NUBE)
# ==========================================
MQTT_BROKER = "e14d1d760b304e20be109e4686f8d3a4.s1.eu.hivemq.cloud"
MQTT_PUERTO = 8883
MQTT_USUARIO = "admin"
MQTT_PASSWORD = "reyxa2026"

# Comodín '+' recibe telemetría de cualquiera de las 15 UDVTA
TOPIC_SENSORES = "agropulso/cundinamarca/+/sensores"

# Control anti-spam para riego autónomo (mínimo 10 min entre órdenes por estación)
ultimo_riego_auto = {}
COOLDOWN_SEGUNDOS = 600


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("✅ [AGRO PULSO CLOUD] Conectado exitosamente a HiveMQ Cloud.")
        client.subscribe(TOPIC_SENSORES)
        print(f"📡 Escuchando telemetría multi-estación en: {TOPIC_SENSORES}")
    else:
        print(f"❌ [ERROR MQTT] Fallo de conexión. Código: {reason_code}")


def on_message(client, userdata, msg):
    payload_raw = msg.payload.decode("utf-8")
    hora_log = datetime.now().strftime("%H:%M:%S")

    try:
        datos = json.loads(payload_raw)

        # Extraer código de estación desde el JSON o desde el tópico MQTT
        partes_topico = msg.topic.split("/")
        estacion_topico = partes_topico[2] if len(partes_topico) >= 4 else "UDVTA-FAC-01"
        estacion_codigo = datos.get("estacion_codigo") or datos.get("dispositivo") or estacion_topico

        # Normalizar variables de sensores (compatible con ESP32 RS485 y simulador)
        temp_val = float(datos.get("temp_suelo", datos.get("temperatura_ambiente", datos.get("temperatura", 18.0))))
        hum_val = float(datos.get("humedad_aire", datos.get("humedad_suelo", datos.get("humedad", 55.0))))
        ph_val = float(datos.get("ph", 6.5))
        tds_val = float(datos.get("tds", datos.get("tds_ppm", 500.0)))

        # 1. Insertar lectura aislada por estación en Supabase
        registro_nube = {
            "estacion_codigo": estacion_codigo,
            "temp_suelo": round(temp_val, 2),
            "humedad_aire": round(hum_val, 2),
            "ph": round(ph_val, 2),
            "tds": round(tds_val, 2),
        }
        supabase.table("lecturas_sensores").insert(registro_nube).execute()
        print(f"[{hora_log}] 💾 {estacion_codigo} -> Temp: {temp_val}°C | Hum: {hum_val}% | pH: {ph_val} | TDS: {tds_val} ppm")

        # 2. Evaluación agroclimática automática (Déficit hídrico < 35%)
        if hum_val < 35.0:
            ahora = time.time()
            ultimo_envio = ultimo_riego_auto.get(estacion_codigo, 0)

            if (ahora - ultimo_envio) >= COOLDOWN_SEGUNDOS:
                print(f"🚨 [ALERTA HÍDRICA] {estacion_codigo} en {hum_val}%. Activando pulso de riego...")
                topico_control = f"agropulso/cundinamarca/{estacion_codigo}/control"
                orden_mqtt = json.dumps({
                    "estacion_codigo": estacion_codigo,
                    "accion": "ABRIR_RIEGO",
                    "duracion_min": 30,
                    "origen": "IA_AGROPULSO_AUTONOMA",
                })
                client.publish(topico_control, orden_mqtt)

                supabase.table("comandos_riego").insert({
                    "dispositivo": estacion_codigo,
                    "accion": "ABRIR_RIEGO",
                    "duracion_min": 30,
                    "estado": "PENDIENTE",
                    "usuario_solicitante": "IA_AGROPULSO_AUTONOMA",
                }).execute()

                ultimo_riego_auto[estacion_codigo] = ahora

    except Exception as e:
        print(f"⚠️ Error procesando mensaje de {msg.topic}: {e}")


if __name__ == "__main__":
    print("🌱 Iniciando Puente IoT Agro Pulso (HiveMQ Cloud -> Supabase)...")
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="puente_nube_agropulso")
    client.username_pw_set(MQTT_USUARIO, MQTT_PASSWORD)
    client.tls_set()
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(MQTT_BROKER, MQTT_PUERTO, 60)
    client.loop_forever()
