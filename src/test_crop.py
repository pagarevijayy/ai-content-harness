from modules.region_detection import detect_active_region
from modules.video_processing import crop_video
from modules.video_processing import resize_to_vertical

resize_to_vertical("output/cropped.mp4","output/vertical.mp4")

video = "../data/video1.mp4"

bbox = detect_active_region(video)

x,y,w,h = bbox

crop_video(video, "../output/cropped.mp4", x,y,w,h)

print("Cropping complete")

resize_to_vertical("../output/cropped.mp4","../output/vertical.mp4")