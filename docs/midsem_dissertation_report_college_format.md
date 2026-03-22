# DESIGN AND IMPLEMENTATION OF AN AUTOMATED SOCIAL MEDIA CONTENT CREATION SYSTEM USING ADVANCED COMPUTER VISION AND NATURAL LANGUAGE PROCESSING TECHNIQUES

## BITS ZG628T: Dissertation

by

**Pagare Vijay Bhatu Sujata**  
**2024TM93171**

Dissertation work carried out at

**Publicis Sapient, Mumbai**

Submitted in partial fulfilment of **M.Tech. Software Engineering**  
degree programme

Under the Supervision of  
**Bhavika Gowniwaripalli**  
**Publicis Sapient, Hyderabad**

**BIRLA INSTITUTE OF TECHNOLOGY & SCIENCE**  
**PILANI (RAJASTHAN)**  
**March 2026**

---

# ABSTRACT
The growth of short-form social media platforms has created a strong practical need for systems that can automate repetitive reel preparation tasks. In common workflows, a source video often has to be reframed, stripped of source-specific branding, supplemented with a new hook, and paired with an updated caption and hashtag set before it becomes usable for reposting under a different page identity. Manual handling of these tasks is repetitive, time-consuming, and difficult to scale.

This dissertation presents a local-first automated social media content creation system that combines computer vision, optical character recognition, speech processing, and natural language generation. The system accepts a source video, detects the active content region, performs content-aware cropping and vertical formatting, extracts speech and on-screen text, interprets visual content, and generates a new hook, caption, and hashtags suitable for a branded reel workflow. The final output is a processed reel with updated overlay text and associated social media copy.

The implemented system is designed primarily around local and open-source components such as OpenCV, FFmpeg, Tesseract OCR, Whisper, transformer-based vision backends, and a locally served language model. A central design focus is multimodal evidence fusion. Since different videos expose useful semantic signal through different modalities, the system evaluates transcript, OCR, visual captions, and optional user guidance before constructing the final prompt for text generation.

The current outcome is an end-to-end working prototype that is practically usable on a consumer-grade machine. The work demonstrates the feasibility of a modular local-first pipeline while also identifying future improvement areas in multilingual robustness, confidence handling, and structured evaluation.

Signature of the Student ____________________  
Signature of the Supervisor ____________________

Name: Pagare Vijay Bhatu Sujata  
Name: Bhavika Gowniwaripalli

Date: __________  
Date: __________

Place: __________  
Place: __________

---

# Contents
1. INTRODUCTION ........................................................................................................ 5
2. SYSTEM ARCHITECTURE AND DESIGN ................................................................... 7
3. MODULES OVERVIEW ............................................................................................ 11
4. TECHNICAL & IMPLEMENTATION DETAILS ............................................................ 14
5. CURRENT OBSERVATIONS & PROGRESS ............................................................... 19
6. FUTURE PLAN ........................................................................................................ 22
7. ABBREVIATIONS & REFERENCES ......................................................................... 24

Figure 1: High-Level Automated Social Media Content Creation Pipeline ......................... 8  
Figure 2: Evidence Fusion View of the Implemented System .......................................... 10  

Table 1: Module-Level View of the System .................................................................. 12  
Table 2: Tools and Libraries Used .............................................................................. 13  
Table 3: Current Progress Status ............................................................................... 20  
Table 4: Proposed Evaluation Rubric .......................................................................... 21  

---

# 1. INTRODUCTION
Short-form video has become a dominant communication format across platforms such as Instagram Reels, YouTube Shorts, and similar ecosystems. In many practical content workflows, the task is not always creating a video from scratch, but preparing an existing source clip for reuse under a different page identity. Such a clip may contain unsuitable framing, source branding, non-essential borders, or mismatched textual overlays. It must therefore be reframed, repackaged, and supplemented with new social media text before publication.

This dissertation addresses that workflow through a modular automated system. The project is motivated by a practical need to reduce manual effort in reel preparation while preserving privacy and minimizing dependence on paid external cloud APIs. The system is therefore designed as a local-first pipeline that integrates multiple capabilities: active region detection, cropping, transcription, OCR, visual captioning, evidence fusion, caption generation, and final branded rendering.

The research problem may be stated as follows:

*How can a local, modular system combine computer vision and natural language processing techniques to automatically transform a source video into a platform-ready branded social media reel, along with relevant hook text, captions, and hashtags, while operating under cost and hardware constraints?*

The current objectives are:

1. Build a modular end-to-end reel preparation pipeline.
2. Detect the useful region of the source video and convert the video into a vertical reel format.
3. Extract multiple contextual signals from speech, on-screen text, and visuals.
4. Fuse these signals dynamically before text generation.
5. Produce one hook, one caption, and one hashtag set using a local language model.
6. Render a final branded reel suitable for reuse.
7. Evaluate the current system with a clear, viva-ready methodology.

The current scope includes region detection, cropping, transcription, OCR, vision captioning, evidence fusion, caption generation, and reel rendering. It does not yet include direct Instagram publishing, large-scale benchmarking against proprietary systems, or full legal/credit compliance automation.

---

# 2. SYSTEM ARCHITECTURE AND DESIGN

## 2.1 High-Level Pipeline
The implemented pipeline can be summarized as:

`Input Video -> Active Region Detection -> Cropping -> Audio Extraction -> Transcription -> OCR on Original Video -> Vision Caption on Cropped Video -> Evidence Fusion -> LLM Caption Generation -> Reel Rendering`

## Figure 1: High-Level Automated Social Media Content Creation Pipeline
Suggested diagram for final insertion:

`Input Video -> Region Detection -> Cropping / Formatting`

`Input Video -> Audio Extraction -> Transcript`

`Input Video -> OCR Extraction -> OCR Signals`

`Cropped Video -> Vision Caption`

`Transcript + OCR + Vision + Optional User Context -> Evidence Fusion -> Local LLM`

`Generated Hook + Branding Assets + Cropped Video -> Final Reel`

## 2.2 Design Rationale
The architecture is deliberately modular and explainable. Each module performs one focused task and produces an intermediate output that can be inspected independently.

The most important design rationale is that the system does **not** assume one modality is always primary. Instead:

1. transcript is used when spoken narration is meaningful,
2. OCR is used when source overlays carry the topic,
3. vision is used as supporting evidence for scene/action understanding,
4. optional user guidance can ground difficult edge cases.

This is important because reel-style source videos are highly heterogeneous. The system therefore performs evidence ranking rather than naive concatenation.

## 2.3 Separation of OCR Source and Vision Source
One key decision in the implemented design is that OCR and vision do not operate on the same representation of the video:

1. OCR runs on the **original source video** so that source topic overlays are preserved.
2. Vision captioning runs on the **cropped output video** so that visual understanding corresponds to the retained content.
3. This improves topic recovery while still grounding the final caption in the actual reel output.

## Figure 2: Evidence Fusion View of the Implemented System
Suggested diagram for final insertion:

`Transcript -> Quality Scoring`

`OCR Topic Text -> Quality Scoring`

`OCR Category Hints -> Quality Scoring`

`Vision Caption -> Quality Scoring`

`Optional User Context -> Quality Scoring`

`Rank Evidence -> Build Prompt -> Local LLM -> Hook / Caption / Hashtags`

---

# 3. MODULES OVERVIEW

## Table 1: Module-Level View of the System

| Sl. No. | Module | Main Responsibility | Technical Basis / How Output Is Achieved |
|---|---|---|---|
| 1 | Video Region Detection | Detect active visual region | Samples grayscale frames, computes temporal variance, thresholds active map, extracts largest contour, returns bounding rectangle |
| 2 | Video Cropping | Convert source video to 9:16 format | Uses crop/scale operations through FFmpeg/OpenCV |
| 3 | Audio Extraction | Extract audio stream | Uses FFmpeg to create mono 16 kHz WAV audio |
| 4 | Audio Transcription | Convert speech to text | Uses Whisper for ASR |
| 5 | OCR Extraction | Read on-screen text | Uses sampled frames, preprocessing, and Tesseract OCR |
| 6 | OCR Signal Structuring | Produce topic text and hints | Uses heuristic cleaning, deduplication, and source-noise filtering |
| 7 | Vision Caption Generation | Describe retained scene/action | Uses sampled-frame vision-language inference |
| 8 | Evidence Fusion | Rank transcript/OCR/vision | Uses heuristic source scoring and confidence ordering |
| 9 | Caption Generation | Generate hook/caption/hashtags | Uses ranked prompt context with a local instruct model |
| 10 | Reel Rendering | Produce branded output reel | Uses PNG overlay composition plus FFmpeg render |

## Table 2: Tools and Libraries Used

| Sl. No. | Tool / Library | Used For | Why Chosen |
|---|---|---|---|
| 1 | OpenCV | Frame access, grayscale, thresholding, contours | Lightweight and standard CV toolkit |
| 2 | NumPy | Variance computation | Efficient numerical array processing |
| 3 | FFmpeg | Audio extraction, crop, encode, render | Standard multimedia processing framework |
| 4 | Whisper | Speech transcription | Strong open-source ASR baseline |
| 5 | Tesseract OCR | On-screen text extraction | Mature local OCR engine |
| 6 | Transformers | Vision backend loading | Supports local VLM experimentation |
| 7 | Ollama | Local LLM serving | Simple local inference workflow |
| 8 | PIL / Pilmoji | Overlay graphics | Text and emoji rendering for branding overlays |

---

# 4. TECHNICAL & IMPLEMENTATION DETAILS

## 4.1 Video Region Detection
This is one of the key under-the-hood components for viva explanation. The current active-region detector is primarily a **temporal frame-variance method**.

The implemented logic is:

1. sample frames at a fixed rate,
2. convert each sampled frame to grayscale,
3. stack the sampled frames,
4. compute pixel-wise variance across time,
5. normalize the variance map,
6. threshold the map into a binary active-region mask,
7. find contours in the thresholded mask,
8. select the largest contour,
9. return its bounding rectangle.

So the current basis of active-region detection is:
- frame variance,
- thresholding,
- contour extraction,
- bounding-box selection.

This is not deep saliency prediction or optical-flow tracking. It is a lightweight motion/activity heuristic, chosen because it is computationally cheap, explainable, and effective enough for the current prototype.

## 4.2 Cropping and Output Preparation
After region detection, the system crops and resizes the video into vertical reel format. FFmpeg is used because it is stable and efficient for crop, scale, pad, and encode operations.

## 4.3 Audio Extraction and Transcription
Audio is extracted as mono PCM WAV using FFmpeg and then passed to Whisper. Whisper is a transformer-based automatic speech recognition model. In this project it is used as one semantic clue source, not as the sole representation of the video.

## 4.4 OCR Extraction and Cleaning
OCR is run on sampled frames from the original video because source overlays often contain the best topic clue. The OCR stage applies:

1. grayscale conversion,
2. resizing,
3. denoising blur,
4. Otsu thresholding,
5. Tesseract OCR,
6. heuristic cleaning and signal structuring.

The OCR output is then split into:

1. `topic_text`
2. `category_hints`
3. `branding_noise`

This improves explainability and keeps the prompt cleaner than a raw OCR dump.

## 4.5 Vision Caption Generation
The current system does not use a true temporal video-language model. Instead, it performs sampled-frame visual understanding:

1. sample candidate frames,
2. select visually useful candidates,
3. run image-captioning / VLM inference,
4. treat the result as supporting evidence.

This is a deliberate local-hardware compromise. It is cheaper than full video modeling but less robust for subtle action understanding.

## 4.6 Evidence Fusion
Transcript, OCR, vision, and optional user guidance are treated as candidate evidence sources. Each source is scored using heuristics such as:

1. content amount,
2. lexical diversity,
3. meaningful-word count,
4. overlap with other evidence,
5. source-specific noise penalties.

The strongest source is labeled **Primary evidence** and the others are treated as **Supporting evidence** or **Weak evidence** before prompt construction.

## 4.7 Low-Confidence Handling
The current implementation also includes a low-confidence path. If the available evidence is weak, contradictory, or noisy, the system shifts toward safer factual description rather than confident but unsupported explanation. This is an important reliability feature for ambiguous videos.

## 4.8 Local LLM Text Generation
The caption generator uses a locally served instruct model via Ollama. It constructs a structured prompt from ranked evidence, asks for one final hook-caption-hashtag set, validates outputs, and uses fallback handling when generations are weak or incomplete.

## 4.9 Reel Rendering
The final rendering stage combines:

1. cropped video,
2. generated hook overlay,
3. target branding assets,
4. localized watermark masking where needed,
5. FFmpeg-based final video render.

---

# 5. CURRENT OBSERVATIONS & PROGRESS

## Table 3: Current Progress Status

| Sl. No. | Area | Status | Remarks |
|---|---|---|---|
| 1 | Problem framing and scope | COMPLETED | Research problem defined |
| 2 | Pipeline architecture | COMPLETED | Modular design implemented |
| 3 | Region detection | COMPLETED | Functional and integrated |
| 4 | Cropping and formatting | COMPLETED | Functional |
| 5 | Audio extraction and transcription | COMPLETED | Functional |
| 6 | OCR extraction and cleaning | COMPLETED | Functional |
| 7 | Vision caption generation | COMPLETED | Functional |
| 8 | Evidence fusion and LLM generation | COMPLETED | Functional |
| 9 | Reel rendering | COMPLETED | Functional |
| 10 | Evaluation framework | IN PROGRESS | Being formalized |

## 5.1 Current Observations
The following observations have emerged from current testing:

1. OCR is often the strongest topic signal in repost-style educational clips.
2. Transcript quality varies widely depending on audio quality and language conditions.
3. Vision backends are useful but still prone to hallucination on subtle scenes.
4. Dynamic evidence fusion is clearly more effective than trusting one modality blindly.
5. Optional user context is highly useful for ambiguous or low-signal clips.

## Table 4: Proposed Evaluation Rubric

| Criterion | Evaluation Type | Rationale |
|---|---|---|
| Topic correctness | Human qualitative rating | Checks whether the system understood what the video is about |
| Hook relevance | Human qualitative rating | Checks whether the hook matches the content and is publishable |
| Caption factuality | Human qualitative rating | Ensures the generated caption does not fake explanations |
| Hashtag relevance | Human qualitative rating | Checks topical usefulness of hashtags |
| Publishability | Human qualitative rating | Measures whether the full output is acceptable for posting |
| Runtime | System metric | Measures practicality of the pipeline |
| Transcript usefulness | System observation | Indicates contribution of ASR |
| OCR usefulness | System observation | Indicates contribution of OCR |
| Vision usefulness | System observation | Indicates contribution of VLM |

The viva-ready answer for evaluation is therefore:

**Primary output quality evaluation will be human-centered using a structured rubric. Secondary evaluation will include runtime and per-modality usefulness observations.**

This is more defensible than claiming the system can already judge caption quality automatically with a single metric.

---

# 6. FUTURE PLAN

The next planned steps are:

1. expand the evaluation set across more video categories,
2. improve multilingual robustness,
3. strengthen OCR cleanup for difficult repost handles,
4. refine low-confidence routing for ambiguous cases,
5. improve overlay design and timed hook display,
6. add tests for important helper functions and rendering logic,
7. complete final dissertation refinement with figures, screenshots, and analysis.

---

# 7. ABBREVIATIONS & REFERENCES

## 7.1 Abbreviations

| Abbreviation | Full Form |
|---|---|
| AI | Artificial Intelligence |
| ASR | Automatic Speech Recognition |
| CV | Computer Vision |
| FFmpeg | Fast Forward Moving Picture Experts Group Multimedia Framework |
| LLM | Large Language Model |
| NLP | Natural Language Processing |
| OCR | Optical Character Recognition |
| RAM | Random Access Memory |
| UI | User Interface |
| VLM | Vision Language Model |
| WILP | Work Integrated Learning Programmes |

## 7.2 References
1. Vaswani, A., et al. *Attention Is All You Need*. NeurIPS, 2017.
2. Radford, A., et al. *Robust Speech Recognition via Large-Scale Weak Supervision*. ICML, 2023.
3. FFmpeg Developers. *FFmpeg Documentation*. https://ffmpeg.org
4. Tesseract OCR Documentation. https://tesseract-ocr.github.io/
5. OpenCV Documentation. https://opencv.org/
6. Whisper Documentation / OpenAI Whisper repository.
7. Hugging Face Transformers Documentation.
