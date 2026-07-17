# Handwritten Multiscript Character Segmentation and OCR Recognition

This repository contains an end-to-end stage-wise pipeline for handwritten character localization, script classification, and text recognition. It is designed to process pages containing mixed handwritten scripts (specifically English and Bengali).

This framework supports:
- **Pre-trained Inference**: Load and run our pre-trained YOLOv8x detector and fine-tuned TrOCR model directly on text pages.
- **Dataset Re-creation & Training**: Complete preprocessing and training scripts to reproduce or fine-tune models from scratch on custom data.

---

## 1. Project Directory Structure

```
.
├── src/
│   ├── run_ocr_inference.ipynb           # Main OCR inference and text generation pipeline
│   ├── preprocessing/                    # Dataset split, labeling, and crop extraction scripts
│   │   ├── split_yolo_dataset.py         # Splits image annotations into train/val datasets
│   │   ├── format_yolo_labels.py         # Converts bounding box formats to normalized YOLO labels
│   │   ├── extract_character_crops.py    # Crops character patches from full pages for training
│   │   └── split_recognizer_dataset.py   # Shuffles and structures character crops into train/val folders
│   └── training/                         # Deep learning model training notebooks
│       ├── train_yolo_detector.ipynb     # Trains baseline YOLO detector
│       ├── train_yolov8x_detector.ipynb  # Trains high-recall YOLOv8x character detector
│       └── fine_tune_trocr_recognizer.ipynb # Fine-tunes TrOCR model on cropped character images
├── requirements.txt                      # Project library dependencies
├── hardware_specs.txt                    # System hardware specifications
└── README.md                             # Project documentation
```

---

## 2. Methodology & Architecture

```mermaid
graph TD
    A[Page Image Input] --> B[YOLOv8x Character Detector]
    B --> C[Extract Bounding Box Coordinates]
    C --> D[Character Crops Extraction]
    D --> E[TrOCR Recognizer Sequence Generator]
    E --> F[Dynamic Test-Time Augmentation TTA]
    F --> G[Character Script Identification]
    G --> H[Output OCR Result File]
```

### Stage 1: Character Bounding Box Detection
Character boundary coordinates are extracted using a YOLOv8x model.
- **Inference Configuration**: Executed at high resolution (`imgsz=1600` or `2560`) with a low confidence threshold (`0.02`) and high proposal limit (`max_det=5000`) to maximize recall of small handwritten glyphs.
- **Precision Preservation**: Bounding box coordinates are processed in float format to maintain IoU overlap accuracy and prevent rounding precision loss.
- **Custom Non-Maximum Suppression (NMS)**: Post-inference NMS merges overlapping bounding box proposals using an IoU threshold of `0.85`.

### Stage 2: Character Text OCR Recognition
Extracted crops are converted to text using a transformer encoder-decoder framework.
- **TTA Slant Correction**: If the prediction confidence is below `0.95` (indicating ambiguous or slanted writing), dynamic Test-Time Augmentation applies slight rotations (0, 5, -5 degrees) and selects the prediction with the highest confidence.
- **Dynamic Script Classification**: Instead of static hardcoding, the page script (Bengali vs. English) is classified dynamically during the page loop based on the ratio of output Unicode block character prefixes. If >= 1.5% of characters belong to the Bengali Unicode block (`U+09xx`), the script code is set to Bengali; otherwise, it is set to English.

---

## 3. Quick Start: Using the Pre-trained Models

To run character segmentation and recognition directly using our pre-trained models:

### Step 1: Install Dependencies
Set up your virtual environment and install the required dependencies:
```bash
pip install -r requirements.txt
```

### Step 2: Setup Pre-trained Model Weights
Since the model weights are large (>1.4 GB), they are ignored in this Git repository. To run inference:
1. Create a directory named `models/` at the root of the project:
   ```bash
   mkdir models
   ```
2. Place your trained weights inside the `models/` folder:
   - **YOLO Detector**: Place the YOLO model weights at `models/yolo_best.pt`.
   - **Fine-tuned TrOCR**: Place the fine-tuned TrOCR directory at `models/trocr_best/` (must contain `config.json`, `model.safetensors`, tokenizer files, etc.).
   *(Alternatively, if reproducing, follow the training instructions in Section 6 to generate these files.)*


### Step 3: Run Inference
1. Place the test images in the directory path:
   `data/test/images/` (e.g. `data/test/images/test_page_001.jpg`)
2. Open and run the cells in `src/run_ocr_inference.ipynb`. The notebook automatically performs end-to-end character localization, script routing, slant correction, and exports predictions.

---

## 4. Python API Usage Example

Below is a clean script demonstration showing how to use the models programmatically in Python:

```python
import os
import cv2
import torch
from PIL import Image
from ultralytics import YOLO
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

# 1. Load Pre-trained Detector and Recognizer
device = "cuda" if torch.cuda.is_available() else "cpu"
detector = YOLO("models/yolo_best.pt")
processor = TrOCRProcessor.from_pretrained("models/trocr_best")
recognizer = VisionEncoderDecoderModel.from_pretrained("models/trocr_best").to(device)
recognizer.eval()

# 2. Run Character Detection
image_path = "data/test/images/test_page_001.jpg"
image = cv2.imread(image_path)
results = detector(image_path, conf=0.02, imgsz=1600, iou=0.7)
boxes = results[0].boxes.xyxy.cpu().numpy()

# 3. Predict Characters
for idx, box in enumerate(boxes[:5]):  # Process first 5 character crops as an example
    x1, y1, x2, y2 = map(int, box[:4])
    crop = image[y1:y2, x1:x2]
    
    # Pad to square and convert to RGB PIL Image
    size = max(crop.shape[:2])
    padded = cv2.copyMakeBorder(crop, (size-crop.shape[0])//2, (size-crop.shape[0]+1)//2,
                                 (size-crop.shape[1])//2, (size-crop.shape[1]+1)//2, 
                                 cv2.BORDER_CONSTANT, value=[255, 255, 255])
    pil_img = Image.fromarray(cv2.cvtColor(padded, cv2.COLOR_BGR2RGB))
    
    # Run TrOCR
    pixel_values = processor(pil_img, return_tensors="pt").pixel_values.to(device)
    with torch.no_grad():
        generated_ids = recognizer.generate(pixel_values, max_length=32)
    decoded_text = processor.tokenizer.decode(generated_ids[0], skip_special_tokens=True).strip()
    
    print(f"Character {idx} crop boundary: {x1, y1, x2, y2} -> OCR Text: {decoded_text}")
```

---

## 5. Dataset Generation Instructions

To recreate the datasets required to train the detection and recognition models from scratch:

### Stage 1: Detector Dataset (YOLO Format)
1. Place the full page training images and JSON annotations in a folder at:
   ```
   data/train/images/
   data/train/annotations/
   ```
2. Initialize a folder named `logs/` for dataset logs:
   ```bash
   mkdir logs
   ```
3. Generate the training and validation splits:
   ```bash
   python src/preprocessing/split_yolo_dataset.py
   ```
4. Normalize and format the shapes into standard YOLO labels:
   ```bash
   python src/preprocessing/format_yolo_labels.py
   ```
   *The script organizes the formatted data under `yolo_dataset/`.*

### Stage 2: Recognizer Dataset (Cropped Character Images)
1. Crop character patches from full pages based on ground truth annotations:
   ```bash
   python src/preprocessing/extract_character_crops.py
   ```
   *Crops are structured into class subdirectories based on their Unicode block values in `crops/`.*
2. Divide character crops into train and validation sets:
   ```bash
   python src/preprocessing/split_recognizer_dataset.py
   ```
   *This copies crops to `recognizer_data/train/` and `recognizer_data/val/`.*

---

## 6. Model Training Instructions

With the datasets generated, you can train both stages of the framework:

### Stage 1: YOLO Detector Training
- Execute the training pipeline in `src/training/train_yolo_detector.ipynb` or `src/training/train_yolov8x_detector.ipynb`.
- Set parameters such as `imgsz=1280` and `epochs=120`.
- Place the resulting detector weights checkpoint (`best.pt`) in `models/yolo_best.pt`.

### Stage 2: TrOCR Recognizer Fine-Tuning
- Run the code cells inside `src/training/fine_tune_trocr_recognizer.ipynb`.
- This scripts loads the pre-trained `microsoft/trocr-base-handwritten` model and fine-tunes it on the cropped character image set (`recognizer_data/`).
- Save the output model checkpoint files under `models/trocr_best/`.
