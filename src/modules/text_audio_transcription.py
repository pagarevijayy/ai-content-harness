import whisper
import subprocess

def extract_audio(video_path, audio_path):

    command = [
        "ffmpeg",
        "-y", "-hide_banner", "-loglevel", "error",
        "-i", video_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        audio_path
    ]

    subprocess.run(command,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    check=True)


def transcribe_audio(audio_path):

    model = whisper.load_model("base")

    result = model.transcribe(audio_path, fp16=False)

    return result["text"]