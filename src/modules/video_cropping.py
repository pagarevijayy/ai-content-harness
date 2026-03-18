import subprocess

def crop_video(input_video, output_video, x, y, w, h):

    command = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", input_video,
        "-filter:v", f"crop={w}:{h}:{x}:{y}",
        "-c:a", "copy",
        output_video
    ]

    subprocess.run(command,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    check=True)


# def resize_to_vertical(input_video, output_video):
#     # vanila resize to 720x1280 with aspect ratio preserved and padding
#     command = [
#         "ffmpeg",
#         "-i", input_video,
#         "-vf",
#         "scale=720:1280:force_original_aspect_ratio=decrease,"
#         "pad=720:1280:(ow-iw)/2:(oh-ih)/2",
#         "-c:a",
#         "copy",
#         output_video
#     ]

#     subprocess.run(command)