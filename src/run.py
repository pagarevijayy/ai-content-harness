# CLI tool to run the entire pipeline for generating AI reels from input videos along with timestamps.

# ---- Silence logs ----
import os
import logging
import warnings

# Env configs
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_TOKEN"] = "dummy"

# Logging suppression
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("urllib3").setLevel(logging.ERROR)

# Warning suppression
warnings.filterwarnings("ignore")
warnings.filterwarnings("ignore", message=".*tied weights.*")
warnings.filterwarnings("ignore", message=".*UNEXPECTED.*")


import argparse
from pathlib import Path
import time
from rich.console import Console
from rich.panel import Panel

from modules.video_region_detection import detect_active_region
from modules.video_cropping import crop_video
from modules.text_audio_transcription import extract_audio, transcribe_audio, unload_whisper_model
from modules.text_ocr_extraction import clean_ocr_text, extract_ocr_signals, extract_text_from_video
from modules.text_vision_caption import generate_visual_caption
from modules.caption_generation import generate_content, ensure_ollama_model_available
from modules.video_edits_overlay import ReelGenerator
from modules.utilities import run_preflight, run_step, format_time

console = Console()


def preflight_checks(input_video_path):
    video_path = Path(input_video_path)
    if not video_path.exists():
        raise FileNotFoundError(f"Input video not found: {input_video_path}")

    ensure_ollama_model_available()

def main():
    parser = argparse.ArgumentParser(description="AI Reel Generator")

    parser.add_argument("--video", required=True, help="Input video file name (without extension)")
    parser.add_argument("--handle", default="@technologypro.in", help="Page handle")
    parser.add_argument("--font", default="../assets/fonts/Poppins/Poppins-Bold.ttf")
    parser.add_argument("--logo_path", default="../assets/logos/techpro.png", help="Path to logo image for overlay")
    parser.add_argument(
        "--context",
        default="",
        help="Optional extra context about the video topic, audience, or intended angle"
    )

    args = parser.parse_args()

    video_name = args.video
    input_video_path = f"../data/{video_name}.mp4"
    cropped_output_path = f"../output/{video_name}_cropped.mp4"
    output_path = f"../output/{video_name}_final.mp4"

    console.rule("[bold cyan]🎬 Reel Generation Started")
    run_preflight("🧪 Running preflight checks", preflight_checks, input_video_path)

    # ---- PIPELINE ----
    start_time = time.time()

    bbox = run_step("🔍 Detecting active region", detect_active_region, input_video_path)
    x, y, w, h = bbox

    run_step("✂️ Cropping video", crop_video, input_video_path, cropped_output_path, x, y, w, h)

    run_step("🔊 Extracting audio", extract_audio, input_video_path, f"../output/{video_name}_audio.wav")

    transcript = run_step("🧠 Transcribing audio", transcribe_audio, f"../output/{video_name}_audio.wav")
    unload_whisper_model()

    ocr_raw = run_step("🔎 Extracting OCR", extract_text_from_video, input_video_path)
    ocr = extract_ocr_signals(ocr_raw)

    visual = run_step("👁️ Generating vision caption", generate_visual_caption, cropped_output_path, ocr)

    content = run_step("✨ Generating AI content", generate_content, ocr, transcript, visual, args.context)

    hook = content["best"]["hook"]
    caption = content["best"]["caption"]
    hashtags = content["best"]["hashtags"]

    generator = ReelGenerator(font_path=args.font, use_blur=True)

    run_step(
        "🎨 Rendering reel",
        generator.create_reel,
        cropped_output_path,
        output_path,
        hook,
        handle=args.handle,
        logo_path=args.logo_path
    )
    
    end_time = time.time()
    total_time = end_time - start_time
    print(f"\n [green]✔ ⏱️ Total Pipeline Time: {format_time(total_time)} [/green]")

    # ---- OUTPUT ----
    console.rule("[bold green]✅ Completed")

    console.print(Panel(hook, title="🎣 Hook"))
    console.print(Panel(caption, title="📝 Caption"))
    console.print(Panel(hashtags, title="🏷️ Hashtags"))

    console.print(f"\n📁 Output: [bold green]{output_path}[/bold green]")


if __name__ == "__main__":
    main()
