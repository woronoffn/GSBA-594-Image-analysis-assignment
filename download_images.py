"""
Download a small, openly licensed test set of adventure-sports photos from Wikimedia Commons.

Why Wikimedia Commons: every file there is free to reuse and comes with its author and license,
which this script records in images/credits.csv so the images can be credited properly.

Usage:   python download_images.py               # tops the folder up to 12 images
         python download_images.py --target 15
Photos already in images/ are kept, so the script can be re-run safely. Wikimedia limits how fast
a client can ask for files (HTTP 429), so the script waits and retries when that happens.
The images are NOT uploaded to GitHub (see .gitignore); anyone can rebuild a comparable set with this script.
"""
import argparse, csv, re, time
from pathlib import Path
import requests

API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "GSBA594-object-detection-assignment/1.1 (student project; https://github.com)"}
TOPICS = ["wingsuit", "BASE jumping", "skydiving", "parachuting", "paragliding",
          "rock climbing", "mountaineering", "hang gliding"]
PER_TOPIC = 3                      # at most this many photos per topic, so the set stays varied
OUT = Path(__file__).resolve().parent / "images"
CREDITS = OUT / "credits.csv"
FIELDS = ["file", "topic", "title", "author", "license", "page_url", "download_url"]


def get(url, params=None, tries=6):
    """GET with polite retries: on a 429 (too many requests) or a network error, wait longer each time."""
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=60)
            if r.status_code == 200:
                return r
            print(f"  server said {r.status_code}, waiting...")
        except requests.RequestException as e:
            print(f"  network error ({type(e).__name__}), waiting...")
        time.sleep(5 * (i + 1))   # 5, 10, 15 ... seconds
    return None


def search(topic):
    """Return candidate photos (JPEG, at least 640 px wide) for one search topic."""
    params = {"action": "query", "format": "json", "generator": "search", "gsrsearch": topic,
              "gsrnamespace": 6, "gsrlimit": 40, "prop": "imageinfo",
              "iiprop": "url|mime|size|extmetadata", "iiurlwidth": 1024}
    r = get(API, params)
    pages = (r.json().get("query", {}).get("pages", {}) if r else {})
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        info = (p.get("imageinfo") or [{}])[0]
        if info.get("mime") != "image/jpeg" or info.get("width", 0) < 640:
            continue
        meta = info.get("extmetadata", {})
        clean = lambda k: re.sub("<[^>]+>", "", meta.get(k, {}).get("value", "")).strip()
        out.append({"title": p["title"], "download_url": info.get("thumburl") or info["url"],
                    "page_url": info.get("descriptionurl", ""), "author": clean("Artist"),
                    "license": clean("LicenseShortName")})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", type=int, default=12, help="total number of images wanted in images/")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)

    # keep whatever was downloaded before
    rows = list(csv.DictReader(open(CREDITS, encoding="utf-8"))) if CREDITS.exists() else []
    rows = [r for r in rows if (OUT / r["file"]).exists()]
    have_titles = {r["title"] for r in rows}
    per_topic = {}
    for r in rows:
        per_topic[r["topic"]] = per_topic.get(r["topic"], 0) + 1
    print(f"{len(rows)} images already in images/, target is {args.target}")

    for topic in TOPICS:
        if len(rows) >= args.target:
            break
        if per_topic.get(topic, 0) >= PER_TOPIC:
            continue
        print(f"searching '{topic}'...")
        for c in search(topic):
            if len(rows) >= args.target or per_topic.get(topic, 0) >= PER_TOPIC:
                break
            if c["title"] in have_titles:
                continue
            r = get(c["download_url"])
            if r is None:
                print(f"  gave up on {c['title']}")
                continue
            n = len(rows) + 1
            name = f"{n:02d}_{re.sub('[^a-z0-9]+', '_', topic.lower()).strip('_')}.jpg"
            (OUT / name).write_bytes(r.content)
            rows.append({"file": name, "topic": topic, **c})
            have_titles.add(c["title"])
            per_topic[topic] = per_topic.get(topic, 0) + 1
            print(f"saved {name}  <- {c['title']}")
            time.sleep(2)          # stay well under Wikimedia's rate limit
        time.sleep(2)

    with open(CREDITS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"\n{len(rows)} images in {OUT} (credits in images/credits.csv)")
    if len(rows) < 10:
        print("WARNING: fewer than 10 images. Run again in a few minutes, or add your own photos to images/.")


if __name__ == "__main__":
    main()
