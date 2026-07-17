import os
import sys
import cv2

# Add the project root to python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, project_root)

from inference.pipeline import OCRPipeline

pipeline = OCRPipeline()

image_dir = os.path.join(project_root, "data", "train", "images")
image_path = os.path.join(image_dir, os.listdir(image_dir)[0])

results = pipeline.predict(image_path)

img = cv2.imread(image_path)

for r in results:
    x1, y1, x2, y2 = r["bbox"]

    label = r["unicode"]

    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)

    cv2.putText(
        img,
        label,
        (x1, max(20, y1 - 5)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.4,
        (0, 0, 255),
        1
    )

output_dir = os.path.join(project_root, "visualization", "output")
os.makedirs(output_dir, exist_ok=True)

save_path = os.path.join(output_dir, "predictions_overlay.jpg")

cv2.imwrite(save_path, img)

print("Saved:", save_path)