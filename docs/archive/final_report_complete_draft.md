# Design and Implementation of an Automated Social Media Content Creation System using Advanced Computer Vision and Natural Language Processing Techniques

**BITS SEZG628T: Dissertation**  
**Student:** Pagare Vijay Bhatu Sujata  
**ID:** 2024TM93171  
**Organization:** Publicis Sapient, Mumbai  
**Supervisor:** Bhavika Gowniwaripalli, Publicis Sapient, Hyderabad  
**Institute:** Birla Institute of Technology and Science, Pilani  

## Abstract

Short-form video repurposing has become an important workflow for creators, agencies, and digital content teams. In practice, a sourced video often needs to be cropped, reformatted for vertical viewing, rebranded, interpreted semantically, and accompanied by a new hook, caption, and hashtags before it can be published as a reel. These tasks are repetitive, time-consuming, and inconsistent when performed manually. This dissertation presents a local-first automated content creation system that combines computer vision, speech processing, optical character recognition, and natural language processing to convert source videos into platform-ready branded reels. The proposed system performs active-region detection, 9:16 reframing, speech transcription, on-screen text extraction, sampled-frame visual understanding, multimodal evidence fusion, and local language-model-based caption generation. A key contribution of the system is its heuristic evidence-fusion layer, which ranks transcript, OCR, visual caption, and optional user guidance before prompt construction instead of relying on a single modality blindly. Initial results indicate that the local-first approach is technically feasible on consumer hardware and that multimodal fusion provides more robust captioning than transcript-only, OCR-only, or vision-only approaches. At the same time, the study identifies important limitations in multilingual speech quality, shallow visual understanding, and low-confidence cases, thereby establishing a practical foundation for further refinement.

## Table of Contents

1. [Introduction and the Current System](#1-introduction-and-the-current-system)  
2. [Literature Review and Survey](#2-literature-review-and-survey)  
3. [Methodology, Flow Diagrams, and Design Elements](#3-methodology-flow-diagrams-and-design-elements)  
4. [Results and Discussions](#4-results-and-discussions)  
5. [Conclusion](#5-conclusion)  
6. [References](#6-references)  
7. [Appendices](#7-appendices)  
8. [Glossary](#8-glossary)  

## 1. Introduction and the Current System

Short-form video has emerged as one of the most widely consumed digital media formats. However, in many professional workflows the challenge is not producing every video from scratch, but repurposing an existing source clip into a new branded reel suitable for another page identity, audience, or content strategy. A sourced video may contain horizontal framing, noisy borders, original page branding, embedded text, irrelevant audio, or incomplete contextual information. To reuse such a video effectively, a creator typically needs to detect the important content region, crop it to a vertical format, recover semantic clues from speech and on-screen text, interpret the visual scene, write an engaging hook, generate a caption and hashtags, and finally render the output with updated branding.

Performing this workflow manually for many videos is both repetitive and expensive. It also produces quality inconsistency because different operators may interpret the same source clip differently. This motivates the design of an automated system that can assist or partially automate the social media reel preparation pipeline while still operating under the practical constraints of privacy, cost, and local hardware availability.

The current dissertation addresses the following research question:

**How can a modular local system combine computer vision and natural language processing techniques to transform a source video into a branded social media reel, together with a relevant hook, caption, and hashtags, while operating under cost and hardware constraints?**

### 1.1 Objectives

The objectives of the present work are:

1. To build an end-to-end modular reel preparation pipeline.
2. To detect the active video region and convert source content into 9:16 reel format.
3. To extract contextual cues from speech, on-screen text, and retained visual content.
4. To rank transcript, OCR, vision, and optional user context dynamically rather than trusting one modality blindly.
5. To generate a hook, caption, and hashtags using a local instruct model.
6. To render a branded reel output with overlays and optional watermark masking.
7. To evaluate both submodules and the overall fused system using defensible quantitative and qualitative measures.

### 1.2 Scope and Boundaries

The implemented system covers video region detection, cropping, audio extraction, speech transcription, OCR extraction and cleanup, sampled-frame visual captioning, heuristic evidence fusion, local LLM caption generation, and reel rendering. The present scope does not include direct Instagram publishing, large-scale cloud deployment, large benchmark competition against proprietary multimodal models, or automated legal compliance for credits and licensing.

### 1.3 Current System Overview

The current system is organized as a local-first pipeline with four high-level layers:

1. **Input and preprocessing layer:** receives the source video, detects the active region, crops the video, and extracts audio.
2. **Multimodal understanding layer:** produces transcript, OCR signals, and visual scene captions.
3. **Fusion and generation layer:** ranks evidence quality, constructs structured prompt context, and generates a hook, caption, and hashtags.
4. **Rendering and output layer:** overlays branding, masks localized source watermarks when needed, and renders the final reel.

The current implementation deliberately favors explainability and modularity. Rather than using a single large multimodal model end to end, it combines lightweight signal extractors and then uses heuristic ranking to determine which source should dominate the final generation. This design choice makes the pipeline easier to debug, cheaper to run locally, and more suitable for an applied dissertation prototype.

## 2. Literature Review and Survey

The proposed system lies at the intersection of video reframing, automatic speech recognition, optical character recognition, vision-language understanding, and language-model-based text generation. This chapter briefly surveys the concepts and tools most relevant to the implemented pipeline.

### 2.1 Video Reframing and Content-Aware Cropping

The problem of adapting videos to new aspect ratios has been studied as a content-aware reframing task. Prior work such as saliency-aware reinforcement-learning approaches to video reframing shows that the central technical challenge is preserving important semantic content while changing composition [3]. In production settings, however, full learned reframing systems can be computationally expensive. The present project therefore adopts a simpler active-region approach based on temporal frame variance and contour extraction using OpenCV [6]. This is not equivalent to a state-of-the-art saliency model, but it offers an explainable and computationally inexpensive approximation for local processing.

### 2.2 Automatic Speech Recognition

Modern ASR systems are largely transformer-based and benefit from large-scale weak supervision [1], [2]. Whisper, used in this project, is an open-source speech recognition model that performs multilingual transcription and is practical for local experimentation [2], [7]. Although Whisper provides a strong baseline, its performance still depends on audio quality, language, accent, and background noise. For this reason, the present system treats transcript as one evidence source among several rather than assuming it is always semantically reliable.

### 2.3 Optical Character Recognition for Video Text

OCR remains a useful technique for extracting topic cues from video overlays, headlines, subtitles, or embedded instructional text. Tesseract OCR is a mature open-source OCR engine and remains attractive for local pipelines because it is free, well-supported, and integrates easily with image preprocessing stages [5]. However, raw OCR from social media videos is often noisy because text appears with low resolution, compression artifacts, stylized fonts, and repeated overlays. Therefore, practical value comes not only from OCR extraction but also from text cleanup, deduplication, and semantic filtering.

### 2.4 Vision-Language Understanding

Vision-language models have improved the ability to describe images and scenes by connecting visual representations with language generation [8]. In a resource-constrained local setup, however, running full temporal video-language understanding is often impractical. The current system therefore uses sampled-frame image captioning as an approximation. This strategy sacrifices temporal depth but still contributes useful semantic evidence for downstream multimodal fusion, particularly when transcript is noisy and OCR alone is incomplete.

### 2.5 Prompted Text Generation with Local Language Models

Transformer-based language models have become the standard foundation for text generation [1]. Instruction-tuned models are especially suitable for applications that require structured outputs, such as “one hook, one caption, and one hashtag set.” In the present work, a local instruct model served through Ollama is used for generation. Unlike large cloud APIs, this local setup preserves privacy and lowers recurring cost, although it imposes tighter limits on model size, reliability, and output consistency.

### 2.6 Gap Addressed by the Present Work

The above literature and tools provide strong individual capabilities, but a practical social media repurposing workflow requires them to operate together. The key gap addressed by the present project is not the invention of a new foundation model, but the design of a **local, modular, evidence-driven multimodal pipeline** that can transform noisy real-world source clips into branded reel outputs. The core contribution therefore lies in system orchestration, evidence ranking, and reliability handling under practical hardware constraints.

## 3. Methodology, Flow Diagrams, and Design Elements

### 3.1 Overall Pipeline

The implemented pipeline may be summarized as follows:

**Input Video -> Active Region Detection -> Video Cropping -> Audio Extraction -> Transcription -> OCR on Original Video -> Vision Caption on Cropped Video -> Evidence Fusion (with optional user context) -> Local LLM Caption Generation -> Reel Rendering**

**Figure 1** should present this overall pipeline as a block diagram in the final formatted report.

### 3.2 Design Principles

The current methodology follows five design principles:

1. Local-first execution wherever practical.
2. Modularity and replaceable backends.
3. Lightweight heuristics before expensive model calls.
4. Evidence ranking instead of naive concatenation.
5. Conservative fallback behavior for low-confidence cases.

These principles were chosen because the project is intended as an applied system prototype rather than a large-scale cloud-native research stack.

### 3.3 Active Region Detection

The current active-region detector is based on temporal frame variance. The source video is sampled at a fixed frame interval. Each sampled frame is converted to grayscale using OpenCV [6]. The sampled grayscale frames are stacked into a NumPy array, and variance is computed at each pixel location over time. Regions with greater temporal variance are assumed to contain higher activity, motion, or visually changing content.

The method can be summarized as:

\[
V(x,y) = \mathrm{Var}(F_1(x,y), F_2(x,y), \dots, F_n(x,y))
\]

where \(F_i(x,y)\) is the grayscale intensity at pixel \((x,y)\) in sampled frame \(i\). The variance map is normalized to the range 0 to 255 and thresholded to obtain a binary activity mask. Contours are then extracted from the mask, and the largest contour is selected. The bounding rectangle of this contour becomes the detected active region.

This method is simple, explainable, and fast, although it is not semantically aware. Its role is therefore to provide a computationally inexpensive reframing signal rather than a complete understanding of scene importance.

### 3.4 Video Cropping and Audio Extraction

Once the active region is detected, FFmpeg is used to crop and scale the content into a vertical 9:16 reel format [4]. FFmpeg is also used to extract a mono 16 kHz PCM WAV audio stream for downstream transcription. FFmpeg was selected because it is stable, efficient, and widely used in multimedia pipelines [4].

### 3.5 Audio Transcription

The extracted audio is transcribed using Whisper [2], [7]. The current implementation uses a locally loaded Whisper model, with the default model size set through environment configuration. Whisper is used here as a semantic clue source rather than the sole authority on video meaning. This design choice is important because real-world reel audio may include music, noise, speech overlaps, filler dialogue, or multilingual content. Therefore, the transcript is treated as useful evidence only when its quality appears sufficiently high.

### 3.6 OCR Extraction, Cleanup, and Signal Structuring

OCR is performed on sampled frames from the **original** video rather than the cropped output because source overlays often contain the strongest topic clue. Each OCR frame undergoes preprocessing consisting of grayscale conversion, 1.5x resizing, Gaussian blur, and Otsu thresholding before being passed to Tesseract [5] with OpenCV-based preprocessing [6].

The raw OCR output is not used directly. Social media videos often contain repeated headings, repost handles, credits, and low-information fragments. Therefore, the OCR stage includes a cleanup pipeline with the following operations:

1. whitespace normalization and removal of non-useful characters,
2. handle-like prefix stripping,
3. repeated-prefix detection across sampled OCR chunks,
4. descriptive clause extraction,
5. duplicate suppression using string similarity,
6. removal of obvious branding terms such as “follow,” “credit,” and “subscribe.”

The cleaned result is then structured into three fields:

1. `topic_text`
2. `category_hints`
3. `branding_noise`

This structuring improves explainability and also reduces prompt pollution in later stages.

### 3.7 Vision Caption Generation

The current system does not run a full temporal video-language model. Instead, it performs sampled-frame visual understanding using lightweight vision-language inference [8]. Candidate frames are drawn from anchor positions in the cropped video. Each candidate frame is assigned a heuristic visual utility score:

\[
\mathrm{FrameScore} = 0.6S + 120E + 80B + 60C
\]

where:

- \(S\) is Laplacian-variance sharpness,
- \(E\) is edge density estimated from Canny edges,
- \(B\) is global brightness variation,
- \(C\) is center-region brightness variation.

The highest-scoring frame is selected for visual caption generation. OCR-derived topic hints may also be added to the visual prompt in order to reduce hallucination. The resulting caption is treated as supporting evidence rather than as a guaranteed correct description.

### 3.8 Evidence Fusion and Source Ranking

The main design element of the proposed system is its heuristic evidence-fusion layer. The system receives up to four candidate sources:

1. transcript,
2. OCR,
3. vision caption,
4. optional user context.

Each source is cleaned, tokenized, compressed, and scored before prompt construction. The source score is based on content length, lexical diversity, longer informative words, meaningful-word count, source-specific bias, and penalties for noisy or very short text. The scoring logic may be summarized as:

\[
\mathrm{SourceScore} =
\mathrm{LengthScore}
+ \mathrm{DiversityScore}
+ \mathrm{LongWordScore}
+ \mathrm{MeaningfulWordScore}
+ \mathrm{SourceBias}
- \mathrm{NoisePenalty}
- \mathrm{ShortTextPenalty}
\]

The biases used in the present system reflect observed behavior in real-world clips:

| Source | Bias | Rationale |
|---|---:|---|
| Transcript | 0 | Audio is often weak or noisy in social media reels |
| OCR | +2 | Topic-bearing overlay text is frequently the strongest clue |
| Vision | +1 | Vision helps with scene grounding but may hallucinate |
| User context | +2 | Human context is usually intentional grounding input |

#### Vision Disagreement Handling

Vision receives additional scrutiny because local visual captioning can drift semantically. The system extracts keywords from the visual caption and compares them with transcript, OCR, and user-context keywords. If overlap with stronger text evidence is too low, a disagreement penalty is applied:

\[
\mathrm{AdjustedVisionScore} =
\mathrm{VisionScore} - \mathrm{VisionDisagreementPenalty}
\]

In stronger conflict cases, vision may be excluded entirely from the prompt context.

#### Ranked Evidence Construction

After scoring, the system ranks available sources:

1. highest-scoring source -> **Primary evidence**
2. close secondary sources -> **Supporting evidence**
3. weaker retained sources -> **Weak evidence**

This ranked structure is then passed to the language model. Therefore, the model sees a prioritized and curated evidence block rather than a raw concatenation of noisy text.

### 3.9 Low-Confidence Handling

Some videos present weak evidence across all modalities. For example, transcript may be meaningless, OCR may be partial, and vision may misinterpret the scene. The system therefore computes a low-confidence flag based on the highest available source score and the number of strong retained sources. If confidence is low, the generation prompt becomes more conservative and explicitly instructs the model to avoid hidden causes, unsupported mechanisms, or dramatic claims.

This can be summarized conceptually as:

\[
\mathrm{LowConfidence} = 1
\quad \text{if no strong source exists or top evidence is below threshold}
\]

This strategy improves reliability by preferring safe factual description over imaginative but unsupported explanation.

### 3.10 Local LLM Generation, Validation, and Fallback

The final hook, caption, and hashtags are generated by a local instruct model served through Ollama. Prompt engineering is used to request one hook, one caption, and one hashtag set. However, the system does not rely on prompting alone.

After generation, the output is:

1. parsed into hook, caption, and hashtags,
2. validated structurally,
3. scored heuristically,
4. either accepted, salvaged, or replaced by fallback output.

The output-ranking heuristic may be summarized as:

\[
\mathrm{OutputScore} =
\mathrm{HookFormatScore}
+ \mathrm{CaptionLengthScore}
+ \mathrm{HashtagScore}
+ \mathrm{ExplanationScore}
+ \mathrm{MeaningfulWordScore}
+ \mathrm{ContextOverlapScore}
- \mathrm{HedgePenalty}
- \mathrm{GenericHashtagPenalty}
- \mathrm{UnsupportedDriftPenalty}
- \mathrm{EmojiOverusePenalty}
\]

The most important semantic penalty is unsupported keyword drift. Let:

\[
\mathrm{UnsupportedKeywords} =
\mathrm{GeneratedKeywords} - \mathrm{ContextKeywords}
\]

and

\[
\mathrm{DriftRatio} =
\frac{|\mathrm{UnsupportedKeywords}|}{|\mathrm{GeneratedKeywords}|}
\]

If the generated output introduces too many concepts not grounded in ranked evidence, its score is reduced. The system generates a bounded number of candidates, scores them, and selects the best valid output. When no output is sufficiently reliable, a salvage or fallback path generates a simpler caption directly from the available evidence.

### 3.11 Reel Rendering

The final rendering stage combines the cropped video, generated hook overlay, branding assets, and localized source-watermark masking where needed. The overlay is composed using PIL/Pilmoji, and the final video is rendered through FFmpeg [4]. The design intentionally keeps rendering separate from caption generation so that layout and wording can evolve independently.

## 4. Results and Discussions

### 4.1 Evaluation Strategy

The system was evaluated at two levels:

1. **Substep benchmarking**, where individual components such as transcription, OCR, and visual captioning were compared against known datasets or representative benchmark samples.
2. **System-level fusion benchmarking**, where the fused pipeline was compared with single-modality variants on real-world production-style videos.

This two-level evaluation was chosen because the project is a modular system. A strong overall result depends not only on final generation quality but also on how well each signal extractor performs.

### 4.2 Transcription Benchmark

For audio transcription, representative samples were evaluated against LibriSpeech text and measured using Word Error Rate (WER). The observed average WER was **0.119**, which indicates reasonably strong alignment between the benchmark text and the produced transcript.

| Sample | WER |
|---|---:|
| Audio1 | 0.116 |
| Audio2 | 0.109 |
| Audio3 | 0.161 |
| Audio4 | 0.091 |
| **Average** | **0.119** |

This result suggests that the transcription pipeline, consisting of FFmpeg audio extraction and Whisper inference, does not itself introduce major degradation. However, benchmark-style clean speech should not be confused with real-world reel audio. In practical videos, multilingual speech, music, and noise frequently reduce transcript usefulness.

### 4.3 OCR Benchmark

OCR evaluation was conducted on selected representative ICDAR-style text samples because the dissertation system is not solving full scene-text detection; it is solving **semantic text extraction for downstream multimodal fusion**. The benchmark therefore compares raw Tesseract output with the proposed OCR pipeline that adds preprocessing and cleanup.

| Method | Precision | Recall | F1 Score |
|---|---:|---:|---:|
| Raw OCR | 0.250 | 0.417 | 0.312 |
| Proposed OCR pipeline | **0.857** | **0.500** | **0.632** |

The proposed OCR pipeline improves F1 substantially over raw OCR. The gain comes primarily from cleaning noisy fragments, suppressing duplicates, and extracting semantically relevant phrases rather than preserving every token verbatim. This is important because in social-media repurposing, a cleaner topical signal is often more useful than a fully exhaustive raw transcript of the frame.

### 4.4 Visual Caption Benchmark

The vision-captioning stage was evaluated on selected MSR-VTT-style samples using ROUGE-L and a simpler keyword-overlap score. The average ROUGE-L was low (**0.054**), whereas the average keyword score was more meaningful (**0.461**).

| Sample | ROUGE-L | Keyword Score |
|---|---:|---:|
| Video1 | 0.047 | 0.25 |
| Video2 | 0.047 | 0.33 |
| Video3 | 0.069 | 0.80 |
| **Average** | **0.054** | **0.461** |

The low ROUGE-L is not surprising because benchmark ground truths are brief while the generated captions are longer descriptive paragraphs. Keyword overlap is a better indicator in this context because the dissertation uses visual captioning as **semantic support**, not as the final output itself. These results show that the visual module can capture core scene concepts, but it is neither uniformly precise nor robust enough to dominate the generation process on its own.

### 4.5 Multimodal Fusion Benchmark

The strongest benchmark result comes from comparing transcript-only, OCR-only, vision-only, and fused generation on curated real-world production videos. Keyword overlap was used as the comparison metric.

| Video | Transcript | OCR | Vision | Fusion |
|---|---:|---:|---:|---:|
| video1.mp4 | 0.14 | 0.43 | 0.00 | 0.29 |
| video2.mp4 | 0.00 | 0.75 | 0.00 | 0.75 |
| video3.mp4 | 0.00 | 0.50 | 0.50 | 0.75 |
| **Average** | **0.048** | **0.560** | **0.167** | **0.595** |

These numbers support three important findings:

1. OCR is often the strongest standalone signal in repost-style videos.
2. Vision alone is inconsistent and may hallucinate or miss the intended concept.
3. Fusion provides the best overall average by combining complementary cues.

The system especially demonstrates value in cases where one modality fails completely. For example, in `video1`, vision produces no useful semantic overlap, but fusion still recovers a partially correct result by leveraging OCR and other context. In `video3`, fusion outperforms both OCR and vision individually because both modalities contribute compatible evidence.

### 4.6 Discussion of the Current System

#### 4.6.1 What Works Well

The present prototype demonstrates that a local-first multimodal pipeline is feasible for social media reel automation. The strongest aspects of the current system are:

1. **Modular architecture:** each stage can be inspected and improved independently.
2. **Explainable evidence fusion:** source ranking is understandable and debuggable.
3. **Strong OCR usefulness:** text-rich repost videos are handled effectively.
4. **Conservative reliability measures:** low-confidence prompting and output validation reduce some unsupported generations.
5. **Practical rendering pipeline:** the system produces an actual branded reel, not merely a text summary.

#### 4.6.2 Current Limitations

The current system also has clear limitations:

1. **Transcript variability:** multilingual or noisy audio reduces Whisper usefulness.
2. **Shallow visual understanding:** sampled-frame captioning is weaker than true temporal video reasoning.
3. **Heuristic dependence:** source scoring and validation are rule-based, not learned from large datasets.
4. **Residual OCR noise:** although improved, some source handles and repeated fragments can still leak through.
5. **Edge-case ambiguity:** some videos still require user context to avoid misleading captions.

#### 4.6.3 Interpretation of Results

The benchmark results indicate that the dissertation’s main contribution is not a single exceptionally strong model, but a **better coordinated system**. OCR is clearly powerful in text-rich clips, but OCR alone is not enough for every case. Vision is helpful when it aligns with text but risky when it conflicts. Transcript is useful when audio is meaningful but weak when the soundtrack is noisy or unrelated. The evidence-fusion layer therefore adds value by choosing what to trust rather than treating every modality equally.

Overall, the results support the dissertation claim that multimodal fusion improves robustness for short-form reel repurposing under local hardware constraints.

## 5. Conclusion

This dissertation presented the design and implementation of a local-first automated social media content creation system for converting source videos into branded short-form reels. The system integrates active-region detection, 9:16 reframing, audio extraction, Whisper-based transcription, OCR extraction and cleanup, sampled-frame visual captioning, heuristic evidence fusion, local LLM-based caption generation, and branded reel rendering.

The work demonstrates that an end-to-end local pipeline is practically achievable without relying heavily on cloud APIs. The strongest technical insight from the project is that semantic signal quality varies widely across reel-style videos. As a result, transcript, OCR, vision, and optional user guidance should not be trusted uniformly. The heuristic evidence-fusion layer addresses this by ranking source quality and constructing structured context before generation.

Benchmarking results show that the proposed pipeline is strongest when OCR-rich and visually meaningful cues are present, and that fusion outperforms single-modality baselines on the curated production-style set. At the same time, the system still faces limitations in multilingual speech, ambiguous scenes, and difficult low-signal videos.

In conclusion, the present work establishes a credible and working foundation for automated reel preparation using local AI components. Its contribution lies in system integration, evidence ranking, and reliability-oriented generation rather than in proposing a new foundation model. Future work can extend this foundation through stronger multilingual ASR, region-aware OCR, richer visual reasoning, larger benchmark sets, and more formal human evaluation protocols.

## 6. References

[1] Vaswani, A., et al., “Attention Is All You Need,” *Advances in Neural Information Processing Systems (NeurIPS)*, 2017.  
[2] Radford, A., et al., “Robust Speech Recognition via Large-Scale Weak Supervision,” *Proceedings of ICML*, 2023.  
[3] Li, D., et al., “Deep Video Reframing: Learning to Crop for Social Media via Saliency-Aware Reinforcement Learning,” *IEEE Transactions on Multimedia*, 2022.  
[4] FFmpeg Developers, “FFmpeg Documentation.” Available: https://ffmpeg.org  
[5] Tesseract OCR, “Tesseract OCR Documentation.” Available: https://tesseract-ocr.github.io/  
[6] OpenCV, “OpenCV Documentation.” Available: https://opencv.org/  
[7] OpenAI, “Whisper Documentation / OpenAI Whisper Repository.”  
[8] Hugging Face, “Transformers Documentation.”  

## 7. Appendices

### Appendix A: Figure Placement

The following diagrams should be included during final formatting:

1. **Figure 1:** Overall system architecture.
2. **Figure 2:** Detailed evidence-fusion engine.
3. **Figure 3:** Active-region detection flow.
4. **Figure 4:** OCR cleanup and signal-structuring pipeline.
5. **Figure 5:** Output validation and ranking flow.

### Appendix B: Supporting Material

The following material should be placed in the appendices instead of the main body when the final report needs to remain concise:

1. Detailed benchmark tables with full sample text and predictions.
2. Example OCR cleanup transformations from raw text to `topic_text`.
3. Example ranked prompt contexts for high-confidence and low-confidence cases.
4. Sample generated outputs before and after validation or salvage.
5. JSON or configuration examples used for reel rendering and overlay placement.
6. Additional screenshots of cropped video, watermark masking, and final reel output.

Keeping these materials in appendices helps maintain readability in the main report while still showing technical depth and implementation transparency.

## 8. Glossary

| Term | Meaning |
|---|---|
| Active region | Automatically detected content area likely to contain the main visual activity |
| Evidence fusion | Ranking and combining transcript, OCR, vision, and user context before prompting |
| Low-confidence mode | Conservative generation mode activated when evidence quality is weak |
| OCR cleanup | Removal of repeated, noisy, or branding-heavy text from raw OCR |
| Unsupported drift | Introduction of output concepts not grounded in available evidence |
| ASR | Automatic Speech Recognition, used for converting video audio into transcript text |
| OCR | Optical Character Recognition, used for extracting on-screen text from frames |
| VLM | Vision-Language Model, used here for sampled-frame scene description |
| LLM | Large Language Model, used for generating hook, caption, and hashtags |
| Primary evidence | Highest-scoring source selected during evidence fusion |
| Supporting evidence | Additional useful sources retained to supplement the primary source |
| Weak evidence | Lower-confidence retained sources that are still passed with caution |
