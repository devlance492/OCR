#!/usr/bin/env python3
import os
import sys
import argparse
import numpy as np
import cv2
from ultralytics import YOLO

def compute_iou(boxA, boxB):
    """
    Computes Intersection over Union (IoU) between two boxes.
    """
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    
    interW = max(0, xB - xA)
    interH = max(0, yB - yA)
    interArea = interW * interH
    
    if interArea == 0:
        return 0.0
        
    boxAArea = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
    boxBArea = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])
    
    return interArea / float(boxAArea + boxBArea - interArea)

def custom_nms(boxes, scores, iou_threshold=0.85):
    """
    Applies custom high-IoU Non-Maximum Suppression to merge duplicate boxes
    while preserving adjacent overlapping characters.
    """
    if len(boxes) == 0:
        return []
        
    # Sort boxes by score descending
    idxs = np.argsort(scores)[::-1]
    keep = []
    
    while len(idxs) > 0:
        i = idxs[0]
        keep.append(i)
        
        suppress = []
        for pos in range(1, len(idxs)):
            j = idxs[pos]
            iou = compute_iou(boxes[i], boxes[j])
            if iou >= iou_threshold:
                suppress.append(pos)
                
        # Delete current and suppressed indices
        idxs = np.delete(idxs, [0] + suppress)
        
    return [boxes[k] for k in keep]

def process_bengali_page(image_path, model_path, imgsz=2560, conf=0.02, iou_nms=0.85, max_det=5000):
    """
    Loads YOLO, runs inference, and applies custom post-processing filters.
    """
    if not os.path.exists(image_path):
        print(f"Error: Image not found at '{image_path}'")
        return None, []
        
    if not os.path.exists(model_path):
        print(f"Error: YOLO model weights not found at '{model_path}'")
        return None, []
        
    print(f"Loading YOLO detector from '{model_path}'...")
    model = YOLO(model_path)
    
    print(f"Reading input image from '{image_path}'...")
    img = cv2.imread(image_path)
    if img is None:
        print("Error: OpenCV could not read image.")
        return None, []
        
    H, W = img.shape[:2]
    
    print(f"Running inference at resolution {imgsz}x{imgsz} with conf={conf}...")
    results = model.predict(
        image_path,
        conf=conf,
        imgsz=imgsz,
        max_det=max_det,
        verbose=False
    )[0]
    
    xyxy = results.boxes.xyxy.cpu().numpy()
    scores = results.boxes.conf.cpu().numpy()
    
    raw_count = len(xyxy)
    print(f"Raw YOLO proposals detected: {raw_count}")
    
    # 1. Custom High-IoU NMS
    print(f"Applying Custom NMS with IoU threshold {iou_nms}...")
    nms_boxes = custom_nms(xyxy, scores, iou_threshold=iou_nms)
    print(f"Proposals after Custom NMS: {len(nms_boxes)}")
    
    # 2. Applying post-processing filters (min-size, aspect-ratio, and grayscale density check)
    print("Applying structural and pixel-density filters...")
    clean_boxes = []
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    for box in nms_boxes:
        x1, y1, x2, y2 = map(int, box)
        
        # Dimensions check
        bw = x2 - x1
        bh = y2 - y1
        
        # Minimum size filter
        if bw < 10 or bh < 10:
            continue
            
        # Max dimension filter (ignores ruled page outlines or large page folds)
        if bw > 180 or bh > 180:
            continue
            
        # Aspect ratio filter (rejects extreme vertical/horizontal rule lines)
        aspect = bh / max(1, bw)
        if aspect > 1.8 or aspect < 0.20:
            continue
            
        # Grayscale density check to filter out empty spaces/margin spots
        x1_clip = max(0, x1)
        y1_clip = max(0, y1)
        x2_clip = min(W, x2)
        y2_clip = min(H, y2)
        
        crop = gray[y1_clip:y2_clip, x1_clip:x2_clip]
        if crop.size == 0:
            continue
            
        # Mean gray value check (threshold=230, closer to 255 is pure white paper background)
        if crop.mean() > 230:
            continue
            
        clean_boxes.append([x1, y1, x2, y2])
        
    print(f"Final clean bounding boxes: {len(clean_boxes)}")
    return img, clean_boxes

def main():
    parser = argparse.ArgumentParser(description="Clean Bounding Box Detector for Bengali OCR Pages")
    parser.add_argument("--image", required=True, help="Path to input handwritten Bengali page image")
    parser.add_argument("--output", default="clean_detection_output.jpg", help="Path to save annotated output image")
    parser.add_argument("--model", default="models/yolo_best.pt", help="Path to pre-trained YOLO weights (.pt)")
    parser.add_argument("--imgsz", type=int, default=2560, help="Inference resolution size")
    parser.add_argument("--conf", type=float, default=0.02, help="YOLO confidence threshold")
    parser.add_argument("--iou", type=float, default=0.85, help="NMS IoU threshold")
    
    args = parser.parse_args()
    
    img, boxes = process_bengali_page(
        image_path=args.image,
        model_path=args.model,
        imgsz=args.imgsz,
        conf=args.conf,
        iou_nms=args.iou
    )
    
    if img is not None:
        print("Drawing annotated bounding boxes...")
        # Draw all final clean boxes on the image in bright green
        for box in boxes:
            x1, y1, x2, y2 = box
            cv2.rectangle(img, (x1, y1), (x2, y2), (22, 163, 74), 2)  # Green (#16A34A)
            
        cv2.imwrite(args.output, img)
        print(f"Success! Annotated image saved to '{args.output}'")

if __name__ == "__main__":
    main()
