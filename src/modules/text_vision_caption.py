import os
import re

import cv2
import torch
from PIL import Image
from transformers import (
    AutoModelForCausalLM,
    AutoProcessor,
    BlipForConditionalGeneration,
    BlipProcessor,
    logging as hf_logging,
)

hf_logging.set_verbosity_error()

VISION_BACKEND = os.getenv("VISION_BACKEND", "florence").lower()
VISION_SAMPLES = int(os.getenv("VISION_SAMPLES", "3"))
VISION_PROMPT = os.getenv(
    "VISION_PROMPT",
    "Describe the main action, subject, and visual context in this frame for a short-form social media reel."
)

BLIP_MODEL_ID = os.getenv("BLIP_MODEL_ID", "Salesforce/blip-image-captioning-base")
FLORENCE_MODEL_ID = os.getenv("FLORENCE_MODEL_ID", "microsoft/Florence-2-base-ft")
FLORENCE_TASK_PROMPT = "<MORE_DETAILED_CAPTION>"

_backend_name = None
_processor = None
_model = None


def get_device():
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def normalize_caption(text):
    text = re.sub(r"\s+", " ", text or "").strip().lower()
    text = re.sub(r"^(there is|there are)\s+", "", text)
    return text


def extract_key_frames(video_path, samples=VISION_SAMPLES):
    cap = cv2.VideoCapture(video_path)
    frames = []
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

    if total_frames <= 0:
        cap.release()
        return frames

    # Spread samples across the clip so process-heavy videos are better represented.
    anchor_points = [0.2, 0.5, 0.8][:samples]

    for anchor in anchor_points:
        frame_index = min(int(total_frames * anchor), max(total_frames - 1, 0))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = cap.read()
        if not ret:
            continue

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frames.append(Image.fromarray(frame_rgb))

    cap.release()
    return frames


def load_blip_backend():
    processor = BlipProcessor.from_pretrained(BLIP_MODEL_ID)

    config = BlipForConditionalGeneration.from_pretrained(BLIP_MODEL_ID).config
    config.tie_word_embeddings = False

    model = BlipForConditionalGeneration.from_pretrained(
        BLIP_MODEL_ID,
        config=config
    )
    model.config.tie_word_embeddings = False
    model.eval()

    return "blip", processor, model


def load_florence_backend():
    processor = AutoProcessor.from_pretrained(FLORENCE_MODEL_ID, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        FLORENCE_MODEL_ID,
        trust_remote_code=True
    )
    model = model.to(get_device())
    model.eval()

    return "florence", processor, model


def get_backend():
    global _backend_name, _processor, _model

    if _backend_name and _processor is not None and _model is not None:
        return _backend_name, _processor, _model

    loaders = [load_florence_backend, load_blip_backend]
    if VISION_BACKEND == "blip":
        loaders = [load_blip_backend, load_florence_backend]

    last_error = None

    for loader in loaders:
        try:
            _backend_name, _processor, _model = loader()
            return _backend_name, _processor, _model
        except Exception as exc:
            last_error = exc

    raise RuntimeError(f"Unable to load any vision caption backend: {last_error}")


def caption_with_blip(frame, processor, model):
    inputs = processor(frame, VISION_PROMPT, return_tensors="pt")
    out = model.generate(**inputs, max_new_tokens=28)
    return processor.decode(out[0], skip_special_tokens=True)


def caption_with_florence(frame, processor, model):
    device = get_device()
    inputs = processor(
        text=FLORENCE_TASK_PROMPT,
        images=frame,
        return_tensors="pt"
    )
    inputs = {key: value.to(device) for key, value in inputs.items()}

    generated_ids = model.generate(
        input_ids=inputs["input_ids"],
        pixel_values=inputs["pixel_values"],
        max_new_tokens=64,
        do_sample=False,
        num_beams=2
    )
    generated_text = processor.batch_decode(generated_ids, skip_special_tokens=False)[0]
    parsed = processor.post_process_generation(
        generated_text,
        task=FLORENCE_TASK_PROMPT,
        image_size=frame.size
    )
    return parsed.get(FLORENCE_TASK_PROMPT, generated_text)


def generate_visual_caption(video_path):
    backend_name, processor, model = get_backend()
    frames = extract_key_frames(video_path)
    captions = []

    for frame in frames:
        if backend_name == "florence":
            caption = caption_with_florence(frame, processor, model)
        else:
            caption = caption_with_blip(frame, processor, model)

        caption = normalize_caption(caption)
        if caption and caption not in captions:
            captions.append(caption)

    return " ".join(captions)
