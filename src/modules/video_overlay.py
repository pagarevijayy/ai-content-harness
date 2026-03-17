import subprocess
import os
import textwrap


def format_hook(hook: str):
    words = hook.split()

    if len(words) <= 6:
        return hook  # single line

    mid = len(words) // 2
    line1 = " ".join(words[:mid])
    line2 = " ".join(words[mid:])

    return f"{line1}\n{line2}"


def create_reel(
    input_video: str,
    output_video: str,
    hook: str,
    page_handle: str = "@technologypro.in",
    font_path: str = "../../data/Poppins/Poppins-Regular.ttf"
):
    # hook = format_hook(hook)

    with open("hook.txt", "w", encoding="utf-8") as f:
        f.write(hook)

    with open("cta.txt", "w", encoding="utf-8") as f:
        f.write(f"Follow {page_handle}")

    filter_complex = f"""
    scale=720:-1,

    pad=720:1280:(ow-iw)/2:(oh-ih)/2:black,

    drawbox=x=60:y=80:w=iw-120:h=150:color=white@0.92:t=fill,

    drawtext=fontfile={font_path}:
    textfile=hook.txt:
    fontcolor=black:
    fontsize=44:
    line_spacing=10:
    x=(w-text_w)/2:
    y=110,

    drawtext=fontfile={font_path}:
    textfile=cta.txt:
    fontcolor=white@0.85:
    fontsize=28:
    x=(w-text_w)/2:
    y=h-290
    """

    filter_complex = " ".join(filter_complex.split())

    cmd = [
        "ffmpeg",
        "-y",
        "-i", input_video,
        "-vf", filter_complex,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "128k",
        output_video
    ]

    subprocess.run(cmd, check=True)

    # os.remove("hook.txt")
    os.remove("cta.txt")

    print(f"✅ Premium Reel created: {output_video}")