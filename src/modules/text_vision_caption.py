from transformers import BlipProcessor, BlipForConditionalGeneration, logging as hf_logging
from PIL import Image
import cv2

processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

hf_logging.set_verbosity_error()

def extract_key_frames(video_path, sample_rate=60):

    cap = cv2.VideoCapture(video_path)

    frames = []
    count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if count % sample_rate == 0:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(Image.fromarray(frame_rgb))

        count += 1

    cap.release()

    return frames


def generate_visual_caption(video_path):

    frames = extract_key_frames(video_path)

    captions = []

    # frames[:5]
    frames = frames[len(frames)//2 : len(frames)//2 + 3]

    for frame in frames:  # limit for speed

        inputs = processor(frame, return_tensors="pt")

        out = model.generate(**inputs, max_new_tokens=30)

        caption = processor.decode(out[0], skip_special_tokens=True)

        captions.append(caption)

    return " ".join(captions)