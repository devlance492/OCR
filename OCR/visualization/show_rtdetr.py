from ultralytics import RTDETR
import cv2
import os

model = RTDETR("models/rtdetr_best.pt")

image_path = "data/train/images/" + os.listdir("data/train/images")[0]

print("Using:", image_path)

results = model(image_path)

img = cv2.imread(image_path)

boxes = results[0].boxes.xyxy.cpu().numpy()

for box in boxes:
    x1, y1, x2, y2 = map(int, box)
    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)

os.makedirs("visualization/output", exist_ok=True)

save_path = "visualization/output/rtdetr_test.jpg"

cv2.imwrite(save_path, img)

print("Saved to:", save_path)