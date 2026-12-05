"""
SmartRoad AIoT - MQTT Integration Tests
Author: Abd Alkareem Shafie

Live cloud communication and authorization tests.
"""

from contextlib import ExitStack
from queue import Queue
from uuid import uuid4

import paho.mqtt.client as mqtt
import pytest

from iot.config import CAMERA_ID, ROAD_NODE_ID
from iot.mqtt_client import SmartRoadMQTTClient
from iot.topics import camera_topics, road_node_topics


CAMERA = camera_topics(CAMERA_ID)
ROAD = road_node_topics(ROAD_NODE_ID)

TIMEOUT = 15

pytestmark = pytest.mark.skipif(
    __import__("os").getenv("RUN_MQTT_TESTS") != "1",
    reason="Live MQTT tests are disabled by default",
)


def create_client(stack, role, handler=None):
    client = SmartRoadMQTTClient(
        role=role,
        client_id=f"test-{role}-{uuid4().hex[:10]}",
        message_handler=handler,
    )

    client.connect()
    stack.callback(client.disconnect)

    return client


def subscribe(client, topic):
    acknowledgments = Queue()

    def on_subscribe(
        mqtt_client, userdata, mid,
        reason_codes, properties
    ):
        acknowledgments.put((mid, reason_codes))

    client.client.on_subscribe = on_subscribe

    result, mid = client.client.subscribe(
        topic,
        qos=1,
    )

    assert result == mqtt.MQTT_ERR_SUCCESS

    received_mid, codes = acknowledgments.get(
        timeout=TIMEOUT
    )

    assert received_mid == mid

    return codes[0]


def publish(client, topic, payload):
    acknowledgments = Queue()

    def on_publish(
        mqtt_client, userdata, mid,
        reason_code, properties
    ):
        acknowledgments.put((mid, reason_code))

    client.client.on_publish = on_publish

    result = client.publish_json(
        topic,
        payload,
        qos=1,
        retain=False,
    )

    received_mid, code = acknowledgments.get(
        timeout=TIMEOUT
    )

    assert received_mid == result.mid

    return code


@pytest.mark.parametrize(
    "role",
    ["camera", "esp32", "backend"],
)
def test_device_connection(role):
    with ExitStack() as stack:
        client = create_client(stack, role)

        assert client.connected.is_set()


@pytest.mark.parametrize(
    "sender,receiver,topic",
    [
        ("camera", "backend", CAMERA["telemetry"]),
        ("camera", "backend", CAMERA["status"]),
        ("esp32", "backend", ROAD["telemetry"]),
        ("esp32", "backend", ROAD["status"]),
        ("esp32", "backend", ROAD["ack"]),
        ("backend", "esp32", ROAD["commands"]),
    ],
)
def test_allowed_communication(
    sender, receiver, topic
):
    received = Queue()

    payload = {
        "type": "integration_test",
        "test_id": uuid4().hex,
    }

    def handler(message_topic, message_payload):
        if (
            message_topic == topic
            and isinstance(message_payload, dict)
            and message_payload.get("test_id")
            == payload["test_id"]
        ):
            received.put(message_payload)

    with ExitStack() as stack:
        subscriber = create_client(
            stack,
            receiver,
            handler,
        )

        code = subscribe(subscriber, topic)

        assert not code.is_failure, str(code)

        publisher = create_client(stack, sender)

        code = publish(
            publisher,
            topic,
            payload,
        )

        assert not code.is_failure, str(code)

        assert received.get(
            timeout=TIMEOUT
        ) == payload


def test_camera_cannot_publish_commands():
    with ExitStack() as stack:
        camera = create_client(stack, "camera")

        code = publish(
            camera,
            ROAD["commands"],
            {
                "type": "authorization_test",
                "test_id": uuid4().hex,
            },
        )

        assert code.is_failure


def test_camera_cannot_subscribe():
    with ExitStack() as stack:
        camera = create_client(stack, "camera")

        code = subscribe(
            camera,
            ROAD["telemetry"],
        )

        assert code.is_failure


def test_esp32_cannot_publish_camera_data():
    with ExitStack() as stack:
        esp32 = create_client(stack, "esp32")

        code = publish(
            esp32,
            CAMERA["telemetry"],
            {"type": "authorization_test"},
        )

        assert code.is_failure


def test_backend_cannot_publish_camera_data():
    with ExitStack() as stack:
        backend = create_client(stack, "backend")

        code = publish(
            backend,
            CAMERA["telemetry"],
            {"type": "authorization_test"},
        )

        assert code.is_failure