from modules.video_region_detection import detect_active_region
from modules.video_cropping import crop_video
from modules.text_audio_transcription import extract_audio, transcribe_audio
from modules.text_ocr_extraction import extract_text_from_video
from modules.text_vision_caption import generate_visual_caption
from modules.caption_generation import generate_content
from modules.video_edits_overlay import ReelGenerator

# Disable warnings and logs
import os
import logging
import warnings

warnings.filterwarnings("ignore")
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1" 


print("------- PIPELINE STARTED -------")
video_name = "video1"
input_video_path = f"../data/{video_name}.mp4" #  dynamic path

print(">>> Detecting active region...")
bbox = detect_active_region(input_video_path)
x, y, w, h = bbox
print(">>> Cropping video...")
cropped__output_path = f"../output/{video_name}_cropped.mp4"
crop_video(input_video_path, cropped__output_path, x, y, w, h)
print(">>> ✅ Cropping complete")

print(">>> Extracting audio...")
extract_audio(input_video_path, f"../output/{video_name}_audio.wav")
print(">>> Transcribing audio...")
transcript_text = transcribe_audio(f"../output/{video_name}_audio.wav")
print(">>> Generating OCR text...")
ocr_text = extract_text_from_video(input_video_path)
print(">>> Generating Visual Caption...")
visual_text = generate_visual_caption(cropped__output_path)

print(">>> Generating Final Caption...")
generated_caption = generate_content(ocr_text, transcript_text, visual_text)

hook = generated_caption["best"]["hook"]
caption = generated_caption["best"]["caption"]
hashtags = generated_caption["best"]["hashtags"]

print("\n\n------- FINAL OUTPUT -------")
print("Hook:", hook)
print("Caption:", caption)
print("Hashtags:", hashtags)

FONT = "../assets/fonts/Poppins/Poppins-Bold.ttf"

generator = ReelGenerator(font_path=FONT, use_blur=True)

generator.create_reel(
    cropped__output_path, 
    f"../output/{video_name}_final_output.mp4", 
    hook,
    "@technologypro.in",
    logo_path="../assets/logos/techpro.png"
)

print("------- PIPELINE ENDED -------")
