import os
import re

import requests

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen2.5:3b-instruct")
OLLAMA_TAGS_URL = os.getenv("OLLAMA_TAGS_URL", "http://localhost:11434/api/tags")

MIN_SOURCE_SCORE = 2
MAX_TRANSCRIPT_WORDS = 120
MAX_OCR_WORDS = 40
MAX_VISION_WORDS = 24
MAX_USER_CONTEXT_WORDS = 80
MAX_PRIMARY_EVIDENCE_WORDS = 55

BASE_STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "if", "then", "that", "this", "these",
    "those", "is", "are", "was", "were", "be", "been", "being", "to", "of", "in",
    "on", "for", "with", "at", "by", "from", "as", "it", "its", "into", "than"
}

KEYWORD_EXTRA_STOPWORDS = {
    "there", "their", "them", "they", "you", "your", "while", "when", "what", "how"
}


def compact_whitespace(text):
    return re.sub(r"\s+", " ", (text or "")).strip()


# =========================
# CONTEXT SELECTION
# =========================

def clean_context_text(text):
    text = re.sub(r"[^\w\s,.?!:;'-]", " ", text or "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_output_text(text):
    text = (text or "").replace("_", "")
    text = text.replace("*", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def to_single_paragraph(text):
    return re.sub(r"\s*\n\s*", " ", clean_output_text(text)).strip()


def truncate_to_complete_sentences(text):
    text = to_single_paragraph(text)
    if not text:
        return ""

    matches = list(re.finditer(r"[^.!?]+[.!?]", text))
    if matches:
        completed = " ".join(match.group(0).strip() for match in matches).strip()
        if completed:
            return completed

    return ""


def format_hook_text(text):
    text = clean_output_text(text)
    if not text:
        return ""

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    text = lines[0] if lines else text
    text = text.strip(" .!?:;,'\"")

    if not text:
        return ""

    words = text.split()
    normalized_words = []
    for word in words:
        if word.startswith("#"):
            continue
        if word.isupper() and len(word) > 1:
            normalized_words.append(word.capitalize())
        else:
            normalized_words.append(word[0].upper() + word[1:] if word else word)

    return " ".join(normalized_words).strip()


def trim_to_words(text, limit):
    words = compact_whitespace(text).split()
    return " ".join(words[:limit]).strip()


def tokenize_words(text):
    return re.findall(r"[a-zA-Z']+", (text or "").lower())


def count_meaningful_words(words):
    return sum(1 for word in words if len(word) >= 4 and word not in BASE_STOPWORDS)


def extract_keywords(text):
    stopwords = BASE_STOPWORDS | KEYWORD_EXTRA_STOPWORDS
    words = tokenize_words(text)
    return {
        word for word in words
        if len(word) >= 4 and word not in stopwords
    }


def keyword_overlap_ratio(source_keywords, reference_keywords):
    if not source_keywords or not reference_keywords:
        return 0.0
    return len(source_keywords & reference_keywords) / max(len(source_keywords), 1)


def collapse_repeated_phrases(text, min_phrase_words=4, max_phrase_words=8):
    words = compact_whitespace(text).split()
    if len(words) < min_phrase_words * 2:
        return compact_whitespace(text)

    for size in range(max_phrase_words, min_phrase_words - 1, -1):
        collapsed = []
        index = 0
        changed = False

        while index < len(words):
            phrase = words[index:index + size]
            next_phrase = words[index + size:index + (2 * size)]
            if len(phrase) == size and phrase == next_phrase:
                collapsed.extend(phrase)
                index += size * 2
                changed = True
            else:
                collapsed.append(words[index])
                index += 1

        words = collapsed
        if changed:
            break

    return " ".join(words).strip()


def trim_trailing_source_label(text):
    words = compact_whitespace(text).split()
    if len(words) < 6:
        return compact_whitespace(text)

    tail = words[-2:]
    if all(word.isalpha() and len(word) >= 5 for word in tail):
        head = words[:-2]
        if len(head) >= 5:
            return " ".join(head).strip()

    return " ".join(words).strip()


def unsupported_keyword_drift(context, generated_text):
    context_keywords = extract_keywords(context)
    generated_keywords = extract_keywords(generated_text)

    if not generated_keywords:
        return 0

    unsupported_keywords = generated_keywords - context_keywords
    if not context_keywords:
        return min(len(unsupported_keywords), 3)

    drift_ratio = len(unsupported_keywords) / max(len(generated_keywords), 1)
    if len(unsupported_keywords) >= 6 and drift_ratio >= 0.55:
        return 3
    if len(unsupported_keywords) >= 4 and drift_ratio >= 0.45:
        return 2
    if len(unsupported_keywords) >= 3 and drift_ratio >= 0.35:
        return 1

    return 0


def generic_context_penalty(text):
    lowered = (text or "").lower()
    generic_phrases = {
        "general audience", "for everyone", "viral reel", "instagram reel",
        "good caption", "write a caption", "social media post"
    }
    return sum(1 for phrase in generic_phrases if phrase in lowered)


def contradictory_vision_penalty(vision_text, transcript_text="", ocr_text="", user_context=""):
    vision_lower = (vision_text or "").lower()
    if not vision_lower:
        return 0

    vision_keywords = extract_keywords(vision_lower)
    if len(vision_keywords) < 4:
        return 0

    transcript_keywords = extract_keywords(transcript_text)
    ocr_keywords = extract_keywords(ocr_text)
    user_keywords = extract_keywords(user_context)

    transcript_overlap = len(vision_keywords & transcript_keywords)
    ocr_overlap = len(vision_keywords & ocr_keywords)
    user_overlap = len(vision_keywords & user_keywords)
    transcript_ratio = keyword_overlap_ratio(vision_keywords, transcript_keywords)
    ocr_ratio = keyword_overlap_ratio(vision_keywords, ocr_keywords)
    user_ratio = keyword_overlap_ratio(vision_keywords, user_keywords)

    strong_other_sources = 0
    if len(transcript_keywords) >= 4:
        strong_other_sources += 1
    if len(ocr_keywords) >= 4:
        strong_other_sources += 1
    if len(user_keywords) >= 4:
        strong_other_sources += 1

    supported_sources = 0
    if transcript_overlap >= 2:
        supported_sources += 1
    if ocr_overlap >= 2:
        supported_sources += 1
    if user_overlap >= 2:
        supported_sources += 1

    strongest_ratio = max(transcript_ratio, ocr_ratio, user_ratio)

    if strong_other_sources >= 1 and strongest_ratio <= 0.2 and len(vision_keywords - (transcript_keywords | ocr_keywords | user_keywords)) >= 4:
        return 3
    if strong_other_sources >= 2 and supported_sources == 0:
        return 3
    if strong_other_sources >= 1 and supported_sources == 0:
        return 1

    return 0


def should_drop_vision_source(vision_text, transcript_text="", ocr_text="", user_context=""):
    vision_keywords = extract_keywords(vision_text)
    if len(vision_keywords) < 4:
        return False

    transcript_keywords = extract_keywords(transcript_text)
    ocr_keywords = extract_keywords(ocr_text)
    user_keywords = extract_keywords(user_context)

    strong_text_sources = sum(
        1 for keywords in [transcript_keywords, ocr_keywords, user_keywords]
        if len(keywords) >= 4
    )
    supporting_sources = sum(
        1 for keywords in [transcript_keywords, ocr_keywords, user_keywords]
        if len(vision_keywords & keywords) >= 2
    )

    strongest_ratio = max(
        keyword_overlap_ratio(vision_keywords, transcript_keywords),
        keyword_overlap_ratio(vision_keywords, ocr_keywords),
        keyword_overlap_ratio(vision_keywords, user_keywords)
    )

    return (
        (strong_text_sources >= 2 and supporting_sources == 0) or
        (strong_text_sources >= 1 and strongest_ratio <= 0.2 and len(vision_keywords) >= 6)
    )


def compress_transcript_text(text):
    cleaned = clean_context_text(text)
    parts = re.split(r"(?<=[.!?])\s+|\s{2,}", cleaned)

    filler_starts = {"oh", "yeah", "okay", "ok", "hmm", "um", "uh", "so", "well", "now"}
    kept = []
    seen = set()

    for part in parts:
        normalized = compact_whitespace(part)
        lowered = normalized.lower()
        words = tokenize_words(lowered)

        if len(words) < 4:
            continue
        if words and words[0] in filler_starts and len(words) < 8:
            continue
        if lowered in seen:
            continue

        seen.add(lowered)
        kept.append(normalized)

    return trim_to_words(" ".join(kept), MAX_TRANSCRIPT_WORDS)


def compress_primary_evidence_text(text):
    words = compact_whitespace(text).split()
    return " ".join(words[:MAX_PRIMARY_EVIDENCE_WORDS]).strip()


def estimate_source_quality(text, source_name):
    words = tokenize_words(text)
    if not words:
        return 0

    unique_ratio = len(set(words)) / max(len(words), 1)
    long_word_count = sum(1 for word in words if len(word) >= 5)
    meaningful_word_count = count_meaningful_words(words)
    score = 0

    if len(words) >= 8:
        score += 2
    if unique_ratio >= 0.55:
        score += 1
    if long_word_count >= 4:
        score += 1
    if meaningful_word_count >= 5:
        score += 1

    source_bias = {
        "transcript": 0,
        "ocr": 2,
        "vision": 1,
        "user_context": 2
    }
    score += source_bias.get(source_name, 0)

    filler_terms = {
        "transcript": {
            "music", "applause", "laughing", "foreign", "instrumental",
            "la", "yeah", "oh", "uh", "um", "okay", "ok"
        },
        "ocr": {"subscribe", "follow", "like", "share", "boost", "post", "view", "insights"},
        "vision": {"close", "image", "photo"},
        "user_context": {"caption", "hook", "reel", "instagram", "post"}
    }.get(source_name, set())

    filler_hits = sum(1 for word in words if word in filler_terms)
    if filler_hits >= max(2, len(words) // 4):
        score -= 2

    if len(words) <= 4:
        score -= 1

    if source_name == "user_context":
        score -= generic_context_penalty(text)

    return score


def compress_ocr_text(text):
    if isinstance(text, dict):
        topic_text = clean_context_text(text.get("topic_text", ""))
        topic_text = collapse_repeated_phrases(topic_text)
        topic_text = trim_trailing_source_label(topic_text)
        return trim_to_words(topic_text, MAX_OCR_WORDS)

    cleaned = clean_context_text(text)
    cleaned = collapse_repeated_phrases(cleaned)
    cleaned = trim_trailing_source_label(cleaned)
    parts = re.split(r"(?<=[.!?])\s+|\s{2,}", cleaned)

    kept = []
    seen = set()

    for part in parts:
        normalized = compact_whitespace(part).lower()
        if len(normalized) < 4 or normalized in seen:
            continue
        seen.add(normalized)
        kept.append(part.strip())

    return trim_to_words(" ".join(kept), MAX_OCR_WORDS)


def compress_ocr_category_hints(text):
    if not isinstance(text, dict):
        return ""

    hints = text.get("category_hints", []) or []
    cleaned_hints = []
    seen = set()

    for hint in hints:
        normalized = clean_context_text(hint).lower()
        if len(normalized) < 3 or normalized in seen:
            continue
        seen.add(normalized)
        cleaned_hints.append(normalized)

    return " ".join(cleaned_hints[:8]).strip()


def build_context_payload(ocr, transcript, vision, user_context=""):
    user_context_clean = trim_to_words(clean_context_text(user_context), MAX_USER_CONTEXT_WORDS)
    transcript_clean = compress_transcript_text(transcript)
    ocr_clean = compress_ocr_text(ocr)
    ocr_category_hints = compress_ocr_category_hints(ocr)
    vision_clean = trim_to_words(clean_context_text(vision), MAX_VISION_WORDS)
    vision_score = estimate_source_quality(vision_clean, "vision") - contradictory_vision_penalty(
        vision_clean,
        transcript_text=transcript_clean,
        ocr_text=f"{ocr_clean} {ocr_category_hints}".strip(),
        user_context=user_context_clean
    )

    candidates = [
        ("User guidance", user_context_clean, estimate_source_quality(user_context_clean, "user_context")),
        ("Spoken content", transcript_clean, estimate_source_quality(transcript_clean, "transcript")),
        ("On-screen topic text", ocr_clean, estimate_source_quality(ocr_clean, "ocr")),
        ("OCR category hints", ocr_category_hints, estimate_source_quality(ocr_category_hints, "ocr")),
        ("Visual scene", vision_clean, vision_score)
    ]

    score_map = {label: score for label, _, score in candidates}
    strong_transcript = score_map.get("Spoken content", 0) >= 4
    strong_ocr = max(
        score_map.get("On-screen topic text", 0),
        score_map.get("OCR category hints", 0)
    ) >= 4

    if (strong_transcript and strong_ocr and vision_score < MIN_SOURCE_SCORE) or should_drop_vision_source(
        vision_clean,
        transcript_text=transcript_clean,
        ocr_text=f"{ocr_clean} {ocr_category_hints}".strip(),
        user_context=user_context_clean
    ):
        candidates = [item for item in candidates if item[0] != "Visual scene"]

    useful_candidates = [
        (label, value, score)
        for label, value, score in candidates
        if value and score >= MIN_SOURCE_SCORE
    ]

    if not useful_candidates:
        useful_candidates = [(label, value, score) for label, value, score in candidates if value]

    useful_candidates.sort(key=lambda item: item[2], reverse=True)

    if useful_candidates:
        primary = useful_candidates[0]
        sections = [(
            f"Primary evidence ({primary[0]})",
            compress_primary_evidence_text(primary[1]),
            primary[2]
        )]

        for label, value, score in useful_candidates[1:]:
            strength = "Supporting evidence" if score >= primary[2] - 1 else "Weak evidence"
            sections.append((f"{strength} ({label})", value, score))
    else:
        sections = []

    low_confidence = False
    if useful_candidates:
        top_score = useful_candidates[0][2]
        strong_sources = sum(1 for _, _, score in useful_candidates if score >= 4)
        low_confidence = top_score < 4 or (strong_sources == 0 and len(useful_candidates) <= 2)
    else:
        low_confidence = True

    if sections:
        return {
            "context_text": "\n".join(f"{label}: {value}" for label, value, _ in sections),
            "low_confidence": low_confidence,
        }

    return {
        "context_text": "Spoken content: short video with limited text context available.",
        "low_confidence": True,
    }


# =========================
# OLLAMA CALL
# =========================

def ensure_ollama_ready():
    try:
        response = requests.get(OLLAMA_TAGS_URL, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            "Ollama server is not running. Start it with `ollama serve` in another terminal."
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Unable to reach Ollama at {OLLAMA_TAGS_URL}: {exc}") from exc


def ensure_ollama_model_available():
    payload = ensure_ollama_ready()
    models = payload.get("models", [])
    available_names = {
        model.get("name", "")
        for model in models
        if model.get("name")
    }

    if MODEL_NAME not in available_names:
        raise RuntimeError(
            f"Ollama model `{MODEL_NAME}` is not installed. Run `ollama pull {MODEL_NAME}` first."
        )


def generate_response(prompt):
    ensure_ollama_model_available()

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.6,
                "top_p": 0.9,
                "repeat_penalty": 1.15,
                "num_predict": 180
            }
        },
        timeout=90
    )

    if not response.ok:
        error_message = response.text.strip()
        try:
            error_payload = response.json()
            error_message = (
                error_payload.get("error")
                or error_payload.get("message")
                or error_message
            )
        except ValueError:
            pass

        if MODEL_NAME in error_message and "not found" in error_message.lower():
            raise RuntimeError(
                f"Ollama model `{MODEL_NAME}` is not available. Run `ollama pull {MODEL_NAME}` first."
            )

        raise RuntimeError(
            f"Ollama request failed for model `{MODEL_NAME}`: {error_message or response.status_code}"
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise RuntimeError("Ollama returned a non-JSON response.") from exc

    return payload.get("response", "")


# =========================
# PARSE OUTPUT
# =========================

def normalize_hashtags(text):
    tags = re.findall(r"#\w+", text or "")
    if not tags:
        return ""

    unique_tags = []
    seen = set()

    for tag in tags:
        lowered = tag.lower()
        if lowered not in seen:
            unique_tags.append(tag)
            seen.add(lowered)
        if len(unique_tags) == 5:
            break

    return " ".join(unique_tags)


def fallback_hashtags(context):
    lowered = (context or "").lower()
    keywords = list(extract_keywords(lowered))

    tag_map = [
        ("science", "#science"),
        ("physics", "#physics"),
        ("biology", "#biology"),
        ("chemistry", "#chemistry"),
        ("technology", "#technology"),
        ("tech", "#technology"),
        ("engineering", "#engineering"),
        ("health", "#health"),
        ("medical", "#medical"),
        ("finance", "#finance"),
        ("business", "#business"),
        ("news", "#news"),
        ("history", "#history"),
        ("space", "#space"),
        ("nature", "#nature"),
        ("animal", "#animals"),
        ("explainer", "#explainer"),
        ("education", "#education")
    ]

    tags = []
    for keyword, tag in tag_map:
        if keyword in lowered and tag not in tags:
            tags.append(tag)
        if len(tags) == 5:
            break

    defaults = ["#explainer", "#education", "#facts", "#insight", "#curiousminds"]
    for tag in defaults:
        if tag not in tags:
            tags.append(tag)
        if len(tags) == 5:
            break

    if len(tags) < 5:
        for keyword in keywords:
            if len(keyword) < 4:
                continue
            candidate = f"#{keyword.replace(' ', '')}"
            if candidate.lower() not in {tag.lower() for tag in tags}:
                tags.append(candidate)
            if len(tags) == 5:
                break

    return " ".join(tags)


def caption_looks_incomplete(caption):
    caption = to_single_paragraph(caption)
    if not caption:
        return True

    stripped = caption.strip()
    if stripped and stripped[-1] not in ".!?":
        return True

    if len(stripped.split()) < 12:
        return True

    return False


def parse_output(output):
    text = clean_output_text(output)

    pattern = re.compile(
        r"Hook:\s*(.*?)\s*Caption:\s*(.*?)\s*Hashtags:\s*(.*)",
        re.IGNORECASE | re.DOTALL
    )
    match = pattern.search(text)

    if match:
        hook = clean_output_text(match.group(1))
        caption = clean_output_text(match.group(2))
        hashtags = normalize_hashtags(match.group(3))
        return hook, caption, hashtags

    hook, caption = "", ""
    caption_lines = []
    hashtag_lines = []
    current_section = None

    for raw_line in text.splitlines():
        line = raw_line.strip()
        lowered = line.lower()

        if lowered.startswith("hook:"):
            current_section = "hook"
            hook = clean_output_text(line.split(":", 1)[1].strip())
        elif lowered.startswith("caption:"):
            current_section = "caption"
            first_line = line.split(":", 1)[1].strip()
            if first_line:
                caption_lines.append(first_line)
        elif lowered.startswith("hashtags:"):
            current_section = "hashtags"
            first_line = line.split(":", 1)[1].strip()
            if first_line:
                hashtag_lines.append(first_line)
        elif current_section == "caption" and line:
            caption_lines.append(line)
        elif current_section == "hashtags" and line:
            hashtag_lines.append(line)

    caption = to_single_paragraph(" ".join(caption_lines))
    hashtags = normalize_hashtags(" ".join(hashtag_lines))

    return hook, caption, hashtags


# =========================
# VALIDATION AND RANKING
# =========================

def detect_style(hook, caption):
    combined = f"{hook} {caption}".lower()

    if any(word in combined for word in ["why", "how", "what", "secret", "actually", "turns out"]):
        return "curiosity"
    return "informative"


def score_output(hook, caption, hashtags, context=""):
    hook_words = hook.split()
    caption_words = caption.split()
    score = 0

    if 4 <= len(hook_words) <= 10:
        score += 3
    if 28 <= len(caption_words) <= 85:
        score += 3
    if hashtags.count("#") == 5:
        score += 2
    if any(word in hook.lower() for word in ["why", "how", "what", "actually", "turns"]):
        score += 2
    if any(phrase in caption.lower() for phrase in ["this is why", "that is why", "which means", "instead of", "because"]):
        score += 2

    caption_lower = caption.lower()
    hook_lower = hook.lower()
    hedge_terms = {"appears", "seems", "possibly", "maybe", "suggests", "likely"}
    hedge_hits = sum(1 for word in tokenize_words(caption_lower) if word in hedge_terms)
    if hedge_hits >= 2:
        score -= 3

    meaningful_caption_words = count_meaningful_words(tokenize_words(caption_lower))
    if meaningful_caption_words >= 10:
        score += 2
    elif meaningful_caption_words <= 5:
        score -= 2

    generic_hashtags = {"#reels", "#trending", "#viral", "#content", "#video"}
    hashtag_tokens = re.findall(r"#\w+", hashtags.lower())
    if hashtag_tokens and sum(1 for tag in hashtag_tokens if tag in generic_hashtags) >= 3:
        score -= 2

    context_keywords = extract_keywords(context)
    output_keywords = extract_keywords(f"{hook_lower} {caption_lower} {hashtags.lower()}")
    overlap = context_keywords & output_keywords
    if len(overlap) >= 3:
        score += 3
    elif context_keywords and len(overlap) == 0:
        score -= 3

    score -= unsupported_keyword_drift(context, f"{hook_lower} {caption_lower}")

    emoji_count = len(re.findall(r"[^\w\s,.:;!?'\-#]", hook))
    if emoji_count > 1:
        score -= 1

    return score


def is_valid_output(hook, caption, hashtags):
    return (
        3 <= len(hook.split()) <= 10 and
        20 <= len(caption.split()) <= 90 and
        3 <= hashtags.count("#") <= 5 and
        "[" not in caption and
        "\"" not in hook and
        not caption_looks_incomplete(caption)
    )


def salvage_output(hook, caption, hashtags, context, low_confidence=False):
    hook = format_hook_text(hook)
    caption = truncate_to_complete_sentences(caption) or to_single_paragraph(caption)
    hashtags = normalize_hashtags(hashtags)

    if not hook and caption:
        first_line = caption.splitlines()[0].strip()
        hook = format_hook_text(" ".join(first_line.split()[:7]))

    if not caption or caption_looks_incomplete(caption):
        fallback_caption = truncate_to_complete_sentences(context)
        if not fallback_caption:
            words = compact_whitespace(context).split()
            fallback_caption = " ".join(words[:36]).strip()
            if fallback_caption and not fallback_caption.endswith((".", "!", "?")):
                fallback_caption += "."
        caption = to_single_paragraph(fallback_caption)

    if not hashtags or hashtags.count("#") < 3:
        hashtags = fallback_hashtags(context)

    if low_confidence and hook:
        hook = format_hook_text(re.sub(r"[!?]+", "", hook))

    if low_confidence and caption:
        caption = to_single_paragraph(caption)

    return {
        "style": "informative" if low_confidence else detect_style(hook, caption),
        "hook": hook or ("Take a look!👀" if low_confidence else "Wait for the End 🤯"),
        "caption": caption or "Wait for the End 🤯",
        "hashtags": hashtags
    }


def fallback_output(context, low_confidence=False):
    words = compact_whitespace(context).split()
    caption = " ".join(words[:36]).strip()

    if caption and not caption.endswith((".", "!", "?")):
        caption += "."

    return {
        "style": "informative",
        "hook": "Take a look!👀" if low_confidence else "Wait for the End 🤯",
        "caption": caption or "Wait for the End 🤯",
        "hashtags": fallback_hashtags(context)
    }


# =========================
# STYLE PROMPT
# =========================

def build_prompt(context, low_confidence=False):
    return f"""
You are a high-quality Instagram reel strategist writing for strong retention.

Ground yourself in the context below.
If User guidance exists, treat it as high-priority intent.
Use the section marked Primary evidence as the strongest signal.
Use spoken content only when it looks meaningful.
Use on-screen text to identify the topic when speech is weak or missing.
Use visual scene details to infer the main action or process.
Do not invent names, studies, brands, statistics, or claims that are not supported.

Context:
{context}

Task:
Create exactly ONE best Instagram content set.
Choose the better direction yourself:
1. curiosity-driven and attention-grabbing
2. informative and insight-driven

Write like a smart human creator, not like an AI assistant.
Aim for the level of a polished educational Instagram page. 


Output requirements:
- Hook: 5-10 words, title case, punchy, natural, clean, emoji optional
- Caption: One paragraph, 2-4 complete sentences.
- Hashtags: exactly 5 niche relevant hashtags

Rules:
- No storytelling angle
- No multiple options
- No generic filler
- No quotation marks around the hook
- Avoid vague praise and motivational language
- If the evidence is weak or noisy, stay plain, factual, and conservative instead of dramatic
- Caption must explain the phenomenon shown in the video or share an interesting fact related to it.
- Caption should earn attention by being useful, specific, and insightful.
- Caption must end as a complete thought, never as a clipped fragment
- Keep wording simple and specific
- When speech is weak, rely more on visuals and OCR
- Prefer describing what is visibly happening over guessing hidden intent
- Do not mention source page names, handles, or credits from the original post
- Do not use emojis unless they feel highly natural, and use at most one
- A single relevant emoji in the hook is allowed and can improve appeal, but only when it fits the topic naturally.
- Prefer concrete nouns from the evidence, like the real object, process, or phenomenon, over generic phrases like environment, scene, or structure
- If transcript and OCR agree strongly on the topic, do not let weaker visual guesses override them
- Write like a credible educator or explainer page, not like generic AI copy
- Avoid fluff, filler adjectives, and empty curiosity bait
- Avoid introducing abstract conclusions or dramatic claims that are not clearly supported by the evidence
- If the evidence mentions a specific phenomenon, use that phrase directly in the caption
- Build the hook from the actual caption idea, not from random hype
- Hooks should feel attention-worthy and natural; surprise, shock, or wonder can work when supported by the evidence
- Build hashtags from the core nouns, subject, process, or central idea in the caption
- Prefer specific topic hashtags that emerge from the evidence over broad generic tags
{"- Low-confidence mode is active: prefer plain factual description over explanation or interpretation\n- Do not infer causes, mechanisms, motives, or hidden details unless clearly supported\n- If the evidence is weak, describe only what is directly supported by the available context" if low_confidence else ""}

Output format:
Hook:
Caption:
Hashtags:
"""


# =========================
# MAIN FUNCTION
# =========================

def generate_content(ocr_text, transcript, vision_caption, user_context=""):
    context_bundle = build_context_payload(ocr_text, transcript, vision_caption, user_context=user_context)
    context = context_bundle["context_text"]
    low_confidence = context_bundle["low_confidence"]
    prompt = build_prompt(context, low_confidence=low_confidence)

    candidates = []
    salvage_candidates = []

    for _ in range(2):
        output = generate_response(prompt)
        hook, caption, hashtags = parse_output(output)
        salvage_candidates.append(salvage_output(hook, caption, hashtags, context, low_confidence=low_confidence))

        if is_valid_output(hook, caption, hashtags):
            candidates.append({
                "style": "informative" if low_confidence else detect_style(hook, caption),
                "hook": hook,
                "caption": to_single_paragraph(caption),
                "hashtags": hashtags,
                "score": score_output(hook, caption, hashtags, context=context)
            })

    if not candidates:
        for candidate in salvage_candidates:
            if candidate["hook"] and candidate["caption"]:
                return {"best": candidate}
        return {"best": fallback_output(context, low_confidence=low_confidence)}

    best_output = max(candidates, key=lambda item: item["score"])
    best_output.pop("score", None)
    return {"best": best_output}
