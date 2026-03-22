# Design and Implementation of an Automated Social Media Content Creation System Using Advanced Computer Vision and Natural Language Processing Techniques

## Mid-Sem Dissertation Report Draft

**Student Name:** Pagare Vijay Bhatu Sujata  
**BITS ID:** 2024TM93171  
**Programme:** M.Tech. Software Engineering  
**Course:** SEZG628T Dissertation / Project Work  
**Organization:** Publicis Sapient, Mumbai  

## Abstract
This dissertation presents a local-first system for converting source videos into platform-ready social media reels. The implemented pipeline detects the active content region, crops the video into a vertical format, extracts transcript and on-screen text, derives a lightweight visual description, and generates a new hook, caption, and hashtags. The final reel is rendered with updated branding and overlay text.

The central challenge addressed by this work is that useful semantic signal is unevenly distributed across videos. In some clips, speech is informative; in others, OCR from source overlays is more useful; in still others, visual evidence contributes the primary clue. The system therefore does not assume one dominant modality. Instead, it performs evidence fusion over transcript, OCR, visual captioning, and optional user guidance before constructing the final prompt for the local language model.

The current outcome is a working modular prototype based primarily on local and open-source components such as OpenCV, FFmpeg, Tesseract OCR, Whisper, transformer-based vision models, and a locally served LLM. Mid-semester observations indicate that the architecture is practically feasible on constrained consumer hardware, while also revealing clear tradeoffs in quality, latency, and robustness across video categories. The work establishes a solid foundation for final-semester refinement, structured evaluation, and deeper optimization.

## 1. Introduction
Short-form video has become one of the most important media formats for creators, agencies, educators, and branded content teams. However, in many practical workflows the task is not always creating content from scratch. It is often repurposing an existing source video into a new branded reel that fits a different page identity, visual style, and captioning strategy.

This preparation process is repetitive and multi-stage. A sourced video may contain horizontal framing, source branding, non-essential borders, unsuitable overlays, weak audio, or topic text embedded directly in the source post. To make that video reusable, the workflow usually requires reframing, transcript extraction, OCR, scene understanding, hook writing, caption generation, hashtag generation, and final branded rendering. These tasks are time-consuming when handled manually and difficult to scale consistently across multiple videos.

The present project addresses this workflow through a modular local AI pipeline. The system accepts a source video and attempts to produce a branded, vertical, reel-style output along with one hook, one caption, and one hashtag set. Unlike a simple transcript summarizer, the system combines multiple weak signals from audio, on-screen text, and visuals before making generation decisions.

### 1.1 Problem Focus
The dissertation addresses the following practical research question:

*How can a local, modular system combine computer vision and natural language processing techniques to automatically transform a source video into a platform-ready branded social media reel, along with relevant hook text, captions, and hashtags, while operating under hardware and cost constraints?*

### 1.2 Motivation
The motivation for this work is both practical and academic:

1. Manual reel preparation is repetitive and does not scale well.
2. Source videos are rarely directly reusable under a different page identity.
3. Existing capabilities such as OCR, speech recognition, cropping, and caption generation are available, but they are fragmented across tools.
4. A local-first design reduces recurring API cost, improves privacy, and provides a stronger engineering understanding of the full pipeline.
5. Multimodal social media automation is a realistic software engineering problem where orchestration matters as much as model choice.

### 1.3 Objectives
The current objectives of the project are:

1. Build a modular end-to-end reel preparation pipeline.
2. Detect the useful video region and convert content to a vertical reel format.
3. Extract transcript, OCR, and visual scene clues from the source video.
4. Fuse those signals dynamically instead of trusting one modality blindly.
5. Generate one best hook, caption, and hashtag set using a local language model.
6. Render the final processed reel with updated branding.
7. Evaluate the system with a clear and defensible methodology.

### 1.4 Scope
The current scope includes:

1. Active region detection and reframing
2. Cropping and 9:16 output generation
3. Audio extraction and Whisper-based transcription
4. OCR extraction and OCR signal cleaning
5. Lightweight visual caption generation
6. Evidence fusion for caption generation
7. Reel rendering with updated branding

The current scope does **not** include:

1. Direct publishing to Instagram or other platforms
2. Commercial-scale benchmarking against hosted proprietary systems
3. Advanced UI/product features beyond command-line execution
4. Full legal/credit compliance automation
5. Perfect automation for every ambiguous video category

## 2. System Architecture and Design

### 2.1 High-Level Pipeline
The implemented pipeline can be summarized as:

`Input Video -> Active Region Detection -> Cropping -> Audio Extraction -> Transcription -> OCR on Original Video -> Vision Caption on Cropped Video -> Evidence Fusion -> LLM Caption Generation -> Reel Rendering`

### 2.2 Architectural Rationale
The design is intentionally modular. Each stage has a narrow responsibility and produces an intermediate output that can be inspected independently. This is useful for debugging, experimentation, and viva discussion because the system is explainable module by module.

The most important design rationale is that the project treats transcript, OCR, and vision as **partial observers** of the same video rather than assuming that one source is always sufficient. This directly reflects practical testing:

1. In speech-heavy clips, transcript can be the strongest signal.
2. In repost-style educational reels, OCR from on-screen topic text can be the strongest signal.
3. In process-heavy or silent clips, visual description can contribute the key action clue.
4. In low-signal cases, optional user context can act as a grounding signal.

### 2.3 Why OCR Uses Original Video and Vision Uses Cropped Video
This was a deliberate design choice.

1. OCR runs on the **original source video** because source overlays often contain the topic clue that may be cropped out later.
2. Vision captioning runs on the **cropped video** because the final reel should describe the retained visual content, not the discarded frame margins.
3. This split improves topic recovery while keeping the final caption grounded in the actual output frame.

### 2.4 Current Design Principles
The implemented system follows these principles:

1. Local-first execution wherever practical
2. Modularity and replaceable backends
3. Lightweight heuristics before expensive model calls
4. Evidence ranking instead of naive concatenation
5. Conservative fallback behavior for low-confidence cases

## 3. Modules Overview

### 3.1 Module-Level View

| Module | Main Responsibility | Technical Basis / Under-the-Hood Idea | Why It Exists |
|---|---|---|---|
| `video_region_detection` | Detect active region in source video | Samples grayscale frames, computes per-pixel variance across time, thresholds the variance map, finds contours, returns the largest bounding box | Avoids naive center crop and tries to keep the visually active content |
| `video_cropping` | Crop and resize to target aspect ratio | Uses FFmpeg/OpenCV-based crop and scale operations | Produces vertical output suitable for reels |
| `text_audio_transcription` | Extract audio and transcribe speech | FFmpeg extracts mono PCM audio; Whisper performs ASR | Provides spoken semantic context when narration is useful |
| `text_ocr_extraction` | Extract and clean on-screen text | Frame sampling, grayscale/threshold preprocessing, Tesseract OCR, cleaning heuristics | Recovers source topic overlays and category clues |
| `text_vision_caption` | Describe retained visual content | Sampled-frame image captioning using pluggable vision backends | Supports silent or process-heavy clips |
| `caption_generation` | Fuse evidence and generate text | Heuristic scoring + ranked prompt construction + local LLM generation | Produces final hook, caption, and hashtags |
| `video_edits_overlay` | Overlay branding and render final reel | PIL/Pilmoji PNG overlay generation + FFmpeg compositing | Produces final branded video asset |
| `utilities` | Shared runtime helpers | Progress wrappers, preflight helpers, timing utilities | Keeps orchestration cleaner and more maintainable |

### 3.2 Tools and Libraries Used

| Tool / Library | Used For | Why Chosen |
|---|---|---|
| `OpenCV` | Frame reading, grayscale conversion, thresholding, contour extraction | Fast, standard CV library with reliable low-level image/video operations |
| `NumPy` | Variance map computation in region detection | Efficient array-level numeric operations |
| `FFmpeg` | Audio extraction, cropping, scaling, final render | Industry-standard multimedia processing tool |
| `Whisper` | Speech-to-text transcription | Strong open-source ASR baseline with multilingual support |
| `Tesseract OCR` | On-screen text extraction | Mature local OCR engine with easy integration |
| `Transformers` | Vision backend loading and inference | Enables experimenting with local vision-language models |
| `Ollama` | Local LLM inference for hook/caption generation | Simple local deployment for instruct models |
| `PIL / Pilmoji` | Overlay image generation | Easy text, emoji, and branding overlay composition |
| `Rich` | CLI presentation and debugging | Useful for readable debugging panels during development |

## 4. Technical & Implementation Details

### 4.1 Active Region Detection: What It Actually Does
This was one of the viva questions raised earlier, so it is important to explain clearly.

The current active-region detector is primarily **frame-variance based**, not deep saliency detection and not optical flow. Conceptually, it works as follows:

1. Sample frames from the input video at a fixed interval.
2. Convert sampled frames to grayscale.
3. Stack those frames and compute the variance of each pixel location over time.
4. A region with higher temporal variance indicates more change, motion, or activity.
5. Normalize the resulting variance map and threshold it into a binary mask.
6. Extract contours from the thresholded mask.
7. Select the largest contour and return its bounding rectangle as the active region.

So the basis of region detection in the current prototype is:
- temporal pixel variance across sampled frames
- binary thresholding of the variance map
- contour extraction
- largest active contour bounding box

This is a lightweight motion/activity heuristic. It is easy to explain, computationally cheap, and good enough for the current prototype, although it is not equivalent to full saliency modeling or learned video retargeting.

### 4.2 Video Cropping and Formatting
Once the active region is identified, the system crops the source video and converts it into a reel-style format. FFmpeg is used because it is robust for:

1. cropping
2. scaling
3. aspect-ratio normalization
4. final encoding

This step produces the video representation used later in visual captioning and final rendering.

### 4.3 Audio Extraction and Transcription
Audio is extracted using FFmpeg into a mono 16 kHz WAV stream. The extracted audio is then passed to Whisper. Under the hood, Whisper is a transformer-based speech recognition system trained on large-scale weakly supervised audio-text pairs. In practical terms for this project, it converts the waveform into text that can be used as one semantic signal among several.

The implementation also includes model unloading after transcription to reduce memory retention on 8 GB machines.

### 4.4 OCR Extraction and Cleaning
OCR is performed on sampled frames of the **original** video.

Under the hood, the OCR stage does:

1. frame sampling from the original video
2. grayscale conversion
3. resizing for clearer character boundaries
4. Gaussian blur for mild denoising
5. Otsu thresholding for binarization
6. Tesseract OCR on the processed frame

The raw OCR text is then cleaned using heuristics to reduce:

1. repeated source headers
2. handles / credits
3. duplicated title fragments
4. low-quality OCR garbage

Instead of flattening OCR into one opaque string, the system structures it into:

1. `topic_text`
2. `category_hints`
3. `branding_noise`

This makes OCR easier to discuss, debug, and use in evidence fusion.

### 4.5 Vision Caption Generation
The vision module does not process full video temporally as a true video model. Instead, it performs **sampled-frame image understanding**:

1. candidate frames are sampled from the cropped video
2. frame quality heuristics select useful candidates
3. one or a few key frames are captioned
4. OCR hints may optionally guide the visual prompt

This is an engineering compromise. It is cheaper than running a true video-language model and more practical on local hardware, but it does not model motion over time directly.

### 4.6 Evidence Fusion Strategy
The caption-generation stage does not blindly merge all inputs. It first scores each source by simple heuristics such as:

1. amount of usable text
2. lexical diversity
3. number of meaningful words
4. source-specific reliability bias
5. overlap with other evidence

The sources are then ranked into:

1. Primary evidence
2. Supporting evidence
3. Weak evidence

This structure is passed into the language model prompt so that stronger sources guide the output more heavily.

### 4.7 Low-Confidence Handling
One important design refinement in the current system is the introduction of a low-confidence path. When the fused evidence is weak, contradictory, or noisy, the prompt is shifted toward a more conservative style. The goal is to produce safer, more factual captions rather than overconfident but wrong “AI slop.” This is especially important for ambiguous process videos and clips where transcript, OCR, and vision all provide partial clues.

### 4.8 Local LLM-Based Hook, Caption, and Hashtag Generation
The local LLM receives a ranked prompt context and is asked to generate:

1. one hook
2. one caption
3. one hashtag set

The system performs light parsing, validation, and scoring on generated outputs. Incomplete or malformed outputs are salvaged or replaced with safer fallbacks. This is necessary because small local instruct models are useful, but not perfectly reliable.

### 4.9 Reel Rendering
The rendering stage creates the final branded reel by combining:

1. the cropped video
2. generated hook overlay
3. target logo / handle
4. optional watermark masking / localized blur

This stage currently uses PIL/Pilmoji for the overlay PNG and FFmpeg for final compositing and encoding.

## 5. Current Observations & Progress

### 5.1 Current Progress

| Area | Status | Remarks |
|---|---|---|
| Problem framing and scope | Completed | Research direction and boundaries established |
| End-to-end modular pipeline | Completed | Core architecture implemented |
| Active region detection | Completed | Functional variance-based method integrated |
| Cropping and formatting | Completed | Vertical reel output functional |
| Audio extraction and transcription | Completed | Whisper-based pipeline working |
| OCR extraction and OCR signal structuring | Completed | Topic text and hints integrated |
| Vision caption generation | Completed | Multiple backends tested |
| Evidence fusion and caption generation | Completed | Ranking-based strategy implemented |
| Reel rendering | Completed | Overlay-based branded output working |
| Structured evaluation | In progress | Evaluation table and observations prepared |
| Automated confidence / fallback refinement | In progress | Conservative handling introduced |

### 5.2 Current Technical Observations
The most important mid-semester observations are:

1. OCR is often the strongest topic signal in repost-style educational reels.
2. Transcript quality varies significantly with source audio quality and language conditions.
3. Lightweight local vision models can be useful, but they also hallucinate on ambiguous clips.
4. Evidence fusion is more reliable than trusting any one modality.
5. Optional user context can strongly improve difficult edge cases.

### 5.3 How Output Quality Will Be Evaluated
This question needs a clear answer for viva. The current evaluation stance is:

**Primary evaluation will be human-centered qualitative evaluation using a structured rubric.**  
This is more defensible than pretending that output quality can be fully judged by one automatic metric.

For each test video, the following will be rated:

1. topic correctness
2. hook relevance
3. caption factuality
4. hashtag relevance
5. overall publishability

In addition, the following **secondary system metrics** will be recorded:

1. end-to-end runtime
2. usefulness of transcript
3. usefulness of OCR
4. usefulness of vision
5. whether user context was needed

So the evaluation approach is:
- **human rubric for content quality**
- **system/runtime observations for technical performance**

This is a clear and defensible answer for viva.

## 6. Future Plan
The remaining work after mid-semester will focus on refinement rather than redesign.

### 6.1 Planned Technical Improvements

1. Improve multilingual transcript handling
2. Strengthen OCR cleanup for difficult repost handles
3. Improve low-confidence routing for ambiguous videos
4. Refine visual overlays and timed hook display
5. Add test cases for important helper functions and rendering logic

### 6.2 Planned Evaluation Work

1. Expand the current video evaluation set
2. Record structured qualitative scores
3. Compare behavior across categories such as science, news, DIY, medical, and puzzle clips
4. Include more screenshots, output samples, and analysis in the final report

## 7. Abbreviations & References

### 7.1 Abbreviations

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

### 7.2 References
1. Vaswani, A., et al. *Attention Is All You Need*. NeurIPS, 2017.
2. Radford, A., et al. *Robust Speech Recognition via Large-Scale Weak Supervision*. ICML, 2023.
3. FFmpeg Developers. *FFmpeg Documentation*. https://ffmpeg.org
4. Tesseract OCR Documentation. https://tesseract-ocr.github.io/
5. OpenCV Documentation. https://opencv.org/
6. Whisper Documentation / OpenAI Whisper repository.
7. Hugging Face Transformers Documentation.
