from modules.region_detection import detect_active_region

video = "../data/video1.mp4"

bbox = detect_active_region(video)

print("Detected region:", bbox)