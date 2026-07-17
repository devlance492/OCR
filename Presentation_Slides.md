# Final Round Presentation: Multiscript Handwritten OCR

**Theme:** Clean White Background, Dark Blue Accents (#003366). Stanford Research style.

---

## Slide 1: Title
**Title:** Multiscript Character Segmentation and Recognition
**Subtitle:** A Localization-First Approach to Dual-Script Handwritten Document Understanding
**Layout:** Center aligned. Very clean. Dark blue title text.
**Visual:** None. Clean typography only.
**Exact Text:**
*   Team: Document AI Research Group
*   Final Score: 0.65648
*   Objective: End-to-End Bounding Box Detection, Unicode Prediction, and Script Identification

**Speaker Notes:**
"Hello everyone, we are excited to present our solution for the Handwritten Multiscript OCR project. Today we’ll walk you through our engineering journey, why we prioritized precision localization over complex language modeling, and the exact pipeline that achieved our 0.656 evaluation score."

---

## Slide 2: The Core Challenge
**Title:** The Challenge: Handwritten Document Understanding
**Layout:** Two-column split. Left: Bullet points. Right: Visual example.
**Visual (Describe):** A side-by-side comparison. Left: Clean printed text. Right: A messy snippet from the dataset showing overlapping Bengali modifiers and English letters.
**Exact Text:**
*   **High Intra-Class Variance:** Severe writing style differences across the dataset.
*   **Inter-Script Ambiguity:** Bengali and English characters frequently resemble one another visually.
*   **Spatial Irregularities:** Extreme stroke thickness variation, sloping baselines, and dense character overlap.
*   **Task Complexity:** Requires simultaneous multi-stage inference (Detection + Recognition + Classification) on massive 2000px images.

**Speaker Notes:**
"Handwritten OCR is a notoriously unsolved problem. Unlike clean printed text, this dataset presented us with extreme visual noise, overlapping strokes, and the dual-script challenge of alternating English and Bengali text. We quickly realized off-the-shelf OCR engines wouldn't survive this level of variance."

---

## Slide 3: The Evaluation Metric (The Catalyst)
**Title:** Decoding the Metric: Hungarian Matching
**Layout:** Large mathematical equation in the center, three key takeaways below.
**Visual:**
`Character Score = (0.3 × Script) + (0.3 × Unicode) + (0.4 × IoU)`
*(With "0.4 x IoU" highlighted in Dark Blue)*
**Exact Text:**
*   **Hard IoU Threshold:** Bounding box IoU must be $\ge 0.50$ to register a match.
*   **1:1 Mapping Penalty:** A single ground-truth box matches only one prediction.
*   **Metric Reality:** False positives and poor bounding boxes guarantee a score of 0.0, regardless of recognizer accuracy.

**Speaker Notes:**
"Before writing any code, we analyzed the evaluation metric. The Hungarian Matching algorithm fundamentally shaped our entire architecture. With IoU weighted at 40% and a hard 0.50 threshold to even qualify for a match, we realized that a perfect Unicode classifier is mathematically worthless if the bounding box is sloppy. This led to our core engineering philosophy..."

---

## Slide 4: Our Engineering Philosophy
**Title:** Strategy: "Boxes Over Brains"
**Layout:** Large bold text centered. Minimalist.
**Visual (Describe):** Two scales tipping. One side has "Heavy Localization (YOLOv8x)" pushing down "Lightweight Recognition (ConvNeXt-T)".
**Exact Text:**
*   Allocate 80% of computational budget to precise spatial localization.
*   Allocate 20% to downstream character classification.
*   Minimize false positive predictions at all costs.

**Speaker Notes:**
"...we called this strategy 'Boxes Over Brains'. We decided to spend the vast majority of our GPU constraints and engineering time on building the tightest, most accurate bounding box detector possible, allowing us to use a very lightweight, fast model for the actual character recognition."

---

## Slide 5: System Architecture Overview
**Title:** End-to-End Pipeline Architecture
**Layout:** Full slide diagram.
**Visual (Mermaid):**
```mermaid
graph LR
    A[Raw 2000px Image] -->|Pad & Resize| B(YOLOv8x 1280px)
    B --> C{Ghost Filter}
    C -->|False Positives| D[Discard]
    C -->|Valid Crops| E[32x32 CLAHE]
    E --> F[ConvNeXt-T]
    F --> G[Unicode Prediction]
    G --> H{Block Check}
    H -->|U+0980 range| I[Bengali]
    H -->|Other| J[English]
```
**Exact Text:** (No text, rely on the diagram labels to tell the story).

**Speaker Notes:**
"This is our complete inference pipeline. Raw images pass through a high-resolution YOLOv8x detector. We then filter out false positives using our custom Ghost Filter. Valid crops are preprocessed and fed into a ConvNeXt-Tiny classifier, which predicts the Unicode value. Finally, we map the Unicode mathematically to determine the script."

---

## Slide 6: Phase 1 - High-Resolution Segmentation
**Title:** The Detector: YOLOv8x Optimization
**Layout:** Bullet points on left, hyperparameters table on right.
**Visual:**
| Parameter | Baseline | Final Submission |
| :--- | :--- | :--- |
| `imgsz` | 640 | 1280 |
| `batch` | 8 | 2 |
| `degrees` | 5.0 | 2.0 |
| `scale` | 0.3 | 0.1 |
**Exact Text:**
*   **Resolution is King:** Increased input size to 1280px to rescue small punctuation and modifiers from feature map collapse.
*   **Conservative Augmentation:** Disabled mosaic augmentation late in training. Reduced affine transformations to preserve character topology.

**Speaker Notes:**
"For our detector, we utilized YOLOv8x. Our biggest breakthrough came from realizing that standard YOLO augmentations—like heavy rotation and scaling—destroy handwritten character topology. By dramatically reducing affine augmentations and doubling our input resolution to 1280, we successfully detected tiny Bengali modifiers that previously vanished in the feature maps."

---

## Slide 7: Phase 2 - Combating Noise
**Title:** Precision Engineering: The Ghost Filter
**Layout:** Left side text, right side before/after image representations.
**Visual (Describe):** A visual of a YOLO bounding box drawn around an empty patch of white paper, crossed out with a red X.
**Exact Text:**
*   **The Problem:** Low confidence thresholds necessary for faded ink resulted in YOLO hallucinating boxes in empty margins.
*   **The Solution:** Intensity Variance Filtering.
*   **Mechanism:** Extract raw pixel crop $\rightarrow$ Convert to Grayscale $\rightarrow$ Compute Standard Deviation.
*   **Result:** Programmatically deleted >90% of false-positive margin artifacts, immediately boosting our Hungarian match score.

**Speaker Notes:**
"Because we had to lower our confidence threshold to catch faded ink, YOLO began hallucinating bounding boxes in empty white margins. To fix this without retraining, we engineered a deterministic 'Ghost Filter'. We analyzed the pixel variance of every crop. If it was perfectly flat white paper, we deleted the box. This algorithmically wiped out our false positive penalty."

---

## Slide 8: Phase 3 - Recognition & Script Mapping
**Title:** Lightweight Recognition: ConvNeXt-T
**Layout:** Split layout. 
**Visual:**
```mermaid
graph TD
    A[Crop] --> B[Adaptive Hist Equalization]
    B --> C[ConvNeXt-Tiny]
    C --> D[Unicode Hex]
    D -.-> E((Deterministic Script Mapping))
```
**Exact Text:**
*   **Pre-processing:** Adaptive Histogram Equalization (CLAHE) to normalize varying pen ink intensity.
*   **Pure Image Classification:** Replaced slow sequence-to-sequence OCR with static image classification against a Unicode dictionary.
*   **Zero-Shot Script ID:** Extracted script classification deterministically by mapping Unicode outputs directly to Bengali or English blocks.

**Speaker Notes:**
"For recognition, we passed the clean crops into a ConvNeXt-Tiny model. Because our bounding boxes were so tight, recognition became a simple, highly accurate image classification problem. We also saved massive compute by skipping script classification entirely—if ConvNeXt output a Bengali Unicode value, we mathematically mapped it to the Bengali script without needing a separate neural network."

---

## Slide 9: Experimental Ablations
**Title:** Ablation Study & Metric Progression
**Layout:** Large central table. Clean borders, dark blue header.
**Visual:**
| Architecture Changes | Local Valid | Score |
| :--- | :--- | :--- |
| YOLOv8s (640px) | 0.412 | 0.405 |
| YOLOv8x (1280px) | 0.589 | 0.570 |
| + ConvNeXt-T Classifier | 0.612 | 0.601 |
| **+ Ghost Filter Tuning (Final)** | **0.661** | **0.656** |
| *Failed: WBF Ensemble* | *0.640* | *0.632* |

**Exact Text:**
*   Resolution bump yielded the highest marginal return (+0.165 LB).
*   Algorithmic post-processing proved highly competitive against raw neural network scaling.

**Speaker Notes:**
"This table tells the story of our competition. Bumping YOLO from 640 to 1280 gave us massive gains. But notice the bottom line: our attempt to ensemble multiple YOLO models using Weighted Box Fusion actually dropped our score. The ensemble created overlapping duplicate boxes that the Hungarian metric severely penalized. Knowing when to abandon an ensemble was crucial."

---

## Slide 10: Engineering Challenges Overcome
**Title:** Dead Ends and Debugging
**Layout:** 3x2 grid of bullet points.
**Visual (Describe):** Small dark blue checkmarks next to each resolved challenge.
**Exact Text:**
*   **Challenge:** Bengali Matra Overlap.
    **Fix:** Relaxed NMS IoU thresholds to allow dense overlapping boxes.
*   **Challenge:** Hidden Test Set Crashes.
    **Fix:** Implemented mathematical coordinate clamping and robust try/except logic for out-of-bounds crops.
*   **Challenge:** Overfitting on Synthetic Data.
    **Fix:** Anchored training strictly to human-annotated distributions.

**Speaker Notes:**
"We faced several roadblocks. Bengali horizontal lines, or matras, caused characters to heavily overlap. We had to carefully relax our NMS thresholds to prevent the network from deleting valid adjacent letters. We also had to defensively program our crop extraction logic with coordinate clamping, preventing our notebook from crashing on edge cases in the hidden test set."

---

## Slide 11: Future Improvements
**Title:** Path to State-of-the-Art
**Layout:** Four distinct quadrants or columns.
**Visual:** Minimalist icons (if required) or just clean headers.
**Exact Text:**
1.  **RT-DETR Integration:** Utilizing Real-Time Detection Transformers to leverage global image context for dense character resolution.
2.  **Segmentation-Assisted Bounding:** Training a parallel mask-head to regress tighter bounding boxes via pixel-perfect boundaries.
3.  **Linguistic Priors:** Implementing an RNN/Transformer language model to correct Unicode outputs based on n-gram probabilities.

**Speaker Notes:**
"If we had an extra month, we would transition our detector to RT-DETR. Transformers naturally excel at global context, which would inherently solve overlapping Bengali characters better than standard NMS. We would also integrate a lightweight language model to correct our Unicode predictions based on Bengali grammatical rules."

---

## Slide 12: Conclusion
**Title:** Why Our Solution Works
**Layout:** Large centered text. High impact.
**Visual:** None. 
**Exact Text:**
*   **Precision over Recall:** Mastered the Hungarian matching metric.
*   **Deterministic Post-Processing:** Lightweight, unbreakable algorithmic filters.
*   **Computational Efficiency:** Minimal pipeline complexity enabling robust inference.
*   **Final Score:** 0.65648

**Speaker Notes:**
"In conclusion, we achieved our high-tier performance not by blindly stacking models, but by deeply understanding the evaluation metric. We prioritized spatial precision, utilized deterministic post-processing over complex neural networks, and built a pipeline that is robust, fast, and easily deployable. Thank you, and we open the floor to your questions."
