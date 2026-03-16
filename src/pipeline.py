from modules.region_detection import detect_active_region
from modules.video_processing import crop_video, resize_to_vertical
from modules.transcription import extract_audio, transcribe_audio
from modules.caption_generation import generate_caption

video_path = "videos/sample1.mp4"

print("Detecting active region...")

bbox = detect_active_region(video_path)

x, y, w, h = bbox

print("Cropping video...")

crop_video(video_path, "output/cropped.mp4", x, y, w, h)

print("Resizing...")

resize_to_vertical("output/cropped.mp4", "output/final_video.mp4")

print("Extracting audio...")

extract_audio("output/final_video.mp4", "output/audio.wav")

print("Transcribing...")

transcript = transcribe_audio("output/audio.wav")

print("Transcript:", transcript)

caption = generate_caption(transcript)

print("Generated Caption:", caption)