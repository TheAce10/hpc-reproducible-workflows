"""
NeuroScan CCRE PPT Editor
Edits the existing PPTX to match the required 14-slide CCRE structure.
"""

from pptx import Presentation
from pptx.util import Pt
from pptx.oxml.ns import qn
from lxml import etree
import copy
import os

PPTX_PATH = r"C:\Users\Elikem\Studies\HPC\Presentation\Guide\Neuroscan\NeuroScan CCRE PPT.pptx"


# ── helpers ──────────────────────────────────────────────────────────────────

def clear_and_set_tf(tf, items):
    """
    items: list of dicts with keys:
        text  : str
        level : int   (default 0)
        bold  : bool  (default False)
        size  : int or None  (points)
    Clears the text frame and rewrites it with the given items.
    """
    txBody = tf._txBody
    for p in txBody.findall(qn('a:p')):
        txBody.remove(p)

    for item in items:
        p_elem = etree.SubElement(txBody, qn('a:p'))
        pPr = etree.SubElement(p_elem, qn('a:pPr'))
        pPr.set('lvl', str(item.get('level', 0)))
        r_elem = etree.SubElement(p_elem, qn('a:r'))
        rPr = etree.SubElement(r_elem, qn('a:rPr'))
        rPr.set('lang', 'en-US')
        rPr.set('dirty', '0')
        if item.get('bold'):
            rPr.set('b', '1')
        if item.get('size'):
            rPr.set('sz', str(item['size'] * 100))
        t_elem = etree.SubElement(r_elem, qn('a:t'))
        t_elem.text = item['text']


def get_ph(slide, idx):
    """Return the placeholder shape with the given idx, or None."""
    for shape in slide.placeholders:
        if shape.placeholder_format.idx == idx:
            return shape
    return None


def delete_slide(prs, index):
    """Delete slide at the given index."""
    xml_slides = prs.slides._sldIdLst
    R_ID_ATTR = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    rId = prs.slides._sldIdLst[index].get(R_ID_ATTR)
    prs.part.drop_rel(rId)
    del xml_slides[index]


def add_content_slide(prs, layout):
    """Add a new slide using the given layout and return it."""
    return prs.slides.add_slide(layout)


def set_title_and_body(slide, section_label, title_text, body_items, section_ph_idx=0, title_ph_idx=1, body_ph_idx=None):
    """
    Set section label (ph idx 0), title (ph idx 1), body (ph idx 1 or body_ph_idx).
    For OBJECT layout slides: section label is idx 0, body (which includes the title line) is idx 1.
    We embed the title as the first bold line inside idx 1.
    """
    # Section label: placeholder idx 0
    ph0 = get_ph(slide, section_ph_idx)
    if ph0:
        clear_and_set_tf(ph0.text_frame, [{"text": section_label, "level": 0}])
        print(f"  Set section label (ph{section_ph_idx}): {section_label!r}")
    else:
        print(f"  WARNING: placeholder idx {section_ph_idx} not found for section label")

    # Title: placeholder idx 1 first paragraph bold, then body items
    ph1 = get_ph(slide, title_ph_idx if body_ph_idx is None else title_ph_idx)
    if body_ph_idx is None:
        # Title + body share placeholder idx 1
        if ph1:
            all_items = [{"text": title_text, "level": 0, "bold": True}] + body_items
            clear_and_set_tf(ph1.text_frame, all_items)
            print(f"  Set title+body (ph1): title={title_text!r}, {len(body_items)} body items")
        else:
            print(f"  WARNING: placeholder idx {title_ph_idx} not found")
    else:
        # Title and body are separate placeholders
        if ph1:
            clear_and_set_tf(ph1.text_frame, [{"text": title_text, "level": 0, "bold": True}])
            print(f"  Set title (ph{title_ph_idx}): {title_text!r}")
        ph_body = get_ph(slide, body_ph_idx)
        if ph_body:
            clear_and_set_tf(ph_body.text_frame, body_items)
            print(f"  Set body (ph{body_ph_idx}): {len(body_items)} items")
        else:
            print(f"  WARNING: body placeholder idx {body_ph_idx} not found")


# ── load ─────────────────────────────────────────────────────────────────────

prs = Presentation(PPTX_PATH)
print(f"Loaded: {PPTX_PATH}")
print(f"Slides before edit: {len(prs.slides)}")

# Store the OBJECT layout (used by slide 2) for new slides
object_layout = prs.slides[1].slide_layout   # OBJECT layout
title_layout  = prs.slides[0].slide_layout   # TITLE layout

print(f"Content layout: {object_layout.name!r}")
print()


# ── STEP 1: Delete slides 8, 9, 10 (indices 7, 8, 9) in reverse order ────────

print("=== Deleting slides 8, 9, 10 ===")
for idx in [9, 8, 7]:
    delete_slide(prs, idx)
    print(f"  Deleted slide at index {idx}")
print(f"Slides after deletion: {len(prs.slides)}")
print()


# ── STEP 2: Update existing slides 1–7 ────────────────────────────────────────

# -- SLIDE 1: Title slide --
print("=== Slide 1: Title ===")
slide1 = prs.slides[0]
ph0 = get_ph(slide1, 0)
ph1 = get_ph(slide1, 1)

if ph0:
    clear_and_set_tf(ph0.text_frame, [{"text": "NEUROSCAN", "level": 0, "bold": True}])
    print("  Set title placeholder (ph0): 'NEUROSCAN'")

if ph1:
    subtitle_items = [
        {"text": "Brain Tumour Classification from MRI Scans Using Transfer Learning", "level": 0},
        {"text": "Presentation by:", "level": 0},
        {"text": "Prince Kofi Asiedu  ·  Bless Elikem Krapah  ·  Ireneaus Nyame", "level": 0},
        {"text": "Centre for Computational Research & Education (CCRE)", "level": 0},
    ]
    clear_and_set_tf(ph1.text_frame, subtitle_items)
    print("  Set subtitle placeholder (ph1): 4 lines")

# Update the free text box too (presenters)
for shape in slide1.shapes:
    if not shape.is_placeholder and shape.has_text_frame:
        clear_and_set_tf(shape.text_frame, [])   # clear the extra text box
        print("  Cleared extra text box on slide 1")
print()


# -- SLIDE 2: Problem Context --
print("=== Slide 2: Problem Context ===")
slide2 = prs.slides[1]
ph0 = get_ph(slide2, 0)
ph1 = get_ph(slide2, 1)

if ph0:
    clear_and_set_tf(ph0.text_frame, [{"text": "PROBLEM CONTEXT", "level": 0}])
    print("  Set section label: 'PROBLEM CONTEXT'")

if ph1:
    items = [
        {"text": "The Clinical Problem", "level": 0, "bold": True},
        {"text": "Brain tumours are life-threatening and time-sensitive to diagnose", "level": 0},
        {"text": "Manual MRI review is slow, subjective and prone to inter-reader variability", "level": 0},
        {"text": "Misclassification of tumour type directly affects treatment choice", "level": 0},
        {"text": "Radiologist shortages in sub-Saharan Africa worsen access to timely diagnosis", "level": 0},
        {"text": "AI-assisted classification can augment clinical decision-making", "level": 0},
    ]
    clear_and_set_tf(ph1.text_frame, items)
    print("  Set body (ph1): title + 5 bullets")
print()


# -- SLIDE 3: Research Gap --
print("=== Slide 3: Research Gap ===")
slide3 = prs.slides[2]
ph0 = get_ph(slide3, 0)
ph1 = get_ph(slide3, 1)

if ph0:
    clear_and_set_tf(ph0.text_frame, [{"text": "RESEARCH GAP", "level": 0}])
    print("  Set section label: 'RESEARCH GAP'")

if ph1:
    items = [
        {"text": "The Technical Gap", "level": 0, "bold": True},
        {"text": "Most CNN studies benchmark a single architecture — no systematic comparison", "level": 0},
        {"text": "Few works report inference efficiency alongside classification performance", "level": 0},
        {"text": "No open-source, reproducible tool targeted at low-resource African settings", "level": 0},
        {"text": "Gap: rigorous multi-architecture comparison with explainability and deployment", "level": 0},
    ]
    clear_and_set_tf(ph1.text_frame, items)
    print("  Set body (ph1): title + 4 bullets")
print()


# -- SLIDE 4: Objectives (was "Proposed Solution" at index 3) --
print("=== Slide 4: Aim & Objectives ===")
slide4 = prs.slides[3]
ph0 = get_ph(slide4, 0)
ph1 = get_ph(slide4, 1)

if ph0:
    clear_and_set_tf(ph0.text_frame, [{"text": "AIM & OBJECTIVES", "level": 0}])
    print("  Set section label: 'AIM & OBJECTIVES'")

if ph1:
    items = [
        {"text": "Research Aim and Objectives", "level": 0, "bold": True},
        {"text": "AIM: Develop and compare CNN transfer-learning models for automated brain tumour classification.", "level": 0, "bold": True},
        {"text": "1.  Preprocess the Brain Tumour MRI Dataset (7,023 scans, 4 classes)", "level": 1},
        {"text": "2.  Fine-tune EfficientNetB3, VGG16 and DenseNet121 via two-phase transfer learning", "level": 1},
        {"text": "3.  Evaluate accuracy, precision, recall, F1 and per-class performance", "level": 1},
        {"text": "4.  Identify the best model and deploy as a web app with Grad-CAM explanations", "level": 1},
        {"text": "5.  Assess computational trade-offs across architectures", "level": 1},
    ]
    clear_and_set_tf(ph1.text_frame, items)
    print("  Set body (ph1): title + aim + 5 objectives")
print()


# -- SLIDE 5: Methodology: Pipeline (was "AIM & OBJECTIVES" at index 4) --
print("=== Slide 5: Two-Phase Transfer Learning Pipeline ===")
slide5 = prs.slides[4]
ph0 = get_ph(slide5, 0)
ph1 = get_ph(slide5, 1)

if ph0:
    clear_and_set_tf(ph0.text_frame, [{"text": "METHODOLOGY", "level": 0}])
    print("  Set section label: 'METHODOLOGY'")

if ph1:
    items = [
        {"text": "Two-Phase Transfer Learning Pipeline", "level": 0, "bold": True},
        {"text": "Pre-trained CNN backbone frozen — custom 4-class head trained only (Phase 1, 10 epochs)", "level": 0},
        {"text": "Top convolutional blocks unfrozen — end-to-end fine-tuning (Phase 2, 15 epochs)", "level": 0},
        {"text": "Optimiser: AdamW with CosineAnnealingLR schedule across both phases", "level": 0},
        {"text": "DenseNet121: focal loss (gamma = 2.0) to address class imbalance", "level": 0},
        {"text": "All models trained concurrently as independent SLURM jobs on CCRE HPC cluster", "level": 0},
    ]
    clear_and_set_tf(ph1.text_frame, items)
    print("  Set body (ph1): title + 5 bullets")
print()


# -- SLIDE 6: Data & Setup (was PICTURE_WITH_CAPTION, idx 5) --
# This slide uses PICTURE_WITH_CAPTION_TEXT layout; ph0=section label, ph2=caption
# We will repurpose ph0 for section label and add a body via ph2 (or a text-only approach)
# Since layout only has ph0 and ph2, we update both.
print("=== Slide 6: Dataset and Experimental Setup ===")
slide6 = prs.slides[5]
ph0 = get_ph(slide6, 0)
ph2 = get_ph(slide6, 2)

if ph0:
    clear_and_set_tf(ph0.text_frame, [{"text": "METHODOLOGY", "level": 0}])
    print("  Set ph0: 'METHODOLOGY'")

if ph2:
    items = [
        {"text": "Dataset and Experimental Setup", "level": 0, "bold": True},
        {"text": "Dataset: Brain Tumour MRI Dataset — Masoud Nickparvar (Kaggle)", "level": 0},
        {"text": "7,023 MRI scans across 4 classes: glioma, meningioma, pituitary, no tumour", "level": 0},
        {"text": "Train: 5,712 samples  |  Test: 1,600 samples (400 per class, held out)", "level": 0},
        {"text": "Preprocessing: 224x224 resize, ImageNet normalisation, data augmentation", "level": 0},
        {"text": "GPU: NVIDIA A10G (24 GB)  |  Cluster: SLURM-managed HPC", "level": 0},
    ]
    clear_and_set_tf(ph2.text_frame, items)
    print("  Set ph2 (caption): title + 5 bullets")
print()


# -- SLIDE 7: CNN Architectures (was PICTURE_WITH_CAPTION, idx 6) --
print("=== Slide 7: CNN Architectures and Training ===")
slide7 = prs.slides[6]
ph0 = get_ph(slide7, 0)
ph1 = get_ph(slide7, 1)
ph2 = get_ph(slide7, 2)

if ph0:
    clear_and_set_tf(ph0.text_frame, [{"text": "METHODOLOGY", "level": 0}])
    print("  Set ph0: 'METHODOLOGY'")

# Try ph1 first, fall back to ph2
target_ph = ph1 if ph1 else ph2
if target_ph:
    items = [
        {"text": "CNN Architectures and Training", "level": 0, "bold": True},
        {"text": "Three ImageNet pre-trained models fine-tuned via two-phase transfer learning", "level": 0},
        {"text": "EfficientNetB3 — compound-scaled efficient feature extraction", "level": 0},
        {"text": "VGG16 — deep sequential convolution blocks, strong baseline", "level": 0},
        {"text": "DenseNet121 — dense skip connections for feature reuse", "level": 0},
        {"text": "Custom 4-class classification head added to each backbone", "level": 0},
        {"text": "Evaluation: accuracy, precision, recall, F1 (weighted), per-class breakdown", "level": 0},
    ]
    clear_and_set_tf(target_ph.text_frame, items)
    print(f"  Set body (ph{target_ph.placeholder_format.idx}): title + 6 bullets")
    if ph2 and target_ph is ph1:
        # also clear ph2 if it exists separately
        clear_and_set_tf(ph2.text_frame, [])
print()


# ── STEP 3: Add new slides 8–14 ───────────────────────────────────────────────

new_slides_data = [
    # (section_label, title, body_items)
    (
        "RESULTS",
        "Overall Model Performance (n = 1,600)",
        [
            {"text": "VGG16:          93.0% accuracy  |  F1: 0.929  —  Best overall model", "level": 0},
            {"text": "EfficientNetB3: 92.0% accuracy  |  F1: 0.918", "level": 0},
            {"text": "DenseNet121:    91.0% accuracy  |  F1: 0.909", "level": 0},
            {"text": "All models within 2% of each other — strong ensemble potential", "level": 0},
            {"text": "Soft-vote ensemble deployed in NeuroScan web application", "level": 0},
            {"text": "(See Figure 1: overall accuracy, F1, precision, recall with 95% CI error bars)", "level": 0},
        ],
    ),
    (
        "RESULTS",
        "Per-Class Recall Analysis",
        [
            {"text": "Pituitary and No-Tumour: consistently >96% recall across all models", "level": 0},
            {"text": "Glioma: most challenging class — 77.8% (EfficientNetB3) to 80.8% (DenseNet121)", "level": 0},
            {"text": "Meningioma: 91.5% (DenseNet121) to 94.8% (VGG16)", "level": 0},
            {"text": "DenseNet121 achieves highest glioma recall — focal loss aids minority class", "level": 0},
            {"text": "VGG16 leads meningioma recall — clinically important (often benign)", "level": 0},
            {"text": "(See Figure 2: per-class recall heatmap  |  Figure 3: per-class P/R/F1)", "level": 0},
        ],
    ),
    (
        "RESULTS",
        "Training Dynamics — Phase 1 vs Phase 2",
        [
            {"text": "All models converged within 25 epochs (10 Phase 1 + 15 Phase 2)", "level": 0},
            {"text": "Phase 2 fine-tuning delivered 5–10% validation accuracy gain over Phase 1", "level": 0},
            {"text": "DenseNet121 focal loss yields lower absolute loss values — not comparable", "level": 0},
            {"text": "No significant overfitting observed — train/val curves track closely", "level": 0},
            {"text": "(See Figure 4: loss and accuracy training curves for all three models)", "level": 0},
        ],
    ),
    (
        "DISCUSSION",
        "Key Findings and Limitations",
        [
            {"text": "All three CNNs exceed 91% accuracy — viable AI diagnostic support tools", "level": 0},
            {"text": "VGG16 best overall; DenseNet121 best for glioma (hardest class)", "level": 0},
            {"text": "Grad-CAM heatmaps confirm models attend to tumour regions — interpretable", "level": 0},
            {"text": "Glioma misclassification remains the primary clinical risk factor", "level": 0},
            {"text": "Limitation: single dataset, no external validation cohort", "level": 0},
            {"text": "Limitation: class distribution differs from real-world clinical prevalence", "level": 0},
        ],
    ),
    (
        "CONCLUSION",
        "Summary and Impact",
        [
            {"text": "Three CNN models trained and compared via two-phase transfer learning", "level": 0},
            {"text": "VGG16 achieves 93% accuracy — selected for NeuroScan deployment", "level": 0},
            {"text": "Soft-vote ensemble of all three models improves robustness", "level": 0},
            {"text": "Fully open-source and reproducible — codebase hosted on GitHub", "level": 0},
            {"text": "Demonstrates AI-assisted diagnosis potential in resource-limited settings", "level": 0},
            {"text": "NeuroScan web app live with Grad-CAM explainability", "level": 0},
        ],
    ),
    (
        "FUTURE WORK",
        "Next Steps",
        [
            {"text": "External validation on African hospital MRI datasets", "level": 0},
            {"text": "Multi-modal fusion: MRI + clinical metadata", "level": 0},
            {"text": "Real-time inference optimisation (ONNX / TensorRT)", "level": 0},
            {"text": "Federated learning for privacy-preserving distributed training", "level": 0},
            {"text": "Prospective clinical study comparing model vs radiologist performance", "level": 0},
        ],
    ),
    (
        "ACKNOWLEDGEMENTS",
        "Acknowledgements",
        [
            {"text": "This work was completed as part of the CCRE HPC Research Training Program. We acknowledge the support of the PRIDSM Laboratory, Department of Mechanical Engineering, KNUST.", "level": 0},
            {"text": "We thank the instructors and mentors for guidance, and the CCRE cohort for collaboration and feedback.", "level": 0},
            {"text": "Dataset: Brain Tumour MRI Dataset by Masoud Nickparvar (Kaggle).", "level": 0},
            {"text": "Computing resources provided by the CCRE HPC cluster (NVIDIA A10G GPU).", "level": 0},
        ],
    ),
]

slide_numbers = [8, 9, 10, 11, 12, 13, 14]

for i, (section, title, body) in enumerate(new_slides_data):
    slide_num = slide_numbers[i]
    print(f"=== Adding Slide {slide_num}: {title} ===")
    new_slide = prs.slides.add_slide(object_layout)

    # Set section label (ph0)
    ph0 = get_ph(new_slide, 0)
    if ph0:
        clear_and_set_tf(ph0.text_frame, [{"text": section, "level": 0}])
        print(f"  Set ph0: {section!r}")
    else:
        print("  WARNING: ph0 not found")

    # Set title + body in ph1
    ph1 = get_ph(new_slide, 1)
    if ph1:
        all_items = [{"text": title, "level": 0, "bold": True}] + body
        clear_and_set_tf(ph1.text_frame, all_items)
        print(f"  Set ph1: title={title!r} + {len(body)} items")
    else:
        print("  WARNING: ph1 not found")
    print()


# ── STEP 4: Save ──────────────────────────────────────────────────────────────

prs.save(PPTX_PATH)
print(f"Saved to: {PPTX_PATH}")
print(f"Total slides: {len(prs.slides)}")
print()
print("=== SUMMARY ===")
print(f"  Deleted: slides 8, 9, 10 (draft guide + blanks)")
print(f"  Updated: slides 1-7 with corrected CCRE content")
print(f"  Added:   7 new slides (Results x3, Discussion, Conclusion, Future Work, Acknowledgements)")
print(f"  Final slide count: {len(prs.slides)}")

# Verify final structure
print()
print("=== FINAL SLIDE STRUCTURE ===")
for si, slide in enumerate(prs.slides):
    ph0 = get_ph(slide, 0)
    ph1 = get_ph(slide, 1)
    label = ph0.text_frame.text.strip() if ph0 and ph0.has_text_frame else "(no ph0)"
    title_line = ""
    if ph1 and ph1.has_text_frame and ph1.text_frame.paragraphs:
        title_line = ph1.text_frame.paragraphs[0].text.strip()
    print(f"  Slide {si+1}: [{label}] {title_line!r}")
