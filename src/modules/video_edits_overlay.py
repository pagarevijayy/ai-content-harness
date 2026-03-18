import subprocess
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont
from pilmoji import Pilmoji

class UIBuilder:
    """Handles the high-quality PNG generation (Text, Emojis, Spacing)."""
    def __init__(self, font_path):
        self.font_path = font_path

    def create_overlay(self, hook_text, handle, logo_path=None, output_png="overlay.png"):
        # Create transparent canvas (720x1280)
        img = Image.new('RGBA', (720, 1280), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        
        font_hook = ImageFont.truetype(self.font_path, 48)
        font_cta = ImageFont.truetype(self.font_path, 28)
        
        # 1. Wrap Hook Text (Safe width for 9:16)
        lines = textwrap.wrap(hook_text, width=20)
        
        y_cursor = 220 
        line_spacing = 15  # TIGHT SPACING as requested

        with Pilmoji(img) as pil_draw:
            for line in lines:
                # Measure text for the background pill
                bbox = draw.textbbox((0, 0), line, font=font_hook)
                w = bbox[2] - bbox[0]
                h = bbox[3] - bbox[1]
                
                # Draw the "Pill" background
                draw.rounded_rectangle(
                    [360 - w/2 - 25, y_cursor - 15, 360 + w/2 + 25, y_cursor + h + 15], 
                    radius=20, 
                    fill=(0, 0, 0, 180) # Semi-transparent black
                )
                
                # Draw the Text + Emoji
                pil_draw.text((360, y_cursor), line, font=font_hook, fill="white", anchor="mt")
                
                # Move cursor down (Text height + small gap)
                y_cursor += h + line_spacing

            # 2. Draw Handle/CTA at bottom
            pil_draw.text((360, 1150), handle, font=font_cta, fill=(255, 255, 255, 204), anchor="mm")

        # ADDING THE LOGO
        if logo_path and os.path.exists(logo_path):
            logo = Image.open(logo_path).convert("RGBA")
            
            # High-Quality Resize
            banner_width = 280 
            w_percent = (banner_width / float(logo.size[0]))
            h_size = int((float(logo.size[1]) * float(w_percent)))
            
            # Use Resampling.LANCZOS for maximum sharpness
            logo = logo.resize((banner_width, h_size), Image.Resampling.LANCZOS)
            
            # Position: 
            logo_x = 50
            logo_y = 80 # Adjust this to match your hook alignment
            
            # Paste using the logo itself as the mask for transparency
            img.paste(logo, (logo_x, logo_y), logo)

        img.save(output_png)
        return output_png

class VideoProcessor:
    """Handles FFmpeg processing with toggleable styles."""
    def __init__(self, use_blur_bg=True):
        self.use_blur_bg = use_blur_bg

    def process(self, input_path, overlay_png, output_path):
        # BUILD FILTER GRAPH
        if self.use_blur_bg:
            # Blurred Background (Viral Look)
            filters = [
                # Stream [bg]: scale to fill 720x1280 and blur
                f"[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,boxblur=20:10[bg]",
                # Stream [fg]: scale to fit 720x1280 (Letterbox)
                f"[0:v]scale=720:1280:force_original_aspect_ratio=decrease[fg]",
                # Merge [bg] and [fg]
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2[base]",
                # Overlay the PNG UI
                f"[base][1:v]overlay=0:0[outv]"
            ]
        else:
            # Classic black bars style
            filters = [
                f"[0:v]scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(720-iw)/2:(1280-ih)/2:black[base]",
                f"[base][1:v]overlay=0:0[outv]"
            ]

        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", input_path, # Input 0: Video
            "-i", overlay_png,  # Input 1: Transparent UI
            "-filter_complex", ";".join(filters),
            "-map", "[outv]",
            "-map", "0:a?",
            "-c:v", "h264_videotoolbox", # Mac HW Accel
            "-realtime", "1",
            "-b:v", "6000k",
            "-profile:v", "main",
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]
        
        print("🎬 Rendering video with Hardware Acceleration...")
        subprocess.run(cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True)

class ReelGenerator:
    """The main entry point to keep your test script simple."""
    def __init__(self, font_path, use_blur=True):
        self.ui = UIBuilder(font_path)
        self.video = VideoProcessor(use_blur_bg=use_blur)

    def create_reel(self, input_path, output_path, hook, handle, logo_path):
        overlay_png = self.ui.create_overlay(hook, handle, logo_path)
        self.video.process(input_path, overlay_png, output_path)
        
        if os.path.exists(overlay_png):
            os.remove(overlay_png)
        print(f"🚀 Viral Reel Created: {output_path}")

# --- Simple Test ---
if __name__ == "__main__":
    # Update this path to your actual Poppins font location
    FONT = "../assets/fonts/Poppins/Poppins-Bold.ttf"
    
