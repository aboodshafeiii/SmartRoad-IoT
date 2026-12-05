from pathlib import Path
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]

def main():
    model = YOLO(str(ROOT / "models/best.pt"))
    print("Model classes:", model.names)
    assert model.names == {0: "car", 1: "motorcycle", 2: "truck"}, "Unexpected model classes"
    result = model.predict(str(ROOT / "samples/traffic.jpg"), imgsz=640, conf=0.25, verbose=False)[0]
    output = ROOT / "data/model_check.jpg"
    output.parent.mkdir(exist_ok=True)
    result.save(filename=str(output))
    print("Detections:", len(result.boxes))
    print("Output:", output)

if __name__ == "__main__":
    main()
