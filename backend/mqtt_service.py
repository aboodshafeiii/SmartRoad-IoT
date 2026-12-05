
"""
SmartRoad AIoT - Backend MQTT Service
Author: Abd Alkareem Shafie

Receives, validates, and stores IoT telemetry
and performs centralized risk assessment.
"""

import logging
import time

from iot.mqtt_client import SmartRoadMQTTClient
from iot.topics import camera_topics, road_node_topics

from backend.config import (
    CAMERA_ID,
    ROAD_NODE_ID,
    BACKEND_CLIENT_ID,
)

from backend.database import (
    initialize_database,
    close_database,
)

from backend.repository import (
    save_camera_telemetry,
    save_road_telemetry,
    update_device_status,
    save_command_ack,
)

from backend.risk_engine import process_risk


logger = logging.getLogger(__name__)

CAMERA = camera_topics(CAMERA_ID)
ROAD = road_node_topics(ROAD_NODE_ID)

RISK_CHECK_INTERVAL = 2


def run_risk_assessment():

    try:
        result = process_risk()

        if result["new_event"]:

            logger.info(
                "[RISK] Level: %s | Camera: %s | Road: %s",
                result["risk_level"],
                result["camera_available"],
                result["road_available"],
            )

            logger.info(
                "[RISK] Reasons: %s",
                " | ".join(result["reasons"]),
            )

            logger.info(
                "[RISK] Event stored: %s",
                result["event_id"],
            )

    except Exception:
        logger.exception(
            "Central risk assessment failed"
        )


def handle_message(topic: str, payload: dict):

    try:
        if topic == CAMERA["telemetry"]:

            document_id = save_camera_telemetry(payload)

            logger.info(
                "[CAMERA] Telemetry stored: %s",
                document_id,
            )

        elif topic == ROAD["telemetry"]:

            document_id = save_road_telemetry(payload)

            logger.info(
                "[ROAD] Telemetry stored | Risk: %s | ID: %s",
                payload["analysis"]["risk_level"],
                document_id,
            )

        elif topic in (
            CAMERA["status"],
            ROAD["status"],
        ):

            payload = dict(payload)

            payload["device_id"] = (
                CAMERA_ID
                if topic == CAMERA["status"]
                else ROAD_NODE_ID
            )

            update_device_status(payload)

            logger.info(
                "[STATUS] %s: %s",
                payload["device_id"],
                payload["status"],
            )

        elif topic == ROAD["ack"]:

            document_id = save_command_ack(payload)

            logger.info(
                "[ACK] Command response stored: %s",
                document_id,
            )

        else:
            logger.warning("Unknown topic: %s", topic)

    except Exception:
        logger.exception(
            "Failed to process message from %s",
            topic,
        )


def create_mqtt_service():

    subscriptions = [
        CAMERA["telemetry"],
        CAMERA["status"],
        ROAD["telemetry"],
        ROAD["status"],
        ROAD["ack"],
    ]

    return SmartRoadMQTTClient(
        role="backend",
        client_id=BACKEND_CLIENT_ID,
        subscriptions=subscriptions,
        message_handler=handle_message,
    )


def main():

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    mqtt_service = None

    try:
        initialize_database()

        mqtt_service = create_mqtt_service()
        mqtt_service.connect()

        logger.info("SmartRoad Backend is running")
        logger.info("Listening for incoming telemetry...")
        logger.info("Central Risk Engine activated")

        while True:

            run_risk_assessment()

            time.sleep(RISK_CHECK_INTERVAL)

    except KeyboardInterrupt:
        logger.info("Stopping SmartRoad Backend...")

    finally:
        try:
            if mqtt_service is not None:
                mqtt_service.disconnect()
        finally:
            close_database()


if __name__ == "__main__":
    main()
