from modules.video_region_detection import detect_active_region
from modules.video_cropping import crop_video, resize_to_vertical
from modules.text_audio_transcription import extract_audio, transcribe_audio
from modules.text_ocr_extraction import extract_text_from_video
from modules.text_vision_caption import generate_visual_caption
from modules.caption_generation import generate_final_caption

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

ocr_text = extract_text_from_video(video_path)
visual_text = generate_visual_caption(video_path)

caption = generate_final_caption(ocr_text, visual_text, transcript)

print("Generated Caption:", caption)