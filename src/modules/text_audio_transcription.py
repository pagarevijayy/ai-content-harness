import os
import subprocess
from functools import lru_cache

import whisper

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


@lru_cache(maxsize=1)
def get_whisper_model():
    model_name = os.getenv("WHISPER_MODEL", "base")
    return whisper.load_model(model_name)


def transcribe_audio(audio_path):
    model = get_whisper_model()
    result = model.transcribe(
        audio_path,
        fp16=False,
        verbose=False,
        condition_on_previous_text=False
    )

    return result["text"]
