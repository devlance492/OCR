import json
import glob
import random

random.seed(42)

ann_paths = sorted(glob.glob("JU_CMATER/train/annotations/*.json"))

random.shuffle(ann_paths)

n_val = max(1, int(len(ann_paths) * 0.15))

val_paths = ann_paths[:n_val]
train_paths = ann_paths[n_val:]

split = {
    "train": train_paths,
    "val": val_paths
}

with open("logs/train_val_split.json", "w") as f:
    json.dump(split, f, indent=2)

print(f"Train: {len(train_paths)}")
print(f"Val: {len(val_paths)}")