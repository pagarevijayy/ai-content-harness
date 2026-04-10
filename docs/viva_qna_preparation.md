# Viva Q&A Preparation Guide

This guide is written to help you explain your project confidently in viva, especially when the faculty asks:

- what each module is doing under the hood,
- why you chose a particular library or method,
- how the system makes decisions,
- how output quality is evaluated,
- what the limitations are.

The goal is **not** to memorize textbook definitions.  
The goal is to be able to explain your system clearly, correctly, and confidently.

---

# 1. 30-Second Project Summary

If they ask:
**"Explain your project in brief."**

Say:

> My project is a local-first automated social media reel preparation system. It takes a source video, detects the active visual region, converts it into a vertical reel format, extracts transcript and OCR, generates a lightweight visual caption, fuses these signals, and then uses a local language model to generate one hook, caption, and hashtag set. Finally, it renders a branded reel. The key idea is that different videos reveal useful information in different modalities, so the system ranks transcript, OCR, vision, and optional user context instead of trusting one source blindly.

---

# 2. The Main Story You Must Be Able to Explain

Your viva confidence will improve a lot if you remember this one storyline:

1. Input video comes in.
2. Active region is detected.
3. Video is cropped into 9:16.
4. Audio is extracted and transcribed.
5. OCR is extracted from the original video.
6. Vision caption is generated from the cropped video.
7. These signals are ranked and fused.
8. A local LLM generates one hook, caption, and hashtags.
9. Reel is rendered with branding.

If you can explain these 9 steps clearly, you already control most of the viva.

---

# 3. Module-by-Module Viva Answers

## 3.1 Video Region Detection

### If asked: "On what basis are you detecting active region?"

Say:

> The current implementation is based on temporal frame variance. I sample frames from the input video, convert them to grayscale, stack them, and compute pixel-wise variance across time. Regions with higher variance indicate more activity or change. Then I normalize the variance map, threshold it, extract contours, and select the largest contour’s bounding rectangle as the active region.

### Simpler version

> I am not doing deep saliency detection. I am using a lightweight motion/activity heuristic. If a part of the frame changes more over time, I treat it as more likely to contain useful content.

### Under the hood

What OpenCV is helping you do here:
- `VideoCapture`: reads video frames
- `cvtColor`: converts frames to grayscale
- `normalize`: scales the variance map
- `threshold`: creates a binary active-region mask
- `findContours`: finds blobs/regions
- `boundingRect`: gives the rectangle around the selected contour

### If asked: "Why grayscale first?"

Say:

> Because region detection here is based on motion/activity, not color semantics. Grayscale reduces dimensionality and makes variance computation cheaper and simpler.

### If asked: "Why choose largest contour?"

Say:

> In the current prototype, I assume the dominant active region is the main content region. It is a practical heuristic for many repost-style videos, although it may fail in some complex layouts.

### Limitation you can openly admit

> This is a heuristic method. It is computationally light and explainable, but it is not equivalent to learned saliency modeling or full semantic object detection.

---

## 3.2 Video Cropping

### If asked: "How are you cropping the video?"

Say:

> Once I get the active-region bounding box, I use crop and scale operations to convert the video into a 9:16 reel-style output. FFmpeg is used because it is robust and efficient for multimedia transformations such as crop, scale, pad, and final encoding.

### If asked: "Why FFmpeg?"

Say:

> FFmpeg is a standard multimedia processing tool. It is fast, stable, and much better suited than writing custom frame-by-frame Python code for video transformations and rendering.

---

## 3.3 Audio Extraction and Transcription

### If asked: "What are you doing in transcription?"

Say:

> I first extract mono 16 kHz PCM WAV audio using FFmpeg. Then I pass that audio to Whisper for speech-to-text transcription. The transcript is treated as one possible semantic signal, not as the only representation of the video.

### If asked: "Why mono 16 kHz?"

Say:

> Speech recognition does not usually need stereo audio, and 16 kHz is a common practical sampling rate for ASR. It reduces unnecessary data while preserving speech information well enough for transcription.

### If asked: "What is Whisper doing under the hood?"

Say:

> Whisper is a transformer-based ASR model. At a high level, it converts the audio waveform into a time-frequency representation and then uses a sequence model to predict text tokens. In my system, I am using it as a local speech-to-text component, not modifying the model internally.

### If asked: "Why use Whisper?"

Say:

> Because it is a strong open-source ASR baseline, easy to run locally, and suitable for prototyping multilingual and noisy social media audio.

### Limitation

> Transcript quality varies a lot with background music, poor audio, and some language conditions. That is why I do not blindly trust transcript for every clip.

---

## 3.4 OCR Extraction

### If asked: "How is OCR being done?"

Say:

> I sample frames from the original source video, preprocess them, and then run Tesseract OCR. The preprocessing includes grayscale conversion, upscaling, Gaussian blur, and Otsu thresholding. This helps make on-screen text easier for the OCR engine to read.

### If asked: "Why original video and not cropped video?"

Say:

> Because in repost workflows, the source video often contains topical overlay text that may be partially removed after cropping. If I do OCR only on the cropped video, I may lose the best topic clue.

### If asked: "What does Tesseract do under the hood?"

Say:

> At a high level, Tesseract performs OCR by segmenting text regions and recognizing characters or word patterns from the processed image. I am using it as a local OCR engine after image preprocessing improves the text visibility.

### If asked: "Why preprocessing?"

Say:

> Raw video frames can have low contrast, noise, and compression artifacts. Preprocessing improves text readability and usually improves OCR quality.

### If asked: "What OCR signals are you extracting?"

Say:

> I do not keep OCR as one raw blob only. I structure it into topic text, category hints, and branding noise. This makes downstream prompt construction cleaner and more explainable.

---

## 3.5 OCR Cleaning

### If asked: "What cleanup heuristics are you using?"

Say:

> I remove repeated phrases, obvious source-handle noise, short low-information fragments, and duplicated OCR chunks. I also try to preserve concise topic phrases like short science titles while trimming repeated source headers.

### If asked: "Is this rule-based?"

Say:

> Yes, the OCR cleanup is heuristic and rule-based. I chose that because it is lightweight, explainable, and practical for the current prototype.

### If asked: "Why not use another model for OCR cleanup?"

Say:

> That is possible, but I preferred lightweight deterministic cleanup before involving additional model cost or complexity.

---

## 3.6 Vision Caption Generation

### If asked: "Are you analyzing full video temporally?"

Say:

> No. The current implementation is sampled-frame visual understanding, not a full video-language model. I sample candidate frames, score them heuristically, choose useful ones, and run image-captioning or VLM inference on those frames.

### If asked: "How do you select frames?"

Say:

> I sample candidate anchor points across the video and score frames using visual heuristics such as sharpness, edge density, and brightness variation. Then I select the highest-ranked frame or frames.

### If asked: "What is sharpness here?"

Say:

> I estimate sharpness using the variance of the Laplacian on the grayscale frame. A blurrier frame usually has lower Laplacian variance.

### If asked: "Why OCR-guided vision prompting?"

Say:

> Small vision-language models often hallucinate or stay too generic. OCR often contains a topical clue, so feeding OCR hints into the vision prompt can help ground the visual interpretation.

### If asked: "What models did you try and why?"

Say:

> I experimented with multiple local vision backends like BLIP, SmolVLM, and Moondream. BLIP was lightweight but weak semantically. Moondream gave better understanding but was heavier. SmolVLM was used as a practical default compromise.

---

## 3.7 Evidence Fusion

### If asked: "What is your main contribution or logic?"

Say:

> A key design element is evidence fusion. Instead of concatenating transcript, OCR, and vision blindly, I score each source and rank them as primary, supporting, or weak evidence before prompt construction.

### If asked: "How are you scoring them?"

Say:

> I use lightweight heuristics such as content amount, lexical diversity, meaningful-word count, source-specific bias, and agreement/disagreement with other sources.

### If asked: "What do you mean by agreement?"

Say:

> I extract keywords from the sources and compare their overlap. For example, if OCR and transcript strongly agree on a topic and vision introduces very different keywords, vision is penalized or even dropped from the prompt.

### If asked: "Why not trust vision directly?"

Say:

> Because local small vision models can hallucinate on subtle scenes. In practical testing, OCR or transcript was often more reliable than vision for some videos.

### If asked: "What is low-confidence handling?"

Say:

> If the available evidence is weak or contradictory, the system moves into a more conservative generation mode. The idea is to produce safer generic captions instead of fake confident explanations.

---

## 3.8 Caption Generation

### If asked: "How are you generating the final caption?"

Say:

> I construct a ranked prompt context from the fused evidence and send it to a local instruct model through Ollama. The prompt asks for one best hook, one caption, and one hashtag set. I then parse, validate, and score the result.

### If asked: "Why local LLM?"

Say:

> To keep the system privacy-preserving, cost-conscious, and self-contained. This is one of the major design goals of the project.

### If asked: "What validations are you doing?"

Say:

> I check basic structure such as hook length, caption completeness, and hashtag count. I also use heuristic output scoring to prefer outputs that stay closer to the available evidence.

### If asked: "What is unsupported keyword drift?"

Say:

> It is a heuristic penalty applied when the generated caption introduces too many keywords that were not supported by the prompt context. It helps reduce overconfident or fabricated explanations.

---

## 3.9 Rendering

### If asked: "How do you create the final reel?"

Say:

> The final hook overlay is generated as a transparent PNG using PIL and Pilmoji. Then FFmpeg composites that overlay onto the cropped video and encodes the final reel. This keeps Python-side memory usage relatively low because FFmpeg handles the heavy video processing.

### If asked: "What recent improvements did you make here?"

Say:

> I improved hook layout using measured pixel-based wrapping, dynamic font sizing, adaptive positioning, and optional watermark masking through localized blur and darkening.

---

# 4. Likely Faculty Drilldown Questions

## Q1. Why is your region detection not using motion estimation, saliency, or deep object detection?
**Answer:**
> The current prototype intentionally uses a lighter frame-variance heuristic because it is computationally cheaper, easier to explain, and sufficient for many repost-style clips. It is a design tradeoff between complexity and practical feasibility on constrained hardware.

## Q2. Why not just use transcript and skip OCR and vision?
**Answer:**
> Because many short-form videos have weak narration, music, or even misleading audio. In many tested cases, OCR from the source overlay carried the strongest topic clue, while transcript contributed little.

## Q3. Why not use only OCR then?
**Answer:**
> OCR is valuable but also noisy. It can include source handles, credits, and duplicated title text. Also, some videos are process-based and visually informative even when OCR is weak.

## Q4. What is the basis of your evaluation?
**Answer:**
> I will evaluate content quality primarily through a structured human rubric: topic correctness, hook relevance, caption factuality, hashtag relevance, and publishability. I will also record runtime and modality usefulness as secondary system metrics.

## Q5. Why human evaluation and not only automatic metrics?
**Answer:**
> Because the output is social-media writing quality, not just classification accuracy. Metrics like BLEU or ROUGE would not capture hook relevance, factuality, or publishability properly in this context.

## Q6. What are the main limitations of your system?
**Answer:**
> The main limitations are hallucination in small local vision models, variable transcript quality, OCR noise in repost-style clips, and ambiguity in videos where all modalities are weak.

## Q7. What is the role of user context?
**Answer:**
> User context is an optional but useful grounding signal. It helps in ambiguous or low-signal clips where transcript, OCR, and vision are not sufficient.

---

# 5. What to Say If You Don’t Know Something Exactly

Use this pattern:

> In the current implementation, I am using the library at the API level, but conceptually the step works like this...

Then explain:
- the input,
- the transformation,
- the output,
- why it is useful in your system.

This is much better than saying:
- “I just used the API”
- or “I don’t know”

Example:

> I am using Whisper through its API, but conceptually it is a transformer-based ASR model that maps processed audio into text tokens.

That is enough for most viva situations.

---

# 6. What Not to Say

Avoid these:

1. “It just works.”
2. “I simply used a library.”
3. “I don’t know what happens inside.”
4. “Either human or automatic evaluation.”
5. “I think maybe transcript is used more.”

Replace them with confident versions:

1. “The current implementation uses a variance-based heuristic.”
2. “The system treats transcript, OCR, and vision as competing evidence sources.”
3. “The current evaluation is primarily human-rubric based.”
4. “This is a design tradeoff between quality and local hardware feasibility.”

---

# 7. 10 High-Confidence Lines to Memorize

1. My system is local-first, modular, and evidence-driven.
2. The active region detector is frame-variance based, followed by thresholding and contour extraction.
3. OCR runs on the original video; vision runs on the cropped video.
4. Transcript, OCR, and vision are treated as partial observers of the same video.
5. The system ranks evidence before prompt construction instead of concatenating everything blindly.
6. OCR is often the strongest topic signal in repost-style educational reels.
7. Local small vision models can hallucinate, so vision is treated carefully.
8. A low-confidence mode is used to prefer safer captions when evidence is weak.
9. Output quality will be evaluated primarily through a structured human rubric.
10. The key engineering challenge is not only model choice, but orchestration of multiple noisy modalities.

---

# 8. Rehearsal Strategy for Tonight

Do this in 3 rounds:

## Round 1: Architecture
Practice explaining:
- pipeline in 1 minute
- active region detection in 30 seconds
- OCR vs vision split in 20 seconds

## Round 2: Libraries and why
Practice answering:
- Why OpenCV?
- Why FFmpeg?
- Why Whisper?
- Why Tesseract?
- Why local LLM?

## Round 3: Evaluation and limitations
Practice answering:
- How will you evaluate quality?
- What are your limitations?
- What is future scope?

If you can answer these without freezing, you will already sound much stronger.

---

# 9. Final Mindset

You do **not** need to sound like you invented every underlying algorithm from scratch.

You need to sound like:

1. you understand the problem,
2. you understand your pipeline,
3. you know why each tool was used,
4. you know the conceptual basis of each module,
5. you know the limitations,
6. you have a clear evaluation plan.

That is what will make you sound confident and technically grounded.
