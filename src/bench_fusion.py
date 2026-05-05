import os

from modules.text_audio_transcription import extract_audio, transcribe_audio, unload_whisper_model
from modules.text_ocr_extraction import extract_text_from_video, extract_ocr_signals
from modules.text_vision_caption import generate_visual_caption
from modules.caption_generation import generate_content


# ===== DATA =====
DATA = [
    {
        "video": "../data/video1.mp4",
        "gt": "baby afraid of heights on glass floor"
    },
    {
        "video": "../data/video2.mp4",
        "gt": "ammonium dichromate volcano experiment"
    },
    {
        "video": "../data/video3.mp4",
        "gt": "knight tour chessboard sequence"
    }
]


# ===== METRIC =====
def keyword_score(gt, pred):
    gt_words = set(gt.lower().split())
    pred_words = set(pred.lower().split())

    if not gt_words:
        return 0

    return len(gt_words & pred_words) / len(gt_words)


# ===== HELPER =====
def get_caption_from_content(content):
    return content["best"]["caption"]


# ===== MAIN =====
def run():
    results = []

    print(f"{'Video':<12} | {'ASR':<6} | {'OCR':<6} | {'Vision':<8} | {'Fusion'}")
    print("-" * 65)

    for item in DATA:
        video = item["video"]
        gt = item["gt"]

        # ===== AUDIO =====
        audio_path = video.replace(".mp4", "_temp.wav")
        extract_audio(video, audio_path)
        transcript = transcribe_audio(audio_path)
        unload_whisper_model()

        # ===== OCR =====
        ocr_raw = extract_text_from_video(video)
        ocr = extract_ocr_signals(ocr_raw)

        # ===== VISION =====
        visual = generate_visual_caption(video, "")

        # ===== INDIVIDUAL MODES =====
        cap_asr = get_caption_from_content(generate_content({}, transcript, "", ""))
        cap_ocr = get_caption_from_content(generate_content(ocr, "", "", ""))
        cap_vision =  get_caption_from_content(generate_content({}, "", visual, ""))

        # ===== FUSION =====
        cap_fusion = get_caption_from_content(
            generate_content(ocr, transcript, visual, "")
        )

        # ===== SCORES =====
        s_asr = keyword_score(gt, cap_asr)
        s_ocr = keyword_score(gt, cap_ocr)
        s_vision = keyword_score(gt, cap_vision)
        s_fusion = keyword_score(gt, cap_fusion)

        results.append((s_asr, s_ocr, s_vision, s_fusion))

        print(f"{os.path.basename(video):<12} | {s_asr:.2f} | {s_ocr:.2f} | {s_vision:.2f}   | {s_fusion:.2f}")

        print("\nGT:      ", gt)
        print("ASR:     ", cap_asr)
        print("OCR:     ", cap_ocr)
        print("Vision:  ", cap_vision)
        print("Fusion:  ", cap_fusion)
        print("-" * 80)

        # cleanup temp audio
        if os.path.exists(audio_path):
            os.remove(audio_path)

    # ===== SUMMARY =====
    avg = [sum(x[i] for x in results)/len(results) for i in range(4)]

    print("\n===== SUMMARY =====")
    print(f"ASR:     {avg[0]:.3f}")
    print(f"OCR:     {avg[1]:.3f}")
    print(f"Vision:  {avg[2]:.3f}")
    print(f"Fusion:  {avg[3]:.3f}")


if __name__ == "__main__":
    run()