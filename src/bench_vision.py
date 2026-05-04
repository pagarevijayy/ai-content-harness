import os
from rouge_score import rouge_scorer

from modules.text_vision_caption import generate_visual_caption

# ===== DATASET =====
DATA = [
    {
        "video": "../data/benchmarking/vision/video1.mp4",
        "gt": "baseball player hits ball"
    },
    {
        "video": "../data/benchmarking/vision/video2.mp4",
        "gt": "two people are preparing for sports"
    },
    {
        "video": "../data/benchmarking/vision/video3.mp4",
        "gt": "a man is playing piano"
    }
]

# ===== METRICS =====
scorer = rouge_scorer.RougeScorer(['rougeL'], use_stemmer=True)


def compute_rouge(pred, gt):
    score = scorer.score(gt, pred)
    return score["rougeL"].fmeasure


def keyword_score(gt, pred):
    gt_words = set(gt.lower().split())
    pred_words = set(pred.lower().split())

    if not gt_words:
        return 0

    return len(gt_words & pred_words) / len(gt_words)


# ===== MAIN =====
def run():
    rouge_scores = []
    keyword_scores = []

    print(f"{'Video':<20} | {'ROUGE-L':<8} | {'Keyword':<8}")
    print("-" * 50)

    for item in DATA:
        video_path = item["video"]
        gt = item["gt"]

        pred = generate_visual_caption(video_path)

        rouge = compute_rouge(pred, gt)
        keyword = keyword_score(gt, pred)

        rouge_scores.append(rouge)
        keyword_scores.append(keyword)

        print(f"{os.path.basename(video_path):<20} | {rouge:.3f}    | {keyword:.3f}")

        print("\nGT:   ", gt)
        print("Pred: ", pred)
        print("-" * 60)

    avg_rouge = sum(rouge_scores) / len(rouge_scores)
    avg_keyword = sum(keyword_scores) / len(keyword_scores)

    print("\n===== SUMMARY =====")
    print(f"Average ROUGE-L:     {avg_rouge:.3f}")
    print(f"Average Keyword:     {avg_keyword:.3f}")


if __name__ == "__main__":
    run()