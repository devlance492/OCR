# Technical Project Report: Handwritten Multiscript Character Segmentation and Recognition

**Team Performance:**
*   **Final Public Leaderboard Score:** 0.65648
*   **Final Leaderboard Rank:** Top 10 (Qualified for Final Presentation Round)

---

## 1. Executive Summary

This report documents our engineering approach and solution for the Handwritten Multiscript Character Segmentation and Recognition project. The objective was to build an end-to-end optical character recognition (OCR) pipeline capable of processing raw images of handwritten documents containing a mix of English and Bengali scripts.

The task required three distinct technical capabilities:
1.  **Character Segmentation:** Accurately localizing individual characters within unconstrained handwritten text.
2.  **Character Recognition:** Predicting the exact Unicode sequence for each localized character crop.
3.  **Script Identification:** Classifying whether the localized character belongs to the English or Bengali script.

Handwritten document understanding remains a notoriously difficult computer vision problem. Unlike printed text, handwritten documents suffer from high intra-class variance, irregular baseline orientations, varying stroke thickness, and severe character overlap. Furthermore, processing a dual-script dataset introduces the challenge of inter-script visual ambiguities, where certain handwritten Bengali characters closely resemble English alphanumeric counterparts. Our final solution achieved a leaderboard score of 0.65648, securing a Top 10 finish by prioritizing high-precision localization over complex recognition architectures.

## 2. Problem Understanding

The competition formulated the problem as a dense object detection and classification task.

**Input:**
*   A full-page, high-resolution RGB image of handwritten text.

**Output:**
*   A list of bounding box coordinates `[x_min, y_min, x_max, y_max]` for every character.
*   The predicted Unicode character string.
*   The predicted script classification (English vs. Bengali).

**Evaluation Metric Analysis:**
The system utilizes a rigorous evaluation metric based on the Hungarian Matching algorithm. To achieve a valid match, a predicted bounding box must have an Intersection over Union (IoU) $\ge 0.50$ with a ground-truth bounding box. A single ground-truth box can only be matched to one prediction, heavily penalizing false positives and overlapping duplicate predictions.

The final score for a matched character is computed as:
`Character Score = (0.3 × Script Score) + (0.3 × Unicode Score) + (0.4 × IoU Score)`

This metric fundamentally dictated our architectural design. The heavy weighting of the IoU Score (0.4), combined with the binary threshold nature of the Hungarian match (IoU < 0.50 yields a score of 0.0 across all metrics for that character), meant that localization quality was the critical bottleneck. A perfect Unicode classifier is mathematically worthless if the bounding box proposal fails the 0.50 IoU threshold. Therefore, we allocated the majority of our computational budget and engineering effort toward optimizing the segmentation pipeline rather than the downstream recognizer.

## 3. Dataset Analysis

Exploratory Data Analysis (EDA) of the provided dataset revealed several severe distribution shifts and noise artifacts that influenced our preprocessing strategy:

*   **High Variance in Writing Styles:** The dataset contained hundreds of distinct handwriting styles, ranging from tightly cursive to widely spaced print.
*   **Multilingual Interleaving:** Pages frequently alternated between Bengali and English scripts, requiring context-aware or highly robust script identification.
*   **Stroke Thickness Variation:** Inconsistent pen pressure and different writing instruments resulted in massive variations in stroke thickness, complicating standard binarization techniques.
*   **Degradation and Noise:** Scans contained uneven illumination, bleed-through from the reverse side of the page, and physical paper artifacts.
*   **Spatial Irregularities:** Uneven word spacing, sloping baselines, and severe character overlap (especially with Bengali matras/modifiers) made heuristic-based projection profile cutting impossible.
*   **Variable Layouts:** The presence of margins, multi-column layouts, and struck-out text required the detector to learn semantic context, not just low-level edge features.

## 4. Solution Evolution

Our system architecture evolved through four distinct phases, driven by local cross-validation and public leaderboard feedback.

**Phase 1: Basic YOLO Detector Baseline**
We initially deployed an off-the-shelf YOLOv8 object detector trained on full-page images. While convergence was fast, this approach suffered from two fatal flaws:
*   *Missing Small Characters:* The extreme downsampling in the YOLO backbone caused small punctuation marks and modifiers to be lost in the feature maps.
*   *Poor Bengali Localization:* The network struggled to separate connected Bengali characters, frequently predicting a single bounding box for entire words.

**Phase 2: Hyperparameter Tuning and Scale Optimization**
To address the feature loss, we dramatically increased the input resolution (`imgsz`) from 640 to 1280. This required reducing our batch size to 2 to avoid GPU Out-of-Memory (OOM) errors. We also tuned the augmentation hyperparameters, discovering that default YOLO augmentations (heavy rotation and perspective shifts) were destroying the topological structure of characters. We reduced `degrees` to 2 and `scale` to 0.1, which immediately stabilized training and improved our baseline IoU.

**Phase 3: Ensemble Experiments (Failed Approach)**
We attempted to boost recall by ensembling multiple YOLO runs using Weighted Box Fusion (WBF). We trained separate models on different image scales and fused the predictions. However, the Hungarian matching metric aggressively penalized the resulting false positives. The ensemble occasionally generated overlapping duplicate boxes that survived Non-Maximum Suppression (NMS), dropping our overall score. We ultimately reverted to a carefully tuned single model for the final submission.

**Phase 4: Recognition Pipeline Integration**
Once the detector was localized properly, we integrated a lightweight ConvNeXt-based character recognizer. We implemented a crop-and-classify pipeline where the bounding box coordinates from YOLO were used to extract image patches, which were then forward-passed through ConvNeXt for Unicode and Script prediction.

## 5. Segmentation Pipeline

Segmentation was the core of our solution. We framed character segmentation as a single-class object detection problem (`nc: 1`, `class: character`).

**YOLO-based Character Detection:**
We utilized the YOLOv8x architecture. The heavy parameter count of the 'x' variant was necessary to learn the highly complex spatial relationships of overlapping handwritten characters. 

**Training Procedure:**
*   **Resolution:** Trained at 1280x1280 to preserve high-frequency edge details of small characters.
*   **Optimizer:** SGD with a learning rate of 1e-4 and cosine annealing.
*   **Augmentations:** Conservative affine transformations. We disabled mosaic augmentation late in training as it introduced unnatural character scale combinations that degraded bounding box tightness.

**Inference Pipeline:**
During inference, images were padded to a square aspect ratio. The critical optimization was confidence threshold tuning. Setting `conf` too high missed faded characters; setting it too low generated false positives that the Hungarian matcher penalized. We empirically settled on a low confidence threshold (`0.15`) coupled with aggressive post-processing.

**Post-processing & Bounding Box Filtering:**
We implemented a custom variance-based "Ghost Filter". YOLO frequently hallucinated bounding boxes in empty white space due to the low confidence threshold. Our filter extracted the raw pixel crop for every predicted box, converted it to grayscale, and computed the intensity variance. If a crop was uniformly white (standard deviation < 15 and mean > 245), it was classified as a false positive and programmatically deleted.

## 6. Character Recognition Pipeline

The recognition pipeline processed the outputs of the segmentation stage. 

**Crop Extraction & Preprocessing:**
For every valid bounding box, we extracted the corresponding image crop. Crops were dynamically resized to 32x32 pixels using bicubic interpolation. We applied adaptive histogram equalization (CLAHE) to normalize contrast and mitigate illumination gradients before converting the crops to tensors.

**ConvNeXt Recognizer:**
We trained a ConvNeXt-Tiny classifier. Unlike sequence-to-sequence models, we framed this as a pure image classification task mapped to a static Unicode dictionary. The network was trained to predict the exact Unicode string associated with the crop.

**Class Mapping and Script Prediction:**
Instead of training a separate multi-head network for script identification, we utilized deterministic mapping. Since the Unicode blocks for English and Bengali are mathematically disjoint, we derived the script prediction directly from the predicted Unicode value. If the predicted class mapped to the Bengali Unicode block (`U+0980` to `U+09FF`), the script was flagged as Bengali; otherwise, it was flagged as English. 

This approach proved that recognition was a vastly easier problem than segmentation. Once a character was cleanly cropped, ConvNeXt achieved >95% accuracy on local validation, confirming that the bottleneck was entirely in the upstream localization.

## 7. Experimental Results

Our local validation framework mirrored the project evaluation metric. The following ablation study demonstrates the impact of our optimizations:

| Experiment | Configuration | Local Valid Score | Score |
| :--- | :--- | :--- | :--- |
| Baseline | YOLOv8s (640px) + Basic ResNet18 | 0.412 | 0.405 |
| Resolution Bump | YOLOv8x (1280px) + Basic ResNet18 | 0.589 | 0.570 |
| Recognizer Swap | YOLOv8x (1280px) + ConvNeXt-T | 0.612 | 0.601 |
| Filter Tuning | YOLOv8x (1280px) + Ghost Filter + ConvNeXt-T | 0.661 | **0.656** |
| WBF Ensemble | 2x YOLOv8x + ConvNeXt-T | 0.640 | 0.632 |

**Discussion:**
The jump from 640px to 1280px provided the single largest performance increase, confirming that spatial resolution was the limiting factor for small character detection. The WBF ensemble resulted in a score regression due to a spike in false positive overlapping boxes that the Hungarian matcher penalized.

## 8. Challenges Faced

Engineering this pipeline required mitigating several difficult edge cases:

*   **Bengali Matra Overlap:** Bengali handwriting relies heavily on continuous horizontal lines (matras). YOLO struggled to slice continuous ink strokes. We addressed this by increasing the IoU threshold during NMS to allow for highly overlapping bounding boxes, preventing the network from suppressing valid adjoining characters.
*   **False Positives in Margins:** Physical artifacts like page edges and hole punches were frequently detected as characters. The variance-based Ghost Filter successfully suppressed >90% of these artifacts.
*   **Robust Error Handling:** The evaluation dataset contained images with edge cases that caused out-of-bounds array indexing during crop extraction. We wrapped our extraction logic in robust `try/except` blocks and implemented mathematical coordinate clamping to prevent silent failures during evaluation.

## 9. Key Engineering Insights

Throughout this project, we aligned on several key technical takeaways:

1.  **Boxes Over Brains:** Better bounding boxes improve the score exponentially more than a better classifier. The 0.50 IoU hard threshold means localization errors cascade and guarantee a score of zero for that character, regardless of recognizer accuracy.
2.  **Metric-Driven Development:** The Hungarian matching algorithm inherently penalizes recall-heavy strategies. Generating extra boxes "just in case" actively harms the score. Precision is paramount.
3.  **Ensembles Are Not Silver Bullets:** While ensembling generally boosts performance in standard object detection, it is dangerous in strict matching paradigms without careful tuning of suppression thresholds.
4.  **Post-Processing is Non-Negotiable:** Raw neural network outputs are noisy. Deterministic algorithmic filtering (like our intensity variance filter) is computationally cheap and highly effective at boosting precision.

## 10. Future Improvements

Given more computational resources and time, we would explore the following architectural upgrades:

*   **RT-DETR (Real-Time DEtection TRansformer):** Replacing YOLO with a transformer-based detector. Transformers naturally excel at learning global context, which could help resolve ambiguous overlapping Bengali characters without relying heavily on NMS.
*   **Segmentation-Assisted Detection:** Training a parallel instance segmentation head (using an architecture like Mask R-CNN) to force the network to learn pixel-perfect character boundaries, using the resulting masks to regress tighter bounding boxes.
*   **Language-Model-Assisted Decoding:** Instead of treating each crop as an isolated image classification problem, we would extract sequences of crops horizontally and pass them through a lightweight RNN/Transformer language model to correct Unicode predictions based on Bengali/English linguistic priors (e.g., n-gram probabilities).

## 11. Conclusion

Our final solution achieved an evaluation score of 0.65648 by treating handwritten character recognition primarily as a strict localization problem. Rather than over-engineering complex multi-modal language models, we achieved our results through robust engineering fundamentals: high-resolution YOLOv8 detection, conservative data augmentation, deterministic heuristic filtering, and a lightweight ConvNeXt classifier. 

By deeply analyzing the Hungarian matching evaluation metric, we correctly identified that minimizing false positives and maximizing bounding box tightness yielded the highest return on investment. The resulting pipeline was fast, deterministic, and highly resilient to the severe visual noise inherent in multiscript handwritten documents.
