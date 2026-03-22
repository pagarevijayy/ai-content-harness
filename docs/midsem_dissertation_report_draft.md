# Design and Implementation of an Automated Social Media Content Creation System Using Advanced Computer Vision and Natural Language Processing Techniques

## Mid-Sem Dissertation Report Draft

**Student Name:** Pagare Vijay Bhatu Sujata  
**BITS ID:** 2024TM93171  
**Programme:** M.Tech. Software Engineering  
**Course:** SEZG628T Dissertation / Project Work  
**Organization:** Publicis Sapient, Mumbai  

## Abstract
With the rapid growth of social media platforms, content creators and digital teams are increasingly required to produce short-form video content at scale. In practice, tasks such as video cropping, aspect-ratio normalization, branding, content repurposing, caption writing, and hashtag generation are repetitive, time-consuming, and often inconsistent when performed manually. This creates a strong need for intelligent automation in social media content preparation workflows.

This dissertation presents the design and implementation of an automated social media content creation system that combines computer vision, speech processing, optical character recognition, and natural language processing to transform source videos into platform-ready reels. The proposed system accepts a raw or sourced video, detects the active content region, performs content-aware cropping and resizing, extracts contextual signals from speech and on-screen text, interprets retained visual content, and generates a new hook, caption, and hashtags aligned to a target branding workflow. The processed video is then edited and rendered with updated overlays and branding elements.

The system is designed primarily around local and open-source technologies in order to preserve privacy, reduce recurring cost, support offline usage, and avoid heavy dependence on external cloud APIs. A central challenge addressed in this work is that useful semantic signal is not uniformly distributed across all videos. In some clips, transcript is informative; in others, OCR from source overlays or visual evidence becomes more important. To handle this, the system introduces an evidence-fusion strategy that ranks OCR, transcript, vision, and optional user guidance before prompt construction for the language model.

The outcome of the current work is a demonstrable end-to-end prototype supported by a modular software architecture. Initial observations show that the local-first design is practically feasible on constrained consumer hardware, although quality and performance tradeoffs remain. The project therefore establishes a working foundation for future refinement toward more robust and scalable social media content automation.

## 1. Introduction
Short-form video has become one of the most dominant formats in digital communication. Platforms such as Instagram, YouTube Shorts, Tiktok, and similar content ecosystems have led creators, agencies, and brands to publish at high frequency. In such environments, the problem is no longer only content creation. It is content preparation at scale. A raw or sourced video is rarely ready to publish as-is. It may contain source branding, horizontal framing, unnecessary borders, irrelevant overlays, or metadata unsuitable for the target page. It must often be reframed, repackaged, and accompanied by new copy aligned to the target brand’s voice.

This problem is especially visible in use cases such as science explainers, commentary videos, current affairs clips, educational snippets, and visual process-based content. In many such videos, the source post already includes topical overlays or a topic hook, but the target workflow requires the same content to be reissued with new branding and a new captioning strategy. Manual preparation becomes repetitive and inefficient when it includes cropping, transcription, OCR extraction, writing hook lines, generating captions, creating hashtags, and rendering the final branded reel.

The present project attempts to address this workflow through an integrated local AI pipeline. The goal is not merely to summarize a video. The goal is to convert a source video into a ready-to-post branded asset. That requires more than one modality. Audio alone is insufficient. OCR alone can be noisy. Vision captioning alone may be too generic. The system therefore combines multiple weak signals into a more useful content representation before generating the final social media text.

The dissertation was motivated by a practical need to reduce manual effort while preserving privacy and minimizing recurring dependency on paid third-party services. The resulting system reflects an engineering-first approach: modular components, local execution, controlled dependencies, and a clear path for iterative refinement.

## 2. Problem Statement
Social media reel preparation is often treated as a lightweight editing task, but in practice it is a multi-stage pipeline involving visual processing, information extraction, and creative rewriting. The following recurring problems motivated this work:

1. Source videos are not automatically ready for reposting under a different page identity.
2. Manual editing is repetitive and does not scale across multiple pages or content categories.
3. Existing tooling is fragmented across multiple software products and services.
4. Cloud-based AI services introduce privacy concerns, recurring cost, and integration dependency.
5. The useful signal in a video is distributed across modalities, and not all modalities are equally reliable for every clip.

The last point is especially important. Some clips contain meaningful spoken narration and can be summarized through transcription. Others contain minimal dialogue but strong visual action. Some source videos are dominated by on-screen topical text. In repost-style educational content, OCR from the original source frames may be more informative than speech. A useful system must therefore reason about source reliability rather than assuming that any single modality is always primary.

Accordingly, the research problem addressed by this dissertation is:

*How can a local, modular system combine computer vision and natural language processing techniques to automatically transform a source video into a platform-ready branded social media reel, along with relevant hook text, captions, and hashtags, while operating under cost and hardware constraints?*

## 3. Objectives
The objectives of the project are as follows:

1. To design a modular end-to-end pipeline that accepts a raw input video and produces a social-media-ready output reel.
2. To detect the useful visual region of the input video and convert it into a vertical aspect ratio suitable for reel-based platforms.
3. To extract multiple contextual signals from the source video, including speech, on-screen text, and visual scene description.
4. To generate a single best hook, caption, and hashtag set using local language models and evidence-driven prompt construction.
5. To support branding requirements by rendering new overlay content onto the processed output video.
6. To maintain a local-first design that minimizes recurring external cost and improves privacy.
7. To evaluate practical tradeoffs in quality, latency, and hardware usage on a constrained machine.

## 4. Scope of Work
The current scope of the dissertation includes:

1. Video region detection and content-aware reframing.
2. Cropping and vertical output generation.
3. Audio extraction and speech-to-text transcription.
4. OCR extraction from source video frames.
5. Lightweight visual caption generation from sampled frames.
6. Fusion of transcript, OCR, visual understanding, and optional user guidance.
7. Hook, caption, and hashtag generation through a local language model.
8. Final reel rendering with updated hook and page branding.

The current scope does **not** include:

1. Direct publishing to Instagram or other social platforms.
2. Social media analytics collection or performance prediction.
3. User interface development beyond command-line execution.
4. Large-scale benchmarking against commercial closed-source systems.
5. Fully automated credit detection or legal compliance validation.

## 5. Background and Motivation
The original motivation for this project was practical rather than purely academic. In real content workflows, especially within digital marketing or media-related use cases, the same broad preparation pattern appears repeatedly. A useful source video may already exist on social media, but it must be reformatted and rewritten before being usable for another page. This creates an opportunity for intelligent automation.

Manual reel preparation usually involves:

1. Selecting or downloading the source video.
2. Detecting the relevant region or removing unwanted borders.
3. Cropping or resizing the video to 9:16.
4. Extracting any useful speech or on-screen text.
5. Understanding what the video is actually about.
6. Writing a new hook line and caption.
7. Generating hashtags aligned to the topic.
8. Rendering the reel with the target page’s visual identity.

Although each of these tasks has existing tools, they are usually disconnected. Editors handle cropping, OCR tools handle text extraction, transcription tools handle speech, and text-generation tools handle captions. The practical challenge lies in orchestration: converting fragmented capabilities into one coherent workflow.

This project was therefore designed as an integration-focused system. Its contribution lies not only in using AI models, but in coordinating them under a constrained, local architecture that is suitable for iterative real-world experimentation.

## 6. Review of Relevant Concepts
The present system combines ideas from computer vision, speech processing, OCR, and large language model prompting.

### 6.1 Computer Vision for Reframing
Source videos frequently contain inactive margins, letterboxing, or non-essential framing. A system preparing vertical reels must detect the active region and crop accordingly. This is closely related to content-aware reframing and video retargeting.

### 6.2 Speech-to-Text for Semantic Context
Speech recognition can provide explicit semantic clues when narration is meaningful. However, in short-form internet videos, audio is not always reliable. Videos often use music, low-information conversation, ambient sound, or recycled speech. Therefore, transcript should be treated as one source of evidence, not as the sole representation.

### 6.3 Optical Character Recognition for Topic Recovery
Many source reels contain topic hooks embedded directly in the video itself. OCR is therefore highly valuable in repost workflows. However, OCR also captures branding noise, social UI elements, credits, and source handles. It is necessary to filter or restructure OCR before giving it to the language model.

### 6.4 Visual Captioning
Vision models can help summarize what is visibly happening in the clip, especially when speech is uninformative. However, small vision-caption models tend to produce generic outputs. Their best use in this project is as supporting evidence for action or process identification rather than as a full semantic replacement for human interpretation.

### 6.5 Local Language Models and Prompt Design
The final hook and caption are generated by a local language model served through a local inference layer. Because local small models are weaker than top hosted models, prompt design becomes especially important. The system therefore structures context into ranked evidence sections and asks the model to choose the strongest direction rather than producing multiple speculative styles.

## 7. System Design Overview
The system is implemented as a modular pipeline. Each module performs a focused task and returns an intermediate output used by later stages.

### 7.1 High-Level Pipeline

1. Input video is accepted through the command-line runner.
2. Active content region is detected.
3. Video is cropped to a vertical output.
4. Audio is extracted and transcribed.
5. OCR is run on the original video to capture source overlays.
6. Vision captioning is run on the cropped video to understand retained visual content.
7. Transcript, OCR, vision, and optional user context are scored and fused.
8. A local language model generates the best single hook, caption, and hashtag set.
9. The final hook is overlaid on the processed video using the target brand styling.
10. Final text outputs are displayed alongside the rendered reel.

### 7.1.1 Architecture Description
The architecture may be understood as four cooperating layers:

1. **Input and preprocessing layer**  
   This layer receives the source video and prepares derived assets such as cropped video and extracted audio.

2. **Multimodal understanding layer**  
   This layer extracts transcript, OCR signals, and visual captions. Each output is treated as partial evidence rather than complete understanding.

3. **Fusion and generation layer**  
   This layer evaluates the quality of available signals, identifies the strongest evidence, constructs a ranked prompt context, and generates one final hook-caption-hashtag set.

4. **Rendering and output layer**  
   This layer applies the selected hook and target branding to the processed video and returns the final reel along with associated caption text.

### 7.2 Design Rationale
One of the important design decisions in the later phase of implementation was to separate **OCR source** from **vision source**:

- OCR is extracted from the **original video**, because source reels often contain the topical clue in their original overlay text.
- Vision captioning is run on the **cropped video**, because the cropped output reflects the actual retained visual content after reframing.
- Transcript is included only when it provides meaningful semantic evidence.

This design helps preserve topic information while still grounding the final output in the portion of the video that survives the reposting pipeline.

### 7.3 Module-Level View

| Module | Main Responsibility | Role in Current Prototype |
|---|---|---|
| `video_region_detection` | Detect active region in source video | Supports content-aware reframing |
| `video_cropping` | Crop and resize to target aspect ratio | Produces vertical reel-ready video |
| `text_audio_transcription` | Extract audio and transcribe speech | Provides transcript when narration is useful |
| `text_ocr_extraction` | Extract and clean on-screen text | Captures topic overlays and category hints |
| `text_vision_caption` | Describe retained visual content | Supports silent or process-heavy clips |
| `caption_generation` | Fuse evidence and generate text | Produces final hook, caption, and hashtags |
| `video_edits_overlay` | Apply overlays and render output | Produces final branded reel |
| `utilities` | Shared execution helpers | Supports orchestration and progress reporting |

## 8. Implementation Details

### 8.1 Video Region Detection
The system first identifies the active visual region of the input video. The purpose of this module is to avoid naive center-cropping and instead retain the content that matters most. This step prepares the video for a 9:16 reel-style output.

### 8.2 Video Cropping and Output Preparation
After the active region is identified, the system uses FFmpeg-based processing to crop and resize the video into the required output format. This processed video becomes the visual base for final reel rendering and for later visual caption extraction.

### 8.3 Audio Extraction and Transcription
Audio is extracted from the input video and transcribed using Whisper. The transcription module has been optimized through model reuse so that the Whisper model is not reloaded on every call. In practice, this reduced avoidable runtime overhead.

### 8.4 OCR Extraction and Cleaning
OCR is performed on sampled frames from the original video. Preprocessing is applied through grayscale conversion, resizing, blurring, and thresholding before passing frames to Tesseract. The raw OCR text is then cleaned to reduce redundancy and source noise.

As the system evolved, OCR handling became more structured. Instead of flattening all OCR into one text block, the pipeline now attempts to separate:

1. topic-bearing on-screen text,
2. category hints such as science or news,
3. branding or credit-related noise.

This change improved both the clarity of the prompt and the explainability of the signal-fusion stage.

### 8.5 Vision Caption Generation
The vision module samples a few frames across the video duration and produces a short visual description. This is useful for silent or process-driven clips where transcript quality is poor. A pluggable backend design has been introduced so that different vision backends can be tested without redesigning the rest of the pipeline.

### 8.6 Evidence Fusion for Caption Generation
The caption generation stage is the most integration-heavy part of the system. It does not blindly concatenate transcript, OCR, and vision text. Instead, it scores each source using lightweight heuristics such as:

1. amount of content,
2. lexical diversity,
3. number of meaningful words,
4. source-specific bias,
5. presence of noisy or filler terms.

Based on these scores, the system labels evidence as:

- Primary evidence
- Supporting evidence
- Weak evidence

This ranked representation is then passed to the language model. Optional user guidance is also treated as one possible evidence source, but it is not always forced to dominate. If user guidance is vague, stronger OCR or transcript evidence can outrank it.

### 8.7 Local LLM-Based Text Generation
The final hook, caption, and hashtags are generated through a local language model. The current implementation uses a locally served instruct model with prompt constraints that favor clarity, topic relevance, and concise social-media-ready text. The system attempts multiple generations, validates structure, ranks outputs heuristically, and falls back gracefully when generation quality is weak.

### 8.8 Reel Rendering
The final step overlays the generated hook and target branding onto the processed video. This creates a single output reel that can be used as a video asset. Supporting caption text and hashtags are displayed separately after processing.

## 9. Current Progress Status
At the mid-semester stage, the project has progressed beyond problem framing and into integrated prototype implementation.

### 9.1 Work Completed So Far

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
| Formal evaluation framework | In progress | Qualitative testing underway |
| Multi-model benchmarking | Pending | Planned for later stage |
| Feature rich user interface | Pending | Planned for later stage |
| Core optimization & enhancements | Pending | Future scope |

## 10. Experimental Development and Iterative Refinement
The implementation did not emerge in a perfect final form. Several revisions were required based on practical testing.

### 10.1 Initial Limitations
In early versions:

1. Caption generation relied too heavily on whichever context source was selected first.
2. OCR and transcript were not ranked intelligently.
3. Vision captioning produced generic descriptions.
4. Multiple style generations increased latency without proportionate quality gain.
5. Weak generations often fell back to bland or structurally poor text.

### 10.2 Improvements Introduced During Iteration
To address these issues, the following refinements were implemented:

1. Replaced multi-style brute force generation with single-best-output generation.
2. Added structured parsing and validation of hook, caption, and hashtags.
3. Introduced evidence scoring for transcript, OCR, vision, and optional user guidance.
4. Cleaned OCR to reduce branding contamination.
5. Split OCR into topic text and category hints.
6. Added preflight checks for input validation and local model availability.
7. Reused the transcription model instead of reloading it repeatedly.
8. Sampled only selected frames for OCR and vision understanding to reduce processing cost.
9. Added fallback and salvage logic to reduce catastrophic output degradation.

These changes made the system more stable and significantly improved the interpretability of its internal behavior.

## 11. Observations from Practical Testing
The system has been tested on multiple short-form videos containing educational, explanatory, and repost-style content. A representative example involved a video showing a baby pausing on a glass floor, where the original source video contained the crucial topical overlay text. In that case:

1. Transcript was weak and partly conversational.
2. OCR from the original video contained the strongest topic clue.
3. Vision captioning helped confirm that the clip involved a baby and a glass floor scenario.
4. The final output quality improved when OCR was treated as the primary evidence source.

This example reinforced an important insight: in short-form repost content, OCR may often outperform transcript as the dominant signal, especially when the original source post already contains topic-setting text.

The total runtime observed on an 8 GB Apple MacBook Air remained in the range of roughly forty seconds for a full end-to-end run including rendering. While this is not suitable for instantaneous interactive editing, it is acceptable for an offline, batch-oriented content preparation workflow.

### 11.1 Sample Runtime Snapshot

| Stage | Approximate Time Observed | Notes |
|---|---|---|
| Active region detection | < 1 second | Low overhead |
| Cropping | ~1 to 2 seconds | FFmpeg-based |
| Audio extraction | < 1 second | Lightweight stage |
| Transcription | ~2 to 3 seconds | Depends on clip and model state |
| OCR | ~3 seconds | Depends on frame content and sampling |
| Vision captioning | ~9 to 11 seconds | One of the slower AI stages |
| Caption generation | ~5 to 8 seconds | Depends on local LLM response |
| Final rendering | ~16 to 17 seconds | Often the largest single stage |
| End-to-end | ~40 to 42 seconds | Acceptable for offline batch use |

### 11.2 Qualitative Observations

| Observation | Implication |
|---|---|
| Transcript usefulness varies significantly across videos | Transcript should not be treated as the default main source |
| OCR from the original source video often carries the topic clue | OCR is highly valuable in repost-style educational content |
| Vision captions help but remain shallow in some cases | Vision is best treated as supporting evidence |
| Local LLM output quality is sensitive to prompt quality | Prompt construction and evidence ranking matter strongly |
| Runtime is acceptable but not interactive | Best suited to batch content preparation rather than live editing |

## 12. Current Limitations
Although the current prototype is functional, several limitations remain.

### 12.1 Quality Ceiling of Local Small Models
The text generation quality is still below the level of strong hosted state-of-the-art systems in many cases. Local small models can produce reasonable hooks and short captions, but richer and more persuasive social-media copy still varies in quality.

### 12.2 OCR Noise
Even with cleanup, OCR remains vulnerable to source branding, low-resolution text, compressed video artifacts, and UI contamination. Further work is needed to focus OCR on likely text regions and filter low-value overlays more precisely.

### 12.3 Vision Generality
Compact local vision-caption models can identify visible scene elements, but they may fail to infer deeper semantic implications or domain-specific insight from a clip.

### 12.4 Lack of Formal Evaluation Metrics
At this stage, evaluation is still primarily heuristic and qualitative. A stronger future version should include a structured evaluation across a sample of videos and possibly human judgment criteria such as relevance, clarity, engagement, and topical correctness.

### 12.5 Hardware Constraints
The local-first approach reduces cost and improves privacy, but it introduces latency and memory pressure on low-resource hardware. The system currently works within those constraints, but performance tradeoffs remain visible.

## 13. Significance of the Work
This project is significant in two ways.

First, it addresses a real, recurring operational problem in media workflows. The issue is not hypothetical. Social media teams and digital creators often repeat the same transformations manually, which makes the workflow a strong candidate for automation.

Second, the project demonstrates how AI can be integrated pragmatically rather than theatrically. The system does not attempt to solve all media automation problems at once. Instead, it combines multiple practical components into a usable local workflow. This makes the work relevant not only as an academic exercise, but also as a prototype for internal tools, agency pipelines, or future productization.

## 14. Future Work
The next phase of work can proceed in several directions:

1. Benchmark multiple local language models for caption quality and speed.
2. Compare Ollama and lower-level inference engines such as _llama.cpp_ for resource efficiency.
3. Improve OCR by detecting text-bearing regions rather than scanning the whole frame uniformly.
4. Add video-type classification so that explainers, news clips, process videos, and commentary videos can use different captioning strategies.
5. Introduce caching for OCR, transcription, and visual analysis to speed up repeated experiments.
6. Build a lightweight review interface for manual approval and editing before export.
7. Explore hybrid local-plus-cloud mode as an optional high-quality fallback.
8. Evaluate generated outputs using a structured test set and human scoring rubric.

### 14.1 Limitations and Improvement Direction

| Current Limitation | Likely Improvement Direction |
|---|---|
| Captions are still inconsistent in richness | Improve caption model selection and prompt design |
| OCR contains residual noise in some clips | Introduce region-aware OCR and stronger filtering |
| Vision understanding remains shallow for some domains | Benchmark stronger or better-tuned local vision backends |
| Evaluation remains qualitative | Build a structured test dataset and scoring rubric |
| Runtime is acceptable but not heavily optimized | Add caching and model/runtime benchmarking |

## 15. Conclusion
This dissertation work presents a functioning local-first system for automated social media reel preparation using computer vision, OCR, speech processing, and natural language generation. The system accepts a source video, detects the active visual region, prepares a vertical output, extracts contextual signals from audio and text, interprets visible content, and generates a new hook, caption, and hashtags for reposting under a different brand identity.

The project demonstrates that meaningful automation of this workflow is possible even on constrained consumer hardware, provided the pipeline is designed carefully. A central lesson from the implementation is that content understanding in short-form video cannot rely on a single modality. Instead, useful automation requires evidence fusion, source ranking, and selective trust in OCR, transcript, vision, and optional user guidance.

While the current prototype still has limitations in caption richness and model quality, it establishes a solid architectural foundation for further refinement. From a mid-semester dissertation perspective, the project has progressed beyond concept and into working system design, implementation, and iterative optimization. The remaining work is therefore less about proving feasibility and more about improving quality, evaluation rigor, and presentation.

## 16. References
1. Vaswani, A., et al. *Attention Is All You Need*. NeurIPS, 2017.
2. Radford, A., et al. *Robust Speech Recognition via Large-Scale Weak Supervision*. ICML, 2023.
3. Wang, C. Y., et al. *YOLOv10: Real-Time End-to-End Object Detection*. arXiv, 2024.
4. Lewis, M., et al. *BART: Denoising Sequence-to-Sequence Pre-training for Natural Language Generation, Translation, and Comprehension*. ACL, 2020.
5. Li, D., et al. *Deep Video Reframing: Learning to Crop for Social Media via Saliency-Aware Reinforcement Learning*. IEEE Transactions on Multimedia, 2022.
6. FFmpeg Developers. *FFmpeg Documentation*. https://ffmpeg.org

