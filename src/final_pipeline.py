from rich.console import Console
from rich.panel import Panel
from rich import print

console = Console()

# ---- Imports ----
from modules.video_region_detection import detect_active_region
from modules.video_cropping import crop_video
from modules.text_audio_transcription import extract_audio, transcribe_audio, unload_whisper_model
from modules.text_ocr_extraction import clean_ocr_text, extract_ocr_signals, extract_text_from_video
from modules.text_vision_caption import generate_visual_caption
from modules.caption_generation import generate_content
from modules.video_edits_overlay import ReelGenerator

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

# ---- Start ----
console.rule("[bold cyan]🎬 AI Reel Generation Pipeline Started")

video_name = "video5"
input_video_path = f"../data/{video_name}.mp4"

# ---- Step 1 ----
console.print("🔍 [yellow]Detecting active region...[/yellow]")
bbox = detect_active_region(input_video_path)
x, y, w, h = bbox

# ---- Step 2 ----
console.print("✂️ [yellow]Cropping video...[/yellow]")
cropped_output_path = f"../output/{video_name}_cropped.mp4"
crop_video(input_video_path, cropped_output_path, x, y, w, h)
console.print("✅ [green]Cropping complete[/green]")

# ---- Step 3 ----
console.print("🔊 [yellow]Extracting audio...[/yellow]")
extract_audio(input_video_path, f"../output/{video_name}_audio.wav")

console.print("🧠 [yellow]Transcribing audio...[/yellow]")
transcript_text = transcribe_audio(f"../output/{video_name}_audio.wav")
unload_whisper_model()

# ---- Step 4 ----
console.print("🔎 [yellow]Extracting OCR text...[/yellow]")
ocr_raw_text = extract_text_from_video(input_video_path)
ocr_text = clean_ocr_text(ocr_raw_text)
ocr_signals = extract_ocr_signals(ocr_raw_text)

console.print("👁️ [yellow]Generating visual caption...[/yellow]")
visual_text = generate_visual_caption(cropped_output_path, ocr_signals)

# ---- Step 5 ----
console.print("✨ [yellow]Generating AI content...[/yellow]")
generated_caption = generate_content(ocr_text, transcript_text, visual_text)

hook = generated_caption["best"]["hook"]
caption = generated_caption["best"]["caption"]
hashtags = generated_caption["best"]["hashtags"]

# ---- Step 6 ----
console.print("🎨 [yellow]Rendering final reel...[/yellow]")

FONT = "../assets/fonts/Poppins/Poppins-Bold.ttf"
generator = ReelGenerator(font_path=FONT, use_blur=True)

output_path = f"../output/{video_name}_final_output.mp4"

generator.create_reel(
    cropped_output_path,
    output_path,
    hook,
    "@technologypro.in",
    logo_path="../assets/logos/techpro.png"
)

# ---- Final Output ----
console.rule("[bold green]✅ Pipeline Completed")

console.print(Panel(f"[bold cyan]{hook}[/bold cyan]", title="🎣 Hook"))
console.print(Panel(caption, title="📝 Caption"))
console.print(Panel(hashtags, title="🏷️ Hashtags"))

console.print(f"\n📁 [bold green]Output saved at:[/bold green] {output_path}")
