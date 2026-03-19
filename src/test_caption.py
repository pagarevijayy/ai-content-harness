from modules.caption_generation import generate_content
from modules.text_audio_transcription import extract_audio
from modules.text_audio_transcription import transcribe_audio
from modules.text_ocr_extraction import extract_ocr_signals, extract_text_from_video
from modules.text_vision_caption import generate_visual_caption
from modules.video_cropping import crop_video
from modules.video_region_detection import detect_active_region

video = "video9"
input_video_path = f"../data/{video}.mp4"

# video cropping 
bbox = detect_active_region(input_video_path)
x, y, w, h = bbox
cropped_path = f"../output/{video}_cropped.mp4"

crop_video(input_video_path, cropped_path, x, y, w, h)

print("---------------- Audio transcription START ------------------")

extract_audio(input_video_path, f"../output/{video}_audio.wav")

print("Audio extracted")

transcript_text = transcribe_audio(f"../output/{video}_audio.wav")

print(f"transcript_text - {transcript_text}")

print("---------------- OCR extraction START ------------------")

ocr_raw_text = extract_text_from_video(input_video_path)

ocr_signals = extract_ocr_signals(ocr_raw_text)

print(f"ocr_signals - {ocr_signals}")

print("---------------- Vision caption START ------------------")
video_input = f"../output/{video}_cropped.mp4"
vision_caption = generate_visual_caption(video_input, ocr_signals)
print("Generated Visual Caption:", vision_caption)  



# print("~~~~~~~~~~~~~~ FINAL ~~~~~~~~~~~~~~~~")
# print("~~~~~~~~~~~~~ OUTPUT ~~~~~~~~~~~~~~~~~")


# content = generate_content(ocr_text, transcript_text, vision_caption)


# print('\n' + content["best"]["hook"] + '\n' + content["best"]["caption"] + '\n' + content["best"]["hashtags"])
