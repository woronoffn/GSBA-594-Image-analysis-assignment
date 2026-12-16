# Adventure-Sports Object Detection Comparison

GSBA 594 Take-Home Assignment (Part A and B). Nick Woronoff

This project runs **three pretrained deep-learning object detectors** on the same set of adventure-sports photos
(wingsuit flying, BASE jumping, skydiving, paragliding) and compares them on **speed, number of objects detected,
and detection probability**. It then extracts **additional image features** (lighting, color, sharpness,
scene type, subject size) that object detection alone does not provide.

It builds on my course project, *Adventure Reel Breakout Predictor*, which measured the same kinds of
visual features on 1,062 Instagram Reels.

## Models compared

| Model | Type | Library | Training data |
|---|---|---|---|
| YOLOv8s | One-stage CNN detector | `ultralytics` | COCO, 80 classes |
| Faster R-CNN ResNet-50 FPN v2 | Two-stage CNN detector (region proposals, then classification) | `torchvision` | COCO, 80 classes |
| DETR ResNet-50 | Transformer detector | Hugging Face `transformers` | COCO, 80 classes |

All three use the same 50% confidence threshold and run on the CPU, so the timings are a fair comparison.
Part (ii) adds OpenCV image statistics, k-means dominant colors, and OpenAI CLIP zero-shot scene classification.

## Which images to use, and how many

- **Number:** 10 to 15 images. The default script downloads **12** (at most 3 per topic). Fewer than 10 makes the
  averages unreliable; many more just makes the run longer (Faster R-CNN takes a few seconds per image on a CPU).
- **Type:** color JPEG or PNG photographs, **at least 640 pixels wide**, of adventure or outdoor sports with
  people in the scene (wingsuit flying, BASE jumping, skydiving, paragliding, climbing). A mix of close-ups and wide
  landscape shots is best, because it shows where the detectors succeed (people, cars, buildings) and where they
  fail (tiny distant athletes, and equipment such as wingsuits and parachutes that COCO has no class for).
- **Source:** `download_images.py` pulls openly licensed photos from **Wikimedia Commons** and writes the author
  and license of each one to `images/credits.csv`. You can also drop your own photos into `images/` instead.
- The images are **not uploaded** to this repository (see `.gitignore`); the script recreates a comparable set.

## How to run

```bash
pip install -r requirements.txt
python download_images.py                 # creates images/ with 12 photos and credits.csv
jupyter notebook object_detection_comparison.ipynb    # run all cells
```

On Windows with Anaconda, `run_assignment.bat` does all of this in one double-click and also builds the Word summary.
The first run downloads the pretrained model weights (about 22 MB for YOLOv8s, 170 MB for Faster R-CNN, 160 MB for DETR, 600 MB for CLIP).

## Files

| File | Purpose |
|---|---|
| `object_detection_comparison.ipynb` | Main notebook: all code, with the printed tables and figures saved in it |
| `download_images.py` | Downloads the test photos from Wikimedia Commons and records credits |
| `make_word_doc.py` | Builds the Word write-up from the result tables |
| `results/model_summary.csv` | Table 1: speed, objects detected, and probability per model |
| `results/per_image_comparison.csv` | Table 2: objects each model found in each image |
| `results/objects_by_label.csv` | Table 3: detections by object type |
| `results/image_features.csv` | Table 4: Part (ii) extra features per image |
| `results/detections_long.csv` | Every single detection with its label, probability and box |
| `results/*.png` | Speed and confidence chart, and annotated sample images |

## Results

See the printed tables in the notebook. In short: YOLO is the fastest by a wide margin, the two-stage and
transformer models are slower but tend to find more small objects, and none of the three can recognize
wingsuits or parachutes because those are not COCO classes. Fine-tuning on labeled adventure-sports images
would be the next step.

## Credits

Images: Wikimedia Commons contributors (see `images/credits.csv`, generated at download time).
Models: Ultralytics YOLOv8; torchvision Faster R-CNN; Facebook AI DETR; OpenAI CLIP.
