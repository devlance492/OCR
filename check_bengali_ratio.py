import pandas as pd
import os

csv_path = r"submissions/submission_yolo_only.csv"
if os.path.exists(csv_path):
    df = pd.read_csv(csv_path)
    for img_id in df["image_id"].unique():
        rows = df[df["image_id"] == img_id]
        bengali_count = sum(1 for _, r in rows.iterrows() if str(r["unicode"]).startswith("U+09"))
        total = len(rows)
        ratio = bengali_count / total if total > 0 else 0
        print(f"Image {img_id}: Bengali char count = {bengali_count} / {total} (Ratio: {ratio:.4f})")
else:
    print(f"CSV not found at {csv_path}")
