import cv2
import pytesseract
import re
import gc
from difflib import SequenceMatcher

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


def similarity(a, b):
    return SequenceMatcher(None, a, b).ratio()


def quality_words(text):
    return re.findall(r"[a-z]{3,}", text.lower())


def is_concise_topic_phrase(words, text):
    if len(words) < 3:
        return False

    long_words = sum(1 for word in words if len(word) >= 5)
    return long_words >= 2 or len(text.strip()) >= 24


def normalize_prefix_key(text):
    text = text.lower()
    text = text.replace("_", " ")
    text = re.sub(r"@\w+", " ", text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\b[a-z]*\d+[a-z\d]*\b", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_handle_like_token(token):
    token = token.strip().lower()
    if not token:
        return False

    if token.startswith("@") or "_" in token:
        return True
    if re.search(r"\d", token):
        return True
    if len(token) >= 15 and token.isalpha():
        return True

    return False


def strip_handle_like_prefix(text):
    words = text.split()
    if len(words) < 4:
        return text

    handle_indexes = []
    for index, word in enumerate(words[:4]):
        if is_handle_like_token(word):
            handle_indexes.append(index)

    if not handle_indexes:
        return text

    candidate = " ".join(words[max(handle_indexes) + 1:]).strip(" ,.-_")
    candidate_words = quality_words(candidate)
    if is_concise_topic_phrase(candidate_words, candidate):
        return candidate

    return text


def best_handle_free_segment(text):
    words = text.split()
    if not words:
        return text

    segments = []
    current_segment = []
    saw_handle = False

    for word in words:
        if is_handle_like_token(word):
            saw_handle = True
            if current_segment:
                segments.append(" ".join(current_segment).strip(" ,.-_"))
                current_segment = []
            continue
        current_segment.append(word)

    if current_segment:
        segments.append(" ".join(current_segment).strip(" ,.-_"))

    if not saw_handle:
        return text

    ranked_segments = []
    for segment in segments:
        cleaned = re.sub(r"\s+", " ", segment).strip(" ,.-_")
        words = quality_words(cleaned)
        if not is_concise_topic_phrase(words, cleaned):
            continue
        ranked_segments.append((count_meaningful_segment_words(cleaned), len(cleaned), cleaned))

    if not ranked_segments:
        return text

    ranked_segments.sort(reverse=True)
    return ranked_segments[0][2]


def count_meaningful_segment_words(text):
    starter_words = {"how", "why", "what", "when", "this", "these", "doctors", "babies", "man", "woman", "child"}
    words = quality_words(text)
    return sum(1 for word in words if len(word) >= 4 or word in starter_words)


def drop_label_before_sentence_starter(text):
    words = text.split()
    if len(words) < 3:
        return text

    sentence_starters = {"how", "why", "what", "when", "this", "these"}
    if words[1].lower() in sentence_starters and words[0].isalpha() and len(words[0]) >= 4:
        candidate = " ".join(words[1:]).strip(" ,.-_")
        candidate_words = quality_words(candidate)
        if is_concise_topic_phrase(candidate_words, candidate):
            return candidate

    return text


def extract_descriptive_clause(text):
    lowered = text.lower()
    starter_patterns = ["how ", "why ", "what ", "this ", "these "]

    start_index = -1
    starter = ""
    for pattern in starter_patterns:
        index = lowered.find(pattern)
        if index != -1 and (start_index == -1 or index < start_index):
            start_index = index
            starter = pattern.strip()

    if start_index == -1:
        return text

    candidate = text[start_index:].strip()
    lowered_candidate = candidate.lower()
    second_start = lowered_candidate.find(starter + " ", len(starter) + 12)
    if second_start != -1:
        candidate = candidate[:second_start].strip(" ,.-_")

    candidate = re.sub(r"\b[a-z]{1,2}\b", " ", candidate, flags=re.IGNORECASE)
    candidate = re.sub(r"\b[a-z]*\d+[a-z\d-]*\b", " ", candidate, flags=re.IGNORECASE)
    candidate = re.sub(r"\s+", " ", candidate).strip(" ,.-_")

    candidate_words = quality_words(candidate)
    if is_concise_topic_phrase(candidate_words, candidate):
        return candidate

    return text


def compress_topic_chunks(chunks):
    compressed = []

    for chunk in chunks:
        cleaned = re.sub(r"\s+", " ", chunk).strip(" ,.-")
        if len(cleaned) < 8:
            continue

        words = quality_words(cleaned)
        if len(words) < 5 and not is_concise_topic_phrase(words, cleaned):
            continue

        if any(similarity(cleaned, existing) > 0.88 for existing in compressed):
            continue

        compressed.append(cleaned)

    compressed.sort(key=len, reverse=True)

    deduped_sentences = []
    seen_sentence_keys = set()
    for chunk in compressed:
        sentences = re.split(r"(?<=[.!?])\s+|,\s+(?=[a-z])", chunk)
        for sentence in sentences:
            sentence = sentence.strip(" ,.-")
            if len(sentence) < 12:
                continue

            words = quality_words(sentence)
            if len(words) < 5 and not is_concise_topic_phrase(words, sentence):
                continue

            key = " ".join(words[:12])
            if key in seen_sentence_keys:
                continue

            seen_sentence_keys.add(key)
            deduped_sentences.append(sentence)

    deduped_sentences.sort(key=len, reverse=True)
    return deduped_sentences[:2]


def detect_repeated_prefix_words(chunks, max_prefix_words=2, min_repeats=2):
    prefix_counts = {}
    canonical_prefixes = []

    for chunk in chunks:
        normalized_chunk = normalize_prefix_key(chunk)
        words = normalized_chunk.split()
        for size in range(1, min(max_prefix_words, len(words)) + 1):
            prefix = " ".join(words[:size]).strip()
            if len(prefix) < 4:
                continue

            matched = False
            for existing in canonical_prefixes:
                if similarity(prefix, existing) > 0.86:
                    prefix_counts[existing] = prefix_counts.get(existing, 0) + 1
                    matched = True
                    break

            if not matched:
                canonical_prefixes.append(prefix)
                prefix_counts[prefix] = prefix_counts.get(prefix, 0) + 1

    repeated = {
        prefix for prefix, count in prefix_counts.items()
        if count >= min_repeats
    }

    # Prefer two-word repeated prefixes over one-word prefixes, but avoid stripping topic words too aggressively.
    return sorted(repeated, key=lambda prefix: (len(prefix.split()), len(prefix)), reverse=True)


def strip_repeated_prefixes(chunks):
    repeated_prefixes = detect_repeated_prefix_words(chunks)
    cleaned_chunks = []

    for chunk in chunks:
        cleaned = chunk
        for prefix in repeated_prefixes:
            normalized_chunk = normalize_prefix_key(cleaned)
            if normalized_chunk.startswith(prefix + " "):
                words = cleaned.split()
                prefix_word_count = len(prefix.split())
                candidate = " ".join(words[prefix_word_count:]).strip(" ,.-_")
                candidate_words = quality_words(candidate)
                if is_concise_topic_phrase(candidate_words, candidate):
                    cleaned = candidate
                    break
        cleaned_chunks.append(cleaned)

    return cleaned_chunks


def drop_header_like_prefix(text):
    words = text.split()
    if len(words) < 5:
        return text

    prefix = words[:2]
    suffix = words[2:]

    # Generic heuristic for repeated short source/page labels appearing at the start.
    if all(word.isalpha() and len(word) >= 4 for word in prefix) and len(" ".join(suffix)) > len(" ".join(prefix)) * 2:
        return " ".join(suffix)

    return text


def strip_branding_and_extract_category(chunk):
    normalized = normalize_ocr_snippet(chunk)
    normalized = strip_handle_like_prefix(normalized)
    normalized = extract_descriptive_clause(normalized)
    normalized = best_handle_free_segment(normalized)
    normalized = drop_label_before_sentence_starter(normalized)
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
    lowered = re.sub(r"\b[a-z]{1,2}\b", " ", lowered)
    lowered = re.sub(r"\b[a-z]*\d+[a-z\d]*\b", " ", lowered)
    lowered = re.sub(r"\s+", " ", lowered).strip()

    words = lowered.split()
    if not words:
        return ""

    # Branding labels are often short; keep category words only.
    if len(words) <= 3:
        category_words = [word for word in words if word in CATEGORY_HINTS]
        return " ".join(category_words).strip()

    return lowered


def dedupe_topic_variants(chunks):
    cleaned_chunks = []

    for chunk in sorted(chunks, key=lambda value: (len(value.split()), len(value))):
        lowered = chunk.lower().strip()
        if not lowered:
            continue

        redundant = False
        for existing in cleaned_chunks:
            existing_lower = existing.lower().strip()
            if lowered == existing_lower:
                redundant = True
                break
            if lowered.endswith(existing_lower) or existing_lower.endswith(lowered):
                redundant = True
                break
            if similarity(lowered, existing_lower) > 0.92:
                redundant = True
                break

        if not redundant:
            cleaned_chunks.append(chunk)

    return cleaned_chunks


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

    stripped_topic_chunks = strip_repeated_prefixes(topic_chunks)
    compressed_topic_chunks = compress_topic_chunks(stripped_topic_chunks)
    topic_chunks = [drop_header_like_prefix(chunk) for chunk in compressed_topic_chunks]
    topic_chunks = dedupe_topic_variants(topic_chunks)

    if not topic_chunks and stripped_topic_chunks:
        fallback_chunks = []
        for chunk in stripped_topic_chunks:
            cleaned = re.sub(r"\s+", " ", chunk).strip(" ,.-")
            words = quality_words(cleaned)
            if is_concise_topic_phrase(words, cleaned):
                fallback_chunks.append(cleaned)

        deduped_fallback = []
        for chunk in fallback_chunks:
            if any(similarity(chunk, existing) > 0.9 for existing in deduped_fallback):
                continue
            deduped_fallback.append(chunk)

        topic_chunks = dedupe_topic_variants(deduped_fallback)[:2]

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

        del processed
        del frame

        if len(normalized) < 6:
            continue

        dedupe_key = normalized.lower()
        if dedupe_key in seen:
            continue

        seen.add(dedupe_key)
        sampled_texts.append(normalized)

    cap.release()
    gc.collect()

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
