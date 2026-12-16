"""
Build the Word deliverable (GSBA594_Take_Home_Woronoff.docx) from the tables the notebook saved in results/.
Run after the notebook:  python make_word_doc.py
The comment sentences are written from the actual numbers; read them over and edit freely in Word.
"""
from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Pt, Inches

R = Path("results")
GITHUB = "https://github.com/YOUR-USERNAME/adventure-object-detection"   # <- replace after uploading

summary = pd.read_csv(R / "model_summary.csv")
times = pd.read_csv(R / "detections_long.csv")
features = pd.read_csv(R / "image_features.csv")
per_image = pd.read_csv(R / "per_image_comparison.csv")
n_img = len(per_image)

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
doc.add_heading("GSBA 594 Take-Home Assignment: Object Detection Comparison", level=1)
doc.add_paragraph("Nick Woronoff")


def table(df, widths=None, size=9):
    t = doc.add_table(rows=1, cols=len(df.columns)); t.style = "Light Grid Accent 1"
    for i, c in enumerate(df.columns):
        t.rows[0].cells[i].text = str(c)
    for _, row in df.iterrows():
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = "" if pd.isna(v) else str(v)
    for row in t.rows:
        for i, cell in enumerate(row.cells):
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size)
            if widths:
                cell.width = Inches(widths[i])
    return t


# ---------------- Part A (i) ----------------
doc.add_heading("Part A (i): Three deep-learning object detectors", level=2)
doc.add_paragraph(f"{n_img} openly licensed adventure-sports photos (Wikimedia Commons) were run through YOLOv8s, "
                  "Faster R-CNN (ResNet-50 FPN v2) and DETR (ResNet-50), all pretrained on COCO, on the same CPU "
                  "with a 50% confidence threshold.")
cols = ["Model", "Avg time per image (s)", "Total objects detected", "Avg objects per image",
        "Avg probability", "Distinct object types", "Images with a person"]
doc.add_paragraph("Table 1. Model comparison").runs[0].bold = True
table(summary[cols], size=10)

# per-image object counts with average probability
rows = []
for img in per_image["Image"]:
    r = {"Image": img}
    for m in summary["Model"]:
        d = times[(times.model == m) & (times.image == img)]
        r[m] = f"{len(d)} ({d.probability.mean():.2f})" if len(d) else "0"
    rows.append(r)
doc.add_paragraph()
doc.add_paragraph("Table 2. Objects detected per image (average probability in brackets); full labels in the GitHub notebook").runs[0].bold = True
table(pd.DataFrame(rows), size=9)

fast = summary.loc[summary["Avg time per image (s)"].idxmin()]
slow = summary.loc[summary["Avg time per image (s)"].idxmax()]
most = summary.loc[summary["Total objects detected"].idxmax()]
conf = summary.loc[summary["Avg probability"].idxmax()]
doc.add_paragraph()
doc.add_paragraph(
    f"{fast.Model} was the fastest at {fast['Avg time per image (s)']:.2f} s per image, about "
    f"{slow['Avg time per image (s)'] / fast['Avg time per image (s)']:.0f} times quicker than {slow.Model} "
    f"({slow['Avg time per image (s)']:.2f} s). {most.Model} found the most objects ({int(most['Total objects detected'])}), "
    f"while {conf.Model} was the most confident on average ({conf['Avg probability']:.2f}). "
    "All three reliably found people, but none has a class for wingsuits or parachutes, so these were missed or "
    "mislabeled (parachute canopies usually came out as kites), which shows the limit of models trained on everyday COCO objects.")

# ---------------- Part A (ii) ----------------
doc.add_heading("Part A (ii): Other features extracted", level=2)
fcols = ["Image", "Brightness (0-255)", "Sharpness", "Dominant colors", "Scene (CLIP)", "People (YOLO)", "Largest person % of frame"]
doc.add_paragraph("Table 3. Additional features per image").runs[0].bold = True
table(features[fcols], size=8)
doc.add_paragraph()
doc.add_paragraph(
    "I also measured brightness, contrast, saturation and sharpness with OpenCV, dominant colors with k-means, the scene "
    "type with the CLIP vision-language model, and the athlete's size in the frame from YOLO's person boxes. These are "
    "useful because they describe how a photo looks, not just what is in it: in my course project on 1,062 adventure "
    "Reels, sharpness was linked to posts outperforming, and scene type and subject size let a creator or sponsor sort "
    "and screen content without manual labeling.")

# ---------------- Part B ----------------
doc.add_heading("Part B: GitHub", level=2)
doc.add_paragraph(f"Code, printed outputs and README: {GITHUB}")

doc.add_heading("Acknowledgment", level=2)
doc.add_paragraph("No peers reviewed this work. Claude (Anthropic) was used as a coding assistant, as encouraged in the course; "
                  "the model runs, results and conclusions are my own.")

out = "GSBA594_Take_Home_Woronoff.docx"
doc.save(out)
print("Saved", out)
