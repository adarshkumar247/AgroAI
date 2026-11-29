"""AgroAI Expanded Dataset Downloader (using datasets library streaming)."""

import os
import sys
import io
from collections import defaultdict
from PIL import Image
from datasets import load_dataset

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "backend", "data")

SOURCE_CONFIGS = [
    {
        "hf_repo": "Project-AgML/rice_leaf_disease_classification",
        "crop_prefix": "Rice",
        "class_map": {
            "Bacterial_Leaf_Blight": "Bacterial_Blight",
            "Brown_Spot": "Brown_spot",
            "Healthy_Rice_Leaf": "healthy",
            "Leaf_Blast": "Leaf_Blast",
            "Leaf_Scald": "Leaf_Scald",
            "Sheath_Blight": "Sheath_Blight",
        },
    },
    {
        "hf_repo": "Project-AgML/sugarcane_leaf_disease_classification",
        "crop_prefix": "Sugarcane",
        "class_map": {
            "Banded Chlorosis": "Banded_Chlorosis",
            "Brown Spot": "Brown_Spot",
            "BrownRust": "Brown_Rust",
            "Dried": "Dried",
            "Grassy shoot": "Grassy_Shoot",
            "Healthy": "Healthy",
            "Pokkah Boeng": "Pokkah_Boeng",
            "Sett Rot": "Sett_Rot",
            "Smut": "Smut",
            "Viral Disease": "Viral_Disease",
            "Yellow Leaf": "Yellow_Leaf",
        },
    },
]

TARGET_IMAGES_PER_CLASS = 150


def download_dataset(config):
    hf_repo = config["hf_repo"]
    crop_prefix = config["crop_prefix"]
    class_map = config["class_map"]

    print(f"\n{'='*65}")
    print(f" Downloading: {hf_repo}")
    print(f"{'='*65}")

    ds = load_dataset(hf_repo, split="train", streaming=True)
    print(f"  Features: {ds.features}")

    # Collect per-label examples
    per_label = defaultdict(list)
    count = 0
    for example in ds:
        label = example["label"]
        img = example["image"]
        per_label[label].append(img)
        count += 1
        if count % 500 == 0:
            print(f"  Scanned {count} examples...")

    print(f"  Total scanned: {count}")

    saved_total = 0
    for label_name, target_suffix in class_map.items():
        # Find the integer index for this label name
        label_idx = None
        for idx, name in enumerate(ds.features["label"].names):
            if name == label_name:
                label_idx = idx
                break
        if label_idx is None:
            print(f"    [Skip] {label_name} not found in dataset labels")
            continue

        imgs = per_label.get(label_idx, [])
        print(f"\n  Class: {label_name} -> {crop_prefix}___{target_suffix} (available: {len(imgs)})")

        target_dir = os.path.join(DATA_DIR, f"{crop_prefix}___{target_suffix}")
        os.makedirs(target_dir, exist_ok=True)

        save_count = 0
        for img_obj in imgs:
            if save_count >= TARGET_IMAGES_PER_CLASS:
                break
            try:
                if isinstance(img_obj, dict) and "bytes" in img_obj:
                    img = Image.open(io.BytesIO(img_obj["bytes"]))
                elif isinstance(img_obj, (bytes, bytearray)):
                    img = Image.open(io.BytesIO(img_obj))
                else:
                    img = img_obj
                img = img.convert("RGB")
                out_path = os.path.join(target_dir, f"img_{save_count+1:03d}.jpg")
                img.save(out_path, "JPEG", quality=90)
                save_count += 1
            except Exception as e:
                print(f"    [Error] {e}")

        existing = len([f for f in os.listdir(target_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))])
        print(f"    Saved: {save_count} (total: {existing})")
        saved_total += save_count

    print(f"\n  -> Total saved: {saved_total}")
    return saved_total


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    print("=" * 65)
    print(" AgroAI Expanded Dataset Downloader (datasets library)")
    print("=" * 65)
    print(f"Target: {DATA_DIR}")
    print(f"Per class: {TARGET_IMAGES_PER_CLASS}")
    print("=" * 65)

    total = 0
    for config in SOURCE_CONFIGS:
        total += download_dataset(config)

    print("\n" + "=" * 65)
    print(" Final Inventory")
    print("=" * 65)
    grand_total = 0
    for folder in sorted(os.listdir(DATA_DIR)):
        fpath = os.path.join(DATA_DIR, folder)
        if os.path.isdir(fpath):
            valid = 0
            for fname in os.listdir(fpath):
                fp = os.path.join(fpath, fname)
                try:
                    with Image.open(fp) as im:
                        im.verify()
                    valid += 1
                except Exception:
                    pass
            grand_total += valid
            print(f"  {folder:<40} | {valid:>4}")
    print("-" * 65)
    n_classes = len([f for f in os.listdir(DATA_DIR) if os.path.isdir(os.path.join(DATA_DIR, f))])
    print(f"Total classes: {n_classes}")
    print(f"Total images: {grand_total}")
    print("=" * 65)


if __name__ == "__main__":
    main()
