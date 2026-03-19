import cv2
import pytesseract
import re

CATEGORY_HINTS = {
    "science", "tech", "technology", "biology", "physics", "chemistry",
    "health", "medical", "history", "finance", "business", "news",
    "politics", "sports", "animal", "nature", "space", "ai", "education"
}

BRANDING_TERMS = {
    "follow", "credit", "credits", "source", "original", "audio", "view",
    "insights", "boost", "post", "share", "subscribe", "like"
}

def preprocess_ocr_frame(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return thresh


def normalize_ocr_snippet(text):
    text = re.sub(r"[^\w\s,.?!:-]", " ", text or "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def strip_branding_and_extract_category(chunk):
    normalized = normalize_ocr_snippet(chunk)
    lowered = normalized.lower()

    if not lowered:
        return ""

    # Remove obvious handles, URLs, and source-credit boilerplate.
    lowered = re.sub(r"\b(?:www|http|https)\S*\b", " ", lowered)
    lowered = re.sub(r"\b\w+\.com\b", " ", lowered)
    lowered = re.sub(r"@\w+", " ", lowered)
    lowered = re.sub(
        r"\b(?:follow|credit|credits|source|original audio|view insights|boost post|share|subscribe|like)\b",
        " ",
        lowered
    )
    lowered = re.sub(r"\s+", " ", lowered).strip()

    words = lowered.split()
    if not words:
        return ""

    # Branding labels are often short; keep category words only.
    if len(words) <= 3:
        category_words = [word for word in words if word in CATEGORY_HINTS]
        return " ".join(category_words).strip()

    return lowered


def extract_ocr_signals(text):
    chunks = re.split(r"(?<=[.!?])\s+|\s{2,}", text or "")
    topic_chunks = []
    category_hints = []
    branding_noise = []

    seen_topics = set()
    seen_categories = set()
    seen_noise = set()

    for chunk in chunks:
        normalized = normalize_ocr_snippet(chunk)
        lowered = normalized.lower()
        if len(lowered) < 2:
            continue

        words = lowered.split()
        category_words = [word for word in words if word in CATEGORY_HINTS]
        branding_words = [word for word in words if word in BRANDING_TERMS or word.startswith("@")]

        cleaned = strip_branding_and_extract_category(chunk)

        if len(words) <= 3 and category_words:
            for word in category_words:
                if word not in seen_categories:
                    category_hints.append(word)
                    seen_categories.add(word)
            continue

        if branding_words and len(words) <= 5:
            if lowered not in seen_noise:
                branding_noise.append(lowered)
                seen_noise.add(lowered)
            for word in category_words:
                if word not in seen_categories:
                    category_hints.append(word)
                    seen_categories.add(word)
            continue

        if cleaned and len(cleaned) >= 4 and cleaned not in seen_topics:
            topic_chunks.append(cleaned)
            seen_topics.add(cleaned)
            for word in category_words:
                if word not in seen_categories:
                    category_hints.append(word)
                    seen_categories.add(word)

    return {
        "topic_text": " ".join(topic_chunks).strip(),
        "category_hints": category_hints,
        "branding_noise": branding_noise,
    }


def extract_text_from_video(video_path, sample_seconds=1.5, max_samples=12):
    cap = cv2.VideoCapture(video_path)

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

    if total_frames <= 0:
        cap.release()
        return ""

    step = max(int(fps * sample_seconds), 1)
    sampled_texts = []
    seen = set()

    for frame_index in range(0, total_frames, step):
        if len(sampled_texts) >= max_samples:
            break

        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = cap.read()
        if not ret:
            continue

        processed = preprocess_ocr_frame(frame)
        text = pytesseract.image_to_string(processed, config="--psm 6")
        normalized = normalize_ocr_snippet(text)

        if len(normalized) < 6:
            continue

        dedupe_key = normalized.lower()
        if dedupe_key in seen:
            continue

        seen.add(dedupe_key)
        sampled_texts.append(normalized)

    cap.release()

    return " ".join(sampled_texts)


def clean_ocr_text(text):
    signals = extract_ocr_signals(text)
    parts = []

    if signals["topic_text"]:
        parts.append(signals["topic_text"])
    if signals["category_hints"]:
        parts.append(" ".join(signals["category_hints"]))

    text = " ".join(parts)
    return re.sub(r"\s+", " ", text).strip()
