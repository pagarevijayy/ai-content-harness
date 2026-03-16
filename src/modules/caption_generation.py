from transformers import pipeline

summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def generate_caption(transcript):

    if len(transcript) < 50:
        return transcript

    summary = summarizer(
        transcript,
        max_length=40,
        min_length=10,
        do_sample=False
    )

    return summary[0]['summary_text']