# Source audit
- Checkpoint SHA256: 3d9eda0d084b353edfdc2a6cec6d47f9ff225a5ffa4a05732a181deb9d021b50
- Identical checkpoint in ADV_Project and Vehicle_Speed_Detection archives.
- Checkpoint metadata: 0 car, 1 motorcycle, 2 truck.
- Dataset archive: 87 train, 8 validation, 4 test images.
- Sample source: palestine_yolo_dataset/test/images/pal_frame_001395_jpg.rf.3ab85cdc0945608fdb47708fcc69e456.jpg
- Older README conflicts with actual class mapping and dataset size.
- Previous showcase hardcodes COCO class IDs; do not reuse those for custom checkpoint.
- Pedestrian detection needs separate model or explicitly marked unavailable.
