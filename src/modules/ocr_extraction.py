import cv2
import pytesseract
import re

def extract_text_from_video(video_path, sample_rate=30):

    cap = cv2.VideoCapture(video_path)

    texts = []
    count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if count % sample_rate == 0:

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            text = pytesseract.image_to_string(gray)

            if text.strip():
                texts.append(text.strip())

        count += 1

    cap.release()

    return " ".join(texts)

def clean_ocr_text(text):

    # Remove special characters clusters
    text = re.sub(r'[^\w\s,.]', ' ', text)

    # Remove repeated phrases
    words = text.split()
    unique_words = []
    for w in words:
        if w not in unique_words:
            unique_words.append(w)

    text = " ".join(unique_words)

    # Normalize spacing
    text = re.sub(r'\s+', ' ', text)

    return text.strip()