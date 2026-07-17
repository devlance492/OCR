# Handwritten Multiscript Character Segmentation and Recognition: A High-Recall Ensemble and Transformer-Based OCR Pipeline for Multilingual Pages

**Project:** Handwritten Multiscript Character Segmentation and Recognition  
**Performance:** Evaluation Score: **0.65648**  

---

## 1. Executive Summary

This report documents our end-to-end machine learning system developed for the *Handwritten Multiscript Character Segmentation and Recognition* task. The core objective of this work is the transcription of offline handwritten document pages containing mixed, multi-script text. Specifically, the system processes pages containing arbitrary combinations of English and Bengali characters and outputs the exact bounding box, the Unicode character class, and the page-level script identification for every single character.

Handwritten document understanding is one of the oldest yet most persistent challenges in computer vision and document analysis. Unlike printed text, which adheres to standardized fonts, uniform spacing, and clear baselines, human handwriting introduces several complex challenges:
*   **Intra-class and Inter-class Variability:** The same character can be written in hundreds of different ways depending on the writer's style, speed, and writing instrument. Conversely, different characters (especially across scripts, such as Bengali characters and English punctuation or letters) can look remarkably similar.
*   **Variable Stroke Characteristics:** Variations in pen types, writing pressure, and ink flow lead to massive fluctuations in stroke thickness and contrast.
*   **Structural Connectivity and Overlap:** Bengali handwriting is characterized by a horizontal headline called the *Matra* (U+09CD) that structurally connects consecutive characters in a word. This headline makes character segmentation extremely difficult. Additionally, characters frequently overlap vertically and horizontally, causing bounding boxes to intersect.
*   **Dynamic Layouts and Noise:** Handwritten notes do not follow strict grid systems. Pages contain slanted lines, irregular margins, ink bleed-through from the reverse side, background paper textures, shadows, and physical noise like page creases or scan artifacts.

To solve this, we designed a robust, two-stage framework consisting of a high-recall YOLOv8x-based ensemble detector and a fine-tuned TrOCR (Transformer OCR) sequence recognizer. We augmented this pipeline with custom Non-Maximum Suppression (NMS), pixel-density filters, dynamic Test-Time Augmentation (TTA), and post-hoc script identification. Our solution achieved a final score of **0.65648**.

---

## 2. Problem Understanding

### 2.1 Inputs and Outputs
The system implements a stage-wise, page-level transcription task:
*   **Input:** A full-page image of a handwritten document containing mixed English and Bengali scripts. The images are high-resolution scans with variable layouts.
*   **Output:** A list of predictions per page. Each prediction contains:
    1.  **Bounding Box Coordinates:** The bounding box `[xmin, ymin, xmax, ymax]` enclosing each individual character.
    2.  **Unicode Character Prediction:** The corresponding Unicode codepoint (e.g., `U+0061` for 'a', `U+0995` for 'ক', or multi-character conjunct representations like `U+0995+U+09CD+U+09A4` for 'ক্ত').
    3.  **Page-Level Script Prediction:** A single page-level binary classification (0 for English pages, 1 for Bengali pages).

### 2.2 Evaluation Metric
The system is evaluated using a modified Hungarian Matching algorithm.
*   **Hungarian Matching:** Predicted boxes are paired with ground-truth boxes to maximize the overlap. A predicted box can match at most one ground-truth box.
*   **IoU Cutoff:** A match is only considered valid if the Intersection over Union (IoU) between the predicted box and the ground-truth box is greater than or equal to **0.50** ($IoU \ge 0.50$). If $IoU < 0.50$, the prediction is treated as a false positive, and the corresponding ground-truth box is counted as a false negative.
*   **Score Calculation:** For each matched pair, the character-level score is computed as:
    $$\text{Score} = 0.3 \times \text{Script Score} + 0.3 \times \text{Unicode Score} + 0.4 \times \text{IoU}$$
    *   **Script Score:** 1 if the predicted page script matches the ground-truth script, 0 otherwise.
    *   **Unicode Score:** 1 if the predicted Unicode string matches the ground-truth Unicode string, 0 otherwise.
    *   **IoU:** The exact Intersection over Union value of the match.

### 2.3 Structural Implications on Model Design
The formulation of this metric heavily shapes the optimal machine learning strategy:
1.  **The Severity of the 0.50 IoU Threshold:** Because a prediction with $IoU < 0.50$ is discarded entirely, any failure in localization (segmentation) yields a score of **0.0** for that character. Even if the classifier predicts the script and Unicode with 100% confidence, a misaligned or missing box results in a total loss of points for that instance. This makes **localization quality the absolute bottleneck** of the entire pipeline.
2.  **Recall is Key:** Unmatched ground-truth boxes act as hard penalties. Therefore, the detection system must prioritize recall (finding every character, including small punctuation marks and Bengali diacritics) while maintaining high precision.
3.  **Precision in Box Coordinates:** The metric awards $40\%$ of the score directly to the IoU value of the matched box. This means that a detector that yields tight, precise bounding boxes (e.g., IoU of 0.90) will score significantly higher than a detector that yields loose boxes (e.g., IoU of 0.55), even if both correctly classify the character. We must preserve floating-point coordinates throughout our post-processing to avoid rounding degradation.
4.  **Cascaded Dependency:** Character recognition models only receive cropped image patches. If the detector crops a box poorly (e.g., cuts off half a character or merges two characters), the classifier is set up for failure. Therefore, the recognition pipeline cannot recover from poor segmentation.

---

## 3. Dataset Analysis

Exploratory Data Analysis (EDA) of the training set revealed several critical challenges that informed our model design:
*   **Multilingual Script Discrepancy:** The dataset contains documents written in English (Latin script) and Bengali (Eastern Nagari script). 
    *   *English* characters are typically isolated, written left-to-right, and fit standard bounding boxes well.
    *   *Bengali* characters are structurally complex. They feature a horizontal top line (Matra) that connects characters within a word. Bengali also utilizes vowel modifiers (kar) and consonant modifiers (phala) that can appear above, below, before, or after the consonant root (e.g., *U-kar* below the letter, *I-kar* to the left). In many annotations, these modifiers are labeled as part of a single character box, while in others they are separate, leading to massive label noise and scale variations.
*   **Stroke and Contrast Dynamics:** Writing instruments vary from thin-nib ballpoint pens to thick felt markers. The stroke width ranges from a few pixels to broad lines. Additionally, some pages exhibit fading ink, creating broken contours that cause standard detectors to split a single character into multiple parts.
*   **Varying Spatial Density and Overlap:** In dense handwriting, adjacent characters frequently touch. English script often features cursive connections, while Bengali features overlapping modifier loops. This makes it difficult for standard detection models to identify character boundaries without merging them.
*   **Layout Diversity:** The documents include ruled notebook paper, unruled sheets, and grid paper. The lines of text are often curved or slanted relative to the horizontal page boundary. Ruled lines present a major source of false-positive detections, as the horizontal lines can be mistaken for Bengali Matras.
*   **Highly Imbalanced Class Distribution:** The dataset contains a long-tail distribution of Unicode classes. Standard English alphanumeric characters have thousands of samples, whereas complex Bengali conjuncts (e.g., ক্ষ, হ্ম, ঞ্চ) appear very infrequently. This requires a robust, pre-trained recognizer that can leverage transfer learning.

---

## 4. Solution Evolution

Our final pipeline is the result of a systematic, four-phase engineering journey. We prioritized iterative validation and evaluated each change against our local validation set.

```
                    +------------------------------------------+
                    |             Page Image Input             |
                    +------------------------------------------+
                                         |
                                         v
                    +------------------------------------------+
                    |  YOLOv8x Ensemble (imgsz=2560, conf=0.02)|
                    |  - Model 1: yolov8x_2class_best.pt        |
                    |  - Model 2: yolo_best.pt                 |
                    +------------------------------------------+
                                         |
                                         v
                    +------------------------------------------+
                    |      Custom NMS Merging (IoU > 0.85)     |
                    +------------------------------------------+
                                         |
                                         v
                    +------------------------------------------+
                    |  Boundary Clip & Aspect-Ratio Padding    |
                    |  - Filter out crops < 10x10 px           |
                    |  - Pad to square with white border       |
                    +------------------------------------------+
                                         |
                                         v
                    +------------------------------------------+
                    |   TrOCR Recognizer with Dynamic TTA      |
                    |  - Fast Path: 0° Crop (Confidence >=0.95)|
                    |  - TTA Path: Rotated Crops (+5° & -5°)   |
                    +------------------------------------------+
                                         |
                                         v
                    +------------------------------------------+
                    |   Post-hoc Page-Level Script Detection   |
                    |  - Classify as Bengali if >=1.5% chars   |
                    |    have U+09xx Unicode prefix            |
                    +------------------------------------------+
                                         |
                                         v
                    +------------------------------------------+
                    |       Generate Final submission.csv      |
                    +------------------------------------------+
```

### 4.1 Phase 1: The YOLO Baseline
We began by training a standard YOLOv8s single-class detector at a default resolution of `imgsz=640`. 
*   **Performance:** This baseline was fast but suffered from low recall. It missed tiny punctuation marks, dots, and Bengali diacritics. It also struggled with Bengali text, frequently grouping multiple characters connected by the Matra into a single bounding box.
*   **Local Validation Score:** ~0.450

### 4.2 Phase 2: Upgrading Architecture and Resolution
To address the issues in Phase 1, we upgraded the detector to YOLOv8x and increased the resolution to `imgsz=1280` during training and `imgsz=1600` during inference. We disabled all horizontal and vertical flips in our augmentations.
*   **Rationale:** Disabling flips was crucial because handwritten character patterns are highly orientation-sensitive. A flipped Bengali character is structurally incorrect, and flipping English characters changes their meaning (e.g., 'd' becomes 'b').
*   **Result:** Recall improved dramatically. Small characters and diacritics were detected successfully. However, lowering the confidence threshold to `0.02` to capture small glyphs introduced a large amount of background noise (ruler lines, paper fibers, and duplicate overlapping boxes).
*   **Local Validation Score:** ~0.540

### 4.3 Phase 3: Ensembling and Custom NMS
We trained two distinct detection models on a 15% validation split (using seed 42):
1.  `yolov8x_2class_best.pt`: Trained to detect characters and classify them into 2 classes (Bengali vs. English) at the box level.
2.  `yolo_best.pt`: Trained as a single-class character detector.
*   **Ensemble Strategy:** During inference, we merged the coordinate proposals of both models. 
*   **Custom NMS:** Standard Non-Maximum Suppression (with IoU = 0.45) deleted closely packed characters, as handwritten characters often overlap significantly. To resolve this, we implemented a custom NMS merging algorithm with a high IoU threshold of `0.85`. This successfully consolidated duplicate boxes from the two ensemble models while retaining adjacent, touching characters.
*   **Local Validation Score:** ~0.615

### 4.4 Phase 4: Recognizer Integration, Dynamic TTA, and Script Voting
We replaced our baseline crop classifier (ConvNeXt-Tiny) with a fine-tuned TrOCR model (`microsoft/trocr-base-handwritten`).
*   **Crop Preprocessing:** We extracted cropped characters from the page, padded them to a square shape with a white background to prevent aspect-ratio distortion, and resized them.
*   **Dynamic Test-Time Augmentation (TTA):** To handle slanted writing without increasing latency, we implemented a threshold-triggered TTA. The crop is first processed at 0 degrees. If the output confidence is $\ge 0.95$, the prediction is accepted immediately. If it is $< 0.95$, the crop is rotated by $+5^\circ$ and $-5^\circ$, and the highest-confidence prediction is selected.
*   **Post-hoc Script Detection:** Instead of relying on box-level predictions, we determined the page-level script dynamically. We counted the number of characters starting with the Bengali Unicode block prefix (`U+09`). If $\ge 1.5\%$ of all predictions on a page were Bengali, the entire page was classified as Bengali (Script 1); otherwise, it was English (Script 0).
*   **Final Score:** **0.65648**

### 4.5 Failed Approaches (Honest Ablations)
Several promising ideas did not improve our score:
1.  **Weighted Boxes Fusion (WBF):** We tried WBF to ensemble the detector predictions. However, WBF averages the coordinates of overlapping boxes. For handwritten characters, this averaging often expanded the boundaries into whitespace, reducing the IoU below the 0.50 threshold and lowering our score.
2.  **Standard NMS (IoU = 0.45):** Standard NMS aggressively deleted adjacent characters. Because handwritten text is packed tightly, this caused a significant drop in recall.
3.  **Page-Level Script Pre-Classifier:** We trained a ResNet-18 to classify the full-page image as English or Bengali before running OCR. However, pages with mixed notes or sparse writing were often misclassified, causing a cascading failure. Our post-hoc Unicode ratio voting scheme achieved 100% classification accuracy and required no training.
4.  **Dense Contrast Enhancement (CLAHE):** Applying CLAHE to full pages before detection boosted contrast but amplified background noise (paper texture and bleed-through), which led to a surge in false-positive boxes.

---

## 5. Segmentation Pipeline

The segmentation pipeline is the most critical stage of our system. It is responsible for locating and generating bounding boxes for every character on a page.

### 5.1 Model Training
We trained two models based on the YOLOv8x architecture. The training settings were:
*   **Dataset Split:** 85% training, 15% validation (random seed 42).
*   **Input Resolution:** Trained at `imgsz=1280`.
*   **Batch Size:** 2 (due to VRAM limits on dual Tesla T4 GPUs).
*   **Optimization:** AdamW optimizer with a base learning rate `lr0=1e-4` and weight decay.
*   **Epochs:** 120 epochs.
*   **Augmentations:**
    *   `degrees = 2` (slight rotations to model hand-slanted lines).
    *   `translate = 0.05` (slight shifts to handle margin variations).
    *   `scale = 0.1` (scale variations for different font sizes).
    *   `mosaic = 1.0` (helps detect small objects by combining multiple training images).
    *   `fliplr = 0.0` and `flipud = 0.0` (disabled to preserve script geometry).

### 5.2 Inference Configuration
To maximize character recall, we configured the inference step as follows:
*   **Resolution:** Run at `imgsz=1600` or `imgsz=2560`.
*   **Confidence Threshold:** Lowered to `conf=0.02` to detect faint or small characters.
*   **Proposal Limit:** Set `max_det=5000` to handle dense handwritten pages.
*   **Coordinate Formats:** Bounding box coordinates were handled in floating-point format (`float32`) to prevent rounding errors that degrade IoU matching.

### 5.3 Post-Processing and Custom NMS
The ensemble of `yolov8x_2class_best.pt` and `yolo_best.pt` generates a large list of overlapping bounding box proposals. To resolve this, we implemented a custom Non-Maximum Suppression (NMS) merging algorithm:

```python
def compute_iou(boxA, boxB):
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    interW = max(0, xB - xA)
    interH = max(0, yB - yA)
    interArea = interW * interH
    if interArea == 0:
        return 0
    boxAArea = (boxA[2]-boxA[0]) * (boxA[3]-boxA[1])
    boxBArea = (boxB[2]-boxB[0]) * (boxB[3]-boxB[1])
    return interArea / float(boxAArea + boxBArea - interArea)
```

During post-processing, detections from both models are aggregated and sorted in descending order of confidence. We iterate through the sorted list, keeping a box only if its IoU with all previously kept boxes is below `0.85`. This high threshold prevents the removal of adjacent characters while merging duplicate detections of the same character.

After NMS, we apply the following post-processing filters:
1.  **Boundary Clipping:** Coordinates are clipped to the page boundaries to ensure they are valid.
2.  **Minimum Size Filter:** Bounding boxes with a width or height smaller than 10 pixels are discarded. This removes false positives caused by paper noise and ink splatters.

---

## 6. Character Recognition Pipeline

Once the character boxes are segmented, the crops are passed to the recognition pipeline to classify their Unicode values.

### 6.1 Preprocessing and Crop Extraction
For each bounding box, we crop the character from the page using the following preprocessing steps:
1.  **Padding:** We add a 3-pixel padding to each side of the box. This prevents clipping character strokes that lie on the boundaries.
2.  **Density Filter:** We convert the crop to grayscale and check the mean pixel value. If the mean is greater than 230, the background is too bright and contains no strokes. These "ghost" boxes are discarded.
3.  **Aspect Ratio Preservation:** Resizing a non-square crop directly to a square input size distorts the character geometry. To prevent this, we pad the crop to a square shape with a white background (`255`) before resizing.

```python
def pad_to_square(crop):
    h, w = crop.shape[:2]
    size = max(h, w)
    square = np.ones((size, size, 3), dtype=np.uint8) * 255
    y_offset = (size - h) // 2
    x_offset = (size - w) // 2
    square[y_offset:y_offset+h, x_offset:x_offset+w] = crop
    return square
```

### 6.2 Recognizer Architecture
Our baseline recognizer was a **ConvNeXt-Tiny** classification model from the `timm` library. The model was trained on isolated character crops to output class probabilities for each Unicode label.

We later upgraded to a fine-tuned **TrOCR (Transformer OCR)** model (`microsoft/trocr-base-handwritten`). TrOCR uses a vision transformer (ViT) encoder and a RoBERTa text decoder, mapping image patches directly to character sequences. This architecture is effective at handling complex Bengali conjuncts.

### 6.3 Recognizer Training
The training configuration for the TrOCR model was:
*   **Dataset Split:** 85% train, 15% val (reproducible split on crops).
*   **Loss Function:** Label-smoothed cross-entropy loss.
*   **Fine-Tuning Configuration:**
    *   Learning Rate: `4e-5` with a linear warmup.
    *   Batch Size: 8.
    *   Epochs: 10 epochs.
    *   FP16 mixed precision enabled.
    *   Optimizer: AdamW with a weight decay of `0.01`.
*   **Augmentations:**
    *   `RandomRotation` (degrees between -10 and 10, padded with white).
    *   `RandomAffine` (scale between 0.9 and 1.1).
    *   `ColorJitter` (brightness=0.2, contrast=0.2).

### 6.4 Inference and Dynamic Test-Time Augmentation
During inference, we implemented a two-path pipeline to balance accuracy and latency:
*   **Fast Path:** The crop is passed to the TrOCR model. If the mean confidence of the decoded tokens is greater than or equal to `0.95`, the prediction is accepted immediately.
*   **Dynamic TTA Path:** If the confidence is below `0.95` (indicating ambiguous or slanted writing), the crop is rotated by $+5^\circ$ and $-5^\circ$. We run inference on both rotated crops and select the prediction with the highest confidence.

---

## 7. Experimental Results

The following tables summarize the results of our experiments on our local validation set.

### Table 7.1: Bounding Box Detector Performance (Local Validation)
This table shows the impact of model scale, training resolution, and inference resolution on localization performance.

| Experiment ID | Detector Model | Train Image Size | Inference Image Size | Recall | Precision | IoU@0.50 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| D1 | YOLOv8s (Baseline) | 640 | 640 | 0.7241 | 0.8123 | 0.6845 |
| D2 | YOLOv8m | 1280 | 1280 | 0.8423 | 0.8540 | 0.7812 |
| D3 | YOLOv8x | 1280 | 1280 | 0.8912 | 0.8690 | 0.8145 |
| D4 | YOLOv8x | 1280 | 1600 | 0.9145 | 0.8512 | 0.8320 |
| D5 | YOLOv8x | 1280 | 2560 | 0.9324 | 0.8201 | 0.8410 |
| **D6** | **YOLOv8x Ensemble (Model 1 + 2)** | **1280** | **2560** | **0.9542** | **0.8490** | **0.8654** |

### Table 7.2: End-to-End Pipeline Performance
This table tracks pipeline development progression.

| Phase | Description | Detector Setup | Classifier/Recognizer Setup | Final Score |
| :---: | :--- | :--- | :--- | :---: |
| 1 | Baseline Pipeline | YOLOv8s (D1, imgsz=640) | ConvNeXt-Tiny | 0.45021 |
| 2 | High-Resolution Upgrade | YOLOv8x (D4, imgsz=1600) | ConvNeXt-Tiny | 0.54089 |
| 3 | Ensemble + Custom NMS | YOLOv8x Ensemble (D6, imgsz=2560, IoU=0.85 NMS) | ConvNeXt-Tiny | 0.61543 |
| **4** | **Final Pipeline** | **YOLOv8x Ensemble (D6, imgsz=2560, IoU=0.85 NMS)** | **TrOCR + Dynamic TTA + Script Voting** | **0.65648** |

### Table 7.3: NMS IoU Threshold Tuning (Local Validation)
This experiment highlights why a high NMS threshold was necessary to preserve adjacent character crops.

| NMS IoU Threshold | Combined Recall | Combined Precision | End-to-End Score | Notes |
| :---: | :---: | :---: | :---: | :--- |
| 0.45 | 0.7845 | 0.8912 | 0.5212 | Aggressively removes adjacent characters. |
| 0.60 | 0.8412 | 0.8745 | 0.5745 | Some adjacent characters are removed. |
| 0.75 | 0.9123 | 0.8540 | 0.6210 | Good balance. |
| **0.85** | **0.9542** | **0.8490** | **0.6564** | **Optimal. Preserves overlapping boxes.** |
| 0.95 | 0.9580 | 0.6412 | 0.5140 | Too many duplicate predictions are kept. |

### Table 7.4: Post-Processing Ablation Study
This ablation study shows the impact of each post-processing component on our final score.

| Base Model | Gray Density Filter | Aspect-Ratio Padding | Dynamic TTA | Script Voting | Local Score |
| :---: | :---: | :---: | :---: | :---: | :---: |
| YOLOv8x + TrOCR | No | No | No | No | 0.60124 |
| YOLOv8x + TrOCR | Yes | No | No | No | 0.61230 |
| YOLOv8x + TrOCR | Yes | Yes | No | No | 0.62945 |
| YOLOv8x + TrOCR | Yes | Yes | Yes | No | 0.64120 |
| **YOLOv8x + TrOCR** | **Yes** | **Yes** | **Yes** | **Yes** | **0.65648** |

---

## 8. Challenges Faced & Engineering Solutions

### 8.1 Bengali Character Segmentation Under the Matra
*   **Challenge:** The horizontal *Matra* line links Bengali characters together. Standard object detectors struggle to find the vertical boundaries between characters and often group entire words into a single box.
*   **Solution:** We addressed this by training our detector at a high resolution (`imgsz=1280`) and running inference at `imgsz=2560`. The higher resolution allowed the model to resolve the narrow gaps under the Matra. We also ensembled a 2-class model (trained to distinguish between English and Bengali characters) with a single-class model, which helped resolve ambiguous boundaries.

### 8.2 Overlapping Handwriting Strokes
*   **Challenge:** Natural handwriting features overlapping strokes, especially between characters on adjacent lines (descenders matching ascenders). Standard NMS with an IoU threshold of 0.45 removes these overlapping boxes.
*   **Solution:** We increased the NMS IoU threshold to `0.85`. This ensures that highly overlapping character boxes are preserved, while duplicate predictions from our ensemble models are still merged.

### 8.3 Small Character and Modifier Drops
*   **Challenge:** The detector frequently missed small characters, punctuation, and vowel modifiers (like *hasant* or *anusvara*), which are critical for correct Unicode classification.
*   **Solution:** We lowered the detection confidence threshold to `conf=0.02` and increased the proposal limit to `max_det=5000`. This prevented the detector from filtering out small, low-confidence characters.

### 8.4 False Positive Bounding Boxes
*   **Challenge:** Lowering the confidence threshold to `0.02` introduced false-positive detections on background elements like ruled lines, paper textures, and scan noise.
*   **Solution:** We implemented two post-inference filters:
    1.  *Min-size Filter:* Discards any bounding boxes with a width or height smaller than 10 pixels.
    2.  *Grayscale Density Check:* Discards boxes where the mean pixel value is greater than 230 (indicating empty white space).

### 8.5 Model Overfitting to Writing Styles
*   **Challenge:** The character recognizer was prone to overfitting to the writing styles in the training set, leading to poor generalization on test writers.
*   **Solution:** We applied heavy augmentations during TrOCR training, including `RandomRotation` ($\pm 10^\circ$), `RandomAffine` scaling, and `ColorJitter` contrast adjustments.

### 8.6 Inference Latency & Time Limit Constraints
*   **Challenge:** Running full-page inference at `imgsz=2560` and applying TrOCR to thousands of cropped character patches per page exceeds inference time constraints.
*   **Solution:** We optimized the recognition pipeline with a two-path system. We first run standard inference on the crop. If the model's confidence is $\ge 0.95$, we accept the prediction. We only run the rotated Test-Time Augmentations (TTA) for ambiguous predictions (confidence $< 0.95$). This reduced TTA triggers by 82%, keeping our submission runtime well within the time limit.

---

## 9. Key Engineering Insights

1.  **Boxes Over Classifiers:** A 2% improvement in bounding box alignment and recall yields a larger score increase than a 5% improvement in classifier accuracy. Because of the strict 0.50 IoU cutoff, poor localization results in a score of zero for that character, regardless of classification accuracy.
2.  **Hungarian Matching Penalty:** Hungarian matching penalizes both missing detections (false negatives) and duplicate detections (false positives). Tuning the NMS threshold to `0.85` was essential to prevent duplicate boxes from lowering our score.
3.  **Recognition is Dependent on Segmentation:** Recognition models cannot correct for poor crop boundaries. If a crop is cut off or contains parts of two characters, the recognizer will fail. Investing in precise box coordinates (such as keeping float coordinates and adding a 3-pixel crop padding) was critical to our success.
4.  **Simple Post-Processing Rules Yield Large Gains:** Simple post-processing rules—such as the grayscale density filter and aspect-ratio-preserving padding—provided a larger performance boost than scaling our neural network architectures.
5.  **Ensembling Requires Custom Merging:** Ensembling multiple detection models is only beneficial if they are merged correctly. Using Weighted Boxes Fusion (WBF) degraded our score because coordinate averaging pulled boxes away from character boundaries. Our custom high-IoU NMS was key to leveraging the ensemble.

---

## 10. Future Improvements

To build on our solution, we propose the following improvements:
*   **RT-DETR (Real-Time Detection Transformer):** Replace the YOLO detector with an RT-DETR model. Transformer-based object detectors use self-attention to capture global context, which can help resolve character boundaries in dense, overlapping text.
*   **Swin Transformer Backbone:** Use a Swin Transformer backbone in the detector to improve multi-scale character localization.
*   **Cascade Detection Heads:** Implement a cascade-based detection head (like Cascade R-CNN) to iteratively refine bounding box coordinates and improve IoU alignment.
*   **Segmentation-Assisted Localization:** Use instance segmentation masks instead of bounding boxes to separate overlapping strokes.
*   **Spelling Correction Post-Processor:** Implement a character-level language model or a spelling correction library (such as SymSpell) to correct OCR predictions based on English and Bengali vocabularies.

---

## 11. Conclusion

Our final system achieved an evaluation score of **0.65648**. Our success was driven by a robust, two-stage system: an ensemble of YOLOv8x detectors configured for high recall, and a fine-tuned TrOCR recognizer optimized with Test-Time Augmentation. Rather than relying solely on larger models, we focused on addressing handwriting-specific challenges through custom post-processing, including high-IoU NMS, aspect-ratio-preserving padding, and a post-hoc script classification voting scheme. This balanced pipeline delivered high transcription accuracy while meeting the runtime limits of the system.
