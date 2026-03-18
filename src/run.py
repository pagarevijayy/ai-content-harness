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
from rich.console import Console
from rich.panel import Panel

from modules.video_region_detection import detect_active_region
from modules.video_cropping import crop_video
from modules.text_audio_transcription import extract_audio, transcribe_audio
from modules.text_ocr_extraction import extract_text_from_video
from modules.text_vision_caption import generate_visual_caption
from modules.caption_generation import generate_content
from modules.video_edits_overlay import ReelGenerator
from modules.utilities import run_step

console = Console()

def main():
    parser = argparse.ArgumentParser(description="AI Reel Generator")

    parser.add_argument("--video", required=True, help="Input video file name (without extension)")
    parser.add_argument("--handle", default="@technologypro.in", help="Page handle")
    parser.add_argument("--font", default="../assets/fonts/Poppins/Poppins-Bold.ttf")
    parser.add_argument("--logo_path", default="../assets/logos/techpro.png", help="Path to logo image for overlay")

    args = parser.parse_args()

    video_name = args.video
    input_video_path = f"../data/{video_name}.mp4"
    cropped_output_path = f"../output/{video_name}_cropped.mp4"
    output_path = f"../output/{video_name}_final.mp4"

    console.rule("[bold cyan]🎬 Reel Generation Started")

    # ---- PIPELINE ----
    bbox = run_step("🔍 Detecting active region", detect_active_region, input_video_path)
    x, y, w, h = bbox

    run_step("✂️ Cropping video", crop_video, input_video_path, cropped_output_path, x, y, w, h)

    run_step("🔊 Extracting audio", extract_audio, input_video_path, f"../output/{video_name}_audio.wav")

    transcript = run_step("🧠 Transcribing audio", transcribe_audio, f"../output/{video_name}_audio.wav")

    ocr = run_step("🔎 Extracting OCR", extract_text_from_video, input_video_path)

    visual = run_step("👁️ Generating vision caption", generate_visual_caption, cropped_output_path)

    content = run_step("✨ Generating AI content", generate_content, ocr, transcript, visual)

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

    # ---- OUTPUT ----
    console.rule("[bold green]✅ Completed")

    console.print(Panel(hook, title="🎣 Hook"))
    console.print(Panel(caption, title="📝 Caption"))
    console.print(Panel(hashtags, title="🏷️ Hashtags"))

    console.print(f"\n📁 Output: [bold green]{output_path}[/bold green]")


if __name__ == "__main__":
    main()