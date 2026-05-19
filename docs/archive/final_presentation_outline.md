# Final Dissertation Presentation Outline

## Slide 1: Title

**Design and Implementation of an Automated Social Media Content Creation System using Advanced Computer Vision and Natural Language Processing Techniques**

- Vijay Pagare
- 2024TM93171
- M.Tech. Software Engineering
- Publicis Sapient, Mumbai
- BITS Pilani, WILP Division

**What to say**
This work focuses on automating the repurposing of source videos into branded short-form social media reels using a local-first multimodal pipeline.

---

## Slide 2: Problem Statement

**Problem**

- Source videos are not directly publishable as reels
- Manual repurposing is repetitive and inconsistent
- Teams must crop, rebrand, interpret content, write captions, and render outputs

**Core challenge**

- Useful semantic signals are distributed unevenly across:
  - audio
  - on-screen text
  - visual scene

**Research question**

- How can a local modular system transform a source video into a branded reel with a relevant hook, caption, and hashtags under practical hardware constraints?

**What to say**
The problem is not just captioning a video. It is end-to-end repurposing, where the system must both understand the video and produce a platform-ready output.

---

## Slide 3: Objectives

- Build an end-to-end modular reel preparation pipeline
- Detect active region and convert content into 9:16 format
- Extract transcript, OCR, and visual clues
- Fuse modalities dynamically instead of trusting one source blindly
- Generate hook, caption, and hashtags using a local LLM
- Render final branded reel
- Evaluate both submodules and the overall fusion pipeline

**What to say**
The goal was not to build a new foundation model, but to build a working multimodal system that can automate a practical workflow.

---

## Slide 4: High-Level Architecture

**Pipeline**

Input Video  
-> Active Region Detection  
-> Cropping  
-> Audio Extraction  
-> Transcription  
-> OCR on Original Video  
-> Vision Caption on Cropped Video  
-> Evidence Fusion  
-> Local LLM Caption Generation  
-> Reel Rendering

**4 layers**

- Input and preprocessing
- Multimodal understanding
- Fusion and generation
- Rendering and output

**Visual**

- Insert architecture figure

**What to say**
The system is modular. Each stage produces an intermediate output that can be inspected independently.

---

## Slide 5: Key Design Choices

- Local-first execution
- Modular and replaceable backends
- Lightweight heuristics before expensive model calls
- Evidence ranking instead of naive concatenation
- Conservative fallback behavior for low-confidence cases

**What to say**
These choices kept the system practical for local execution while still giving enough control over reliability and debugging.

---

## Slide 6: Active Region Detection and Cropping

**Method**

- Sample frames at fixed interval
- Convert frames to grayscale
- Compute pixel-wise temporal variance
- Threshold activity map
- Extract contours
- Select largest contour as active region

**Why**

- Lightweight
- Explainable
- Fast enough for local processing

**Tools**

- OpenCV
- NumPy
- FFmpeg

**Visual**

- Show input frame vs cropped output example

**What to say**
This module solves the reframing problem without a heavy saliency model by using frame variance as a proxy for active content.

---

## Slide 7: Multimodal Signal Extraction

**Audio**

- FFmpeg for audio extraction
- Whisper for transcription

**OCR**

- OCR on original video
- Preprocessing: grayscale, resize, blur, Otsu threshold
- Tesseract OCR
- Cleanup into:
  - topic_text
  - category_hints
  - branding_noise

**Vision**

- Sampled-frame captioning on cropped video
- Frame scoring based on sharpness, edges, and brightness variation

**What to say**
OCR often carries the strongest topic clue in repost-style videos, while transcript and vision contribute only when they are sufficiently informative.

---

## Slide 8: Evidence Fusion

**Problem**

- Different videos have different strongest modalities

**Approach**

- Score transcript, OCR, vision, and optional user context
- Use heuristics:
  - content amount
  - lexical diversity
  - meaningful-word count
  - source bias
  - noise penalties

**Ranking**

- Primary evidence
- Supporting evidence
- Weak evidence

**Special handling**

- Vision is penalized or dropped when it conflicts with stronger text evidence

**Visual**

- Insert evidence fusion figure

**What to say**
Instead of concatenating all inputs blindly, the system first decides what to trust for that particular video.

---

## Slide 9: LLM Generation and Reliability

**Generation**

- Local instruct model via Ollama
- Generates:
  - one hook
  - one caption
  - one hashtag set

**Reliability steps**

- Structured prompt from ranked evidence
- Low-confidence mode for weak inputs
- Output validation:
  - hook length
  - caption completeness
  - hashtag count
- Output scoring and best-candidate selection
- Salvage/fallback if outputs are weak

**What to say**
The model is not trusted blindly. Its outputs are validated and scored before the final result is selected.

---

## Slide 10: Rendering

**Final output**

- Hook overlay
- Branding assets
- Watermark masking where needed
- FFmpeg-based final render

**Libraries**

- PIL / Pilmoji
- FFmpeg

**Visual**

- Show final reel screenshot

**What to say**
The system produces a reel-style video output, not just text, which makes it directly useful for the target workflow.

---

## Slide 11: Benchmarking Strategy

**Two-level evaluation**

1. Substep benchmarking
2. System-level fusion benchmarking

**Benchmarks used**

- LibriSpeech for transcription
- ICDAR-style text sample for OCR
- MSR-VTT-style samples for visual captioning
- Curated production videos for fusion evaluation

**Metrics**

- WER
- Precision / Recall / F1
- ROUGE-L
- Keyword overlap

**What to say**
The evaluation was designed to test both the individual modules and the overall multimodal pipeline.

---

## Slide 12: Submodule Results

**Transcription**

- Average WER: 0.119

**OCR**

- Raw OCR F1: 0.312
- Proposed OCR pipeline F1: 0.632

**Vision captioning**

- Average ROUGE-L: 0.054
- Average keyword score: 0.461

**Takeaway**

- OCR improved significantly after cleanup
- Vision gives useful semantics but remains weaker than OCR in many cases

**What to say**
The submodule results show that OCR cleanup adds clear value, while visual captioning helps semantically but is not strong enough to dominate alone.

---

## Slide 13: Fusion Results

**Average keyword overlap**

- Transcript only: 0.048
- OCR only: 0.560
- Vision only: 0.167
- Fusion: 0.595

**Takeaways**

- OCR is the strongest standalone signal
- Vision can fail or hallucinate
- Fusion gives the best overall robustness

**What to say**
The fused system performs best overall because it combines complementary information and avoids relying on any single weak modality.

---

## Slide 14: Example Outputs

**Show 2-3 examples**

- Input clip / cropped output
- OCR / transcript / vision / fusion comparison
- Final generated reel with hook

**Suggested examples**

- Chemistry volcano
- Knight’s Tour
- One ambiguous case with user context

**What to say**
These examples show where OCR dominates, where OCR and vision combine, and where optional user context helps resolve ambiguity.

---

## Slide 15: Limitations

- Transcript quality drops with noisy or multilingual audio
- Sampled-frame vision is weaker than temporal video reasoning
- Heuristic scoring is rule-based, not learned
- OCR can still contain residual source noise
- Some difficult clips still require user context

**What to say**
The current system is effective, but not universal. The main limitations come from noisy real-world inputs and lightweight local models.

---

## Slide 16: Conclusion

- Developed a working local-first multimodal reel-generation pipeline
- Integrated cropping, ASR, OCR, vision, fusion, generation, and rendering
- Showed that multimodal fusion improves robustness over single-modality approaches
- Demonstrated practical feasibility on local consumer hardware

**Closing line**

The main contribution of this work is a coordinated, evidence-driven multimodal pipeline for automated social media reel preparation under practical local constraints.

---

## Slide 17: Future Work

- Stronger multilingual ASR
- Region-aware OCR
- Better local vision backends
- Larger benchmark set
- Richer human evaluation rubric
- Category-aware caption strategies
- Optional hybrid local-plus-cloud mode

**What to say**
Future work can improve both understanding quality and evaluation rigor without changing the modular structure of the system.

---

## Slide 18: Thank You

- Thank you
- Questions

---

## Short Backup Slide Ideas

### Backup 1: Tools Used

- OpenCV
- NumPy
- FFmpeg
- Whisper
- Tesseract OCR
- Transformers
- Ollama
- PIL / Pilmoji

### Backup 2: Source Scoring Logic

- Length score
- Diversity score
- Meaningful-word score
- Source bias
- Noise penalty
- Vision disagreement penalty

### Backup 3: Why OCR on Original Video and Vision on Cropped Video

- OCR on original video preserves source overlay text
- Vision on cropped video focuses on retained content region

### Backup 4: Why Local-First

- Lower recurring cost
- Better privacy
- Offline capability
- Easier experimentation and modular replacement
