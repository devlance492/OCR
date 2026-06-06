import json
import glob
import os
import cv2
import numpy as np

CROP_SIZE = 96
PAD = 8

ann_paths = glob.glob("JU_CMATER/train/annotations/*.json")

saved = 0
skipped = 0

for ann_path in ann_paths:
    stem = os.path.splitext(os.path.basename(ann_path))[0]
    img_path = f"JU_CMATER/train/images/{stem}.jpg"

    if not os.path.exists(img_path):
        continue

    img = cv2.imread(img_path)

    if img is None:
        continue

    H, W = img.shape[:2]

    with open(ann_path, encoding="utf-8") as f:
        data = json.load(f)

    for i, shape in enumerate(data["shapes"]):
        label = shape["label"]
        pts = shape["points"]

        x1 = int(min(pts[0][0], pts[1][0]))
        y1 = int(min(pts[0][1], pts[1][1]))
        x2 = int(max(pts[0][0], pts[1][0]))
        y2 = int(max(pts[0][1], pts[1][1]))

        x1 = max(0, x1 - PAD)
        y1 = max(0, y1 - PAD)
        x2 = min(W, x2 + PAD)
        y2 = min(H, y2 + PAD)

        patch = img[y1:y2, x1:x2]

        if patch.size == 0:
            skipped += 1
            continue

        side = max(patch.shape[0], patch.shape[1])

        sq = np.ones((side, side, 3), dtype=np.uint8) * 255

        yo = (side - patch.shape[0]) // 2
        xo = (side - patch.shape[1]) // 2

        sq[yo:yo+patch.shape[0], xo:xo+patch.shape[1]] = patch

        crop = cv2.resize(sq, (CROP_SIZE, CROP_SIZE))

        cp = label.replace("U+", "0x")

        os.makedirs(f"crops/{cp}", exist_ok=True)

        cv2.imwrite(
            f"crops/{cp}/{stem}_{i}.png",
            crop
        )

        saved += 1

print(f"Saved: {saved}")
print(f"Skipped: {skipped}")