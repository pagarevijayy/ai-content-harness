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
    stopwords = {
        "the", "a", "an", "and", "or", "but", "if", "then", "that", "this", "these",
        "those", "is", "are", "was", "were", "be", "been", "being", "to", "of", "in",
        "on", "for", "with", "at", "by", "from", "as", "it", "its", "into", "than"
    }
    return sum(1 for word in words if len(word) >= 4 and word not in stopwords)


def generic_context_penalty(text):
    lowered = (text or "").lower()
    generic_phrases = {
        "general audience", "for everyone", "viral reel", "instagram reel",
        "good caption", "write a caption", "social media post"
    }
    return sum(1 for phrase in generic_phrases if phrase in lowered)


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
        return trim_to_words(topic_text, MAX_OCR_WORDS)

    cleaned = clean_context_text(text)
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

    candidates = [
        ("User guidance", user_context_clean, estimate_source_quality(user_context_clean, "user_context")),
        ("Spoken content", transcript_clean, estimate_source_quality(transcript_clean, "transcript")),
        ("On-screen topic text", ocr_clean, estimate_source_quality(ocr_clean, "ocr")),
        ("OCR category hints", ocr_category_hints, estimate_source_quality(ocr_category_hints, "ocr")),
        ("Visual scene", vision_clean, estimate_source_quality(vision_clean, "vision"))
    ]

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
        sections = [(f"Primary evidence ({primary[0]})", primary[1], primary[2])]

        for label, value, score in useful_candidates[1:]:
            strength = "Supporting evidence" if score >= primary[2] - 1 else "Weak evidence"
            sections.append((f"{strength} ({label})", value, score))
    else:
        sections = []

    if sections:
        return "\n".join(f"{label}: {value}" for label, value, _ in sections)

    return "Spoken content: short video with limited text context available."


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

    return " ".join(tags)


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

    caption = clean_output_text("\n".join(caption_lines))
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


def score_output(hook, caption, hashtags):
    hook_words = hook.split()
    caption_words = caption.split()
    score = 0

    if 4 <= len(hook_words) <= 10:
        score += 3
    if 28 <= len(caption_words) <= 85:
        score += 3
    if hashtags.count("#") == 5:
        score += 2
    if any(tag in hashtags.lower() for tag in ["#science", "#physics", "#biology", "#depthperception", "#babydevelopment"]):
        score += 1
    if any(word in hook.lower() for word in ["why", "how", "what", "actually", "turns"]):
        score += 2
    if any(phrase in caption.lower() for phrase in ["this is why", "that is why", "which means", "instead of", "because"]):
        score += 2
    if 2 <= caption.count("\n") <= 4:
        score += 1
    if any(phrase in caption.lower() for phrase in ["little ones", "unlock", "amazing journey"]):
        score -= 4

    return score


def is_valid_output(hook, caption, hashtags):
    return (
        3 <= len(hook.split()) <= 10 and
        20 <= len(caption.split()) <= 90 and
        3 <= hashtags.count("#") <= 5 and
        "[" not in caption and
        "\"" not in hook
    )


def salvage_output(hook, caption, hashtags, context):
    hook = format_hook_text(hook)
    caption = clean_output_text(caption)
    hashtags = normalize_hashtags(hashtags)

    if not hook and caption:
        first_line = caption.splitlines()[0].strip()
        hook = format_hook_text(" ".join(first_line.split()[:7]))

    if not caption:
        caption = " ".join(compact_whitespace(context).split()[:24]).strip()

    if caption and "\n" not in caption:
        words = caption.split()
        if len(words) >= 24:
            caption = "\n".join([
                " ".join(words[:8]),
                " ".join(words[8:16]),
                " ".join(words[16:24]),
            ]).strip()
        elif len(words) >= 16:
            caption = "\n".join([
                " ".join(words[:8]),
                " ".join(words[8:16]),
            ]).strip()

    if not hashtags or hashtags.count("#") < 3:
        hashtags = fallback_hashtags(context)

    return {
        "style": detect_style(hook, caption),
        "hook": hook or "Here’s What Happens",
        "caption": caption or "A short, clear moment worth sharing.",
        "hashtags": hashtags
    }


def fallback_output(context):
    words = compact_whitespace(context).split()
    caption = " ".join(words[:36]).strip()

    if caption and not caption.endswith((".", "!", "?")):
        caption += "."

    return {
        "style": "informative",
        "hook": "Here’s What Stands Out",
        "caption": caption or "A short, clear moment worth sharing.",
        "hashtags": fallback_hashtags(context)
    }


# =========================
# STYLE PROMPT
# =========================

def build_prompt(context):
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
- Hook: 5-10 words, title case, punchy, natural, clean, optional one relevant emoji at the end
- Caption: 3-5 lines, around 35-80 words total
- Hashtags: exactly 5 relevant hashtags

Rules:
- No storytelling angle
- No multiple options
- No generic filler
- No quotation marks around the hook
- Avoid vague praise and motivational language
- Caption must explain the visible phenomenon, process, or implication
- Keep wording simple and specific
- When speech is weak, rely more on visuals and OCR
- Prefer describing what is visibly happening over guessing hidden intent
- Do not mention source page names, handles, or credits from the original post
- Do not use emojis unless they feel highly natural, and use at most one
- Prefer specific niche hashtags over generic tags like reels or trending

Output format:
Hook:
Caption:
Hashtags:
"""


# =========================
# MAIN FUNCTION
# =========================

def generate_content(ocr_text, transcript, vision_caption, user_context=""):
    context = build_context_payload(ocr_text, transcript, vision_caption, user_context=user_context)
    prompt = build_prompt(context)

    candidates = []
    salvage_candidates = []

    for _ in range(2):
        output = generate_response(prompt)
        hook, caption, hashtags = parse_output(output)
        salvage_candidates.append(salvage_output(hook, caption, hashtags, context))

        if is_valid_output(hook, caption, hashtags):
            candidates.append({
                "style": detect_style(hook, caption),
                "hook": hook,
                "caption": caption,
                "hashtags": hashtags,
                "score": score_output(hook, caption, hashtags)
            })

    if not candidates:
        for candidate in salvage_candidates:
            if candidate["hook"] and candidate["caption"]:
                return {"best": candidate}
        return {"best": fallback_output(context)}

    best_output = max(candidates, key=lambda item: item["score"])
    best_output.pop("score", None)
    return {"best": best_output}
