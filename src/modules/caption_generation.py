import requests
import re

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "phi3"

# =========================
# CONTEXT SELECTION
# =========================

def select_best_context(ocr, transcript, vision):
    if ocr and len(ocr.strip()) > 40:
        return ocr
    if transcript and len(transcript.strip()) > 30:
        return transcript
    return vision


# =========================
# CLEAN TEXT
# =========================

def clean_context_text(text):
    text = re.sub(r'[^\w\s,.]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def clean_output_text(text):
    text = text.replace("_", "")
    text = text.replace("*", "")
    return text.strip()

# =========================
# OLLAMA CALL
# =========================

def generate_response(prompt):
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False
        }
    )
    return response.json()["response"]


# =========================
# PARSE OUTPUT
# =========================

def parse_output(output):
    hook, caption, hashtags = "", "", ""

    for line in output.split("\n"):
        if "Hook:" in line:
            hook = line.replace("Hook:", "").strip()
        elif "Caption:" in line:
            caption = line.replace("Caption:", "").strip()
        elif "Hashtags:" in line:
            hashtags = line.replace("Hashtags:", "").strip()
    
    hook = clean_output_text(hook)
    caption = clean_output_text(caption)
    hashtags = clean_output_text(hashtags)

    return hook, caption, hashtags


# =========================
# VALIDATION
# =========================

def is_valid_output(hook, caption, hashtags):
    return (
        len(hook.split()) >= 2 and
        len(caption.split()) >= 6 and
        "#" in hashtags and
        "[" not in caption and
        "\"" not in hook
    )


# =========================
# SCORING FUNCTION
# =========================

def score_output(hook, caption):

    score = 0

    # curiosity hooks
    if any(word in hook.lower() for word in ["why", "how", "what"]):
        score += 15

    # realistic caption
    if len(caption.split()) >= 10:
        score += 10

    # penalize weird symbols
    if "_" in hook or "*" in hook:
        score -= 10

    return score


# =========================
# STYLE PROMPTS
# =========================

def build_prompt(context, style):

    style_instruction = {
        "viral": "Make it curiosity-driven and attention-grabbing like Instagram reels.",
        "educational": "Make it informative and insight-driven.",
        "storytelling": "Make it emotional and narrative-driven."
    }[style]

    return f"""
    You are a professional Instagram content creator.

    Context:
    {context}

    {style_instruction}

    Generate:

    Hook: (max 8 words, lowercase, no symbols, no underscores)
    Caption: (3–5 short lines, each line under 12 words, total under 60 words, natural, insightful, no fluff)
    Hashtags: (5 common instagram hashtags, simple words only)

    Rules:
    - No symbols like _ or *
    - No fake or complex hashtags
    - Avoid generic phrases like "little ones"
    - Sound human, not AI
    - Keep it clean and realistic

    Output format:
    Hook:
    Caption:
    Hashtags:
    """


# =========================
# MAIN FUNCTION
# =========================

def generate_content(ocr_text, transcript, vision_caption):

    context = select_best_context(ocr_text, transcript, vision_caption)
    context = clean_context_text(context)

    styles = ["viral", "educational", "storytelling"]
    results = []

    for style in styles:

        prompt = build_prompt(context, style)

        for _ in range(2):  # retry per style

            output = generate_response(prompt)
            hook, caption, hashtags = parse_output(output)

            if is_valid_output(hook, caption, hashtags):

                score = score_output(hook, caption)

                results.append({
                    "style": style,
                    "hook": hook,
                    "caption": caption,
                    "hashtags": hashtags,
                    "score": score
                })
                break

    # sort by best
    results = sorted(results, key=lambda x: x["score"], reverse=True)

    return {
        "top_3": results,
        "best": results[0] if results else {}
    }