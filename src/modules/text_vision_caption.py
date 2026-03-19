import gc
import os
import re
from contextlib import contextmanager

import cv2
import torch
from PIL import Image
from transformers import (
    AutoModelForCausalLM,
    AutoModelForImageTextToText,
    AutoProcessor,
    AutoTokenizer,
    BlipForConditionalGeneration,
    BlipProcessor,
    logging as hf_logging,
)

hf_logging.set_verbosity_error()

VISION_BACKEND = os.getenv("VISION_BACKEND", "smolvlm").lower()
VISION_SAMPLES = int(os.getenv("VISION_SAMPLES", "1"))
VISION_CANDIDATES = int(os.getenv("VISION_CANDIDATES", "3"))
VISION_DEBUG = os.getenv("VISION_DEBUG", "0") == "1"
VISION_MAX_SIDE = int(os.getenv("VISION_MAX_SIDE", "384"))

MOONDREAM_MODEL_ID = os.getenv("MOONDREAM_MODEL_ID", "vikhyatk/moondream2")
MOONDREAM_REVISION = os.getenv("MOONDREAM_REVISION", "2025-01-09")
SMOLVLM_MODEL_ID = os.getenv("SMOLVLM_MODEL_ID", "HuggingFaceTB/SmolVLM-500M-Instruct")
BLIP_MODEL_ID = os.getenv("BLIP_MODEL_ID", "Salesforce/blip-image-captioning-base")

MOONDREAM_PROMPT = os.getenv(
    "MOONDREAM_PROMPT",
    "Describe the main subject, action, and setting in one sentence."
)

# Reduce hallucination via feeding in topic context from OCR.
SMOLVLM_PROMPT = os.getenv(
    "SMOLVLM_PROMPT",
    "Describe the main subject, action, and setting in one short paragraph."
)


def get_device():
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def debug_log(message):
    if VISION_DEBUG:
        print(f"[vision-debug] {message}")


def normalize_caption(text):
    text = re.sub(r"\s+", " ", text or "").strip()
    text = re.sub(r"^(there is|there are)\s+", "", text, flags=re.IGNORECASE)
    text = re.sub(
        r"\b(Science Explored|Twitter post|screenshot of a Twitter post)\b",
        "",
        text,
        flags=re.IGNORECASE,
    )
    return text.strip(" .")


def build_visual_context_hint(ocr_context):
    if not ocr_context:
        return ""

    if isinstance(ocr_context, dict):
        topic_text = (ocr_context.get("topic_text") or "").strip()
        category_hints = ocr_context.get("category_hints") or []
        pieces = []

        if topic_text:
            pieces.append(topic_text)
        if category_hints:
            pieces.append(", ".join(category_hints[:4]))

        hint = " ".join(piece for piece in pieces if piece).strip()
    else:
        hint = str(ocr_context).strip()

    hint = re.sub(r"\s+", " ", hint)
    return hint[:220].strip()


def score_frame(frame_rgb):
    gray = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2GRAY)
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    edges = cv2.Canny(gray, 80, 180)
    edge_density = float(edges.mean()) / 255.0
    brightness_std = float(gray.std()) / 255.0
    center_crop = gray[gray.shape[0] // 4: (3 * gray.shape[0]) // 4, gray.shape[1] // 4: (3 * gray.shape[1]) // 4]
    center_brightness = float(center_crop.std()) / 255.0 if center_crop.size else 0.0

    # Favor sharp, visually structured frames without over-complicating the heuristic.
    return sharpness * 0.6 + edge_density * 120.0 + brightness_std * 80.0 + center_brightness * 60.0


def extract_key_frames(video_path, samples=VISION_SAMPLES):
    cap = cv2.VideoCapture(video_path)
    scored_frames = []
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

    if total_frames <= 0:
        cap.release()
        return []

    anchor_points = [0.15, 0.4, 0.7, 0.85][:max(VISION_CANDIDATES, samples)]

    for anchor in anchor_points:
        frame_index = min(int(total_frames * anchor), max(total_frames - 1, 0))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = cap.read()
        if not ret:
            continue

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        score = score_frame(frame_rgb)
        scored_frames.append((score, Image.fromarray(frame_rgb), anchor))

    cap.release()

    scored_frames.sort(key=lambda item: item[0], reverse=True)
    selected = scored_frames[:samples]

    if VISION_DEBUG and scored_frames:
        preview = ", ".join(f"{anchor:.2f}:{score:.2f}" for score, _, anchor in scored_frames[:4])
        debug_log(f"frame candidates ranked -> {preview}")

    return [frame for _, frame, _ in selected]


def prepare_frame_for_inference(frame):
    frame = frame.copy()
    frame.thumbnail((VISION_MAX_SIDE, VISION_MAX_SIDE), Image.Resampling.LANCZOS)
    return frame


class VisionBackend:
    def __init__(self):
        self.backend_name = None
        self.model = None
        self.processor = None
        self.tokenizer = None
        self.device = get_device()

    @contextmanager
    def load(self):
        try:
            self._load_backend()
            yield self
        finally:
            self.unload()

    def _load_backend(self):
        loaders = [self._load_moondream_backend, self._load_blip_backend]
        if VISION_BACKEND == "blip":
            loaders = [self._load_blip_backend, self._load_moondream_backend]
        elif VISION_BACKEND == "smolvlm":
            loaders = [self._load_smolvlm_backend, self._load_moondream_backend, self._load_blip_backend]

        load_errors = []

        for loader in loaders:
            try:
                loader()
                debug_log(f"loaded backend={self.backend_name} on device={self.device}")
                return
            except Exception as exc:
                load_errors.append(f"{loader.__name__}: {exc}")
                debug_log(f"backend load failed -> {loader.__name__}: {exc}")
                self.unload()

        raise RuntimeError("Unable to load any vision backend. " + " | ".join(load_errors))

    def _load_moondream_backend(self):
        self.backend_name = "moondream"
        self.tokenizer = AutoTokenizer.from_pretrained(
            MOONDREAM_MODEL_ID,
            revision=MOONDREAM_REVISION,
            trust_remote_code=True,
        )
        torch_dtype = torch.float16 if self.device.type == "mps" else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(
            MOONDREAM_MODEL_ID,
            revision=MOONDREAM_REVISION,
            trust_remote_code=True,
            torch_dtype=torch_dtype,
        ).to(self.device)
        self.model.eval()

    def _load_smolvlm_backend(self):
        self.backend_name = "smolvlm"
        self.processor = AutoProcessor.from_pretrained(
            SMOLVLM_MODEL_ID,
            do_resize=True,
            size={"longest_edge": VISION_MAX_SIDE},
        )
        torch_dtype = torch.float16 if self.device.type == "mps" else torch.float32
        self.model = AutoModelForImageTextToText.from_pretrained(
            SMOLVLM_MODEL_ID,
            torch_dtype=torch_dtype,
        ).to(self.device)
        self.model.eval()

    def _load_blip_backend(self):
        self.backend_name = "blip"
        self.processor = BlipProcessor.from_pretrained(BLIP_MODEL_ID)

        config = BlipForConditionalGeneration.from_pretrained(BLIP_MODEL_ID).config
        config.tie_word_embeddings = False

        self.model = BlipForConditionalGeneration.from_pretrained(
            BLIP_MODEL_ID,
            config=config,
        ).to(self.device)
        self.model.config.tie_word_embeddings = False
        self.model.eval()

    def unload(self):
        if self.model is not None:
            try:
                self.model.to("cpu")
            except Exception:
                pass

        self.model = None
        self.processor = None
        self.tokenizer = None
        self.backend_name = None

        gc.collect()
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()

    def caption_frame(self, frame, ocr_context_hint=""):
        prepared_frame = prepare_frame_for_inference(frame)
        if self.backend_name == "moondream":
            return self._caption_with_moondream(prepared_frame, ocr_context_hint)
        if self.backend_name == "smolvlm":
            return self._caption_with_smolvlm(prepared_frame, ocr_context_hint)
        if self.backend_name == "blip":
            return self._caption_with_blip(prepared_frame)
        return ""

    def _caption_with_moondream(self, frame, ocr_context_hint=""):
        if ocr_context_hint and hasattr(self.model, "encode_image") and hasattr(self.model, "answer_question"):
            encoded_image = self.model.encode_image(frame)
            prompt = f"{MOONDREAM_PROMPT} Possible topic hints from on-screen text: {ocr_context_hint}"
            result = self.model.answer_question(encoded_image, prompt, self.tokenizer)
            if isinstance(result, dict):
                return result.get("answer", result.get("caption", ""))
            return str(result)

        if hasattr(self.model, "caption"):
            result = self.model.caption(frame, length="normal")
            if isinstance(result, dict):
                return result.get("caption", "")
            return str(result)

        if hasattr(self.model, "encode_image") and hasattr(self.model, "answer_question"):
            encoded_image = self.model.encode_image(frame)
            result = self.model.answer_question(encoded_image, MOONDREAM_PROMPT, self.tokenizer)
            if isinstance(result, dict):
                return result.get("answer", result.get("caption", ""))
            return str(result)

        raise RuntimeError("Moondream backend does not expose a supported caption API.")

    def _caption_with_smolvlm(self, frame, ocr_context_hint=""):
        prompt_text = SMOLVLM_PROMPT
        if ocr_context_hint:
            prompt_text += f" Possible topic hints from on-screen text: {ocr_context_hint}"

        conversation = [
            {
                "role": "user",
                "content": [
                    {"type": "image"},
                    {"type": "text", "text": prompt_text},
                ],
            }
        ]
        prompt = self.processor.apply_chat_template(conversation, add_generation_prompt=True)
        inputs = self.processor(text=prompt, images=[frame], return_tensors="pt")
        inputs = {key: value.to(self.device) for key, value in inputs.items()}
        output_ids = self.model.generate(**inputs, max_new_tokens=96, do_sample=False)
        decoded = self.processor.batch_decode(output_ids, skip_special_tokens=True)[0]
        if "Assistant:" in decoded:
            decoded = decoded.split("Assistant:", 1)[1]
        return decoded.strip()

    def _caption_with_blip(self, frame):
        inputs = self.processor(images=frame, return_tensors="pt")
        inputs = {key: value.to(self.device) for key, value in inputs.items()}
        output = self.model.generate(**inputs, max_new_tokens=28)
        return self.processor.decode(output[0], skip_special_tokens=True)


def generate_visual_caption(video_path, ocr_context=""):
    frames = extract_key_frames(video_path)
    if not frames:
        return ""

    captions = []
    ocr_context_hint = build_visual_context_hint(ocr_context)

    with VisionBackend().load() as backend:
        debug_log(f"generate_visual_caption backend_name={backend.backend_name}")

        for frame in frames:
            caption = normalize_caption(backend.caption_frame(frame, ocr_context_hint))
            if caption and caption not in captions:
                captions.append(caption)

    return " ".join(captions)
