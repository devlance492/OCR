import os
import sys
import cv2

# Add the project root to python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, project_root)

from detectors.yolo_detector import YOLODetector

detector = YOLODetector(
    model_path=os.path.join(project_root, "models", "yolo_best.pt")
)

# CHANGE THIS TO TEST DIFFERENT BENGALI PAGES
image_path = os.path.join(project_root, "data", "test", "images", "101.jpg")

img = cv2.imread(image_path)

detections = detector.predict(image_path)

print("Total detections:", len(detections))

for det in detections:
    x1, y1, x2, y2 = det["bbox"]

    conf = det["confidence"]

    cv2.rectangle(
        img,
        (x1, y1),
        (x2, y2),
        (0, 255, 0),
        2
    )

    cv2.putText(
        img,
        f"{conf:.2f}",
        (x1, max(20, y1 - 5)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.4,
        (0, 0, 255),
        1
    )

output_dir = os.path.join(project_root, "visualization", "output")
os.makedirs(output_dir, exist_ok=True)

save_path = os.path.join(output_dir, "bengali_detection.jpg")

cv2.imwrite(save_path, img)

print("Saved:", save_path)
