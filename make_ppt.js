const pptxgen = require("pptxgenjs");

// Colors
const NAVY = "0A2540";
const MID_BLUE = "1E3A8A";
const BODY = "333333";
const MUTED = "666666";
const WHITE = "FFFFFF";
const LIGHT_GRAY = "F4F6F9";
const CORAL = "C7254E";
const SUCCESS_GREEN = "0D7A55";

async function main() {
  let pres = new pptxgen();
  pres.layout = 'LAYOUT_WIDE'; // 13.333" x 7.5"
  pres.title = 'Handwritten Multiscript Character Segmentation & Recognition';

  // ─── SLIDE 1: TITLE ───────────────────────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: NAVY };

    // Main heading (subtitle line)
    s.addText("Handwritten Multiscript Character Segmentation & Recognition", {
      x: 0.8, y: 1.4, w: 11.7, h: 1.0,
      fontSize: 22, fontFace: "Trebuchet MS", color: "8BAED8",
      align: "center", bold: false
    });

    // Giant question title
    s.addText("What Happens When 95% of Your Score Depends on\nSomething You Almost Ignored?", {
      x: 0.8, y: 2.5, w: 11.7, h: 2.4,
      fontSize: 34, fontFace: "Trebuchet MS", color: WHITE,
      align: "center", bold: true
    });

    // Team line
    s.addText("Document AI Project  |  Multiscript Handwritten OCR Pipeline", {
      x: 0.8, y: 5.1, w: 11.7, h: 0.5,
      fontSize: 14, fontFace: "Arial", color: "8BAED8",
      align: "center"
    });

    // Score card
    s.addShape(pres.shapes.RECTANGLE, {
      x: 10.0, y: 6.2, w: 2.9, h: 1.0,
      fill: { color: "F4F6F9" }, line: { color: "F4F6F9" }
    });
    s.addText("EVALUATION SCORE: 0.65648", {
      x: 10.1, y: 6.25, w: 2.7, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: NAVY, bold: true, margin: 0
    });
    s.addText("PERFORMANCE: Top-Tier", {
      x: 10.1, y: 6.6, w: 2.7, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: MID_BLUE, margin: 0
    });
  }

  // ─── SLIDE 2: THE TASK ────────────────────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: WHITE };

    // Title
    s.addText("The Task: Read Handwritten Bengali and English Pages", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 26, fontFace: "Trebuchet MS", color: NAVY, bold: true
    });

    // Left column - task cards
    const tasks = [
      { num: "TASK 1", title: "Segment Every Character", body: "Draw a bounding box around each handwritten character." },
      { num: "TASK 2", title: "Recognize the Character", body: "Predict its exact Unicode value (e.g., U+0995)." },
      { num: "TASK 3", title: "Identify the Script", body: "Classify each character as English or Bengali." }
    ];

    tasks.forEach((t, i) => {
      const y = 1.2 + i * 1.7;
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.5, y, w: 5.8, h: 1.45,
        fill: { color: LIGHT_GRAY }, line: { color: LIGHT_GRAY }
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.5, y, w: 0.08, h: 1.45,
        fill: { color: MID_BLUE }, line: { color: MID_BLUE }
      });
      s.addText(t.num, {
        x: 0.7, y: y + 0.12, w: 5.4, h: 0.35,
        fontSize: 10, fontFace: "Courier New", color: MID_BLUE, bold: true, margin: 0
      });
      s.addText(t.title, {
        x: 0.7, y: y + 0.42, w: 5.4, h: 0.38,
        fontSize: 15, fontFace: "Trebuchet MS", color: NAVY, bold: true, margin: 0
      });
      s.addText(t.body, {
        x: 0.7, y: y + 0.82, w: 5.4, h: 0.5,
        fontSize: 12, fontFace: "Arial", color: BODY, margin: 0
      });
    });

    // Right: placeholder box for visualization
    s.addShape(pres.shapes.RECTANGLE, {
      x: 7.0, y: 1.2, w: 5.8, h: 5.1,
      fill: { color: LIGHT_GRAY }, line: { color: "CCCCCC", width: 1 }
    });
    s.addText("[ Prediction Visualization ]\nBounding boxes on handwritten text\n\nprediction_viz/001.jpg", {
      x: 7.0, y: 2.8, w: 5.8, h: 1.5,
      fontSize: 12, fontFace: "Courier New", color: MUTED,
      align: "center", italic: true
    });
  }

  // ─── SLIDE 3: THE WRONG ASSUMPTION ───────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: WHITE };

    s.addText("Our First Assumption Was Wrong", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 26, fontFace: "Trebuchet MS", color: NAVY, bold: true
    });

    // What we assumed - top block
    s.addShape(pres.shapes.RECTANGLE, {
      x: 1.5, y: 1.2, w: 10.3, h: 2.3,
      fill: { color: "FFF5F7" }, line: { color: CORAL, width: 1 }
    });
    s.addText("WHAT WE ASSUMED", {
      x: 1.7, y: 1.3, w: 9.9, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: CORAL, bold: true, margin: 0
    });
    // strikethrough via formatting
    s.addText([
      { text: '"The hardest part is recognizing handwritten characters."', options: { strike: true, italic: true } }
    ], {
      x: 1.7, y: 1.65, w: 9.9, h: 0.45,
      fontSize: 15, fontFace: "Trebuchet MS", color: BODY, margin: 0
    });
    s.addText("We spent 70% of our effort training a better classifier.\nConvNeXt-Small → 768 features → Unicode dictionary.\nResult: 0.45 on the leaderboard.", {
      x: 1.7, y: 2.15, w: 9.9, h: 0.9,
      fontSize: 13, fontFace: "Arial", color: MUTED, margin: 0
    });

    // What was actually true - bottom block
    s.addShape(pres.shapes.RECTANGLE, {
      x: 1.5, y: 3.8, w: 10.3, h: 2.4,
      fill: { color: "F0FFF8" }, line: { color: SUCCESS_GREEN, width: 1 }
    });
    s.addText("WHAT WAS ACTUALLY TRUE", {
      x: 1.7, y: 3.9, w: 9.9, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: SUCCESS_GREEN, bold: true, margin: 0
    });
    s.addText('"The hardest part is drawing the box correctly."', {
      x: 1.7, y: 4.3, w: 9.9, h: 0.45,
      fontSize: 15, fontFace: "Trebuchet MS", color: NAVY, bold: true, italic: true, margin: 0
    });
    s.addText("A perfect classifier scores 0.0 if the bounding box\nfails the 0.50 IoU threshold.", {
      x: 1.7, y: 4.85, w: 9.9, h: 0.9,
      fontSize: 13, fontFace: "Arial", color: BODY, margin: 0
    });
  }

  // ─── SLIDE 4: THE METRIC ──────────────────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: WHITE };

    s.addText("The Metric That Rewired Our Entire Pipeline", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 26, fontFace: "Trebuchet MS", color: NAVY, bold: true
    });

    // Formula box
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.8, y: 1.1, w: 11.7, h: 1.1,
      fill: { color: NAVY }, line: { color: NAVY }
    });
    s.addText("CHARACTER SCORE  =  0.3 × Script  +  0.3 × Unicode  +  ", {
      x: 1.0, y: 1.2, w: 8.0, h: 0.7,
      fontSize: 17, fontFace: "Courier New", color: WHITE, bold: false, margin: 0
    });
    s.addText("0.4 × IoU", {
      x: 8.6, y: 1.2, w: 2.0, h: 0.7,
      fontSize: 17, fontFace: "Courier New", color: "FFD700", bold: true, margin: 0
    });
    s.addText("↑ HIGHEST WEIGHT", {
      x: 8.6, y: 1.75, w: 2.5, h: 0.3,
      fontSize: 9, fontFace: "Courier New", color: "FFD700", margin: 0
    });

    // Three constraints
    const constraints = [
      {
        num: "CONSTRAINT 1",
        body: "IoU must be ≥ 0.50 to even register as a match.\nBelow 0.50 → Score = 0.0 for that character. No partial credit."
      },
      {
        num: "CONSTRAINT 2",
        body: "Hungarian matching enforces 1-to-1 pairing.\nExtra boxes → unmatched predictions → score penalty."
      },
      {
        num: "CONSTRAINT 3",
        body: "Localization errors cascade. If the box is wrong, Script and Unicode scores\nare automatically zero — regardless of accuracy."
      }
    ];

    constraints.forEach((c, i) => {
      const y = 2.45 + i * 1.6;
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.8, y, w: 11.7, h: 1.35,
        fill: { color: LIGHT_GRAY }, line: { color: LIGHT_GRAY }
      });
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.8, y, w: 0.08, h: 1.35,
        fill: { color: MID_BLUE }, line: { color: MID_BLUE }
      });
      s.addText(c.num, {
        x: 1.05, y: y + 0.1, w: 11.2, h: 0.3,
        fontSize: 11, fontFace: "Courier New", color: MID_BLUE, bold: true, margin: 0
      });
      s.addText(c.body, {
        x: 1.05, y: y + 0.45, w: 11.2, h: 0.8,
        fontSize: 13, fontFace: "Arial", color: BODY, margin: 0
      });
    });
  }

  // ─── SLIDE 5: THE FAILURES ────────────────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: WHITE };

    s.addText("Three Experiments That Failed", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 26, fontFace: "Trebuchet MS", color: NAVY, bold: true
    });

    const cards = [
      {
        title: "FAILURE: Standard NMS (IoU = 0.45)",
        what: "Adjacent Bengali characters sharing a Matra line were suppressed as duplicates.",
        why: "Standard NMS was designed for separate objects. Handwritten Bengali characters physically overlap. Result: Massive recall drop."
      },
      {
        title: "FAILURE: WBF Ensemble",
        what: "Fused two YOLO models using Weighted Box Fusion. Expected higher recall.",
        why: "WBF created overlapping duplicate predictions. Hungarian matching penalized every unmatched box. Score dropped from 0.61 to below 0.58."
      },
      {
        title: "FAILURE: Hardcoded Script",
        what: "V1 code literally had: script = \"english\" for every single prediction.",
        why: "30% of the character score comes from script ID. We were throwing away 30% of points on Bengali pages."
      }
    ];

    cards.forEach((c, i) => {
      const x = 0.5 + i * 4.3;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 1.15, w: 4.0, h: 5.9,
        fill: { color: LIGHT_GRAY }, line: { color: LIGHT_GRAY }
      });
      // red top bar
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 1.15, w: 4.0, h: 0.07,
        fill: { color: CORAL }, line: { color: CORAL }
      });
      s.addText(c.title, {
        x: x + 0.15, y: 1.28, w: 3.7, h: 0.65,
        fontSize: 12, fontFace: "Trebuchet MS", color: CORAL, bold: true, margin: 0
      });
      s.addText("WHAT HAPPENED:", {
        x: x + 0.15, y: 2.05, w: 3.7, h: 0.3,
        fontSize: 10, fontFace: "Courier New", color: MID_BLUE, bold: true, margin: 0
      });
      s.addText(c.what, {
        x: x + 0.15, y: 2.4, w: 3.7, h: 1.3,
        fontSize: 12, fontFace: "Arial", color: BODY, margin: 0
      });
      s.addText("WHY IT FAILED:", {
        x: x + 0.15, y: 3.85, w: 3.7, h: 0.3,
        fontSize: 10, fontFace: "Courier New", color: CORAL, bold: true, margin: 0
      });
      s.addText(c.why, {
        x: x + 0.15, y: 4.2, w: 3.7, h: 1.8,
        fontSize: 12, fontFace: "Arial", color: BODY, margin: 0
      });
    });
  }

  // ─── SLIDE 6: THE INVESTIGATION ───────────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: WHITE };

    s.addText("Where Were We Losing Points?", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 26, fontFace: "Trebuchet MS", color: NAVY, bold: true
    });

    // Left: loss analysis
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.5, y: 1.15, w: 6.8, h: 5.9,
      fill: { color: LIGHT_GRAY }, line: { color: LIGHT_GRAY }
    });
    s.addText("SCORE DECOMPOSITION ON A TYPICAL PAGE", {
      x: 0.65, y: 1.3, w: 6.5, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: MID_BLUE, bold: true, margin: 0
    });

    const rows = [
      { label: "Total possible score:", val: "1.000", delta: "", c: NAVY },
      { label: "Points lost to IoU < 0.50", val: "-0.241", delta: "boxes too loose / wrong position", c: CORAL },
      { label: "Points lost to duplicate predictions", val: "-0.089", delta: "unmatched extras penalized", c: CORAL },
      { label: "Points lost to wrong script ID", val: "-0.112", delta: "hardcoded English on Bengali pages", c: CORAL },
      { label: "Points lost to wrong Unicode", val: "-0.103", delta: "ConvNeXt can't output conjuncts", c: CORAL },
      { label: "Remaining score:", val: "0.455", delta: "", c: MID_BLUE },
    ];

    rows.forEach((r, i) => {
      const y = 1.85 + i * 0.78;
      if (i === rows.length - 1) {
        s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: y - 0.08, w: 6.8, h: 0.04, fill: { color: "CCCCCC" }, line: { color: "CCCCCC" } });
      }
      s.addText(r.label, {
        x: 0.65, y: y, w: 4.0, h: 0.35,
        fontSize: 12, fontFace: "Courier New", color: r.c, bold: i === 0 || i === rows.length - 1, margin: 0
      });
      s.addText(r.val, {
        x: 4.5, y: y, w: 1.2, h: 0.35,
        fontSize: 12, fontFace: "Courier New", color: r.c, bold: true, align: "right", margin: 0
      });
      if (r.delta) {
        s.addText("→ " + r.delta, {
          x: 0.85, y: y + 0.33, w: 5.8, h: 0.3,
          fontSize: 10, fontFace: "Arial", color: MUTED, italic: true, margin: 0
        });
      }
    });

    // Right: the realization
    s.addShape(pres.shapes.RECTANGLE, {
      x: 7.6, y: 1.15, w: 5.2, h: 5.9,
      fill: { color: NAVY }, line: { color: NAVY }
    });
    s.addText("THE REALIZATION", {
      x: 7.8, y: 1.35, w: 4.8, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: "8BAED8", bold: true, margin: 0
    });
    s.addText('"Fix the boxes first.\nEverything else follows."', {
      x: 7.8, y: 1.85, w: 4.8, h: 1.1,
      fontSize: 18, fontFace: "Trebuchet MS", color: WHITE, bold: true, italic: true, margin: 0
    });
    s.addText("71% of lost points traced back to two localization failures:\n\n1. Bounding box precision too low\n2. Too many false positive predictions\n\nIf we fix these two things,\nrecognition accuracy is already >95%.", {
      x: 7.8, y: 3.15, w: 4.8, h: 2.9,
      fontSize: 13, fontFace: "Arial", color: "D0E4FF", margin: 0
    });
  }

  // ─── SLIDE 7: BREAKTHROUGH 1 ──────────────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: WHITE };

    s.addText("Breakthrough: Rebuilding the Detector from First Principles", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 24, fontFace: "Trebuchet MS", color: NAVY, bold: true
    });

    // Table header
    s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 1.2, w: 6.2, h: 0.45, fill: { color: NAVY }, line: { color: NAVY } });
    s.addText("PARAMETER", { x: 0.6, y: 1.25, w: 2.2, h: 0.35, fontSize: 10, fontFace: "Courier New", color: WHITE, bold: true, margin: 0 });
    s.addText("V1 (OLD)", { x: 2.9, y: 1.25, w: 1.6, h: 0.35, fontSize: 10, fontFace: "Courier New", color: "8BAED8", bold: true, margin: 0 });
    s.addText("V2 (FINAL)", { x: 4.6, y: 1.25, w: 1.8, h: 0.35, fontSize: 10, fontFace: "Courier New", color: "FFD700", bold: true, margin: 0 });

    const params = [
      ["Inference Resolution", "640×640", "2560×2560"],
      ["Confidence Threshold", "0.35", "0.02"],
      ["Max Detections", "300", "5000"],
      ["NMS IoU Threshold", "0.45", "0.85"],
      ["Coordinate Format", "Integer", "Float32"],
      ["Horizontal Flip", "Enabled", "Disabled"],
      ["Training Augmentation", "Default", "Conservative"],
    ];
    params.forEach((p, i) => {
      const y = 1.65 + i * 0.65;
      const bg = i % 2 === 0 ? LIGHT_GRAY : WHITE;
      s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y, w: 6.2, h: 0.6, fill: { color: bg }, line: { color: bg } });
      s.addText(p[0], { x: 0.6, y: y + 0.12, w: 2.2, h: 0.38, fontSize: 11, fontFace: "Courier New", color: BODY, margin: 0 });
      s.addText(p[1], { x: 2.9, y: y + 0.12, w: 1.6, h: 0.38, fontSize: 11, fontFace: "Courier New", color: CORAL, margin: 0 });
      s.addText(p[2], { x: 4.6, y: y + 0.12, w: 1.8, h: 0.38, fontSize: 11, fontFace: "Courier New", color: SUCCESS_GREEN, bold: true, margin: 0 });
    });

    // Right side rationale
    s.addShape(pres.shapes.RECTANGLE, { x: 7.0, y: 1.2, w: 5.8, h: 6.0, fill: { color: LIGHT_GRAY }, line: { color: LIGHT_GRAY } });
    s.addText("WHY EACH CHANGE MATTERED", {
      x: 7.2, y: 1.35, w: 5.4, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: MID_BLUE, bold: true, margin: 0
    });

    const rationale = [
      { header: "Resolution 640 → 2560", body: "Bengali modifiers (matras, vowel signs) are 12–20px. At 640px, they vanish in the feature map." },
      { header: "Confidence 0.35 → 0.02", body: "Faded ink needs low thresholds. We handle false positives downstream." },
      { header: "NMS 0.45 → 0.85", body: "Characters physically overlap in Bengali. Standard NMS deletes valid neighbors." },
      { header: "Integer → Float", body: "Rounding coordinates loses 2–4% IoU. With a hard 0.50 cutoff, that's the difference between a match and a zero." },
    ];
    rationale.forEach((r, i) => {
      const y = 1.9 + i * 1.35;
      s.addText(r.header, { x: 7.2, y, w: 5.4, h: 0.35, fontSize: 12, fontFace: "Trebuchet MS", color: NAVY, bold: true, margin: 0 });
      s.addText(r.body, { x: 7.2, y: y + 0.38, w: 5.4, h: 0.7, fontSize: 12, fontFace: "Arial", color: BODY, margin: 0 });
    });
  }

  // ─── SLIDE 8: GHOST FILTER ────────────────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: WHITE };

    s.addText("Solving the False Positive Problem Without Retraining", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 24, fontFace: "Trebuchet MS", color: NAVY, bold: true
    });

    // Left: problem
    s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 1.15, w: 5.8, h: 5.9, fill: { color: LIGHT_GRAY }, line: { color: LIGHT_GRAY } });
    s.addText("THE PROBLEM", { x: 0.7, y: 1.3, w: 5.4, h: 0.35, fontSize: 11, fontFace: "Courier New", color: CORAL, bold: true, margin: 0 });
    s.addText("Setting confidence to 0.02 catches faded characters but also hallucinates boxes in empty white margins.\n\nEvery false positive hurts:\n  → Hungarian matcher assigns it, wastes a GT slot\n  → Or it goes unmatched, contributing nothing\n  → Either way, precision drops\n\nWe needed to eliminate false positives\nwithout raising the confidence threshold\nand losing faded characters.", {
      x: 0.7, y: 1.8, w: 5.4, h: 4.8,
      fontSize: 13, fontFace: "Arial", color: BODY, margin: 0
    });

    // Right: solution
    s.addShape(pres.shapes.RECTANGLE, { x: 7.0, y: 1.15, w: 5.8, h: 5.9, fill: { color: NAVY }, line: { color: NAVY } });
    s.addText("THE SOLUTION: INTENSITY VARIANCE FILTER", {
      x: 7.2, y: 1.3, w: 5.4, h: 0.4,
      fontSize: 11, fontFace: "Courier New", color: "8BAED8", bold: true, margin: 0
    });
    s.addText("for each predicted crop:\n    gray = convert_to_grayscale(crop)\n    \n    if gray.mean() > 230:\n        discard(crop)    # empty white paper\n        \n    if crop.size == 0:\n        discard(crop)    # degenerate box", {
      x: 7.2, y: 1.85, w: 5.4, h: 2.3,
      fontSize: 12, fontFace: "Courier New", color: "A8D5A2", margin: 0
    });
    s.addText("No neural network needed.\nNo retraining needed.\n5 lines of code.", {
      x: 7.2, y: 4.3, w: 5.4, h: 0.85,
      fontSize: 14, fontFace: "Trebuchet MS", color: WHITE, bold: true, margin: 0
    });
    s.addShape(pres.shapes.RECTANGLE, { x: 7.0, y: 5.35, w: 5.8, h: 0.04, fill: { color: "A8D5A2" }, line: { color: "A8D5A2" } });
    s.addText("RESULT: Eliminated >90% of false positive margin artifacts.\nScore jumped +0.03.", {
      x: 7.2, y: 5.5, w: 5.4, h: 0.8,
      fontSize: 13, fontFace: "Arial", color: "A8D5A2", bold: true, margin: 0
    });
  }

  // ─── SLIDE 9: RECOGNIZER UPGRADE ─────────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: WHITE };

    s.addText("From Classification to Sequence Generation", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 26, fontFace: "Trebuchet MS", color: NAVY, bold: true
    });

    // Left: ConvNeXt limitation
    s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 1.15, w: 5.8, h: 5.9, fill: { color: "FFF5F7" }, line: { color: CORAL, width: 1 } });
    s.addText("WHY ConvNeXt COULDN'T FINISH THE JOB", {
      x: 0.7, y: 1.3, w: 5.4, h: 0.4,
      fontSize: 11, fontFace: "Courier New", color: CORAL, bold: true, margin: 0
    });
    s.addText("ConvNeXt treats recognition as classification:\n  Input: crop image → Output: one class label\n\nThis works for isolated characters.\nIt fails for Bengali conjuncts.\n\nBengali conjunct example:\n  ক্ত = ক + ্ + ত\n  Three Unicode codepoints. One visual glyph.\n  \nConvNeXt can only predict ONE class.\nIt cannot output: U+0995+U+09CD+U+09A4", {
      x: 0.7, y: 1.85, w: 5.4, h: 4.7,
      fontSize: 13, fontFace: "Arial", color: BODY, margin: 0
    });

    // Right: TrOCR solution
    s.addShape(pres.shapes.RECTANGLE, { x: 7.0, y: 1.15, w: 5.8, h: 5.9, fill: { color: "F0F8FF" }, line: { color: MID_BLUE, width: 1 } });
    s.addText("TrOCR: SEQUENCE-TO-SEQUENCE RECOGNITION", {
      x: 7.2, y: 1.3, w: 5.4, h: 0.4,
      fontSize: 11, fontFace: "Courier New", color: MID_BLUE, bold: true, margin: 0
    });
    s.addText("Architecture:\n  ViT Encoder → extracts visual features\n       ↓\n  RoBERTa Decoder → generates Unicode sequence\n       ↓\n  Output: \"U+0995+U+09CD+U+09A4\" (variable length)", {
      x: 7.2, y: 1.85, w: 5.4, h: 2.0,
      fontSize: 12, fontFace: "Courier New", color: BODY, margin: 0
    });
    s.addText("DYNAMIC TEST-TIME AUGMENTATION", {
      x: 7.2, y: 4.05, w: 5.4, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: MID_BLUE, bold: true, margin: 0
    });
    s.addText("Step 1: Predict at 0° rotation\nStep 2: If confidence < 0.95 →\n        Generate ±5° rotated views\nStep 3: Select highest confidence prediction\n\nTriggers on only 18% of crops.\nAdds no latency on clear characters.", {
      x: 7.2, y: 4.5, w: 5.4, h: 2.1,
      fontSize: 12, fontFace: "Arial", color: BODY, margin: 0
    });
  }

  // ─── SLIDE 10: SCRIPT CLASSIFICATION ─────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: WHITE };

    s.addText("The 5-Line Algorithm That Got 100% Accuracy", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 26, fontFace: "Trebuchet MS", color: NAVY, bold: true
    });

    // Center code block
    s.addShape(pres.shapes.RECTANGLE, { x: 0.8, y: 1.1, w: 11.7, h: 3.0, fill: { color: NAVY }, line: { color: NAVY } });
    s.addText("POST-HOC SCRIPT VOTING", {
      x: 1.0, y: 1.2, w: 11.3, h: 0.38,
      fontSize: 12, fontFace: "Courier New", color: "8BAED8", bold: true, margin: 0
    });
    s.addText("After all characters on a page are recognized:\n\n    bengali_count = count(predictions starting with \"U+09\")\n    total_count   = len(all_predictions)\n    ratio         = bengali_count / total_count\n\n    if ratio >= 0.015:\n        script = \"Bengali\"    # Script ID = 1\n    else:\n        script = \"English\"    # Script ID = 0", {
      x: 1.0, y: 1.65, w: 11.3, h: 2.25,
      fontSize: 13, fontFace: "Courier New", color: "A8D5A2", margin: 0
    });

    // Why this works section
    s.addShape(pres.shapes.RECTANGLE, { x: 0.8, y: 4.35, w: 5.5, h: 2.75, fill: { color: LIGHT_GRAY }, line: { color: LIGHT_GRAY } });
    s.addText("WHY THIS WORKS", {
      x: 1.0, y: 4.5, w: 5.1, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: MID_BLUE, bold: true, margin: 0
    });
    s.addText("Bengali Unicode block: U+0980 to U+09FF\nEnglish Unicode block: U+0041 to U+007A\n\nThese ranges are mathematically disjoint.\nIf TrOCR predicts a Bengali character,\nthe Unicode value itself tells you the script.\nNo classifier needed.", {
      x: 1.0, y: 4.95, w: 5.1, h: 1.9,
      fontSize: 12, fontFace: "Arial", color: BODY, margin: 0
    });

    // Results box
    s.addShape(pres.shapes.RECTANGLE, { x: 6.5, y: 4.35, w: 6.3, h: 2.75, fill: { color: NAVY }, line: { color: NAVY } });
    s.addText("ACCURACY: 100% on all validation splits\nLATENCY: Zero additional compute\n\nCOMPARED TO: V1 code that had\nhardcoded  script = \"english\"", {
      x: 6.7, y: 4.6, w: 5.9, h: 2.3,
      fontSize: 14, fontFace: "Courier New", color: WHITE, margin: 0
    });
  }

  // ─── SLIDE 11: THE RESULT ─────────────────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: WHITE };

    s.addText("The Journey: 0.45 → 0.656", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 26, fontFace: "Trebuchet MS", color: NAVY, bold: true
    });

    // Table header
    s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 1.15, w: 7.5, h: 0.48, fill: { color: NAVY }, line: { color: NAVY } });
    s.addText("LEADERBOARD SCORE PROGRESSION", {
      x: 0.7, y: 1.22, w: 7.1, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: WHITE, bold: true, margin: 0
    });

    const phases = [
      ["1", "Baseline (ConvNeXt + YOLO 640)", "0.450", "—"],
      ["2", "Resolution → 2560, Conf → 0.02", "0.541", "+0.091"],
      ["3", "Custom NMS (0.85) + Float coords", "0.615", "+0.074"],
      ["4", "Ghost Filter + Density Check", "0.631", "+0.016"],
      ["5", "TrOCR + Dynamic TTA", "0.643", "+0.012"],
      ["6", "Post-hoc Script Voting (Final)", "0.656", "+0.013"],
    ];

    phases.forEach((p, i) => {
      const y = 1.63 + i * 0.67;
      const isLast = i === phases.length - 1;
      const bg = isLast ? "EBF5FF" : (i % 2 === 0 ? LIGHT_GRAY : WHITE);
      s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y, w: 7.5, h: 0.62, fill: { color: bg }, line: { color: bg } });
      s.addText(p[0], { x: 0.6, y: y + 0.13, w: 0.4, h: 0.35, fontSize: 12, fontFace: "Courier New", color: MID_BLUE, bold: true, margin: 0 });
      s.addText(p[1], { x: 1.05, y: y + 0.13, w: 4.8, h: 0.35, fontSize: 12, fontFace: "Arial", color: isLast ? NAVY : BODY, bold: isLast, margin: 0 });
      s.addText(p[2], { x: 5.9, y: y + 0.13, w: 1.1, h: 0.35, fontSize: 12, fontFace: "Courier New", color: isLast ? MID_BLUE : BODY, bold: isLast, margin: 0 });
      s.addText(p[3], { x: 7.0, y: y + 0.13, w: 0.9, h: 0.35, fontSize: 12, fontFace: "Courier New", color: p[3] === "—" ? MUTED : SUCCESS_GREEN, bold: true, margin: 0 });
    });

    // Footer total
    s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 5.7, w: 7.5, h: 0.05, fill: { color: MID_BLUE }, line: { color: MID_BLUE } });
    s.addText("TOTAL IMPROVEMENT: +0.206", {
      x: 0.5, y: 5.8, w: 7.5, h: 0.38,
      fontSize: 12, fontFace: "Courier New", color: MID_BLUE, bold: true, align: "right", margin: 0
    });

    // Right: attribution
    s.addShape(pres.shapes.RECTANGLE, { x: 8.3, y: 1.15, w: 4.7, h: 5.7, fill: { color: NAVY }, line: { color: NAVY } });
    s.addText("WHERE THE POINTS CAME FROM", {
      x: 8.5, y: 1.3, w: 4.3, h: 0.35,
      fontSize: 11, fontFace: "Courier New", color: "8BAED8", bold: true, margin: 0
    });

    const attrib = [
      { label: "Localization improvements", val: "+0.181  (88%)", detail: "Resolution, NMS, Float, Ghost Filter", c: "FFD700" },
      { label: "Recognition improvements", val: "+0.012  (6%)", detail: "TrOCR replacing ConvNeXt", c: "A8D5A2" },
      { label: "Script classification fix", val: "+0.013  (6%)", detail: "Post-hoc voting replacing hardcoded", c: "A8D5A2" },
    ];
    attrib.forEach((a, i) => {
      const y = 1.9 + i * 1.35;
      s.addText(a.label, { x: 8.5, y, w: 4.3, h: 0.35, fontSize: 12, fontFace: "Trebuchet MS", color: WHITE, bold: true, margin: 0 });
      s.addText(a.val, { x: 8.5, y: y + 0.38, w: 4.3, h: 0.35, fontSize: 14, fontFace: "Courier New", color: a.c, bold: true, margin: 0 });
      s.addText(a.detail, { x: 8.5, y: y + 0.75, w: 4.3, h: 0.38, fontSize: 11, fontFace: "Arial", color: "8BAED8", margin: 0 });
    });

    s.addShape(pres.shapes.RECTANGLE, { x: 8.3, y: 6.0, w: 4.7, h: 0.04, fill: { color: "FFD700" }, line: { color: "FFD700" } });
    s.addText("88% from fixing bounding boxes.\nNot from a bigger model.", {
      x: 8.5, y: 6.1, w: 4.3, h: 0.8,
      fontSize: 13, fontFace: "Trebuchet MS", color: "FFD700", bold: true, margin: 0
    });
  }

  // ─── SLIDE 12: LESSONS ────────────────────────────────────────────────────────
  {
    let s = pres.addSlide();
    s.background = { color: NAVY };

    s.addText("What We'd Tell Our Week-One Selves", {
      x: 0.5, y: 0.3, w: 12.3, h: 0.7,
      fontSize: 26, fontFace: "Trebuchet MS", color: WHITE, bold: true
    });

    const lessons = [
      {
        num: "LESSON 1",
        heading: "Read the metric before writing code.",
        body: "We spent a week optimizing the wrong component.\nThe evaluation function is the spec."
      },
      {
        num: "LESSON 2",
        heading: "Simple algorithms beat complex models — when applied correctly.",
        body: "A 5-line intensity filter outperformed a WBF ensemble.\nPost-hoc Unicode voting outperformed a script classifier."
      },
      {
        num: "LESSON 3",
        heading: "Coordinate precision matters at the margins.",
        body: "Integer rounding, 0.45 vs 0.85 NMS, 640 vs 2560 resolution.\nThese \"small\" engineering decisions drove 88% of our gains."
      }
    ];

    lessons.forEach((l, i) => {
      const x = 0.5 + i * 4.3;
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: 1.2, w: 4.0, h: 5.0,
        fill: { color: "112240" }, line: { color: "1E3A8A", width: 1 }
      });
      s.addShape(pres.shapes.RECTANGLE, { x, y: 1.2, w: 4.0, h: 0.07, fill: { color: "FFD700" }, line: { color: "FFD700" } });
      s.addText(l.num, {
        x: x + 0.2, y: 1.35, w: 3.6, h: 0.35,
        fontSize: 11, fontFace: "Courier New", color: "FFD700", bold: true, margin: 0
      });
      s.addText(l.heading, {
        x: x + 0.2, y: 1.85, w: 3.6, h: 1.0,
        fontSize: 14, fontFace: "Trebuchet MS", color: WHITE, bold: true, margin: 0
      });
      s.addText(l.body, {
        x: x + 0.2, y: 3.0, w: 3.6, h: 1.8,
        fontSize: 12, fontFace: "Arial", color: "8BAED8", margin: 0
      });
    });

    // Final score bar
    s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 6.55, w: 12.3, h: 0.7, fill: { color: MID_BLUE }, line: { color: MID_BLUE } });
    s.addText("FINAL SCORE: 0.65648   |   TOP-TIER PERFORMANCE", {
      x: 0.5, y: 6.62, w: 12.3, h: 0.55,
      fontSize: 16, fontFace: "Trebuchet MS", color: WHITE, bold: true, align: "center", margin: 0
    });
  }

  // ─── WRITE ────────────────────────────────────────────────────────────────────
  const outputFilename = "OCR_Presentation_JS.pptx";
  await pres.writeFile({ fileName: outputFilename });
  console.log(`Done! Saved to ${outputFilename}`);
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
