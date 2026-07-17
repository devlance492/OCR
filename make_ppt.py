import sys
import os
import subprocess

# Auto-install python-pptx if missing
try:
    import pptx
except ImportError:
    print("python-pptx not found. Installing...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-pptx"])
    import pptx

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE


def create_presentation():
    prs = Presentation()

    # 16:9 widescreen
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # ── Color Palette ──
    NAVY = RGBColor(10, 37, 64)         # #0A2540 - titles, primary
    MID_BLUE = RGBColor(30, 58, 138)    # #1E3A8A - accents, highlights
    DARK_GRAY = RGBColor(51, 51, 51)    # #333333 - body text
    MUTED = RGBColor(102, 102, 102)     # #666666 - labels, captions
    LIGHT_GRAY = RGBColor(244, 246, 249)  # #F4F6F9 - card backgrounds
    BORDER = RGBColor(218, 224, 233)    # #DAE0E9 - card borders
    WHITE = RGBColor(255, 255, 255)
    CORAL = RGBColor(199, 37, 78)       # #C7254E - failure indicators
    GREEN = RGBColor(22, 163, 74)       # #16A34A - success indicators
    SCORE_BG = RGBColor(239, 246, 255)  # #EFF6FF - score highlight bg

    # ── Fonts ──
    HEADER = "Trebuchet MS"
    BODY = "Arial"
    MONO = "Courier New"

    blank = prs.slide_layouts[6]

    # ── Helper Functions ──
    def white_bg(slide):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = WHITE

    def add_slide_number(slide, num):
        """Add a subtle slide number in bottom-right corner"""
        tb = slide.shapes.add_textbox(Inches(12.4), Inches(7.0), Inches(0.7), Inches(0.35))
        p = tb.text_frame.paragraphs[0]
        p.text = str(num)
        p.font.name = BODY
        p.font.size = Pt(10)
        p.font.color.rgb = MUTED
        p.alignment = PP_ALIGN.RIGHT

    def add_thin_accent_line(slide, y=Inches(1.35)):
        """Add a thin navy accent line below the title"""
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.8), y, Inches(2.0), Pt(3)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = MID_BLUE
        line.line.fill.background()

    def title_text(slide, text, y=Inches(0.45), size=Pt(34)):
        tb = slide.shapes.add_textbox(Inches(0.8), y, Inches(11.7), Inches(0.9))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = text
        p.font.name = HEADER
        p.font.size = size
        p.font.bold = True
        p.font.color.rgb = NAVY
        return tb

    def card(slide, x, y, w, h, fill_color=LIGHT_GRAY):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
        shape.line.color.rgb = BORDER
        shape.line.width = Pt(0.75)
        # Round corners
        shape.adjustments[0] = 0.02
        return shape

    def text_block(slide, x, y, w, h):
        tb = slide.shapes.add_textbox(x, y, w, h)
        tb.text_frame.word_wrap = True
        return tb.text_frame

    def add_para(tf, text, font=BODY, size=Pt(14), color=DARK_GRAY,
                 bold=False, space_after=Pt(8), alignment=PP_ALIGN.LEFT):
        if len(tf.paragraphs) == 1 and tf.paragraphs[0].text == "":
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = text
        p.font.name = font
        p.font.size = size
        p.font.color.rgb = color
        p.font.bold = bold
        p.space_after = space_after
        p.alignment = alignment
        return p

    # ════════════════════════════════════════════
    # SLIDE 1: TITLE
    # ════════════════════════════════════════════
    s1 = prs.slides.add_slide(blank)
    white_bg(s1)

    # Large opening question
    tf1 = text_block(s1, Inches(0.8), Inches(1.2), Inches(8.0), Inches(2.5))
    add_para(tf1, "What Happens When 95% of", font=HEADER, size=Pt(38),
             color=NAVY, bold=True, space_after=Pt(2))
    add_para(tf1, "Your Score Depends on Something", font=HEADER, size=Pt(38),
             color=NAVY, bold=True, space_after=Pt(2))
    add_para(tf1, "You Almost Ignored?", font=HEADER, size=Pt(38),
             color=MID_BLUE, bold=True, space_after=Pt(30))

    # Subtitle
    add_para(tf1, "Handwritten Multiscript Character Segmentation & Recognition",
             font=BODY, size=Pt(18), color=DARK_GRAY, space_after=Pt(6))
    add_para(tf1, "Document AI Project  |  Multiscript Handwritten OCR Pipeline",
             font=BODY, size=Pt(14), color=MUTED, space_after=Pt(0))

    # Score card (right side)
    card(s1, Inches(9.5), Inches(1.4), Inches(3.2), Inches(3.8), SCORE_BG)
    tf_sc = text_block(s1, Inches(9.7), Inches(1.6), Inches(2.8), Inches(3.4))

    add_para(tf_sc, "COMPETITION OUTCOME", font=BODY, size=Pt(10),
             color=MUTED, bold=True, space_after=Pt(20), alignment=PP_ALIGN.CENTER)
    add_para(tf_sc, "PUBLIC LB SCORE", font=BODY, size=Pt(10),
             color=MUTED, space_after=Pt(2), alignment=PP_ALIGN.CENTER)
    add_para(tf_sc, "0.65648", font=HEADER, size=Pt(48),
             color=NAVY, bold=True, space_after=Pt(20), alignment=PP_ALIGN.CENTER)
    add_para(tf_sc, "LEADERBOARD RANK", font=BODY, size=Pt(10),
             color=MUTED, space_after=Pt(2), alignment=PP_ALIGN.CENTER)
    add_para(tf_sc, "Top-Tier Performance", font=HEADER, size=Pt(26),
             color=MID_BLUE, bold=True, space_after=Pt(0), alignment=PP_ALIGN.CENTER)

    # Bottom thin accent
    line = s1.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(6.8), Inches(11.7), Pt(2)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()

    add_slide_number(s1, 1)

    # ════════════════════════════════════════════
    # SLIDE 2: THE TASK
    # ════════════════════════════════════════════
    s2 = prs.slides.add_slide(blank)
    white_bg(s2)
    title_text(s2, "The Task: Read Handwritten Bengali and English Pages")
    add_thin_accent_line(s2)
    add_slide_number(s2, 2)

    # Three task cards on the left
    tasks = [
        ("TASK 1", "Segment Every Character",
         "Draw a precise bounding box around each handwritten character on full-page scans."),
        ("TASK 2", "Recognize the Character",
         "Predict the exact Unicode value for each character crop (e.g., U+0995, U+0065)."),
        ("TASK 3", "Identify the Script",
         "Classify each detected character as belonging to English or Bengali script.")
    ]
    for i, (label, title, desc) in enumerate(tasks):
        cy = Inches(1.7) + i * Inches(1.75)
        card(s2, Inches(0.8), cy, Inches(5.8), Inches(1.55))
        tf = text_block(s2, Inches(1.1), cy + Inches(0.15), Inches(5.3), Inches(1.3))
        add_para(tf, label, font=BODY, size=Pt(10), color=MID_BLUE, bold=True, space_after=Pt(4))
        add_para(tf, title, font=HEADER, size=Pt(18), color=NAVY, bold=True, space_after=Pt(6))
        add_para(tf, desc, font=BODY, size=Pt(13), color=DARK_GRAY, space_after=Pt(0))

    # Right side: Real prediction visualization placeholder + label
    card(s2, Inches(7.2), Inches(1.7), Inches(5.3), Inches(5.0))
    # Try to insert the real prediction visualization image
    pred_viz_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "clean_001.jpg")
    alt_pred_viz = "clean_001.jpg"

    img_inserted = False
    for img_path in [pred_viz_path, alt_pred_viz]:
        if os.path.exists(img_path):
            try:
                s2.shapes.add_picture(img_path, Inches(7.4), Inches(1.9),
                                      width=Inches(4.9), height=Inches(4.6))
                img_inserted = True
                break
            except Exception:
                pass

    if not img_inserted:
        tf_img = text_block(s2, Inches(7.6), Inches(3.5), Inches(4.5), Inches(1.5))
        add_para(tf_img, "[ Real Detection Output ]", font=HEADER, size=Pt(20),
                 color=MUTED, bold=False, alignment=PP_ALIGN.CENTER)
        add_para(tf_img, "YOLOv8x bounding boxes overlaid on\nhandwritten page scan",
                 font=BODY, size=Pt(13), color=MUTED, alignment=PP_ALIGN.CENTER)

    # ════════════════════════════════════════════
    # SLIDE 3: THE WRONG ASSUMPTION
    # ════════════════════════════════════════════
    s3 = prs.slides.add_slide(blank)
    white_bg(s3)
    title_text(s3, "Our First Assumption Was Wrong")
    add_thin_accent_line(s3)
    add_slide_number(s3, 3)

    # Top block: WHAT WE ASSUMED (with strikethrough visual - crossed out feeling)
    card(s3, Inches(0.8), Inches(1.7), Inches(11.7), Inches(2.3), RGBColor(254, 242, 242))
    tf_wrong = text_block(s3, Inches(1.2), Inches(1.85), Inches(11.0), Inches(2.0))
    add_para(tf_wrong, "✗  WHAT WE ASSUMED", font=BODY, size=Pt(12),
             color=CORAL, bold=True, space_after=Pt(10))
    add_para(tf_wrong, '"The hardest part is recognizing handwritten characters."',
             font=HEADER, size=Pt(24), color=CORAL, bold=True, space_after=Pt(10))
    add_para(tf_wrong, "We spent 70% of our effort training a better classifier.  ConvNeXt-Small → 768 features → Unicode dictionary.  Result: 0.45 on the leaderboard.",
             font=BODY, size=Pt(15), color=DARK_GRAY, space_after=Pt(0))

    # Bottom block: WHAT WAS ACTUALLY TRUE
    card(s3, Inches(0.8), Inches(4.3), Inches(11.7), Inches(2.5), RGBColor(240, 253, 244))
    tf_right = text_block(s3, Inches(1.2), Inches(4.45), Inches(11.0), Inches(2.2))
    add_para(tf_right, "✓  WHAT WAS ACTUALLY TRUE", font=BODY, size=Pt(12),
             color=GREEN, bold=True, space_after=Pt(10))
    add_para(tf_right, '"The hardest part is drawing the bounding box correctly."',
             font=HEADER, size=Pt(24), color=NAVY, bold=True, space_after=Pt(10))
    add_para(tf_right, "A perfect classifier scores 0.0 if the bounding box fails the 0.50 IoU threshold.  The metric doesn't care how good your recognizer is — if the box is wrong, everything is zero.",
             font=BODY, size=Pt(15), color=DARK_GRAY, space_after=Pt(0))

    # ════════════════════════════════════════════
    # SLIDE 4: THE METRIC
    # ════════════════════════════════════════════
    s4 = prs.slides.add_slide(blank)
    white_bg(s4)
    title_text(s4, "The Metric That Rewired Our Entire Pipeline")
    add_thin_accent_line(s4)
    add_slide_number(s4, 4)

    # Formula card (center-top, prominent)
    card(s4, Inches(1.5), Inches(1.7), Inches(10.3), Inches(1.3), SCORE_BG)
    tf_formula = text_block(s4, Inches(1.8), Inches(1.85), Inches(9.7), Inches(1.0))
    add_para(tf_formula, "Character Score  =  0.3 × Script  +  0.3 × Unicode  +  0.4 × IoU",
             font=MONO, size=Pt(22), color=NAVY, bold=True, space_after=Pt(6),
             alignment=PP_ALIGN.CENTER)
    add_para(tf_formula, "IoU carries the highest weight — and is the gatekeeper for all other components",
             font=BODY, size=Pt(12), color=MID_BLUE, bold=False, space_after=Pt(0),
             alignment=PP_ALIGN.CENTER)

    # Three constraint cards below
    constraints = [
        ("CONSTRAINT 1", "Hard IoU Threshold",
         "IoU must be ≥ 0.50 to register as a match. Below 0.50 → Score = 0.0 for that character. No partial credit."),
        ("CONSTRAINT 2", "1-to-1 Hungarian Matching",
         "Every prediction maps to at most one ground-truth box. Extra predictions go unmatched and contribute nothing."),
        ("CONSTRAINT 3", "Cascading Localization Failure",
         "If the box is wrong, Script and Unicode scores are automatically zero — regardless of classifier accuracy.")
    ]
    for i, (label, heading, desc) in enumerate(constraints):
        cx = Inches(0.8) + i * Inches(4.1)
        card(s4, cx, Inches(3.3), Inches(3.8), Inches(3.6))
        tf = text_block(s4, cx + Inches(0.2), Inches(3.5), Inches(3.4), Inches(3.2))
        add_para(tf, label, font=BODY, size=Pt(10), color=MID_BLUE, bold=True, space_after=Pt(8))
        add_para(tf, heading, font=HEADER, size=Pt(17), color=NAVY, bold=True, space_after=Pt(10))
        add_para(tf, desc, font=BODY, size=Pt(13), color=DARK_GRAY, space_after=Pt(0))

    # ════════════════════════════════════════════
    # SLIDE 5: THE FAILURES
    # ════════════════════════════════════════════
    s5 = prs.slides.add_slide(blank)
    white_bg(s5)
    title_text(s5, "Three Experiments That Failed")
    add_thin_accent_line(s5)
    add_slide_number(s5, 5)

    failures = [
        ("FAILURE 1", "Standard NMS (IoU = 0.45)",
         "Adjacent Bengali characters sharing a Matra line were suppressed as duplicates.",
         "Standard NMS was designed for separate objects. Handwritten Bengali characters physically overlap. Massive recall drop."),
        ("FAILURE 2", "Weighted Box Fusion Ensemble",
         "Fused two YOLO models expecting higher recall.",
         "WBF created overlapping duplicate predictions. Hungarian matching penalized every unmatched box. Score dropped from 0.61 to 0.58."),
        ("FAILURE 3", "Hardcoded Script Classification",
         'V1 code literally had: script = "english" for every prediction.',
         "30% of the character score comes from script ID. We discarded 30% of points on every Bengali page.")
    ]
    for i, (label, heading, what, why) in enumerate(failures):
        cx = Inches(0.8) + i * Inches(4.1)
        # Red-tinted card
        card(s5, cx, Inches(1.7), Inches(3.8), Inches(5.3), RGBColor(254, 242, 242))
        tf = text_block(s5, cx + Inches(0.2), Inches(1.9), Inches(3.4), Inches(5.0))
        add_para(tf, label, font=BODY, size=Pt(11), color=CORAL, bold=True, space_after=Pt(8))
        add_para(tf, heading, font=HEADER, size=Pt(16), color=NAVY, bold=True, space_after=Pt(14))
        add_para(tf, "WHAT HAPPENED", font=BODY, size=Pt(10), color=MUTED, bold=True, space_after=Pt(4))
        add_para(tf, what, font=BODY, size=Pt(13), color=DARK_GRAY, space_after=Pt(16))
        add_para(tf, "WHY IT FAILED", font=BODY, size=Pt(10), color=CORAL, bold=True, space_after=Pt(4))
        add_para(tf, why, font=BODY, size=Pt(13), color=DARK_GRAY, space_after=Pt(0))

    # ════════════════════════════════════════════
    # SLIDE 6: THE INVESTIGATION
    # ════════════════════════════════════════════
    s6 = prs.slides.add_slide(blank)
    white_bg(s6)
    title_text(s6, "Where Were We Losing Points?")
    add_thin_accent_line(s6)
    add_slide_number(s6, 6)

    # Left: Score decomposition card
    card(s6, Inches(0.8), Inches(1.7), Inches(5.8), Inches(5.3))
    tf_loss = text_block(s6, Inches(1.1), Inches(1.9), Inches(5.3), Inches(4.9))
    add_para(tf_loss, "SCORE LOSS DECOMPOSITION", font=BODY, size=Pt(11),
             color=MID_BLUE, bold=True, space_after=Pt(14))

    losses = [
        ("Total possible score:", "1.000", DARK_GRAY),
        ("", "", DARK_GRAY),
        ("Points lost to IoU < 0.50", "−0.241", CORAL),
        ("   Boxes too loose or mispositioned", "", MUTED),
        ("", "", DARK_GRAY),
        ("Points lost to duplicate predictions", "−0.089", CORAL),
        ("   Unmatched extras penalized by metric", "", MUTED),
        ("", "", DARK_GRAY),
        ("Points lost to wrong script ID", "−0.112", CORAL),
        ("   Hardcoded English on Bengali pages", "", MUTED),
        ("", "", DARK_GRAY),
        ("Points lost to wrong Unicode", "−0.103", CORAL),
        ("   ConvNeXt can't output conjuncts", "", MUTED),
        ("", "", DARK_GRAY),
        ("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", "", BORDER),
        ("Remaining score:", "0.455", NAVY),
    ]
    for label, val, color in losses:
        text = f"{label}  {val}".strip() if val else label
        if text:
            add_para(tf_loss, text, font=MONO, size=Pt(12), color=color,
                     bold=(color == NAVY), space_after=Pt(2))

    # Right: The Realization card (highlighted)
    card(s6, Inches(7.2), Inches(1.7), Inches(5.3), Inches(5.3), SCORE_BG)
    tf_real = text_block(s6, Inches(7.5), Inches(1.9), Inches(4.7), Inches(4.9))
    add_para(tf_real, "THE REALIZATION", font=BODY, size=Pt(11),
             color=MID_BLUE, bold=True, space_after=Pt(16))
    add_para(tf_real, '"Fix the boxes first.\n Everything else follows."',
             font=HEADER, size=Pt(22), color=NAVY, bold=True, space_after=Pt(20))
    add_para(tf_real, "71% of lost points traced back to\ntwo localization failures:",
             font=BODY, size=Pt(15), color=DARK_GRAY, space_after=Pt(14))
    add_para(tf_real, "1.  Bounding box precision too low",
             font=BODY, size=Pt(15), color=NAVY, bold=True, space_after=Pt(6))
    add_para(tf_real, "2.  Too many false positive predictions",
             font=BODY, size=Pt(15), color=NAVY, bold=True, space_after=Pt(18))
    add_para(tf_real, "The recognizer was already >95% accurate.\nThe bounding boxes were the bottleneck.",
             font=BODY, size=Pt(14), color=MUTED, space_after=Pt(0))

    # ════════════════════════════════════════════
    # SLIDE 7: BREAKTHROUGH 1 — THE DETECTOR
    # ════════════════════════════════════════════
    s7 = prs.slides.add_slide(blank)
    white_bg(s7)
    title_text(s7, "Breakthrough: Rebuilding the Detector from First Principles")
    add_thin_accent_line(s7)
    add_slide_number(s7, 7)

    # Left: Parameter comparison table
    card(s7, Inches(0.8), Inches(1.7), Inches(5.8), Inches(5.3))

    # Build parameter table
    rows_data = [
        ["PARAMETER", "V1 (OLD)", "V2 (FINAL)"],
        ["Inference Resolution", "640×640", "2560×2560"],
        ["Confidence Threshold", "0.35", "0.02"],
        ["Max Detections", "300", "5000"],
        ["NMS IoU Threshold", "0.45", "0.85"],
        ["Coordinate Format", "Integer", "Float32"],
        ["Horizontal Flip", "Enabled", "Disabled"],
    ]

    tbl_shape = s7.shapes.add_table(
        len(rows_data), 3,
        Inches(1.0), Inches(1.9), Inches(5.4), Inches(4.8)
    )
    tbl = tbl_shape.table
    # Set column widths
    tbl.columns[0].width = Inches(2.2)
    tbl.columns[1].width = Inches(1.4)
    tbl.columns[2].width = Inches(1.8)

    for r_idx, row in enumerate(rows_data):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = val
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = NAVY
            else:
                cell.fill.fore_color.rgb = WHITE
            p = cell.text_frame.paragraphs[0]
            p.font.name = BODY if r_idx > 0 else HEADER
            p.font.size = Pt(12) if r_idx > 0 else Pt(11)
            p.font.bold = (r_idx == 0)
            p.font.color.rgb = WHITE if r_idx == 0 else DARK_GRAY
            if c_idx == 2 and r_idx > 0:
                p.font.color.rgb = MID_BLUE
                p.font.bold = True
            p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT
            # Vertical centering
            cell.text_frame.paragraphs[0].space_before = Pt(4)
            cell.text_frame.paragraphs[0].space_after = Pt(4)

    # Right: Rationale cards
    rationales = [
        ("Resolution 640 → 2560",
         "Bengali modifiers (matras, vowel signs) are 12-20px. At 640px input, they vanish in the feature map."),
        ("Confidence 0.35 → 0.02",
         "Faded ink needs low thresholds. We handle the resulting false positives with downstream filtering."),
        ("NMS 0.45 → 0.85",
         "Bengali characters physically overlap. Standard NMS deletes valid neighbors. High IoU only merges near-duplicates."),
        ("Integer → Float",
         "Rounding coordinates loses 2-4% IoU. With a hard 0.50 cutoff, that's the difference between a match and a zero."),
    ]
    for i, (heading, desc) in enumerate(rationales):
        ry = Inches(1.7) + i * Inches(1.3)
        card(s7, Inches(7.2), ry, Inches(5.3), Inches(1.15))
        tf = text_block(s7, Inches(7.45), ry + Inches(0.1), Inches(4.85), Inches(0.95))
        add_para(tf, heading, font=HEADER, size=Pt(13), color=MID_BLUE, bold=True, space_after=Pt(4))
        add_para(tf, desc, font=BODY, size=Pt(11), color=DARK_GRAY, space_after=Pt(0))

    # ════════════════════════════════════════════
    # SLIDE 8: BREAKTHROUGH 2 — GHOST FILTER
    # ════════════════════════════════════════════
    s8 = prs.slides.add_slide(blank)
    white_bg(s8)
    title_text(s8, "Solving False Positives Without Retraining")
    add_thin_accent_line(s8)
    add_slide_number(s8, 8)

    # Left: The Problem
    card(s8, Inches(0.8), Inches(1.7), Inches(5.8), Inches(5.3), RGBColor(254, 242, 242))
    tf_prob = text_block(s8, Inches(1.1), Inches(1.9), Inches(5.3), Inches(4.9))
    add_para(tf_prob, "THE PROBLEM", font=BODY, size=Pt(11), color=CORAL, bold=True, space_after=Pt(12))
    add_para(tf_prob, "Setting confidence to 0.02 catches faded characters but also hallucinates boxes in empty white margins.",
             font=BODY, size=Pt(15), color=DARK_GRAY, space_after=Pt(16))
    add_para(tf_prob, "Every false positive hurts:", font=BODY, size=Pt(14),
             color=NAVY, bold=True, space_after=Pt(8))

    fp_impacts = [
        "→ Hungarian matcher assigns it, wastes a GT slot",
        "→ Or it goes unmatched, contributing nothing",
        "→ Either way, precision drops and score falls"
    ]
    for impact in fp_impacts:
        add_para(tf_prob, impact, font=BODY, size=Pt(13), color=DARK_GRAY, space_after=Pt(4))

    add_para(tf_prob, "", font=BODY, size=Pt(6), color=DARK_GRAY, space_after=Pt(8))
    add_para(tf_prob, "We needed to eliminate false positives without raising the confidence threshold.",
             font=BODY, size=Pt(14), color=NAVY, bold=True, space_after=Pt(0))

    # Right: The Solution
    card(s8, Inches(7.2), Inches(1.7), Inches(5.3), Inches(5.3), RGBColor(240, 253, 244))
    tf_sol = text_block(s8, Inches(7.5), Inches(1.9), Inches(4.7), Inches(4.9))
    add_para(tf_sol, "THE SOLUTION: INTENSITY FILTER", font=BODY, size=Pt(11),
             color=GREEN, bold=True, space_after=Pt(12))

    code_lines = [
        "for each predicted crop:",
        "    gray = to_grayscale(crop)",
        "",
        "    if gray.mean() > 230:",
        "        discard(crop)  # white paper",
        "",
        "    if crop.size == 0:",
        "        discard(crop)  # degenerate",
    ]
    for line in code_lines:
        add_para(tf_sol, line, font=MONO, size=Pt(13), color=DARK_GRAY,
                 space_after=Pt(1))

    add_para(tf_sol, "", font=BODY, size=Pt(6), color=DARK_GRAY, space_after=Pt(10))
    add_para(tf_sol, "No neural network. No retraining.", font=BODY, size=Pt(14),
             color=NAVY, bold=True, space_after=Pt(4))
    add_para(tf_sol, "5 lines of code.", font=BODY, size=Pt(14),
             color=NAVY, bold=True, space_after=Pt(10))
    add_para(tf_sol, "Eliminated >90% of false positive margin artifacts.\nScore jumped +0.03 on the leaderboard.",
             font=BODY, size=Pt(13), color=GREEN, bold=True, space_after=Pt(0))

    # ════════════════════════════════════════════
    # SLIDE 9: BREAKTHROUGH 3 — TrOCR
    # ════════════════════════════════════════════
    s9 = prs.slides.add_slide(blank)
    white_bg(s9)
    title_text(s9, "From Classification to Sequence Generation")
    add_thin_accent_line(s9)
    add_slide_number(s9, 9)

    # Left: ConvNeXt limitation
    card(s9, Inches(0.8), Inches(1.7), Inches(5.8), Inches(5.3))
    tf_conv = text_block(s9, Inches(1.1), Inches(1.9), Inches(5.3), Inches(4.9))
    add_para(tf_conv, "WHY ConvNeXt COULDN'T FINISH THE JOB",
             font=BODY, size=Pt(11), color=CORAL, bold=True, space_after=Pt(12))
    add_para(tf_conv, "ConvNeXt treats recognition as classification:",
             font=BODY, size=Pt(14), color=DARK_GRAY, space_after=Pt(4))
    add_para(tf_conv, "Input: crop image → Output: one class label",
             font=MONO, size=Pt(13), color=DARK_GRAY, space_after=Pt(16))
    add_para(tf_conv, "This works for isolated characters.\nIt fails for Bengali conjuncts.",
             font=BODY, size=Pt(14), color=DARK_GRAY, space_after=Pt(16))
    add_para(tf_conv, "Bengali conjunct example:", font=BODY, size=Pt(13),
             color=MUTED, bold=True, space_after=Pt(6))
    add_para(tf_conv, "  ক্ত  =  ক + ্ + ত", font=BODY, size=Pt(20),
             color=NAVY, bold=True, space_after=Pt(6))
    add_para(tf_conv, "Three Unicode codepoints. One visual glyph.",
             font=BODY, size=Pt(14), color=DARK_GRAY, space_after=Pt(12))
    add_para(tf_conv, "ConvNeXt can only predict ONE class.\nIt cannot output: U+0995+U+09CD+U+09A4",
             font=BODY, size=Pt(14), color=CORAL, bold=True, space_after=Pt(0))

    # Right: TrOCR solution
    card(s9, Inches(7.2), Inches(1.7), Inches(5.3), Inches(5.3), SCORE_BG)
    tf_trocr = text_block(s9, Inches(7.5), Inches(1.9), Inches(4.7), Inches(4.9))
    add_para(tf_trocr, "TrOCR: SEQUENCE-TO-SEQUENCE",
             font=BODY, size=Pt(11), color=MID_BLUE, bold=True, space_after=Pt(14))

    arch_steps = [
        "ViT Encoder",
        "   ↓  extracts visual patch features",
        "RoBERTa Decoder",
        "   ↓  generates Unicode sequence",
        'Output: "U+0995+U+09CD+U+09A4"',
        "   (variable length string)",
    ]
    for step in arch_steps:
        is_arrow = step.strip().startswith("↓") or step.strip().startswith("(")
        add_para(tf_trocr, step, font=MONO, size=Pt(13),
                 color=MUTED if is_arrow else NAVY,
                 bold=not is_arrow, space_after=Pt(2))

    add_para(tf_trocr, "", size=Pt(6), space_after=Pt(10))
    add_para(tf_trocr, "DYNAMIC TEST-TIME AUGMENTATION",
             font=BODY, size=Pt(11), color=MID_BLUE, bold=True, space_after=Pt(10))
    tta_steps = [
        "Step 1: Predict at 0° rotation",
        "Step 2: If confidence < 0.95 →",
        "        Generate ±5° rotated views",
        "Step 3: Select highest confidence",
        "",
        "Triggers on only 18% of crops.",
        "No latency on clear characters.",
    ]
    for tstep in tta_steps:
        add_para(tf_trocr, tstep, font=BODY, size=Pt(12), color=DARK_GRAY,
                 space_after=Pt(2))

    # ════════════════════════════════════════════
    # SLIDE 10: BREAKTHROUGH 4 — SCRIPT VOTING
    # ════════════════════════════════════════════
    s10 = prs.slides.add_slide(blank)
    white_bg(s10)
    title_text(s10, "The 5-Line Algorithm That Got 100% Accuracy")
    add_thin_accent_line(s10)
    add_slide_number(s10, 10)

    # Center: Algorithm card
    card(s10, Inches(1.5), Inches(1.7), Inches(10.3), Inches(3.0), SCORE_BG)
    tf_algo = text_block(s10, Inches(2.0), Inches(1.9), Inches(9.3), Inches(2.6))
    add_para(tf_algo, "POST-HOC SCRIPT VOTING", font=BODY, size=Pt(11),
             color=MID_BLUE, bold=True, space_after=Pt(12))

    algo_lines = [
        'bengali_count = count(predictions starting with "U+09")',
        'total_count   = len(all_predictions)',
        'ratio         = bengali_count / total_count',
        '',
        'if ratio >= 0.015:',
        '    script = "Bengali"     # Script ID = 1',
        'else:',
        '    script = "English"     # Script ID = 0',
    ]
    for aline in algo_lines:
        add_para(tf_algo, aline, font=MONO, size=Pt(15), color=NAVY,
                 bold=False, space_after=Pt(1))

    # Bottom: Why it works + comparison
    card(s10, Inches(0.8), Inches(5.0), Inches(5.8), Inches(2.0))
    tf_why = text_block(s10, Inches(1.1), Inches(5.15), Inches(5.3), Inches(1.7))
    add_para(tf_why, "WHY THIS WORKS", font=BODY, size=Pt(11),
             color=MID_BLUE, bold=True, space_after=Pt(8))
    add_para(tf_why, "Bengali Unicode block: U+0980 to U+09FF\nEnglish Unicode block: U+0041 to U+007A",
             font=MONO, size=Pt(12), color=DARK_GRAY, space_after=Pt(8))
    add_para(tf_why, "These ranges are mathematically disjoint.\nIf TrOCR predicts a Bengali character,\nthe Unicode value itself tells you the script.",
             font=BODY, size=Pt(12), color=DARK_GRAY, space_after=Pt(0))

    # Stats card (right)
    card(s10, Inches(7.2), Inches(5.0), Inches(5.3), Inches(2.0), RGBColor(240, 253, 244))
    tf_stats = text_block(s10, Inches(7.5), Inches(5.15), Inches(4.7), Inches(1.7))
    add_para(tf_stats, "PERFORMANCE", font=BODY, size=Pt(11),
             color=GREEN, bold=True, space_after=Pt(10))
    add_para(tf_stats, "Accuracy:   100% on all validation splits",
             font=BODY, size=Pt(14), color=NAVY, bold=True, space_after=Pt(4))
    add_para(tf_stats, "Latency:    Zero additional compute",
             font=BODY, size=Pt(14), color=NAVY, bold=True, space_after=Pt(4))
    add_para(tf_stats, 'Compared to: V1 code that hardcoded script = "english"',
             font=BODY, size=Pt(13), color=MUTED, space_after=Pt(0))

    # ════════════════════════════════════════════
    # SLIDE 11: THE RESULT
    # ════════════════════════════════════════════
    s11 = prs.slides.add_slide(blank)
    white_bg(s11)
    title_text(s11, "The Journey: 0.450 → 0.656")
    add_thin_accent_line(s11)
    add_slide_number(s11, 11)

    # Left: Score progression table
    card(s11, Inches(0.8), Inches(1.65), Inches(7.4), Inches(0.4))
    tf_lbl = text_block(s11, Inches(1.0), Inches(1.68), Inches(7.0), Inches(0.35))
    add_para(tf_lbl, "LEADERBOARD SCORE PROGRESSION", font=BODY, size=Pt(11),
             color=MID_BLUE, bold=True, space_after=Pt(0))

    prog_data = [
        ["Phase", "Change", "LB Score", "Delta"],
        ["1", "Baseline (ConvNeXt + YOLO 640)", "0.450", "—"],
        ["2", "Resolution → 2560, Conf → 0.02", "0.541", "+0.091"],
        ["3", "Custom NMS (0.85) + Float coords", "0.615", "+0.074"],
        ["4", "Ghost Filter + Density Check", "0.631", "+0.016"],
        ["5", "TrOCR + Dynamic TTA", "0.643", "+0.012"],
        ["6", "Post-hoc Script Voting (Final)", "0.656", "+0.013"],
    ]
    tbl2_shape = s11.shapes.add_table(
        len(prog_data), 4,
        Inches(0.8), Inches(2.1), Inches(7.4), Inches(4.8)
    )
    tbl2 = tbl2_shape.table
    tbl2.columns[0].width = Inches(0.7)
    tbl2.columns[1].width = Inches(3.7)
    tbl2.columns[2].width = Inches(1.5)
    tbl2.columns[3].width = Inches(1.5)

    for r_idx, row in enumerate(prog_data):
        for c_idx, val in enumerate(row):
            cell = tbl2.cell(r_idx, c_idx)
            cell.text = val
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = NAVY
            elif r_idx == len(prog_data) - 1:
                cell.fill.fore_color.rgb = SCORE_BG
            else:
                cell.fill.fore_color.rgb = WHITE
            p = cell.text_frame.paragraphs[0]
            p.font.name = BODY
            p.font.size = Pt(12)
            p.font.bold = (r_idx == 0 or r_idx == len(prog_data) - 1)
            if r_idx == 0:
                p.font.color.rgb = WHITE
            elif r_idx == len(prog_data) - 1:
                p.font.color.rgb = MID_BLUE
            else:
                p.font.color.rgb = DARK_GRAY
            p.alignment = PP_ALIGN.CENTER if c_idx != 1 else PP_ALIGN.LEFT
            p.space_before = Pt(6)
            p.space_after = Pt(6)

    # Right: Attribution card
    card(s11, Inches(8.8), Inches(1.7), Inches(3.8), Inches(5.3), SCORE_BG)
    tf_attr = text_block(s11, Inches(9.05), Inches(1.9), Inches(3.3), Inches(4.9))
    add_para(tf_attr, "WHERE THE\nPOINTS CAME FROM", font=HEADER, size=Pt(16),
             color=NAVY, bold=True, space_after=Pt(18))

    # Localization bar
    bar1 = s11.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.05), Inches(3.1),
                                 Inches(3.0), Inches(0.35))
    bar1.fill.solid()
    bar1.fill.fore_color.rgb = MID_BLUE
    bar1.line.fill.background()
    tf_b1 = text_block(s11, Inches(9.1), Inches(3.12), Inches(2.9), Inches(0.3))
    add_para(tf_b1, "Localization: +0.181 (88%)", font=BODY, size=Pt(11),
             color=WHITE, bold=True, space_after=Pt(0))

    add_para(tf_attr, "", size=Pt(4), space_after=Pt(36))
    add_para(tf_attr, "", size=Pt(4), space_after=Pt(12))

    # Recognition bar
    bar2 = s11.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.05), Inches(3.65),
                                 Inches(0.4), Inches(0.3))
    bar2.fill.solid()
    bar2.fill.fore_color.rgb = RGBColor(96, 165, 250)
    bar2.line.fill.background()
    tf_b2 = text_block(s11, Inches(9.55), Inches(3.65), Inches(2.5), Inches(0.3))
    add_para(tf_b2, "Recognition: +0.012 (6%)", font=BODY, size=Pt(10),
             color=DARK_GRAY, space_after=Pt(0))

    # Script bar
    bar3 = s11.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.05), Inches(4.1),
                                 Inches(0.4), Inches(0.3))
    bar3.fill.solid()
    bar3.fill.fore_color.rgb = RGBColor(147, 197, 253)
    bar3.line.fill.background()
    tf_b3 = text_block(s11, Inches(9.55), Inches(4.1), Inches(2.5), Inches(0.3))
    add_para(tf_b3, "Script Fix: +0.013 (6%)", font=BODY, size=Pt(10),
             color=DARK_GRAY, space_after=Pt(0))

    # Key insight
    tf_insight = text_block(s11, Inches(9.05), Inches(4.8), Inches(3.3), Inches(2.0))
    add_para(tf_insight, "88% of our total improvement came from fixing how we draw bounding boxes.",
             font=BODY, size=Pt(13), color=NAVY, bold=True, space_after=Pt(10))
    add_para(tf_insight, "Not from a better neural network.\nNot from more training data.\nFrom understanding the metric.",
             font=BODY, size=Pt(12), color=MUTED, space_after=Pt(0))

    # ════════════════════════════════════════════
    # SLIDE 12: LESSONS
    # ════════════════════════════════════════════
    s12 = prs.slides.add_slide(blank)
    white_bg(s12)
    title_text(s12, "What We'd Tell Our Week-One Selves")
    add_thin_accent_line(s12)
    add_slide_number(s12, 12)

    lessons = [
        ("LESSON 1",
         "Read the metric before writing code.",
         "We spent a week optimizing the wrong component. The evaluation function is the spec."),
        ("LESSON 2",
         "Simple algorithms beat complex models — when applied correctly.",
         "A 5-line intensity filter outperformed a WBF ensemble. Post-hoc Unicode voting outperformed a script classifier."),
        ("LESSON 3",
         "Coordinate precision matters at the margins.",
         "Integer rounding, 0.45 vs 0.85 NMS, 640 vs 2560 resolution — these \"small\" decisions drove 88% of our gains."),
    ]

    for i, (label, headline, desc) in enumerate(lessons):
        ly = Inches(1.7) + i * Inches(1.85)
        card(s12, Inches(0.8), ly, Inches(11.7), Inches(1.65))
        tf = text_block(s12, Inches(1.2), ly + Inches(0.15), Inches(10.9), Inches(1.4))
        add_para(tf, label, font=BODY, size=Pt(10), color=MID_BLUE, bold=True, space_after=Pt(6))
        add_para(tf, headline, font=HEADER, size=Pt(22), color=NAVY, bold=True, space_after=Pt(6))
        add_para(tf, desc, font=BODY, size=Pt(14), color=DARK_GRAY, space_after=Pt(0))

    # Final score banner at bottom
    banner = s12.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(7.0), Inches(11.7), Inches(0.4)
    )
    banner.fill.solid()
    banner.fill.fore_color.rgb = NAVY
    banner.line.fill.background()
    tf_banner = text_block(s12, Inches(0.8), Inches(7.0), Inches(11.7), Inches(0.4))
    add_para(tf_banner, "FINAL SCORE: 0.65648   |   TOP-TIER PERFORMANCE",
             font=HEADER, size=Pt(14), color=WHITE, bold=True, space_after=Pt(0),
             alignment=PP_ALIGN.CENTER)

    # ── Save ──
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "OCR_Presentation.pptx")
    prs.save(output_path)
    print(f"\n{'='*60}")
    print(f"  Presentation saved: {output_path}")
    print(f"  Slides: 12")
    print(f"  Style: Narrative Storytelling (Apple Keynote × Stanford)")
    print(f"{'='*60}")
    return output_path


if __name__ == "__main__":
    create_presentation()
