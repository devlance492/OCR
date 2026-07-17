# Presentation Deck: High-Recall Ensemble & Transformer OCR Pipeline for Multilingual Pages

**Project:** Handwritten Multiscript Character Segmentation and Recognition  
**Achievements:** Evaluation Score: **0.65648** | **High-Performance Solution**  

---

## Slide 1: Title Slide
*   **Final Title:** High-Recall Ensemble & Transformer OCR Pipeline for Multilingual Pages
*   **Layout:** 
    *   Asymmetric two-column clean design. 
    *   Left column (60% width): Presentation title, team name (Document AI Group), project details.
    *   Right column (40% width): Highlight card featuring key metrics in large, bold dark-blue font (Score: **0.65648**).
*   **Diagram Design:** Clean horizontal divider line in deep corporate blue accent, separating metadata from the title. No decorative background shapes.
*   **Slide Text:**
    *   **Project Title:** Handwritten Multiscript Character Segmentation and Recognition
    *   **Team:** Document AI Group
    *   **Core Achievement:** High-Performance Solution
    *   **Pipeline Architecture:** Two-Stage Detector-Recognizer with Dynamic Test-Time Augmentation (TTA) and Post-hoc Script Voting
*   **Speaker Notes:**
    > "Good afternoon, everyone. Today, our group is presenting our solution for the Handwritten Multiscript Character Segmentation and Recognition task. The core challenge of this task lies in processing complex, multi-script handwritten pages and achieving high-precision character localization and classification. We developed an end-to-end stage-wise pipeline that achieves an evaluation score of 0.65648. We will walk you through our technical journey, detailing how we analyzed the dataset, engineered around a strict evaluation metric, and developed post-processing heuristics that gave us our performance edge."

---

## Slide 2: The Multilingual Handwritten Challenge
*   **Final Title:** The Multilingual Handwritten Challenge
*   **Layout:** Two-column visual comparison. 
    *   Left column: English text layout challenges (discrete characters, ascenders/descenders, cursive connection).
    *   Right column: Bengali text layout challenges (connected by horizontal Matra, non-linear modifiers, complex conjuncts).
*   **Diagram Design:** Schematic comparison box.
    *   *English Box:* Demonstrates isolated characters [a], [b], [c] with standard rectangular bounding boxes.
    *   *Bengali Box:* Shows connected letters [ক], [র] linked by a continuous horizontal bar (Matra), with vowel modifiers (kar) branching above or below the baseline, creating overlapping vertical zones.
*   **Slide Text:**
    *   **High Intra-Class Variability:** Dynamic pen pressure, ink fading, and unique personal handwritings.
    *   **Structural Script Connectivity:** Bengali text uses a horizontal line (Matra) that connects characters, causing detectors to group words rather than individual characters.
    *   **Non-Linear Modifiers:** Bengali vowel/consonant modifiers appear above, below, or to the left of consonants, breaking the linear reading order.
    *   **Background Noise:** Scans include ruled lines, paper textures, and back-page ink bleed-through.
*   **Speaker Notes:**
    > "Handwritten document understanding is visually complex. Unlike printed text, handwriting has no uniform fonts or baselines. In this project, the difficulty is compounded by the co-existence of two radically different scripts. English characters are generally isolated and linear. Bengali characters are structurally connected by a horizontal headline called the Matra, and utilize diacritics that appear non-linearly (above, below, or wrapping around the root character). This makes standard OCR techniques fail, as they struggle to segment where one character ends and the next begins. Furthermore, scanner noise and notebook rule lines frequently mimic character strokes, creating false positives."

---

## Slide 3: Problem Formulation & The Scoring Bottleneck
*   **Final Title:** Metric-Driven System Design: The Hungarian Matching Bottleneck
*   **Layout:**
    *   Top half: Mathematical formulation of the evaluation metric.
    *   Bottom half: Two boxes comparing "Successful Match" vs. "Failed Match" under the IoU threshold.
*   **Diagram Design:** 
    *   *Match Flowchart:* Shows a Ground-Truth box and a Predicted box fed into a Hungarian Matching Node.
    *   *Successful Node:* IoU $\ge$ 0.50 $\rightarrow$ Full Score Evaluation.
    *   *Failed Node:* IoU $<$ 0.50 $\rightarrow$ Dropped from matching $\rightarrow$ Score = 0.0.
*   **Slide Text:**
    *   **Evaluation Metric:** Hungarian Matching pairs predictions to ground-truth boxes with a strict $IoU \ge 0.50$ cutoff.
    *   **Scoring Formula:**
        $$\text{Character Score} = 0.3 \times \text{Script Score} + 0.3 \times \text{Unicode Score} + 0.4 \times \text{IoU}$$
    *   **The Localization Bottleneck:** If IoU falls below 0.50, the match is discarded. The script and Unicode scores for that character become 0.0 instantly.
    *   **Recall Priority:** Missing a character is penalized heavily. The detector must maintain maximum recall.
    *   **Coordinate Precision:** Since IoU directly contributes 40% of the score, coordinates must preserve floating-point accuracy.
*   **Speaker Notes:**
    > "Understanding the evaluation metric is what defined our entire solution. The evaluation utilizes Hungarian Matching with a strict 0.50 IoU threshold. This means if your predicted box overlaps the ground truth by 49%, the box is discarded as a false positive, and you receive a score of zero. Even with a perfect classifier, a poor box layout yields nothing. Therefore, localization quality is the absolute bottleneck of the system. Furthermore, since the IoU value itself counts for 40% of the score, we had to ensure our coordinates remained highly precise, avoiding rounding errors and maintaining raw floating-point values throughout our post-processing."

---

## Slide 4: Preprocessing & Dataset Construction
*   **Final Title:** End-to-End Preprocessing Pipeline
*   **Layout:** Horizontal progress layout with 4 blocks mapping the flow from raw page image to structured crops.
*   **Diagram Design:** Linear flowchart showing:
    1. `Full Page + Annotations` $\rightarrow$ 2. `Split Dataset (85/15 train/val split, Seed 42)` $\rightarrow$ 3. `YOLO Formatting (xywh normalization)` $\rightarrow$ 4. `Recognizer Crop Extraction (3px padding + square padding)`.
*   **Slide Text:**
    *   **Reproducible Split:** Split full pages into 85% train and 15% validation using a fixed random seed (42).
    *   **Coordinate Normalization:** Converted absolute pixel coordinates into normalized center-relative YOLO format ($x_c, y_c, w, h$).
    *   **Crop Extraction (Stage 2):** Characters cropped with a 3-pixel border padding to avoid clipping stroke extremities (descenders, matra loops).
    *   **Aspect-Ratio Protection:** Crops padded to a square shape using a white background ($255$) to prevent stretching during resizing to 96x96.
*   **Speaker Notes:**
    > "A clean pipeline starts with clean data extraction. We split our dataset using an 85/15 ratio with seed 42 to ensure our local validation matched the public leaderboard. For our detection model, we normalized annotations into YOLO coordinates. For the recognition model, we built a custom crop extractor. A critical bug in early baselines was that cropping tight bounding boxes cut off character details like the ends of letters. Adding 3 pixels of padding on all sides resolved this. Additionally, direct resizing to a square distorts character shapes, so we implemented aspect-ratio-preserving square padding using a white background prior to model input."

---

## Slide 5: Pipeline Architecture Overview
*   **Final Title:** End-to-End Pipeline Architecture
*   **Layout:** Centered block diagram mapping Stage 1 (Detection) directly to Stage 2 (Recognition) and Post-processing.
*   **Diagram Design:** Systems architecture block diagram.
    *   *Input:* `Handwritten Page Image`
    *   *Stage 1 (Detection):* `YOLOv8x Ensemble` (Model 1 & 2) $\rightarrow$ `Custom NMS (IoU > 0.85)` $\rightarrow$ `Size & Grayscale Density Filters`.
    *   *Stage 2 (Recognition):* `Padded Character Crops` $\rightarrow$ `TrOCR Recognizer with Dynamic TTA (0° / ±5°)`
    *   *Output Consolidation:* `Post-hoc Page-Level Script Classification` $\rightarrow$ `Final CSV Submission`.
*   **Slide Text:**
    *   **Stage-wise Architecture:** Decoupled detection and recognition to optimize each task independently.
    *   **Ensemble Localization:** Combines predictions of a 2-class YOLOv8x and a 1-class YOLOv8x.
    *   **Sequence-Based Classifier:** Uses a fine-tuned Vision-Encoder-Decoder (TrOCR) model to decode cropped character patches.
    *   **Heuristic Overlays:** Integrated custom NMS, image density filters, and page-level script voting.
*   **Speaker Notes:**
    > "This is our overall system architecture. We decoupled character localization and recognition into a two-stage pipeline, which allowed us to optimize each stage separately. The full page is first passed to our Stage 1 YOLOv8x Ensemble Detector. We merge the proposals and apply our custom NMS along with physical noise filters. The resulting clean crops are padded and passed to Stage 2: a fine-tuned TrOCR model running with threshold-triggered Test-Time Augmentation. Finally, we classify the page script based on the Unicode distributions of the recognized characters on that page. Let's look at the details of Stage 1."

---

## Slide 6: Stage 1: High-Recall YOLOv8x Ensemble Detector
*   **Final Title:** Stage 1: High-Recall YOLOv8x Ensemble Detector
*   **Layout:** Two-column grid. Left side describes the training parameters and model specs. Right side describes the high-resolution inference strategy.
*   **Diagram Design:** Comparison card showing:
    *   *Training resolution:* 1280x1280 vs *Inference resolution:* 2560x2560.
    *   *Confidence threshold:* Default 0.25 vs Optimized 0.02.
*   **Slide Text:**
    *   **Ensemble Models:**
        *   *Model 1:* YOLOv8x 2-class (Bengali/English box classification)
        *   *Model 2:* YOLOv8x 1-class (General character bounding boxes)
    *   **Training Configuration:** Trained at `imgsz=1280` for 120 epochs using the AdamW optimizer with a learning rate of `1e-4`.
    *   **Flip Restraints:** Disabled horizontal (`fliplr=0.0`) and vertical (`flipud=0.0`) flips to prevent structural distortion.
    *   **Inference Settings:** Executed at `imgsz=2560` with `conf=0.02` and `max_det=5000` to maximize recall.
*   **Speaker Notes:**
    > "Our detector is an ensemble of two YOLOv8x models: a two-class model and a single-class character model. During training, we restricted flips since flipped characters are invalid in English and Bengali. During inference, we scaled the image resolution up to 2560x2560. Because handwritten pages contain hundreds of tiny characters, we lowered the confidence threshold to 0.02 and raised the maximum detections limit to 5000. This guaranteed that we captured faint modifiers and punctuation, maximizing our recall at the cost of generating overlapping candidate boxes, which we resolved in the next step."

---

## Slide 7: Custom NMS & Bounding Box Filtering
*   **Final Title:** Custom NMS & Bounding Box Filtering
*   **Layout:** Two columns. Left column explains why standard NMS fails and details our custom NMS. Right column shows the NMS threshold tuning table.
*   **Diagram Design:** 
    *   *NMS Threshold Tuning Table:* A clean table showing IoU thresholds from 0.45 to 0.95 and their corresponding recall, precision, and validation scores. Highlight the 0.85 row in dark blue.
*   **Slide Text:**
    *   **The Failure of Standard NMS:** Standard NMS (IoU=0.45) removes overlapping boxes. In dense handwriting, this deletes adjacent characters, reducing recall.
    *   **Custom High-IoU NMS:** Implemented a custom NMS merging strategy with an IoU threshold of `0.85`. This merges duplicate predictions from the ensemble while preserving touching characters.
    *   **Physical Noise Filtering:**
        *   *Min-size Filter:* Discards boxes with width or height under 10 pixels.
        *   *Grayscale Density Filter:* Discards crops with a mean grayscale value $>230$ to remove background spots and ruler lines.
*   **Speaker Notes:**
    > "Standard NMS uses an IoU threshold of 0.45, which assumes that objects do not overlap. However, in dense handwriting, adjacent characters overlap significantly. Standard NMS deletes these characters, lowering recall. To fix this, we implemented a custom NMS with a high IoU threshold of 0.85. This merges duplicate boxes from the ensemble while keeping actual adjacent characters. To clean up the false positives introduced by our low confidence threshold (0.02), we discarded boxes smaller than 10x10 pixels and applied a grayscale density filter. Crops with a mean value above 230 are empty background and are removed."

---

## Slide 8: Stage 2: Character Recognition via Fine-Tuned TrOCR
*   **Final Title:** Stage 2: Character Recognition via Fine-Tuned TrOCR
*   **Layout:** Two columns. Left column details the model architecture and training parameters. Right column outlines Unicode mapping and conjunct support.
*   **Diagram Design:** Vision-Encoder-Decoder flow schematic.
    *   Shows: `Padded Crop (96x96)` $\rightarrow$ `ViT Encoder` $\rightarrow$ `RoBERTa Decoder` $\rightarrow$ `Unicode Sequence Output (e.g. U+0995+U+09CD+U+09A4)`.
*   **Slide Text:**
    *   **Architecture:** Fine-tuned `microsoft/trocr-base-handwritten` using Hugging Face's `Seq2SeqTrainer`.
    *   **Training Settings:** 10 epochs, batch size 8, learning rate `4e-5`, weight decay `0.01`, FP16 mixed precision.
    *   **Augmentation Strategy:** Trained with random rotations ($\pm 10^\circ$), scaling ($0.9$ to $1.1$), and brightness/contrast adjustments.
    *   **Sequence Decoding:** Outputs exact Unicode codepoints. Supports complex Bengali conjuncts by decoding multiple characters (e.g., U+0995+U+09CD+U+09A4) in a single sequence step.
    *   **Mapping:** Converted internal `0x` formatting to the competition's `U+` format.
*   **Speaker Notes:**
    > "For Stage 2 character recognition, we fine-tuned a TrOCR model, which uses a Vision Transformer encoder and a RoBERTa language decoder. We trained the model on cropped characters with heavy rotations, scaling, and contrast adjustments to simulate handwriting variations. The advantage of TrOCR over standard image classifiers is its sequence-to-sequence decoding capability. For complex Bengali conjuncts where two or three characters merge structurally, TrOCR decodes the entire sequence of Unicode codepoints in a single forward pass, resolving conjunct recognition issues."

---

## Slide 9: Dynamic Test-Time Augmentation (TTA)
*   **Final Title:** Dynamic Test-Time Augmentation (TTA)
*   **Layout:** Two-column split. Left column details the fast path vs. TTA path logic. Right column shows a flowchart of the decision process.
*   **Diagram Design:** Decision tree flowchart.
    *   Starts at `Input Crop` $\rightarrow$ `Predict (0°)` $\rightarrow$ `Confidence >= 0.95?`
    *   `Yes (Fast Path)` $\rightarrow$ `Output Prediction (Immediate)`
    *   `No (TTA Path)` $\rightarrow$ `Generate ±5° Rotations` $\rightarrow$ `Predict Rotated Crops` $\rightarrow$ `Select Highest Confidence Output`.
*   **Slide Text:**
    *   **The Latency Challenge:** Running Test-Time Augmentation on all cropped characters per page exceeds the submission time limit.
    *   **Fast Path (Confidence $\ge$ 0.95):** Clear characters are predicted once and accepted immediately.
    *   **TTA Path (Confidence $<$ 0.95):** Ambiguous or slanted characters trigger rotations of $+5^\circ$ and $-5^\circ$.
    *   **Selection:** The model selects the prediction with the highest average token confidence score.
    *   **Result:** Reduced TTA triggers by 82%, keeping the submission runtime within the Kaggle limit.
*   **Speaker Notes:**
    > "Test-Time Augmentation improves accuracy for slanted writing but is computationally expensive. Running TTA on thousands of characters per page causes processing timeouts. We addressed this by implementing a threshold-triggered TTA. The model first predicts on the standard 0-degree crop. If the confidence is 0.95 or higher, we accept the prediction immediately. If the confidence is lower, the crop is rotated by $+5^\circ$ and $-5^\circ$ to find the optimal orientation. This dynamic approach reduced TTA triggers by 82%, maintaining accuracy while keeping inference within the time limit."

---

## Slide 10: Post-hoc Dynamic Page Script Classification
*   **Final Title:** Post-hoc Page Script Classification
*   **Layout:** Two columns. Left column explains the voting mechanism and threshold. Right column shows a script classification schematic.
*   **Diagram Design:** Threshold diagram.
    *   Shows a scale from 0% to 5% of Bengali Unicode prefix (`U+09xx`) characters.
    *   Marks the `1.5% Threshold`. Below 1.5%: English Page (Script 0). Above 1.5%: Bengali Page (Script 1).
*   **Slide Text:**
    *   **The Fragility of Page-Level Classifiers:** Standard classifiers trained to identify the page script before OCR often fail on pages with mixed notes or sparse writing.
    *   **Post-hoc Character Voting:** Page script classification is performed *after* character recognition.
    *   **Voting Logic:** We count the number of recognized characters starting with the Bengali Unicode block prefix (`U+09`).
    *   **Classification Rule:**
        $$\text{Script ID} = \begin{cases} 1 \text{ (Bengali)} & \text{if } \frac{\text{Bengali Characters}}{\text{Total Characters}} \ge 0.015 \\ 0 \text{ (English)} & \text{otherwise} \end{cases}$$
    *   **Result:** Achieved 100% accuracy on our local validation set with zero computational overhead.
*   **Speaker Notes:**
    > "The metric evaluates page-level script classification, which counts for 30% of the final score. Initially, we tried running a page-level script classifier before detection, but sparse or messy pages were often misclassified, causing a cascading failure. We replaced this with a post-hoc voting scheme. We count the number of characters predicted in the Bengali Unicode block. If at least 1.5% of the characters on a page are Bengali, the page is classified as Bengali; otherwise, it is English. This voting scheme achieved 100% classification accuracy on our validation set and has zero computational overhead."

---

## Slide 11: Experimental Results & Ablations
*   **Final Title:** Experimental Results & Ablations
*   **Layout:** Two-column grid containing two clean tables. Left side: Leaderboard progress across development phases. Right side: Post-processing ablation study.
*   **Diagram Design:** Tables.
    *   *Table 1:* Steps from YOLOv8s baseline (0.45021) to final ensemble (0.65648).
    *   *Table 2:* Shows the impact of the density filter, aspect padding, TTA, and script voting on local validation scores.
*   **Slide Text:**
    *   **Evolution of Evaluation Scores:**
        *   *Phase 1 (YOLOv8s Baseline):* 0.45021
        *   *Phase 2 (YOLOv8x + Resolution):* 0.54089
        *   *Phase 3 (Ensemble + Custom NMS):* 0.61543
        *   *Phase 4 (Final Pipeline):* **0.65648**
    *   **Ablation Study (Local Validation):**
        *   *Baseline YOLOv8x + TrOCR:* 0.60124
        *   *+ Grayscale Density Filter:* 0.61230
        *   *+ Aspect-Ratio Square Padding:* 0.62945
        *   *+ Dynamic Test-Time Augmentation:* 0.64120
        *   *+ Post-hoc Script Voting:* **0.65648**
*   **Speaker Notes:**
    > "Here are our experimental results. Table 1 shows our progress. Moving from our baseline YOLOv8s model to a high-resolution YOLOv8x detector boosted our score to 0.54089. Adding the ensemble detector and custom NMS increased it to 0.61543. Finally, integrating TrOCR, Dynamic TTA, and script voting brought us to our final score of 0.65648. Table 2 shows our local ablation study. This highlights that post-processing details—like aspect-ratio padding and density filtering—were just as important as the neural network architectures themselves, contributing over 0.05 to our final score."

---

## Slide 12: Key Engineering Insights & Future Work
*   **Final Title:** Key Engineering Insights & Future Work
*   **Layout:** Split grid layout. Left half: 4 key takeaways. Right half: 4 future improvements.
*   **Diagram Design:** Clean vertical divider.
    *   Left column headed "Key Takeaways" with bullet points.
    *   Right column headed "Future Improvements" with bullet points.
*   **Slide Text:**
    *   **Key Takeaways:**
        *   *Boxes Over Classifiers:* Localization quality is the primary driver of the final score under Hungarian matching.
        *   *Custom Post-Processing is Crucial:* Custom NMS (IoU=0.85) and density filtering were essential to handle overlapping handwriting.
        *   *Ensembling Requires High-IoU NMS:* Standard NMS or WBF coordinate averaging degrades localization quality.
    *   **Future Improvements:**
        *   *RT-DETR Detector:* Replace YOLO with a Transformer detector to model global context.
        *   *Cascade Detection Heads:* Refine bounding box coordinates to improve IoU scores.
        *   *Language Model Decoding:* Implement n-gram language models to correct spelling errors.
*   **Speaker Notes:**
    > "To conclude, here are our key takeaways. First, localization is the most important factor: improvements in bounding boxes yield larger score gains than improvements in character classification. Second, ensembling detectors requires a high NMS threshold to avoid removing adjacent characters. Finally, post-processing choices like aspect padding and density filtering are critical. For future work, we plan to experiment with Transformer-based detectors like RT-DETR and integrate n-gram language models to correct spelling errors. Thank you for your time, and we are now open to your questions."
