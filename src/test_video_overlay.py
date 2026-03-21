from modules.video_cropping import crop_video
from modules.video_region_detection import detect_active_region
from modules.video_edits_overlay import ReelGenerator

import argparse
import json
from rich.console import Console
console = Console()
print = console.print

parser = argparse.ArgumentParser(description="AI Reel Generator")
parser.add_argument("--video", default="video9", help="Input video file name (without extension)")
parser.add_argument("--config", default="", help="Optional JSON config file for overlay testing")

args = parser.parse_args()
video = args.video

default_config = {
    "video": video,
    "font": "../assets/fonts/Poppins/Poppins-Bold.ttf",
    "handle": "@technologypro.in",
    "logo_path": "../assets/logos/techpro.png",
    "use_blur": True,
    "hook": "Future Jetpacks for Battlefield 🚀",
    "source_logo_mask": None,
}

if args.config:
    with open(args.config, "r", encoding="utf-8") as fp:
        file_config = json.load(fp)
    default_config.update(file_config)

video = default_config["video"]
input_video_path = f"../data/{video}.mp4"
FONT = default_config["font"]

bbox = detect_active_region(input_video_path)
x, y, w, h = bbox
cropped_path = f"../output/{video}_cropped.mp4"

crop_video(input_video_path, cropped_path, x, y, w, h)

print("[green] 🎨 Rendering reel...")

# Change use_blur=False if you want to go back to black bars
generator = ReelGenerator(font_path=FONT, use_blur=default_config["use_blur"])
hook = default_config["hook"]
output_path = f"../output/{video}_final.mp4"

generator.create_reel(
    f"../output/{video}_cropped.mp4", 
    output_path, 
    hook,
    default_config["handle"],
    logo_path=default_config["logo_path"],
    source_logo_mask=default_config.get("source_logo_mask"),
)

print(f"\n📁 Output: [bold green]{output_path}[/bold green]")
