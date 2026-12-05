"""
SmartRoad AIoT - Video Processing Pipeline
Author: Abd Alkareem Shafie

Dual-model traffic analysis with optional secure
MQTT telemetry publishing.
"""

import argparse
import json
import logging
import math
import time

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import cv2

from edge.traffic_analyzer import analyze_traffic
from edge.detector import TrafficDetector
from edge.fusion import fuse_detections
from edge.tracker import TrafficTracker
from edge.visualizer import (
    draw_detections,
    draw_summary,
)

from iot.config import CAMERA_ID
from iot.mqtt_client import SmartRoadMQTTClient
from iot.topics import camera_topics


ROOT = Path(__file__).resolve().parents[1]

logger = logging.getLogger(__name__)


def process_video(
    source,
    max_frames=0,
    preview=False,
    mqtt_enabled=False,
    telemetry_interval=1.0,
    web_feed=None,
):

    source = Path(source)
    feed_dir = Path(web_feed) if web_feed else None
    if feed_dir is not None:
        feed_dir.mkdir(parents=True, exist_ok=True)

    if not source.is_file():
        raise FileNotFoundError(source)

    if max_frames < 0:
        raise ValueError("Invalid frame limit")

    if (
        not math.isfinite(telemetry_interval)
        or telemetry_interval <= 0
    ):
        raise ValueError("Invalid telemetry interval")

    detector = TrafficDetector()
    tracker = TrafficTracker()

    output_dir = ROOT / "data" / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = (
        output_dir / f"{source.stem}_tracked.mp4"
    )

    cap = cv2.VideoCapture(str(source))

    writer = None
    mqtt_client = None

    frame_count = 0
    telemetry_count = 0
    queued_count = 0
    skipped_count = 0

    vehicle_ids = set()
    human_ids = set()

    session_id = uuid4().hex

    topics = camera_topics(CAMERA_ID)

    try:

        if not cap.isOpened():
            raise RuntimeError("Cannot open video")

        fps = cap.get(cv2.CAP_PROP_FPS)

        if not math.isfinite(fps) or fps <= 0:
            raise RuntimeError("Invalid video FPS")

        ok, frame = cap.read()

        if not ok:
            raise RuntimeError("Cannot read first frame")

        height, width = frame.shape[:2]

        writer = cv2.VideoWriter(
            str(output_path),
            cv2.VideoWriter_fourcc(*"mp4v"),
            fps,
            (width, height),
        )

        if not writer.isOpened():
            raise RuntimeError("Cannot create output video")

        telemetry_frames = max(
            1,
            round(fps * telemetry_interval),
        )

        if mqtt_enabled:

            mqtt_client = SmartRoadMQTTClient(
                role="camera",
                client_id=f"smartroad-{CAMERA_ID}",
                status_topic=topics["status"],
            )

            mqtt_client.connect()

            print("MQTT connection: ACTIVE")

        start_time = time.perf_counter()

        print("\nSMARTROAD AIoT")
        print("-" * 40)

        print(f"Source: {source.name}")
        print(f"Resolution: {width}x{height}")
        print(f"Source FPS: {fps:.2f}")
        print(f"Camera ID: {CAMERA_ID}")
        print(f"Session ID: {session_id}")

        print(
            f"Mode: "
            f"{'IoT Connected' if mqtt_enabled else 'Local'}"
        )

        print(
            f"Telemetry interval: "
            f"{telemetry_interval:.2f}s (video time)"
        )

        while ok:

            if feed_dir is not None and (feed_dir / "stop").exists():
                break

            custom, general = detector.detect(frame)

            detections = fuse_detections(
                custom,
                general,
            )

            tracks = tracker.update(
                detections,
                frame,
            )

            vehicles = [
                obj for obj in tracks
                if obj.label != "human"
            ]

            pedestrians = [
                obj for obj in tracks
                if obj.label == "human"
            ]

            vehicle_ids.update(
                obj.track_id for obj in vehicles
            )

            human_ids.update(
                obj.track_id for obj in pedestrians
            )

            annotated = draw_detections(
                frame,
                tracks,
            )

            annotated = draw_summary(
                annotated,
                len(vehicles),
                len(pedestrians),
            )

            writer.write(annotated)

            if feed_dir is not None:
                # Publish only the newest annotated frame locally.
                ok_jpeg, encoded = cv2.imencode(".jpg", annotated)
                if ok_jpeg:
                    temporary = feed_dir / "frame.tmp"
                    temporary.write_bytes(encoded.tobytes())
                    try:
                        temporary.replace(feed_dir / "frame.jpg")
                    except PermissionError:
                        # Windows may briefly lock a file being read.
                        pass

            frame_count += 1

            if frame_count % telemetry_frames == 0:

                telemetry = analyze_traffic(
                    tracks=tracks,
                    camera_id=CAMERA_ID,
                    frame_number=frame_count,
                    video_time_seconds=(
                        frame_count - 1
                    ) / fps,
                )

                telemetry.update({
                    "schema_version": "1.0",
                    "message_id": uuid4().hex,
                    "session_id": session_id,
                    "source_type": "recorded_video",
                    "source": source.name,
                    "timestamp": datetime.now(
                        timezone.utc
                    ).isoformat(),
                })

                telemetry_count += 1

                print(
                    json.dumps(
                        telemetry,
                        indent=2,
                        allow_nan=False,
                    )
                )

                if mqtt_client is not None:

                    try:

                        mqtt_client.publish_json(
                            topic=topics["telemetry"],
                            payload=telemetry,
                            qos=1,
                            retain=False,
                        )

                        queued_count += 1

                        print(
                            "[MQTT] Telemetry queued "
                            f"| Frame: {frame_count}"
                        )

                    except (
                        ConnectionError,
                        RuntimeError,
                    ) as exc:

                        skipped_count += 1

                        logger.warning(
                            "Telemetry skipped: %s",
                            exc,
                        )

            if preview:

                display = annotated

                if height > 800:

                    ratio = 800 / height

                    display = cv2.resize(
                        annotated,
                        (int(width * ratio), 800),
                    )

                cv2.imshow(
                    "SmartRoad AIoT",
                    display,
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

            if max_frames and frame_count >= max_frames:
                break

            ok, frame = cap.read()

        elapsed = time.perf_counter() - start_time

    finally:

        cap.release()

        if writer is not None:
            writer.release()

        if preview:
            cv2.destroyAllWindows()

        if mqtt_client is not None:

            try:
                mqtt_client.disconnect()

            except Exception:
                logger.exception(
                    "MQTT cleanup failed"
                )

    print("\nPROCESSING SUMMARY")
    print("-" * 40)

    print(f"Processed frames: {frame_count}")
    print(f"Unique vehicle IDs: {len(vehicle_ids)}")
    print(f"Unique pedestrian IDs: {len(human_ids)}")
    print(f"Processing time: {elapsed:.2f}s")

    print(
        f"Processing FPS: "
        f"{frame_count / max(elapsed, 0.001):.2f}"
    )

    print(f"Telemetry generated: {telemetry_count}")

    if mqtt_enabled:
        print(f"MQTT messages queued: {queued_count}")
        print(f"MQTT messages skipped: {skipped_count}")

    print(f"Output: {output_path}")


def main():

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(message)s"
        ),
    )

    parser = argparse.ArgumentParser(
        description="SmartRoad AIoT Video Pipeline"
    )

    parser.add_argument(
        "--source",
        required=True,
    )

    parser.add_argument(
        "--max-frames",
        type=int,
        default=0,
    )

    parser.add_argument(
        "--preview",
        action="store_true",
    )

    parser.add_argument(
        "--mqtt",
        action="store_true",
        help="Enable secure MQTT telemetry publishing",
    )

    parser.add_argument(
        "--telemetry-interval",
        type=float,
        default=1.0,
        help="Telemetry interval in video seconds",
    )

    parser.add_argument("--web-feed", default=None)

    args = parser.parse_args()

    process_video(
        source=args.source,
        max_frames=args.max_frames,
        preview=args.preview,
        mqtt_enabled=args.mqtt,
        telemetry_interval=args.telemetry_interval,
        web_feed=args.web_feed,
    )


if __name__ == "__main__":
    main()