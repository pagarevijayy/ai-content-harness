# Mid-Sem Viva PPT Outline

##  Slide Count
**10 to 12 slides** total.  

---

## Slide 1: Title Slide
**Title**
- Design and Implementation of an Automated Social Media Content Creation System Using Advanced Computer Vision and Natural Language Processing Techniques

**Include**
- Name
- BITS ID
- M.Tech. Software Engineering
- Dissertation / Mid-Sem Viva

**What to say**
- This project focuses on automating the preparation of social media reels from source videos.
- The system takes a source video, understands it using multiple signals, and generates a branded reel with a hook, caption, and hashtags.

---

## Slide 2: Problem Context
**Title**
- Problem and Motivation

**Bullets**
- Manual reel preparation is repetitive and time-consuming.
- Source videos are often not directly reusable.
- Important information may be present in speech, on-screen text, or visuals.
- A useful automation system must combine multiple modalities, not just one.

**What to say**
- The problem is not just video editing.
- It is a pipeline problem involving reframing, OCR, speech understanding, caption generation, and rendering.
- This motivated a local, modular automation system.

---

## Slide 3: Problem Statement and Objectives
**Title**
- Problem Statement and Objectives

**Bullets**
- Build a local-first modular pipeline for reel preparation.
- Detect active region and convert video to 9:16 format.
- Extract transcript, OCR, and visual context.
- Fuse evidence dynamically.
- Generate one hook, caption, and hashtag set.
- Render final branded reel.

**What to say**
- The core research question is how to transform a source video into a platform-ready branded reel under hardware and cost constraints.

---

## Slide 4: High-Level Pipeline
**Title**
- System Pipeline

**Visual**
- Use a pipeline diagram:
  - Input Video
  - Active Region Detection
  - Cropping
  - Audio Extraction
  - Transcription
  - OCR on Original Video
  - Vision Caption on Cropped Video
  - Evidence Fusion
  - LLM Caption Generation
  - Reel Rendering

**What to say**
- Explain that OCR and vision intentionally operate on different video representations.
- OCR runs on the original video to preserve source topic text.
- Vision runs on the cropped video to reflect retained content.

---

## Slide 5: Active Region Detection
**Title**
- How Active Region Detection Works

**Bullets**
- Sample frames from the input video.
- Convert frames to grayscale.
- Compute temporal variance across frames.
- Threshold variance map.
- Find contours.
- Select largest contour and return bounding box.

**Key line for viva**
- The current method is **frame-variance based active region detection**, not deep saliency detection.

**What to say**
- We are identifying where the visual activity is concentrated across time.
- Areas with higher temporal change are likely to contain the important content.

---

## Slide 6: Multimodal Understanding
**Title**
- Transcript, OCR, and Vision Signals

**Bullets**
- Transcript: useful when narration is meaningful.
- OCR: useful when source overlays contain the topic clue.
- Vision: useful for scene or process understanding.
- User context: optional grounding for ambiguous clips.

**What to say**
- Different videos have different strongest modalities.
- So the system should not blindly trust transcript or vision alone.

---

## Slide 7: Evidence Fusion Strategy
**Title**
- Evidence Fusion and Prompt Construction

**Bullets**
- Score each source using lightweight heuristics.
- Label sources as:
  - Primary evidence
  - Supporting evidence
  - Weak evidence
- Construct ranked prompt for the local LLM.
- Use safer generation when confidence is low.

**What to say**
- This is one of the key contributions of the prototype.
- Instead of concatenating everything, the system evaluates usefulness before generation.

---

## Slide 8: Tools and Libraries Used
**Title**
- Tools Used and Why

**Suggested table**
- OpenCV: frame processing, grayscale, thresholding, contours
- NumPy: variance computation
- FFmpeg: audio extraction, cropping, rendering
- Whisper: speech-to-text
- Tesseract OCR: on-screen text extraction
- Transformers / VLMs: visual captioning
- Ollama + local instruct model: hook/caption/hashtag generation
- PIL / Pilmoji: overlay rendering

**What to say**
- The project leverages existing libraries rather than reinventing them.
- But it is important to understand conceptually what each of them does internally.

---

## Slide 9: Current Results / Demo Examples
**Title**
- Current Results and Example Cases

**Show 2 to 3 examples**
- Example where OCR dominates
- Example where transcript dominates
- Example where user context helps

**Good candidate examples**
- `video1`: baby / depth perception
- `video2`: ammonium dichromate volcano
- `video7`: empty cylinder stove with and without user context

**What to say**
- Mention that different videos require different dominant signals.
- This validates the multimodal design.

---

## Slide 10: Evaluation Methodology
**Title**
- How Output Quality Will Be Evaluated

**Bullets**
- Primary evaluation: human qualitative rubric
- Secondary evaluation: system metrics and observations

**Human rubric**
- Topic correctness
- Hook relevance
- Caption factuality
- Hashtag relevance
- Publishability

**System observations**
- Runtime
- Transcript usefulness
- OCR usefulness
- Vision usefulness
- Need for user context

**Key viva line**
- Output quality will be evaluated primarily through a structured human rubric, not a single automatic metric.

---

## Slide 11: Current Status and Limitations
**Title**
- Current Progress and Limitations

**Bullets**
- End-to-end prototype is working.
- Local-first design is feasible on constrained hardware.
- OCR is often the strongest signal for repost-style clips.
- Vision models still hallucinate on subtle scenes.
- Some ambiguous clips still need user context.

**What to say**
- Be honest here. This increases credibility.
- Say the system is functional, but not perfect, and that current work is focused on reliability and structured evaluation.

---

## Slide 12: Future Plan
**Title**
- Future Work

**Bullets**
- Better multilingual transcript handling
- Stronger OCR cleanup for repost handles
- Improved low-confidence routing
- Better overlay design and timed hook display
- More structured testing and evaluation

**Closing line**
- The current system already demonstrates feasibility; the next phase is refinement, benchmarking, and formal evaluation.

---

## Visuals to Include
1. One pipeline diagram
2. One active-region detection explanation figure
3. One screenshot of OCR / transcript / vision outputs side by side
4. One final reel output screenshot
5. One small evaluation table or progress table


---

## Summary

1. The problem is automating reel preparation from source videos.
2. A single modality is not enough, so the system uses transcript, OCR, and vision.
3. It detects active region using frame variance across sampled grayscale frames.
4. It ranks evidence before prompting a local LLM.
5. It renders a branded final reel.
6. Current prototype works, but quality still depends on video type.

---
