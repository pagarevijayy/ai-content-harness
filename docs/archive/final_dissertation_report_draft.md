# Design and Implementation of an Automated Social Media Content Creation System using Advanced Computer Vision and Natural Language Processing Techniques

**BITS SEZG628T: Dissertation**  
**Student:** Pagare Vijay Bhatu Sujata  
**BITS ID:** 2024TM93171  
**Programme:** M.Tech. Software Engineering  
**Organization:** Publicis Sapient, Mumbai  
**Supervisor:** Bhavika Gowniwaripalli, Publicis Sapient, Hyderabad  
**Date:** May 2026

---

## Abstract
The rapid growth of social media platforms has created a strong demand for tools that can automate repetitive short-form video preparation tasks. In practical content workflows, a source video often needs active-region detection, reframing into a vertical aspect ratio, transcription, OCR extraction, visual understanding, caption generation, hashtag generation, and final branded rendering before it becomes reusable for reposting. Performing these tasks manually is time-consuming, difficult to scale, and often inconsistent.

This dissertation presents a local-first automated social media content creation system that combines computer vision, optical character recognition, speech processing, and natural language generation to transform source videos into platform-ready reels. The system accepts a raw or sourced video, detects the active content region, performs content-aware cropping and resizing, extracts contextual signals from speech and on-screen text, interprets retained visual content, and generates a new hook, caption, and hashtags aligned to a target branding workflow. The final output is rendered as a branded reel with updated overlays.

A core challenge addressed by this work is that useful semantic signal is not uniformly distributed across modalities. In some clips transcript is informative, while in others OCR from source overlays or visual evidence becomes more important. To handle this, the proposed system introduces an evidence-fusion strategy that scores and ranks transcript, OCR, vision, and optional user guidance before prompt construction for the local language model.

The outcome of the current work is a demonstrable end-to-end prototype supported by a modular software architecture. Benchmarking on substeps and curated real-world videos shows that OCR and multimodal fusion contribute strongly to downstream understanding, while the local-first design remains feasible on constrained consumer hardware. The project establishes a working foundation for further refinement toward robust, privacy-preserving, and scalable social media content automation.

---

# 1. Introduction and the Current System

## 1.1 Background and Motivation
Short-form video has become one of the most important publishing formats across social platforms such as Instagram Reels and YouTube Shorts. In many practical workflows, however, the task is not always creating content from scratch. It is often repurposing an existing source video into a new branded asset that fits another page identity, visual style, and captioning strategy.

This process is repetitive and multi-stage. A source video may contain horizontal framing, source branding, non-essential borders, weak audio, or topic text embedded directly in the source post. To make it reusable, the workflow usually requires reframing, transcript extraction, OCR, scene understanding, hook writing, caption generation, hashtag generation, and final branded rendering. These tasks are time-consuming when handled manually and difficult to scale consistently across multiple videos.

The present project addresses this workflow through a modular local AI pipeline. The system accepts a source video and attempts to produce a branded, vertical, reel-style output along with one hook, one caption, and one hashtag set. Unlike a simple transcript summarizer, the system combines multiple weak signals from audio, on-screen text, and visuals before making generation decisions.

## 1.2 Problem Statement
The dissertation addresses the following practical research question:

**How can a local, modular system combine computer vision and natural language processing techniques to automatically transform a source video into a platform-ready branded social media reel, along with relevant hook text, captions, and hashtags, while operating under cost and hardware constraints?**

## 1.3 Objectives
The current objectives of the project are:

1. Build a modular end-to-end reel preparation pipeline.
2. Detect the useful video region and convert content to a vertical reel format.
3. Extract transcript, OCR, and visual scene clues from the source video.
4. Fuse those signals dynamically instead of trusting one modality blindly.
5. Generate one best hook, caption, and hashtag set using a local language model.
6. Render the final processed reel with updated branding.
7. Evaluate the system using a clear and defensible methodology.

## 1.4 Scope
The current scope includes active region detection, cropping, transcription, OCR, vision captioning, evidence fusion, caption generation, and reel rendering. It does not yet include direct Instagram publishing, large-scale benchmarking against commercial proprietary systems, or full legal/credit compliance automation.

## 1.5 Overview of the Current System
The implemented system can be viewed as four cooperating layers:

1. **Input and preprocessing layer**: accepts the source video and prepares derived assets such as cropped video and extracted audio.
2. **Multimodal understanding layer**: extracts transcript, OCR signals, and visual captions. Each output is treated as partial evidence rather than complete understanding.
3. **Fusion and generation layer**: evaluates available signals, identifies the strongest evidence, constructs a ranked prompt context, and generates one final hook-caption-hashtag set.
4. **Rendering and output layer**: applies the selected hook and target branding to the processed video and returns the final reel along with associated caption text.

The high-level pipeline is:

**Input Video → Active Region Detection → Cropping → Audio Extraction → Transcription → OCR on Original Video → Vision Caption on Cropped Video + OCR signals → Evidence Fusion (with optional user context) → LLM Caption Generation → Reel Rendering**

This architecture is deliberately modular and explainable. It does not assume that one modality is always primary. Instead:

- transcript is used when spoken narration is meaningful,
- OCR is used when source overlays carry the topic,
- vision is used as supporting evidence for scene or action understanding,
- optional user guidance can ground difficult edge cases.

This is important because reel-style source videos are highly heterogeneous. The system therefore performs evidence ranking rather than naive concatenation.

---

# 2. Literature Review and Survey

## 2.1 Computer Vision for Video Reframing
Video reframing and retargeting are important in converting source material into formats suitable for social media platforms. Learned approaches have explored saliency-aware video retargeting and reinforcement-learning-based reframing for social media use cases [5]. In contrast, the present work uses a lightweight frame-variance-based heuristic because the goal is a local, explainable prototype that can run on consumer hardware.

## 2.2 Speech Recognition for Semantic Context
Modern speech recognition systems such as Whisper have demonstrated robust performance on large-scale weakly supervised speech data [2]. In the current project, ASR is not treated as the sole representation of meaning, but as one semantic signal among several. This is necessary because many short-form videos contain weak narration, background music, or recycled speech.

## 2.3 OCR in Video Understanding Pipelines
OCR is especially important in repost-style educational and explainer videos because topic-setting overlays often carry the strongest semantic clue. Tesseract remains a widely used local OCR engine, especially when privacy and offline execution are important [7]. However, raw OCR text is often noisy, requiring additional semantic cleanup and structuring before downstream use.

## 2.4 Vision-Language Models
Transformer-based vision-language pipelines have made it practical to perform image captioning and multimodal inference using shared text and visual representations [10]. However, lightweight local VLMs still suffer from hallucination and weak temporal reasoning. Therefore, in the proposed system, vision captioning is treated as one supporting signal rather than complete video understanding.

## 2.5 Local Language Models and Instruction Following
Large language models based on the transformer architecture [1] have enabled powerful text generation. In particular, instruct-style models are suitable for structured tasks such as generating one hook, one caption, and one hashtag set from ranked multimodal evidence. The present system uses a locally served instruct model through Ollama to reduce dependence on external APIs.

## 2.6 Related Design Direction
The project is best positioned as an applied systems contribution rather than a new foundation model. Its novelty lies in local-first orchestration, modality-aware evidence fusion, confidence handling, and practical evaluation across heterogeneous reel-style videos. In this sense, the project sits at the intersection of software engineering, multimodal AI integration, and content automation.

---

# 3. Methodology, Flow Diagrams and Design Elements

## 3.1 Architectural Principles
The implemented system follows the following design principles:

1. Local-first execution wherever practical
2. Modularity and replaceable backends
3. Lightweight heuristics before expensive model calls
4. Evidence ranking instead of naive concatenation
5. Conservative fallback behavior for low-confidence cases

## 3.2 Design Rationale: OCR on Original Video, Vision on Cropped Video
One of the most important design decisions is that OCR and vision do not operate on the same representation of the video.

1. OCR runs on the **original source video** because source overlays often contain the strongest topic clue.
2. Vision captioning runs on the **cropped video** because the visual understanding should correspond to the retained content in the final reel.
3. This split improves topic recovery while still grounding the final caption in the actual output frame.

## 3.3 Module-Level View

| SN | Module | Main Responsibility | Technical Basis / How Output Is Achieved |
|---|---|---|---|
| 1 | Video Region Detection | Detect active visual region | Samples grayscale frames, computes temporal variance, thresholds active map, extracts largest contour, returns bounding rectangle |
| 2 | Video Cropping | Convert source video to 9:16 format | Uses crop/scale operations through FFmpeg |
| 3 | Audio Extraction | Extract audio stream | Uses FFmpeg to create mono 16 kHz WAV audio |
| 4 | Audio Transcription | Convert speech to text | Uses Whisper for ASR |
| 5 | OCR Extraction | Read on-screen text | Uses sampled frames, preprocessing, and Tesseract OCR |
| 6 | OCR Signal Structuring | Produce topic text and hints | Uses heuristic cleaning, deduplication, and source-noise filtering |
| 7 | Vision Caption Generation | Describe retained scene/action | Uses sampled-frame vision-language inference along with OCR signals |
| 8 | Evidence Fusion | Rank transcript/OCR/vision | Uses heuristic source scoring and confidence ordering |
| 9 | Caption Generation | Generate hook/caption/hashtags | Uses ranked prompt context with a local instruct model |
| 10 | Reel Rendering | Produce branded output reel | Uses PNG overlay composition plus FFmpeg render |

## 3.4 Tools and Libraries Used

| SN | Tool / Library | Used For | Why Chosen |
|---|---|---|---|
| 1 | OpenCV | Frame access, grayscale, thresholding, contours | Lightweight and standard CV toolkit |
| 2 | NumPy | Variance computation | Efficient numerical array processing |
| 3 | FFmpeg | Audio extraction, crop, encode, render | Standard multimedia processing framework |
| 4 | Whisper | Speech transcription | Strong open-source ASR baseline |
| 5 | Tesseract OCR | On-screen text extraction | Mature local OCR engine |
| 6 | Transformers | Vision backend loading | Supports local VLM experimentation |
| 7 | Ollama | Local LLM serving | Simple local inference workflow |
| 8 | PIL / Pilmoji | Overlay graphics | Text and emoji rendering for branding overlays |

## 3.5 Technical Details of Core Modules

### 3.5.1 Video Region Detection
The current active-region detector is primarily a temporal frame-variance method. Conceptually, it works as follows:

1. Sample frames from the input video at a fixed interval.
2. Convert sampled frames to grayscale.
3. Stack those frames and compute the variance of each pixel location over time.
4. A region with higher temporal variance indicates more change, motion, or activity.
5. Normalize the resulting variance map and threshold it into a binary mask.
6. Extract contours from the thresholded mask.
7. Select the largest contour and return its bounding rectangle as the active region.

Thus, the current region detector is based on:

- temporal pixel variance across sampled frames,
- binary thresholding of the variance map,
- contour extraction,
- largest active contour bounding box.

This is a lightweight motion/activity heuristic. It is computationally cheap, explainable, and effective enough for the current prototype, although it is not equivalent to full saliency modeling or learned video retargeting.

### 3.5.2 OCR Extraction, Cleanup and Signal Structuring
OCR is performed on sampled frames from the original source video because source overlays often contain the strongest topic clue. Before OCR, each selected frame is preprocessed using grayscale conversion, resizing, mild denoising through Gaussian blur, and Otsu thresholding. This improves character contrast and helps Tesseract read compressed or low-contrast video text more reliably.

The raw OCR output is not passed directly to the caption generator because source videos often contain repeated titles, repost handles, credits, short noisy fragments, and duplicated text across frames. The OCR cleanup stage therefore applies lightweight heuristic filtering. It removes obvious handles and source-credit patterns, filters low-information fragments, collapses repeated phrases, and uses string-similarity checks to avoid keeping multiple near-identical versions of the same text.

The cleaned OCR output is structured into three signals:

1. `topic_text`: the main topic-bearing text extracted from the video.
2. `category_hints`: short category clues such as science, news, technology, physics, or health.
3. `branding_noise`: source handles, credits, or platform-related noise when detected.

This structuring makes OCR more explainable than a raw text dump and helps the evidence-fusion stage decide whether OCR should dominate, support, or be ignored.

### 3.5.3 Vision Caption Generation
The current system does not use a full temporal video-language model. Instead, it performs sampled-frame visual understanding, which is more practical for local hardware. Candidate frames are selected from multiple anchor points in the cropped video. Each frame is scored using simple visual quality heuristics:

```text
FrameScore =
    0.6 × Sharpness
  + 120 × EdgeDensity
  + 80 × BrightnessVariation
  + 60 × CenterBrightnessVariation
```

Here, sharpness is estimated using variance of the Laplacian, edge density is computed using Canny edge detection, and brightness variation is used as a lightweight contrast measure. The highest-ranked frame is passed to the vision backend for captioning. The frame is resized before inference to reduce memory usage.

OCR hints may also be supplied to the vision prompt. This is useful because small local vision-language models can misinterpret subtle scenes. OCR guidance helps anchor the visual caption when source overlays contain a reliable topic clue. The resulting visual caption is treated as one evidence source, not as the absolute truth.

### 3.5.4 Evidence Fusion and Input Source Scoring
Transcript, OCR, vision caption, and optional user guidance are treated as candidate evidence sources. The system does not concatenate them blindly. Each source is cleaned, compressed, scored, and ranked before prompt construction.

The source-quality score can be summarized as:

```text
SourceScore =
    LengthScore
  + DiversityScore
  + LongWordScore
  + MeaningfulWordScore
  + SourceBias
  - NoisePenalty
  - ShortTextPenalty
```

The score rewards sources that contain enough usable text, diverse vocabulary, longer content-bearing words, and meaningful non-stopword terms. It penalizes very short text and filler/noisy terms. A small source-specific bias is added because practical testing showed that OCR and user context are often strong topic signals in repost-style videos.

Current source biases are:

| Source | Bias | Reason |
|---|---:|---|
| Transcript | 0 | Reels often contain filler music, songs, or low-information speech |
| OCR | +2 | Repost-style clips often carry the strongest topic clue in on-screen text |
| Vision | +1 | Lightweight local VLMs are useful but prone to hallucination |
| User context | +2 | User guidance is intentional human grounding when provided |

Vision receives additional treatment because local vision models can hallucinate. The system compares keywords from the visual caption with transcript, OCR, and user-context keywords. If vision has very low overlap with stronger text evidence, its score is reduced:

```text
AdjustedVisionScore = VisionScore - VisionDisagreementPenalty
```

After scoring, the system ranks the available evidence:

1. highest-scoring source becomes **Primary evidence**,
2. close secondary sources become **Supporting evidence**,
3. weaker retained sources become **Weak evidence**.

This ranked evidence is then passed to the language model. Therefore, the model receives a structured context instead of an unorganized mixture of transcript, OCR, and vision text.

### 3.5.5 Low-Confidence Handling
Some videos contain weak or contradictory evidence across all modalities. For example, the transcript may be noisy, OCR may contain only a partial topic phrase, and vision may misinterpret the scene. To handle such cases, the system marks the input as low-confidence when no strong evidence source is available or when useful evidence is limited.

This decision can be summarized as:

```text
LowConfidence = True,
if TopEvidenceScore is below threshold
or if no strong evidence source is available
```

When low-confidence mode is active, the prompt is made more conservative. The language model is instructed to avoid unsupported explanations, hidden causes, or dramatic claims, and to describe only what is directly supported by the available evidence. This prevents the system from producing confident but false captions when the input signals are weak.

### 3.5.6 Local LLM Text Generation, Output Validation and Ranking
The final hook, caption, and hashtags are generated using a locally served instruct model through Ollama. The model receives the ranked evidence context and is asked to produce exactly one hook, one caption, and one hashtag set.

Prompt constraints are used to guide the model, but the system does not rely on prompting alone. After generation, the output is parsed into:

1. hook,
2. caption,
3. hashtags.

The output is then validated structurally. The system checks whether the hook length is acceptable, whether the caption has a reasonable length, whether the hashtag count is valid, and whether the caption ends as a complete thought. Captions that appear clipped or incomplete are rejected or salvaged.

Valid candidates are ranked using a heuristic output score:

```text
OutputScore =
    HookFormatScore
  + CaptionLengthScore
  + HashtagScore
  + ExplanationScore
  + MeaningfulWordScore
  + ContextOverlapScore
  - HedgePenalty
  - GenericHashtagPenalty
  - UnsupportedDriftPenalty
  - EmojiOverusePenalty
```

The most important reliability check is unsupported keyword drift. It compares keywords in the generated output with keywords in the ranked evidence context:

```text
UnsupportedKeywords = GeneratedKeywords - ContextKeywords
DriftRatio = UnsupportedKeywords / GeneratedKeywords
```

If the generated caption introduces too many unsupported concepts, it receives a penalty and becomes less likely to be selected. The system currently generates a bounded number of candidates, validates and scores them, and selects the best valid output. If no reliable candidate is available, salvage and fallback logic produce a simpler, safer output from the available context.

This two-layer strategy of prompt constraints plus post-generation validation improves reliability when using small local instruct models.

### 3.5.7 Reel Rendering
The final rendering stage combines:

1. cropped video,
2. generated hook overlay,
3. target branding assets,
4. localized watermark masking where needed,
5. FFmpeg-based final video render.

---

# 4. Results and Discussions

## 4.1 Overall Observations from Development
The following observations have emerged from current testing:

1. OCR is often the strongest topic signal in repost-style educational clips.
2. Transcript quality varies widely depending on audio quality and language conditions.
3. Vision backends are useful but still prone to hallucination on subtle scenes.
4. Dynamic evidence fusion is clearly more effective than trusting one modality blindly.
5. Optional user context is highly useful for ambiguous or low-signal clips.

## 4.2 Current Progress Status

| Area | Status | Remarks |
|---|---|---|
| Problem definition and scope | Completed | Use case and research boundaries established |
| Pipeline architecture design | Completed | End-to-end modular flow defined |
| Active region detection | Completed | Working module integrated |
| Video cropping and formatting | Completed | 9:16 output generation functional |
| Audio extraction and transcription | Completed | Whisper-based pipeline functional |
| OCR extraction and cleaning | Completed | Original-video OCR integrated with filtering |
| Vision caption generation | Completed | Working backend-based module integrated |
| Evidence fusion logic | Completed | Source scoring and ranking implemented |
| Hook/caption/hashtag generation | Completed | Local LLM output generation working |
| Overlay rendering | Completed | End-to-end reel rendering functional |
| Formal evaluation framework | In progress | Qualitative testing plus benchmark setup underway |
| Multi-model benchmarking | Pending | Planned for later stage |
| Feature-rich user interface | Pending | Planned for later stage |
| Core optimization and enhancements | Pending | Future scope |

## 4.3 Substep Benchmarking

### 4.3.1 Transcription Benchmark
For the transcription stage, LibriSpeech was used as a reference dataset because it provides clean speech and gold transcriptions suitable for Word Error Rate (WER) measurement.

**Metric:** Word Error Rate (WER)

| Sample | WER |
|---|---:|
| Audio1 | 0.116 |
| Audio2 | 0.109 |
| Audio3 | 0.161 |
| Audio4 | 0.091 |
| **Average** | **0.119** |

**Discussion:**  
The transcription outputs closely matched the benchmark text, with most differences arising from punctuation and sentence structuring. The low average WER indicates that the transcription pipeline preserves semantic content effectively. Since the system uses Whisper as the ASR engine, the result is consistent with expected modern ASR performance and confirms that transcription is reliable enough to act as a multimodal signal.

### 4.3.2 OCR Benchmark
For OCR, ICDAR 2015 was used as a benchmark reference. Because the project’s OCR goal is semantic extraction rather than standard detection-based transcription, selected representative samples were evaluated manually using semantic phrase comparison.

**Compared methods:**

1. Raw Tesseract OCR
2. Proposed OCR pipeline (preprocessing + semantic cleanup)

| Method | Precision | Recall | F1 Score |
|---|---:|---:|---:|
| Raw OCR | 0.250 | 0.417 | 0.312 |
| Proposed OCR | **0.857** | 0.500 | **0.632** |

**Discussion:**  
The proposed OCR pipeline significantly improves precision by removing noisy and irrelevant text while also improving semantic usefulness. Although recall is not maximized, the resulting OCR is cleaner and more suitable for downstream multimodal fusion. This is acceptable because the project values topic-bearing semantic extraction over literal complete transcription of every visible token.

### 4.3.3 Vision Caption Benchmark
For lightweight visual captioning, MSR-VTT was used to compare generated descriptions with short reference captions.

**Metrics:** ROUGE-L and Keyword Score

| Sample | ROUGE-L | Keyword Score |
|---|---:|---:|
| Video 1 | 0.047 | 0.25 |
| Video 2 | 0.047 | 0.33 |
| Video 3 | 0.069 | 0.80 |
| **Average** | **0.054** | **0.461** |

**Discussion:**  
ROUGE-L remains low because the generated captions are more descriptive than the benchmark ground truth. However, keyword overlap indicates that the model still captures important semantic elements such as baseball activity, sports preparation, and piano playing. This suggests that the visual module is useful as a semantic signal even when it is not ideal as a final captioning system.

## 4.4 Multimodal Fusion Benchmarking
To evaluate the effect of evidence fusion, real-world production-style videos were used as a curated benchmark set. The evaluation compares single-modality outputs against the proposed fused pipeline.

**Metric:** Keyword overlap with concise semantic ground truth

### 4.4.1 Qualitative Results

| Video | Ground Truth | ASR Output | OCR Output | Vision Output | Fusion Output |
|---|---|---|---|---|---|
| video1.mp4 | baby afraid of heights on glass floor | curious but semantically weak | OCR captures depth perception and fear of heights | vision misses danger/height semantics | fusion combines cues into a more accurate summary |
| video2.mp4 | ammonium dichromate volcano experiment | transcript irrelevant | OCR strongly captures topic | vision hallucinates unrelated science-app framing | fusion follows OCR and produces a correct chemistry explanation |
| video3.mp4 | knight tour chessboard sequence | transcript irrelevant | OCR captures knight tour puzzle | vision also captures the chessboard puzzle | fusion combines OCR and vision into the best result |

### 4.4.2 Quantitative Results

| Video | Transcript | OCR | Vision | Fusion |
|---|---:|---:|---:|---:|
| video1.mp4 | 0.14 | 0.43 | 0.00 | 0.29 |
| video2.mp4 | 0.00 | 0.75 | 0.00 | 0.75 |
| video3.mp4 | 0.00 | 0.50 | 0.50 | 0.75 |

### 4.4.3 Average Performance

| Mode | Score |
|---|---:|
| Transcript Only | 0.048 |
| OCR Only | 0.560 |
| Vision Only | 0.167 |
| **Fusion (Proposed)** | **0.595** |

### 4.4.4 Discussion
The results show that OCR is often the strongest standalone signal in text-rich repost videos. Vision and transcript can be weak or noisy when used alone. However, the fused system provides the best overall score because it is able to integrate complementary signals across modalities.

This is especially visible in difficult cases:

1. In `video1`, the vision model fails to capture the idea of height and danger, but fusion still recovers part of the intended meaning through OCR and transcript.
2. In `video2`, OCR dominates and fusion correctly follows OCR instead of misleading transcript or vision.
3. In `video3`, both OCR and vision contribute useful evidence, and fusion outperforms either modality alone.

The benchmark therefore supports the main design claim of this dissertation:

**multimodal fusion improves robustness by compensating for failures in individual modalities.**

## 4.5 Evaluation Methodology for Final System Assessment
The final system will be evaluated primarily through a human-centered qualitative rubric, because social media captions do not have a single correct reference answer.

### 4.5.1 Human Evaluation Rubric

| Criterion | Score Range | Meaning |
|---|---|---|
| Topic correctness | 1–5 | Does the system identify the correct video topic? |
| Hook relevance | 1–5 | Is the hook attention-worthy and aligned with the topic? |
| Caption factuality | 1–5 | Does the caption avoid unsupported claims? |
| Caption usefulness | 1–5 | Does the caption add explanation or insight? |
| Hashtag relevance | 1–5 | Are hashtags specific and topic-aligned? |
| Publishability | 1–5 | Would the result be acceptable for posting with minimal edits? |

Maximum score = `30`.

### 4.5.2 Secondary Technical Metrics

1. end-to-end runtime,
2. transcription time,
3. OCR extraction time,
4. vision captioning time,
5. LLM generation time,
6. render time,
7. whether low-confidence mode was triggered,
8. whether user context was needed.

### 4.5.3 Modality Usefulness Annotation
Each benchmark video will also be annotated with transcript usefulness, OCR usefulness, vision usefulness, and the need for user context. This directly supports the project’s central hypothesis that modality usefulness is video-dependent.

---

# 5. Conclusion
This dissertation presented a local-first automated social media content creation system for converting source videos into platform-ready branded reels. The implemented pipeline combines active region detection, cropping, transcription, OCR, visual caption generation, evidence fusion, local LLM-based text generation, and final reel rendering. Unlike a single-modality summarization system, the proposed approach treats transcript, OCR, vision, and optional user guidance as competing but complementary evidence sources.

The current prototype demonstrates that such a system is practically feasible on constrained consumer hardware. The project’s main strength lies in its evidence-fusion strategy, which improves robustness by ranking modalities instead of trusting one source blindly. Benchmarking confirms that OCR is often the strongest standalone signal in repost-style educational clips, while multimodal fusion provides the best overall performance across curated real-world examples.

At the same time, the current implementation has important limitations. Vision understanding remains shallow in some domains, transcript quality varies with audio conditions, OCR can still contain residual noise, and evaluation must rely substantially on structured human judgment. These limitations do not invalidate the system; rather, they define a clear path for future refinement.

Overall, the project establishes a technically grounded and extensible foundation for privacy-preserving social media content automation. Its contribution lies not in proposing a new foundation model, but in designing, implementing, and evaluating a practical local-first multimodal pipeline under realistic engineering constraints.

---

# References

[1] Vaswani, A., et al. *Attention Is All You Need*. NeurIPS, 2017.  
[2] Radford, A., et al. *Robust Speech Recognition via Large-Scale Weak Supervision*. ICML, 2023.  
[3] Wang, C. Y., et al. *YOLOv10: Real-Time End-to-End Object Detection*. arXiv, 2024.  
[4] Lewis, M., et al. *BART: Denoising Sequence-to-Sequence Pre-training for Natural Language Generation, Translation, and Comprehension*. ACL, 2020.  
[5] Li, D., et al. *Deep Video Reframing: Learning to Crop for Social Media via Saliency-Aware Reinforcement Learning*. IEEE Transactions on Multimedia, 2022.  
[6] FFmpeg Developers. *FFmpeg Documentation*. https://ffmpeg.org  
[7] Tesseract OCR Documentation. https://tesseract-ocr.github.io/  
[8] OpenCV Documentation. https://opencv.org/  
[9] Whisper Documentation / OpenAI Whisper repository.  
[10] Hugging Face Transformers Documentation. https://huggingface.co/docs/transformers  
