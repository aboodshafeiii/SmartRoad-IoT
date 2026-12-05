"""
SmartRoad AIoT - Secure MQTT Client
Author: Abd Alkareem Shafie

Reusable MQTT communication layer.
"""

import json
import logging
import ssl
import threading

import paho.mqtt.client as mqtt

from iot.config import load_mqtt_config


logger = logging.getLogger(__name__)


class SmartRoadMQTTClient:

    def __init__(
        self,
        role: str,
        client_id: str,
        subscriptions=None,
        message_handler=None,
        status_topic=None,
    ):
        self.config = load_mqtt_config(role)
        self.client_id = client_id
        self.subscriptions = subscriptions or []
        self.message_handler = message_handler
        self.status_topic = status_topic

        self.connected = threading.Event()
        self.connection_result = threading.Event()
        self.connection_error = None

        self.client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id=client_id,
            protocol=mqtt.MQTTv5,
        )

        self.client.username_pw_set(
            self.config.username,
            self.config.password,
        )

        tls_context = ssl.create_default_context(
            cafile=str(self.config.ca_cert)
        )

        tls_context.minimum_version = ssl.TLSVersion.TLSv1_2

        self.client.tls_set_context(tls_context)

        self.client.reconnect_delay_set(
            min_delay=1,
            max_delay=30,
        )

        self.client.max_queued_messages_set(100)
        self.client.max_inflight_messages_set(20)

        if self.status_topic:
            self.client.will_set(
                self.status_topic,
                payload=json.dumps({
                    "device_id": self.client_id,
                    "status": "offline",
                }),
                qos=1,
                retain=True,
            )

        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        self.client.on_subscribe = self._on_subscribe
        self.client.on_publish = self._on_publish

    def _on_connect(
        self, client, userdata, flags,
        reason_code, properties
    ):
        if reason_code.is_failure:
            self.connection_error = str(reason_code)
            self.connected.clear()
            self.connection_result.set()

            logger.error(
                "Connection rejected: %s", reason_code
            )
            return

        self.connection_error = None
        self.connected.set()

        logger.info(
            "MQTT connected: %s", self.client_id
        )

        for topic in self.subscriptions:
            client.subscribe(topic, qos=1)

        if self.status_topic:
            self.publish_json(
                self.status_topic,
                {
                    "device_id": self.client_id,
                    "status": "online",
                },
                retain=True,
            )

        self.connection_result.set()

    def _on_disconnect(
        self, client, userdata, disconnect_flags,
        reason_code, properties
    ):
        self.connected.clear()

        logger.info(
            "MQTT disconnected: %s", reason_code
        )

    def _on_subscribe(
        self, client, userdata, mid,
        reason_codes, properties
    ):
        for code in reason_codes:
            if code.is_failure:
                logger.error(
                    "Subscription rejected: %s", code
                )
            else:
                logger.info(
                    "Subscription acknowledged: %s", code
                )

    def _on_publish(
        self, client, userdata, mid,
        reason_code, properties
    ):
        if reason_code.is_failure:
            logger.error(
                "Publish rejected: %s", reason_code
            )

    def _on_message(self, client, userdata, message):
        try:
            payload = json.loads(
                message.payload.decode("utf-8")
            )

            if self.message_handler:
                self.message_handler(
                    message.topic,
                    payload,
                )

        except Exception:
            logger.exception(
                "Message processing failed"
            )

    def connect(self, timeout=15):
        self.connection_result.clear()
        self.connection_error = None

        try:
            self.client.connect(
                self.config.host,
                self.config.port,
                self.config.keepalive,
            )

            self.client.loop_start()

            if not self.connection_result.wait(timeout):
                raise TimeoutError(
                    "MQTT connection timed out"
                )

            if self.connection_error:
                raise ConnectionError(
                    self.connection_error
                )

        except Exception:
            self.client.disconnect()
            self.client.loop_stop()
            raise

    def publish_json(
        self,
        topic: str,
        payload: dict,
        qos: int = 1,
        retain: bool = False,
    ):
        if not self.connected.is_set():
            raise ConnectionError(
                "MQTT client is not connected"
            )

        message = json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        )

        result = self.client.publish(
            topic,
            message,
            qos=qos,
            retain=retain,
        )

        if result.rc != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(
                f"MQTT publish error: {result.rc}"
            )

        return result

    def disconnect(self):
        try:
            if self.connected.is_set() and self.status_topic:
                result = self.publish_json(
                    self.status_topic,
                    {
                        "device_id": self.client_id,
                        "status": "offline",
                    },
                    retain=True,
                )

                result.wait_for_publish(timeout=5)

        finally:
            self.client.disconnect()
            self.client.loop_stop()
            self.connected.clear()