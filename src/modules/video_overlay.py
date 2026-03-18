import subprocess
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont
from pilmoji import Pilmoji

class InstaReelEngine:
    def __init__(self, font_path):
        self.font_path = font_path

    def create_ui_overlay(self, hook_text, handle, output_png="overlay.png"):
        """Renders the Text/UI layer as a transparent PNG with Emojis."""
        # 720x1280 Canvas (Transparent)
        img = Image.new('RGBA', (720, 1280), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        
        font_hook = ImageFont.truetype(self.font_path, 45)
        font_cta = ImageFont.truetype(self.font_path, 28)
        
        # 1. Wrap Hook Text
        lines = textwrap.wrap(hook_text, width=20)
        y_text = 220
        
        with Pilmoji(img) as pil_draw:
            for line in lines:
                # Use standard draw to get the bounding box for the background pill
                # This avoids the 'Pilmoji' object has no attribute 'get_bbox' error
                left, top, right, bottom = draw.textbbox((0, 0), line, font=font_hook)
                w = right - left
                h = bottom - top
                
                # Draw the "Pill" background (Semi-transparent black)
                draw.rounded_rectangle(
                    [360 - w/2 - 25, y_text - 15, 360 + w/2 + 25, y_text + h + 15], 
                    radius=20, 
                    fill=(0, 0, 0, 180)
                )
                
                # Draw the Text + Emoji
                pil_draw.text((360, y_text), line, font=font_hook, fill="white", anchor="mm")
                y_text += h + 45

            # 2. Draw Handle/CTA at bottom
            # Adding a tiny dark glow/shadow behind handle for readability
            pil_draw.text((360, 1120), handle, font=font_cta, fill="white", anchor="mm")

        img.save(output_png)
        return output_png

    def create_reel(self, input_path, output_path, hook, handle):
        overlay_img = self.create_ui_overlay(hook, handle)
        
        # Get duration for the dynamic progress bar
        cmd_dur = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", input_path]
        duration = float(subprocess.check_output(cmd_dur).decode().strip())

        # FFmpeg Filter Complex:
        # Note the single quotes around the drawbox width 'iw*(t/duration)' 
        # This is CRITICAL for the progress bar to move!
        filters = [
            f"scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(720-iw)/2:(1280-ih)/2:black[base]",
            f"[base][1:v]overlay=0:0[combined]",
            f"[combined]drawbox=x=0:y=ih-10:w='iw*(t/{duration})':h=10:color=white@0.9:t=fill[outv]"
        ]

        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,      # Input 0: Video
            "-i", overlay_img,     # Input 1: Transparent UI
            "-filter_complex", ";".join(filters),
            "-map", "[outv]", 
            "-map", "0:a?",        # Map audio if it exists
            "-c:v", "h264_videotoolbox", # Use Mac Hardware Acceleration
            "-b:v", "6000k",       # High quality bitrate
            "-c:a", "aac", "-b:a", "192k",
            output_path
        ]
        
        print("🎬 Rendering video with Hardware Acceleration...")
        subprocess.run(cmd, check=True)
        
        # Clean up the temporary image
        if os.path.exists(overlay_img):
            os.remove(overlay_img)
            
        print(f"✅ Reel Saved: {output_path}")

