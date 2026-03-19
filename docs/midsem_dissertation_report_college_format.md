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
The rapid growth of short-form social media content has created a practical need for systems that can automate repetitive content preparation tasks. In current workflows, videos often need to be reframed, stripped of source-specific branding, supplemented with a new hook, and paired with an updated caption and hashtag set before they are ready for reposting under another page identity. These tasks are time-consuming, repetitive, and difficult to scale when handled manually across multiple videos or content categories.

This dissertation presents the design and implementation of an automated social media content creation system that combines computer vision, optical character recognition, speech processing, and natural language generation in a local-first pipeline. The system accepts a source video, detects the active content region, performs content-aware cropping and vertical formatting, extracts speech and on-screen text, interprets visual content, and generates a new hook, caption, and hashtags suitable for a branded reel workflow. The final output is a processed reel with updated overlay text and associated social media copy.

The work emphasizes privacy preservation, cost efficiency, and practical deployment on constrained hardware by relying primarily on local and open-source components such as FFmpeg, OpenCV, Tesseract OCR, Whisper, transformer-based vision models, and a locally served language model. A major focus of the system is evidence fusion. Since not all videos carry useful information in the same modality, the system evaluates transcript, OCR, visual captions, and optional user guidance before constructing the final prompt for text generation.

The current implementation has resulted in an end-to-end working prototype capable of preparing reel-style social media outputs within practical time on a consumer-grade machine. The project demonstrates the feasibility of a modular local-first approach while also identifying clear areas for future improvement in caption quality, evaluation methodology, and hardware efficiency.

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
2. SYSTEM ARCHITECTURE / FUNCTIONAL DESCRIPTION ....................................... 7
3. MAJOR MODULES OF THE SYSTEM ....................................................................... 10
4. SIGNAL FUSION AND CONTENT GENERATION STRATEGY ................................... 14
5. IMPLEMENTATION STATUS AND OBSERVATIONS ................................................ 17
6. DESIGN CONSIDERATIONS ................................................................................... 20
7. FUTURE PLAN ........................................................................................................ 21
8. ABBREVIATIONS .................................................................................................... 22

Figure 1: High-Level Automated Social Media Content Creation Pipeline ......................... 8  
Figure 2: Functional Flow of Multimodal Evidence Fusion ............................................... 9  

Table 1: Major Modules in the Proposed System ........................................................... 11  
Table 2: Current Progress Status ................................................................................. 18  
Table 3: Sample Runtime Snapshot .............................................................................. 19  

---

# 1. INTRODUCTION
Short-form video has become one of the most dominant formats in present-day digital communication. Platforms such as Instagram and YouTube Shorts have increased the frequency with which creators, agencies, and media teams are expected to publish high-volume, visually consistent, and contextually relevant content. In such workflows, the challenge is not only creating content from scratch, but also preparing existing source videos for reuse under a target page identity.

In many practical scenarios, a source reel already exists but cannot be published directly. It may contain source branding, an unsuitable aspect ratio, unwanted overlays, or text that does not align with the target page’s tone. Manual reel preparation therefore includes several repetitive tasks such as cropping, aspect-ratio normalization, extracting information from video content, rewriting hook lines, generating captions, and preparing hashtags.

This dissertation addresses that workflow problem through a modular automated system that combines computer vision and natural language processing techniques. The project focuses on local execution, privacy-first design, and reduced dependence on third-party cloud services. Instead of relying on a single source of information, the system extracts and combines speech, OCR, and visual context before generating one final output set consisting of hook, caption, and hashtags.

The practical motivation behind this work lies in content automation for reel-style videos such as explainers, news snippets, commentary clips, and educational posts. In such use cases, the meaning of the video may be captured through speech, through on-screen text, or through the visual process itself. A useful automation system must therefore account for varying signal quality across modalities rather than assuming that one input type is always dominant.

---

# 2. SYSTEM ARCHITECTURE / FUNCTIONAL DESCRIPTION
The proposed system follows a modular pipeline in which each stage performs one well-defined function and passes an intermediate output to the next stage. The overall design has been kept local-first and extensible so that individual modules can be refined without redesigning the whole pipeline.

## 2.1 High-Level Pipeline
The major processing flow of the system is as follows:

1. Accept source video as input.
2. Detect the active visual region in the source clip.
3. Crop and resize the video into a vertical format suitable for reel-style platforms.
4. Extract audio and transcribe speech to text.
5. Extract OCR from the original source video to recover topic overlays and source text.
6. Generate a visual caption from sampled frames of the cropped video.
7. Evaluate transcript, OCR, vision, and optional user guidance using lightweight heuristics.
8. Construct ranked prompt context for the local language model.
9. Generate one hook, one caption, and one hashtag set.
10. Render the final reel with updated hook and target branding.

## Figure 1: High-Level Automated Social Media Content Creation Pipeline
Suggested final report figure to be inserted here:

`Input Video -> Region Detection -> Cropping/Formatting -> Audio Extraction -> Transcript`

`Input Video -> OCR Extraction -> OCR Cleaning -> OCR Signals`

`Cropped Video -> Vision Captioning`

`Transcript + OCR Signals + Vision Caption + Optional User Context -> Evidence Fusion -> LLM Generation`

`Generated Hook + Branding Assets + Cropped Video -> Reel Rendering -> Final Output`

## 2.2 Functional Design Rationale
One of the key design decisions in the implemented system is that OCR and vision do not operate on the same representation of the video.

1. OCR is performed on the **original video** so that the system can capture topical overlays already present in the source content.
2. Vision captioning is performed on the **cropped video** so that visual understanding corresponds to the retained content region rather than the discarded frame areas.
3. Transcript is used only when it appears meaningful and content-bearing.

This distinction is important in repost-style workflows, especially for educational or commentary videos. In many such clips, the most reliable topic clue comes from the source video’s on-screen text rather than from spoken narration.

## Figure 2: Functional Flow of Multimodal Evidence Fusion
Suggested final report figure to be inserted here:

`Transcript -> Quality Scoring`

`OCR Topic Text -> Quality Scoring`

`OCR Category Hints -> Quality Scoring`

`Vision Caption -> Quality Scoring`

`Optional User Guidance -> Quality Scoring`

`Rank Evidence -> Build Prompt -> Local LLM -> Hook / Caption / Hashtags`

---

# 3. MAJOR MODULES OF THE SYSTEM
The system consists of a number of core modules, each contributing to the final reel generation process.

## Table 1: Major Modules in the Proposed System

| Sl. No. | Module | Main Responsibility |
|---|---|---|
| 1 | Video Region Detection | Detect active visual region in the source video |
| 2 | Video Cropping | Crop and resize video into target 9:16 format |
| 3 | Audio Extraction | Extract audio stream from source video |
| 4 | Audio Transcription | Convert speech to transcript using Whisper |
| 5 | OCR Extraction | Extract on-screen text from sampled source frames |
| 6 | OCR Cleaning and Signal Structuring | Separate topic text, category hints, and branding noise |
| 7 | Vision Caption Generation | Describe retained scene/action from cropped video |
| 8 | Evidence Fusion | Rank the relative usefulness of transcript, OCR, and vision |
| 9 | Caption Generation | Generate hook, caption, and hashtags using local LLM |
| 10 | Reel Rendering | Overlay branding and output final reel |

## 3.1 Video Region Detection
The system first analyzes the source video and identifies the active content region. This reduces the risk of naive center-cropping and helps preserve the portion of the frame that actually contains useful subject matter.

## 3.2 Video Cropping and Formatting
After region detection, the video is cropped and resized to a vertical format suitable for reels. This step ensures that later rendering and overlay placement are consistent with the intended platform.

## 3.3 Audio Extraction and Transcription
The audio stream is extracted and passed through a speech-to-text module. This produces a transcript that can serve as semantic evidence in cases where narration is meaningful.

## 3.4 OCR Extraction and Signal Structuring
OCR is run on the original source video because source overlays frequently contain the strongest topic clue. The extracted OCR is cleaned and then separated into:

1. topic text,
2. category hints,
3. branding or credit-related noise.

This improves the clarity of the final prompt and reduces unnecessary leakage of source branding into the generated output.

## 3.5 Vision Caption Generation
The vision module samples a few frames across the clip and generates a short description of the visible scene or action. This is particularly important for silent or process-heavy videos where transcript is weak.

## 3.6 Caption Generation and Output Selection
The final text-generation module constructs one ranked prompt based on available evidence and asks the local language model to produce one best hook-caption-hashtag set. Instead of producing many style options, the system aims to return one final usable output.

## 3.7 Reel Rendering
The generated hook and the selected branding elements are overlaid on the processed video to create a branded, ready-to-post reel.

---

# 4. SIGNAL FUSION AND CONTENT GENERATION STRATEGY
One of the central technical challenges in this project is that not all videos contain meaningful signal in the same modality. Some clips are narration-heavy and benefit from transcript. Others have weak or irrelevant audio but strong on-screen text. Some clips rely mostly on visible action. The system therefore uses evidence fusion rather than a single-source approach.

## 4.1 Why Signal Fusion is Necessary
If transcript alone is used for every clip, silent or music-backed videos are poorly represented. If OCR alone is used, the system may overfit to source hooks and branding. If vision alone is used, the descriptions may become too generic. The implemented solution therefore evaluates the available evidence before prompt construction.

## 4.2 Current Evidence Strategy
The system currently treats the following as candidate evidence sources:

1. User guidance, if provided
2. Spoken transcript
3. OCR topic text
4. OCR category hints
5. Visual scene description

Each source is scored using simple heuristics such as:

1. amount of usable content,
2. lexical diversity,
3. number of meaningful words,
4. source-specific bias,
5. presence of filler or low-information terms.

The highest-quality source is marked as **Primary evidence**, while the others are treated as **Supporting evidence** or **Weak evidence**. This ranking is then passed to the language model as structured prompt context.

## 4.3 Current Practical Insight
A key observation from current testing is that source OCR is often more important than transcript for repost-style educational reels, especially when the original content already includes a topic-setting overlay. This does not mean OCR is always dominant, but it shows that signal importance is dynamic and should be evaluated per video.

---

# 5. IMPLEMENTATION STATUS AND OBSERVATIONS
At the current stage, the system has progressed from concept to working integrated prototype.

## Table 2: Current Progress Status

| Sl. No. | Area | Status | Remarks |
|---|---|---|---|
| 1 | Problem definition and scope | COMPLETED | Use case established |
| 2 | Architecture design | COMPLETED | Modular pipeline defined |
| 3 | Region detection | COMPLETED | Integrated and tested |
| 4 | Video cropping and formatting | COMPLETED | Functional |
| 5 | Audio extraction and transcription | COMPLETED | Functional |
| 6 | OCR extraction and cleaning | COMPLETED | Functional |
| 7 | Vision caption generation | COMPLETED | Functional |
| 8 | Evidence fusion logic | COMPLETED | Functional |
| 9 | Hook, caption, and hashtag generation | COMPLETED | Functional |
| 10 | Final reel rendering | COMPLETED | Functional |
| 11 | Testing across multiple videos | IN PROGRESS | Ongoing |
| 12 | Formal evaluation framework | PENDING | Planned |

## Table 3: Sample Runtime Snapshot

| Stage | Approximate Runtime |
|---|---|
| Active region detection | Less than 1 second |
| Cropping | 1 to 2 seconds |
| Audio extraction | Less than 1 second |
| Transcription | 2 to 3 seconds |
| OCR | Around 3 seconds |
| Vision captioning | 9 to 11 seconds |
| Caption generation | 5 to 8 seconds |
| Final rendering | 16 to 17 seconds |
| End-to-end runtime | Around 40 to 42 seconds |

## 5.1 Key Observations
The current implementation shows that a local-first automation pipeline is feasible on an 8 GB consumer machine, provided the pipeline is carefully structured. However, practical testing also highlights the following:

1. OCR often carries the strongest topic clue in repost-style educational content.
2. Vision captioning is useful but still generic in some cases.
3. The local LLM can generate decent hooks and captions, but output quality remains inconsistent.
4. Runtime is acceptable for offline batch preparation, though not for real-time interactive editing.

---

# 6. DESIGN CONSIDERATIONS
The following considerations influenced the design of the current system:

1. The system should operate primarily on local and open-source tools to reduce recurring cost and protect privacy.
2. The architecture should remain modular so that individual models can be replaced later without redesigning the whole workflow.
3. OCR and visual understanding should be separated conceptually because they operate on different useful representations of the same video.
4. The system should remain usable on limited hardware, even if this introduces some latency and quality tradeoffs.
5. The pipeline should prefer explainable heuristics where possible, especially in the evidence-fusion stage, so that behavior can be discussed clearly in the dissertation.

---

# 7. FUTURE PLAN

| Sl. No. | Phase | Work to be Done | Status |
|---|---|---|---|
| 1 | Mid-sem prototype completion | Stabilize current end-to-end pipeline and document architecture | COMPLETED |
| 2 | Evaluation phase | Test across multiple video categories and record observations | IN PROGRESS |
| 3 | Optimization phase | Benchmark local models, improve OCR filtering, refine prompts | PENDING |
| 4 | Final dissertation refinement | Add structured evaluation, diagrams, screenshots, and discussion | PENDING |
| 5 | Final submission | Complete report formatting, plagiarism check, and final submission | PENDING |

The immediate future work will focus on better evaluation and model benchmarking rather than architectural redesign, because the core pipeline is already functional.

---

# 8. ABBREVIATIONS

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

---

# References
1. Vaswani, A., et al. *Attention Is All You Need*. NeurIPS, 2017.
2. Radford, A., et al. *Robust Speech Recognition via Large-Scale Weak Supervision*. ICML, 2023.
3. Wang, C. Y., et al. *YOLOv10: Real-Time End-to-End Object Detection*. arXiv, 2024.
4. Lewis, M., et al. *BART: Denoising Sequence-to-Sequence Pre-training for Natural Language Generation, Translation, and Comprehension*. ACL, 2020.
5. Li, D., et al. *Deep Video Reframing: Learning to Crop for Social Media via Saliency-Aware Reinforcement Learning*. IEEE Transactions on Multimedia, 2022.
6. FFmpeg Developers. *FFmpeg Documentation*. https://ffmpeg.org
