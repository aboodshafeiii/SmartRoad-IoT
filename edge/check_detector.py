
"""
SmartRoad AIoT - Dual-model smoke test.
Author: Abd Alkareem Shafie
Student ID: 12241203
"""

from pathlib import Path

import cv2

from detector import TrafficDetector


ROOT = Path(__file__).resolve().parents[1]


def main():

    image_path = ROOT / "samples" / "traffic.jpg"

    frame = cv2.imread(str(image_path))

    if frame is None:
        raise FileNotFoundError(image_path)

    detector = TrafficDetector()

    custom, general = detector.detect(frame)

    print("\nCUSTOM MODEL")
    print("-" * 40)

    for detection in custom:
        print(
            f"{detection.label}: "
            f"{detection.confidence:.2%}"
        )

    print("\nGENERAL MODEL")
    print("-" * 40)

    for detection in general:
        print(
            f"{detection.label}: "
            f"{detection.confidence:.2%}"
        )

    print("\nDETECTION SUMMARY")
    print("-" * 40)
    print(f"Custom detections: {len(custom)}")
    print(f"General detections: {len(general)}")


if __name__ == "__main__":
    main()
