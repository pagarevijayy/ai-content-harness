from modules.video_region_detection import detect_active_region
from modules.video_cropping import crop_video, resize_to_vertical

video = "video2.mp4"

#  dynamic path
input_video_path = f"../data/{video}"

print("Detecting active region...")

bbox = detect_active_region(input_video_path)

x, y, w, h = bbox

print("Cropping video...")

cropped_path = f"../output/{video}_cropped.mp4"

crop_video(input_video_path, cropped_path, x, y, w, h)

print("Cropping complete")

vertical_path = f"../output/{video}_vertical.mp4"

resize_to_vertical(cropped_path, vertical_path)

print("Vertical conversion complete")