import yt_dlp
import os

def download_video_and_metadata(url, download_path="../../data"):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    final_path = os.path.abspath(os.path.join(base_dir, download_path))
    os.makedirs(final_path, exist_ok=True)

    ydl_opts = {
        'format': 'bestvideo+bestaudio/best',
        'merge_output_format': 'mp4',
        'outtmpl': os.path.join(final_path, '%(title)s.%(ext)s'),
        # 'cookiesfrombrowser': ('chrome',), 
        'quiet': True,
        'restrictfilenames': True,
        'writeinfojson': False,         # Saves the .info.json file
        'writedescription': False,      # Saves the caption to a .description file
        'get_comments': False,         # Set to True if you need sentiment analysis
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

# Usage
if __name__ == "__main__":
    url = input("Enter Instagram URL: ")
    download_video_and_metadata(url)