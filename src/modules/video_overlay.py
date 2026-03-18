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
        
        # Setup Fonts
        font_hook = ImageFont.truetype(self.font_path, 48)
        font_cta = ImageFont.truetype(self.font_path, 28)
        
        # 1. Wrap Hook Text
        lines = textwrap.wrap(hook_text, width=22)
        
        # Start position for the hook
        y_cursor = 220 
        line_spacing_extra = 15 # ADJUST THIS to reduce/increase gap between lines

        with Pilmoji(img) as pil_draw:
            for line in lines:
                # Get precise text dimensions
                bbox = draw.textbbox((0, 0), line, font=font_hook)
                w = bbox[2] - bbox[0]
                h = bbox[3] - bbox[1]
                
                # Draw the "Pill" background
                # We use a slightly smaller padding (20px) for a tighter look
                draw.rounded_rectangle(
                    [360 - w/2 - 20, y_cursor - 10, 360 + w/2 + 20, y_cursor + h + 10], 
                    radius=15, 
                    fill=(0, 0, 0, 180)
                )
                
                # Draw text (using 'top' alignment for predictable spacing)
                pil_draw.text((360, y_cursor), line, font=font_hook, fill="white", anchor="mt")
                
                # Move cursor down by the height of the text + our small gap
                y_cursor += h + line_spacing_extra

            # 2. Draw Handle at bottom
            pil_draw.text((360, 1150), handle, font=font_cta, fill="white", anchor="mm")

        img.save(output_png)
        return output_png

    def create_reel(self, input_path, output_path, hook, handle):
        overlay_img = self.create_ui_overlay(hook, handle)
        
        # 1. Define the filters clearly with matching labels
        # [0:v] is video, [1:v] is the PNG overlay
        filters = [
            f"[0:v]scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(720-iw)/2:(1280-ih)/2:black[vbase]",
            f"[vbase][1:v]overlay=0:0[outv]" # Labeling the final result as [outv]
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

