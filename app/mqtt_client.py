import ssl, json, paho.mqtt.client as mqtt
from .config import BROKER_HOST, BROKER_PORT, MQTT_USERNAME, MQTT_PASSWORD, TOPIC_CONTROL

def build_client(on_message_cb=None, client_id="edge-pi"):
    client = mqtt.Client(client_id=client_id, clean_session=True)
    if MQTT_USERNAME:
        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

    client.tls_set(cert_reqs=ssl.CERT_REQUIRED, tls_version=ssl.PROTOCOL_TLS_CLIENT)
    client.tls_insecure_set(False)

    def _on_connect(c, u, f, rc, props=None):
        print(f"[MQTT] Connected rc={rc}")
        c.subscribe(TOPIC_CONTROL, qos=1)

    client.on_connect = _on_connect
    if on_message_cb:
        client.on_message = on_message_cb

    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
    return client

def publish(client, topic, payload: dict, qos=1, retain=False):
    client.publish(topic, json.dumps(payload), qos=qos, retain=retain)
