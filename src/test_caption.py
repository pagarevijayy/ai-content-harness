import os
import logging
import warnings

# 🔕 Disable all warnings
warnings.filterwarnings("ignore")

# 🔕 Disable transformers + HF logs
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)

# 🔕 Disable tqdm progress bars
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"

# 🔕 Disable HF telemetry warning
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"


from modules.caption_generation import generate_content
from modules.text_audio_transcription import extract_audio
from modules.text_audio_transcription import transcribe_audio
from modules.text_ocr_extraction import clean_ocr_text, extract_text_from_video
from modules.text_vision_caption import generate_visual_caption
from modules.video_edits_overlay import create_reel

video = "video1.mp4"

extract_audio(f"../output/{video}_vertical.mp4", f"../output/{video}_audio.wav")

print("Audio extracted")

transcript_text = transcribe_audio(f"../output/{video}_audio.wav")

print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")

print("---------------- Audio transcription START ------------------")

# print(transcript_text)

print("---------------- OCR extraction START ------------------")

ocr_raw_text = extract_text_from_video(f"../data/{video}")

ocr_text = clean_ocr_text(ocr_raw_text)

print(ocr_text)

print("---------------- Vision caption START ------------------")

vision_caption = generate_visual_caption(f"../data/{video}")
print("Generated Visual Caption:", vision_caption)  



print("~~~~~~~~~~~~~~ FINAL ~~~~~~~~~~~~~~~~")
print("~~~~~~~~~~~~~ OUTPUT ~~~~~~~~~~~~~~~~~")


content = generate_content(ocr_text, transcript_text, vision_caption)


print('\n' + content["best"]["hook"] + '\n' + content["best"]["caption"] + '\n' + content["best"]["hashtags"])

