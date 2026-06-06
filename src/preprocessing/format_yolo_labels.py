import json
import os
import shutil
from PIL import Image

os.makedirs("yolo_dataset/labels/train", exist_ok=True)
os.makedirs("yolo_dataset/labels/val", exist_ok=True)
os.makedirs("yolo_dataset/images/train", exist_ok=True)
os.makedirs("yolo_dataset/images/val", exist_ok=True)

with open("logs/train_val_split.json") as f:
    split = json.load(f)

def convert(ann_list, split_name):
    for ann_path in ann_list:
        stem = os.path.splitext(os.path.basename(ann_path))[0]
        img_path = f"JU_CMATER/train/images/{stem}.jpg"

        if not os.path.exists(img_path):
            continue

        with Image.open(img_path) as im:
            W, H = im.size

        with open(ann_path, encoding="utf-8") as f:
            data = json.load(f)

        lines = []

        for shape in data["shapes"]:
            pts = shape["points"]

            x1 = pts[0][0]
            y1 = pts[0][1]
            x2 = pts[1][0]
            y2 = pts[1][1]

            xmin = min(x1, x2)
            xmax = max(x1, x2)
            ymin = min(y1, y2)
            ymax = max(y1, y2)

            bw = xmax - xmin
            bh = ymax - ymin
            cx = xmin + bw / 2
            cy = ymin + bh / 2

            cx /= W
            cy /= H
            bw /= W
            bh /= H

            lines.append(f"0 {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")

        with open(f"yolo_dataset/labels/{split_name}/{stem}.txt", "w") as f:
            f.write("\n".join(lines))

        shutil.copy2(
            img_path,
            f"yolo_dataset/images/{split_name}/{stem}.jpg"
        )

convert(split["train"], "train")
convert(split["val"], "val")

with open("yolo_dataset/data.yaml", "w") as f:
    f.write("path: ../yolo_dataset\n")
    f.write("train: images/train\n")
    f.write("val: images/val\n")
    f.write("nc: 1\n")
    f.write('names: ["character"]\n')

print("YOLO dataset ready")