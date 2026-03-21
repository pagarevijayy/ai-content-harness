from modules.video_cropping import crop_video
from modules.video_region_detection import detect_active_region
from modules.video_edits_overlay import ReelGenerator

import argparse
import os
from rich.console import Console
console = Console()
print = console.print

parser = argparse.ArgumentParser(description="AI Reel Generator")
parser.add_argument("--video", default="video9", help="Input video file name (without extension)")
parser.add_argument("--hook", default="", help="Hook for the video")
parser.add_argument("--blur", default=False, help="Should the background have blur effect")

args = parser.parse_args()
video = args.video

default_config = {
    "video": video,
    "hook": args.hook or "Real-Time Flying Umbrella ☔️",
    "use_blur": args.blur or False,
    "handle": "@technologypro.in",
    "logo_path": "../assets/logos/techpro.png",
    "font": "../assets/fonts/Poppins/Poppins-Bold.ttf",
    "source_logo_mask": None,
}

#   "source_logo_mask" value:
#   "source_logo_mask": {
#     "x": 15,
#     "y": 350,
#     "w": 110,
#     "h": 72,
#     "blur_luma": 20,
#     "blur_chroma": 10,
#     "darken": 0.16
#   }


video = default_config["video"]
input_video_path = f"../data/{video}.mp4"
FONT = default_config["font"]

bbox = detect_active_region(input_video_path)
x, y, w, h = bbox
cropped_output_path = f"../output/{video}_cropped.mp4"

crop_video(input_video_path, cropped_output_path, x, y, w, h)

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
    
#  Cleanup intermediate steps
os.remove(cropped_output_path)
