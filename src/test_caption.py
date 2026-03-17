import os
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

import warnings
warnings.filterwarnings("ignore")

from modules.caption_generation import generate_content
from modules.transcription import extract_audio
from modules.transcription import transcribe_audio
from modules.ocr_extraction import clean_ocr_text, extract_text_from_video
from modules.vision_caption import generate_visual_caption

video = "video1.mp4"

# extract_audio(f"../output/{video}_vertical.mp4", f"../output/{video}_audio.wav")

print("Audio extracted")

transcript_text = transcribe_audio(f"../output/{video}_audio.wav")

print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")

print("---------------- Audio transcription START ------------------")

print(transcript_text)

print("---------------- OCR extraction START ------------------")

ocr_raw_text = extract_text_from_video(f"../data/{video}")

ocr_text = clean_ocr_text(ocr_raw_text)

print(ocr_text)

print("---------------- Vision caption START ------------------")

vision_caption = generate_visual_caption(f"../data/{video}")
print("Generated Visual Caption:", vision_caption)  

# REMOVE VISION IF NOT USEFUL - For reels like yours: OCR is STRONG signal, Vision is WEAK signal

# if len(ocr_text) > 50:
#     ignore vision


print("~~~~~~~~~~~~~~ FINAL ~~~~~~~~~~~~~~~~")
print("~~~~~~~~~~~~~ OUTPUT ~~~~~~~~~~~~~~~~~")


content = generate_content(ocr_text, transcript_text, vision_caption)


print(content)


