import numpy as np

def compute_iou(boxA, boxB):
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    interW = max(0, xB - xA)
    interH = max(0, yB - yA)
    interArea = interW * interH
    if interArea == 0:
        return 0.0
    boxAArea = (boxA[2]-boxA[0]) * (boxA[3]-boxA[1])
    boxBArea = (boxB[2]-boxB[0]) * (boxB[3]-boxB[1])
    return interArea / float(boxAArea + boxBArea - interArea)

def custom_nms(boxes, scores, iou_threshold=0.85):
    if len(boxes) == 0:
        return []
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
        print(f"Index {i} keeps, suppressing positions {suppress} corresponding to indices {[idxs[p] for p in suppress]}")
        idxs = np.delete(idxs, [0] + suppress)
    return [boxes[k] for k in keep]

# Mock data: boxes 1 and 2 are identical, box 3 is slightly shifted
boxes = np.array([
    [100, 100, 200, 200],
    [100, 100, 200, 200],
    [105, 105, 205, 205],
    [300, 300, 400, 400]
], dtype=float)
scores = np.array([0.9, 0.8, 0.85, 0.7], dtype=float)

print("Running Custom NMS (threshold=0.85)...")
keep_boxes = custom_nms(boxes, scores, 0.85)
print(f"Boxes kept: {len(keep_boxes)}")
print(keep_boxes)
