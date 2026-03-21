from modules.caption_generation import generate_content
from modules.text_audio_transcription import extract_audio
from modules.text_audio_transcription import transcribe_audio
from modules.text_ocr_extraction import extract_ocr_signals, extract_text_from_video
from modules.text_vision_caption import generate_visual_caption
from modules.video_cropping import crop_video
from modules.video_region_detection import detect_active_region

import argparse
import os
from rich.console import Console
from rich.panel import Panel
from rich.pretty import Pretty
console = Console()
print = console.print

parser = argparse.ArgumentParser(description="AI Reel Generator")

parser.add_argument("--video", default="video1", help="Input video file name (without extension)")
parser.add_argument("--context", default="", help="Optional extra context about the video topic, audience, or intended angle")

args = parser.parse_args()

video = args.video
user_context = args.context

input_video_path = f"../data/{video}.mp4"
extracted_audio_path = f"../output/{video}_audio.wav"

# video cropping 
bbox = detect_active_region(input_video_path)
x, y, w, h = bbox
cropped_output_path = f"../output/{video}_cropped.mp4"

crop_video(input_video_path, cropped_output_path, x, y, w, h)

print("[green]🧠 Transcribing audio...")

extract_audio(input_video_path, extracted_audio_path)

transcript_text = transcribe_audio(extracted_audio_path)

print(Panel(transcript_text, title="transcription"))

print("[green] 🔎 Extracting OCR...")

ocr_raw_text = extract_text_from_video(input_video_path)

ocr_signals = extract_ocr_signals(ocr_raw_text)

print(Panel(Pretty(ocr_signals), title="OCR"))


print("[green] 👁️ Generating vision caption...")

video_input = f"../output/{video}_cropped.mp4"
vision_caption = generate_visual_caption(video_input, ocr_signals)
print(Panel(vision_caption, title="Visual Caption"))

print("[green] ✨ Generating AI content...")

if user_context:
    print(Panel(user_context, title="User Context"))

content = generate_content(ocr_signals, transcript_text, vision_caption, user_context)

print(Panel(Pretty(content), title="GEN AI Caption"))

# Cleanup
os.remove(cropped_output_path)
os.remove(extracted_audio_path)
