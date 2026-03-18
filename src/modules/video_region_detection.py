import cv2
import numpy as np

def detect_active_region(video_path, sample_rate=10):

    cap = cv2.VideoCapture(video_path)

    frames = []
    count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if count % sample_rate == 0:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            frames.append(gray)

        count += 1

    cap.release()

    frames = np.array(frames)

    # Compute variance across frames
    variance_map = np.var(frames, axis=0)

    # Normalize
    variance_map = cv2.normalize(variance_map, None, 0, 255, cv2.NORM_MINMAX)

    variance_map = variance_map.astype(np.uint8)

    # Threshold
    _, thresh = cv2.threshold(variance_map, 40, 255, cv2.THRESH_BINARY)

    contours, _ = cv2.findContours(
        thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    if not contours:
        return None

    largest = max(contours, key=cv2.contourArea)

    x, y, w, h = cv2.boundingRect(largest)

    return x, y, w, h