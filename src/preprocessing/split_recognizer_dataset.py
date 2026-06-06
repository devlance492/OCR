import os
import random
import shutil

random.seed(42)

SRC = "crops"
DST = "recognizer_data"

train_root = os.path.join(DST, "train")
val_root = os.path.join(DST, "val")

os.makedirs(train_root, exist_ok=True)
os.makedirs(val_root, exist_ok=True)

classes = [d for d in os.listdir(SRC) if os.path.isdir(os.path.join(SRC, d))]

for cls in classes:
    cls_src = os.path.join(SRC, cls)
    imgs = [f for f in os.listdir(cls_src) if f.endswith(".png")]

    random.shuffle(imgs)

    n_val = max(1, int(len(imgs) * 0.15))

    val_imgs = imgs[:n_val]
    train_imgs = imgs[n_val:]

    os.makedirs(os.path.join(train_root, cls), exist_ok=True)
    os.makedirs(os.path.join(val_root, cls), exist_ok=True)

    for img in train_imgs:
        shutil.copy2(
            os.path.join(cls_src, img),
            os.path.join(train_root, cls, img)
        )

    for img in val_imgs:
        shutil.copy2(
            os.path.join(cls_src, img),
            os.path.join(val_root, cls, img)
        )

print("Recognizer split ready")