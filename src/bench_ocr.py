import cv2
import pytesseract
import re

from modules.text_ocr_extraction import (
    preprocess_ocr_frame,
    clean_ocr_text,
    normalize_ocr_snippet
)

# ===== PATHS =====
IMAGE_PATH = "../data/benchmarking/ocr/images/img_108.jpg"
GT_PATH = "../data/benchmarking/ocr/gt/img_108.txt"


# ===== PARSE ICDAR GT =====
def parse_icdar_gt(path):
    texts = []

    with open(path, "r", encoding="utf-8-sig") as f:
        for line in f:
            parts = line.strip().split(',')
            if len(parts) < 9:
                continue

            text = ",".join(parts[8:]).strip()

            if text in ["", "###"]:
                continue

            texts.append(text.lower())

    return " ".join(texts)


# ===== NORMALIZATION =====
def normalize(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# ===== F1 METRIC =====
def calculate_f1(gt_text, pred_text):
    gt_words = set(normalize(gt_text).split())
    pred_words = set(normalize(pred_text).split())

    if not gt_words:
        return 0, 0, 0

    tp = len(gt_words & pred_words)
    fp = len(pred_words - gt_words)
    fn = len(gt_words - pred_words)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0

    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0

    return precision, recall, f1


# ===== MAIN =====
def run():
    img = cv2.imread(IMAGE_PATH)

    # Ground truth
    gt_text = parse_icdar_gt(GT_PATH)
    gt_text = normalize(gt_text)

    print("\n===== GROUND TRUTH =====")
    print(gt_text)

    # ===== RAW OCR =====
    raw_out = pytesseract.image_to_string(img, config="--psm 6")
    raw_out = normalize_ocr_snippet(raw_out)

    # ===== YOUR OCR PIPELINE =====
    processed = preprocess_ocr_frame(img)
    engine_out = pytesseract.image_to_string(processed, config="--psm 6")
    system_out = clean_ocr_text(engine_out)
    system_out = normalize(system_out)

    # ===== SCORES =====
    p_raw, r_raw, f1_raw = calculate_f1(gt_text, raw_out)
    p_sys, r_sys, f1_sys = calculate_f1(gt_text, system_out)

    # ===== PRINT RESULTS =====
    print("\n===== RAW OCR =====")
    print(raw_out)
    print(f"Precision: {p_raw:.3f}, Recall: {r_raw:.3f}, F1: {f1_raw:.3f}")

    print("\n===== CLEAN OCR (YOUR SYSTEM) =====")
    print(system_out)
    print(f"Precision: {p_sys:.3f}, Recall: {r_sys:.3f}, F1: {f1_sys:.3f}")

    print("\n===== SUMMARY =====")
    print(f"Raw OCR F1:    {f1_raw:.3f}")
    print(f"Clean OCR F1:  {f1_sys:.3f}")
    print(f"Improvement:   {(f1_sys - f1_raw):+.3f}")


if __name__ == "__main__":
    run()