import subprocess
import os
from PIL import Image, ImageDraw, ImageFont
from pilmoji import Pilmoji

class UIBuilder:
    """Handles the high-quality PNG generation (Text, Emojis, Spacing)."""
    def __init__(self, font_path):
        self.font_path = font_path
        self.canvas_width = 720
        self.canvas_height = 1280
        self.hook_max_width = 560
        self.hook_top_margin = 220
        self.logo_left = 50
        self.logo_top = 80
        self.logo_target_width = 280
        self.hook_side_padding = 25
        self.hook_vertical_padding = 15
        self.hook_line_gap = 15
        self.max_hook_lines = 4
        self.min_hook_font_size = 16
        self.max_hook_font_size = 36
        self.handle_font_size = 28
        self.handle_y = 1150

    def _load_font(self, size):
        return ImageFont.truetype(self.font_path, size)

    def _measure_text(self, draw, text, font):
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox[2] - bbox[0], bbox[3] - bbox[1]

    def _wrap_text_to_width(self, draw, text, font, max_width):
        words = (text or "").split()
        if not words:
            return []

        lines = []
        current_line = words[0]

        for word in words[1:]:
            candidate = f"{current_line} {word}"
            candidate_width, _ = self._measure_text(draw, candidate, font)
            if candidate_width <= max_width:
                current_line = candidate
            else:
                lines.append(current_line)
                current_line = word

        lines.append(current_line)
        return lines

    def _fit_hook_layout(self, draw, hook_text):
        text = " ".join((hook_text or "").split())
        for font_size in range(self.max_hook_font_size, self.min_hook_font_size - 1, -2):
            font = self._load_font(font_size)
            lines = self._wrap_text_to_width(draw, text, font, self.hook_max_width)
            if lines and len(lines) <= self.max_hook_lines:
                return font, lines

        fallback_font = self._load_font(self.min_hook_font_size)
        fallback_lines = self._wrap_text_to_width(draw, text, fallback_font, self.hook_max_width)
        return fallback_font, fallback_lines[:self.max_hook_lines]

    def _prepare_logo(self, logo_path):
        if not logo_path or not os.path.exists(logo_path):
            return None

        logo = Image.open(logo_path).convert("RGBA")
        width_ratio = self.logo_target_width / float(logo.size[0])
        height = int(float(logo.size[1]) * width_ratio)
        return logo.resize((self.logo_target_width, height), Image.Resampling.LANCZOS)

    def create_overlay(self, hook_text, handle, logo_path=None, output_png="overlay.png"):
        # Create transparent canvas (720x1280)
        img = Image.new('RGBA', (self.canvas_width, self.canvas_height), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)

        font_cta = self._load_font(self.handle_font_size)
        font_hook, lines = self._fit_hook_layout(draw, hook_text)

        logo = self._prepare_logo(logo_path)
        logo_height = logo.size[1] if logo else 0

        y_cursor = self.hook_top_margin + max(0, logo_height - 90)

        with Pilmoji(img) as pil_draw:
            longest_line_width = 0
            line_metrics = []

            for line in lines:
                width, height = self._measure_text(draw, line, font_hook)
                longest_line_width = max(longest_line_width, width)
                line_metrics.append((line, width, height))

            for line, width, height in line_metrics:
                draw.rounded_rectangle(
                    [
                        self.canvas_width / 2 - longest_line_width / 2 - self.hook_side_padding,
                        y_cursor - self.hook_vertical_padding,
                        self.canvas_width / 2 + longest_line_width / 2 + self.hook_side_padding,
                        y_cursor + height + self.hook_vertical_padding,
                    ],
                    radius=0, 
                    fill=(0, 0, 0, 200) # semi-transparent black (RBGA)
                )

                pil_draw.text((self.canvas_width / 2, y_cursor), line, font=font_hook, fill="white", anchor="mt")
                y_cursor += height + self.hook_line_gap

            # 2. Draw Handle/CTA at bottom
            pil_draw.text((self.canvas_width / 2, self.handle_y), handle, font=font_cta, fill=(255, 255, 255, 204), anchor="mm")

        if logo:
            img.paste(logo, (self.logo_left, self.logo_top), logo)

        img.save(output_png)
        return output_png

class VideoProcessor:
    """Handles FFmpeg processing with toggleable styles."""
    def __init__(self, use_blur_bg=True):
        self.use_blur_bg = use_blur_bg

    def _build_mask_filters(self, base_label, mask_region):
        if not mask_region:
            return [], base_label

        x = int(mask_region.get("x", 0))
        y = int(mask_region.get("y", 0))
        w = int(mask_region.get("w", 0))
        h = int(mask_region.get("h", 0))
        blur_luma = int(mask_region.get("blur_luma", 12))
        darken = float(mask_region.get("darken", 0.18))

        if w <= 0 or h <= 0:
            return [], base_label

        # Keep blur radius conservative for small cropped watermark regions.
        safe_blur_radius = max(1, min(blur_luma, 12, (min(w, h) // 4) or 1))

        filters = [
            f"[{base_label}]split=2[baseclean][masksrc]",
            f"[masksrc]crop={w}:{h}:{x}:{y},boxblur={safe_blur_radius}:1[maskblur]",
            f"[baseclean][maskblur]overlay={x}:{y}[maskedbase]"
        ]

        output_label = "maskedbase"
        if darken > 0:
            filters.append(
                f"[maskedbase]drawbox=x={x}:y={y}:w={w}:h={h}:color=black@{darken}:t=fill[maskedboxed]"
            )
            output_label = "maskedboxed"

        return filters, output_label

    def process(self, input_path, overlay_png, output_path, source_logo_mask=None):
        # BUILD FILTER GRAPH
        if self.use_blur_bg:
            # Blurred Background (Viral Look)
            filters = [
                # Stream [bg]: scale to fill 720x1280 and blur
                f"[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,boxblur=20:10[bg]",
                # Stream [fg]: scale to fit 720x1280 (Letterbox)
                f"[0:v]scale=720:1280:force_original_aspect_ratio=decrease[fg]",
                # Merge [bg] and [fg]
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2[base]"
            ]
        else:
            # Classic black bars style
            filters = [
                f"[0:v]scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(720-iw)/2:(1280-ih)/2:black[base]"
            ]

        mask_filters, base_output = self._build_mask_filters("base", source_logo_mask)
        filters.extend(mask_filters)
        filters.append(f"[{base_output}][1:v]overlay=0:0[outv]")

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

    def create_reel(self, input_path, output_path, hook, handle, logo_path, source_logo_mask=None):
        overlay_png = self.ui.create_overlay(hook, handle, logo_path)
        self.video.process(input_path, overlay_png, output_path, source_logo_mask=source_logo_mask)
        
        if os.path.exists(overlay_png):
            os.remove(overlay_png)
        print(f"🚀 Viral Reel Created: {output_path}")

# --- Simple Test ---
if __name__ == "__main__":
    # Update this path to your actual Poppins font location
    FONT = "../assets/fonts/Poppins/Poppins-Bold.ttf"
    
