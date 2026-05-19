# Dissertation Viva Preparation - 30 Minutes

## 1. Your Core Story

One clear sentence:

> My dissertation designs and implements a local-first multimodal pipeline that converts source videos into branded short-form social media reels by combining active-region cropping, audio transcription, OCR, visual captioning, evidence fusion, local LLM generation, and final video rendering.

The important framing:

- This is not a new foundation model.
- This is not only video captioning.
- This is an end-to-end applied system for social media content repurposing.
- The main research contribution is the coordinated multimodal pipeline and evidence-driven fusion strategy under practical local hardware constraints.

## 2. Recommended 30-Minute Viva Flow

Assume around 18-20 minutes for presentation and 10-12 minutes for questions.

| Time | Slides | Focus |
| --- | --- | --- |
| 0:00-1:00 | 1 | Title and one-line contribution |
| 1:00-3:00 | 2-3 | Problem statement and objectives |
| 3:00-5:00 | 4-5 | Architecture and design choices |
| 5:00-8:00 | 6 | Active-region detection and cropping |
| 8:00-11:00 | 7 | Audio, OCR, and vision extraction |
| 11:00-14:00 | 8-9 | Evidence fusion and LLM generation |
| 14:00-15:30 | 10 | Rendering and final output |
| 15:30-18:30 | 11-13 | Evaluation and benchmark results |
| 18:30-20:00 | 14-17 | Examples, limitations, conclusion, future work |
| 20:00-30:00 | 18 | Questions |

If the panel asks questions during the presentation, shorten Slides 14-17 and preserve time for results.

## 3. Opening Script

Good morning respected panel members. My dissertation is titled "Design and Implementation of an Automated Social Media Content Creation System using Advanced Computer Vision and Natural Language Processing Techniques."

The work addresses a practical problem: long or source videos are often not directly suitable for short-form social media publishing. They need to be reframed into vertical format, interpreted, captioned, branded, and rendered. Doing this manually is repetitive and inconsistent.

My system solves this using a local-first multimodal pipeline. It detects the active video region, crops the video, extracts information from audio, on-screen text, and visual frames, ranks these signals using evidence fusion, generates hook, caption, and hashtags using a local LLM, and finally renders a branded reel.

The key idea is that no single modality is always reliable. Some videos are explained best by OCR, some by audio, some by visual content, and some require combining all signals. Therefore, the system ranks and fuses evidence instead of blindly concatenating everything.

## 4. Slide-Wise Speaking Notes

### Slide 2: Problem Statement

Say:

The problem is not just generating a caption. The real problem is end-to-end reel preparation. A source video must be converted into a platform-ready output with correct framing, relevant textual content, and branding. The semantic clues may come from audio, on-screen text, or the visual scene, and their reliability varies across videos.

Expected question:

**Why is this a research problem and not just automation?**

Answer:

Because the central challenge is multimodal understanding and reliability. If the system trusts only the transcript, it fails when audio is irrelevant. If it trusts only vision, it can hallucinate. If it trusts only OCR, it may miss visual context. The research component is designing a robust multimodal pipeline that decides which evidence to trust for each video.

### Slide 3: Objectives

Say:

The objectives were implementation-oriented and evaluation-oriented. I wanted to build a working pipeline, not only a proof of concept. The system performs cropping, transcription, OCR, visual captioning, evidence fusion, local LLM generation, and rendering. I also evaluated submodules and the fused pipeline.

Expected question:

**What is your main contribution?**

Answer:

The main contribution is a modular local-first multimodal reel-generation pipeline with evidence-driven fusion. It integrates multiple existing models and tools into a practical workflow and improves robustness by ranking transcript, OCR, vision, and optional context before generation.

### Slide 4: Architecture

Say:

The pipeline has four layers: preprocessing, multimodal understanding, fusion and generation, and rendering. Each stage produces intermediate output, so the system is inspectable and debuggable.

Expected question:

**Why did you make it modular?**

Answer:

Because each component can fail independently and may need replacement. For example, Whisper can be replaced by another ASR model, Tesseract by another OCR engine, and the local LLM by a stronger model. Modularity also helped benchmark individual stages.

### Slide 6: Active Region Detection

Say:

The active-region module samples frames, converts them to grayscale, computes temporal variance, thresholds the activity map, extracts contours, and selects the largest contour as the active region. This is lightweight and explainable.

Expected question:

**Why use temporal variance instead of a deep saliency model?**

Answer:

The goal was practical local execution. Temporal variance captures changing regions of the video and works well for many repost-style videos where the meaningful content is in the active moving area. A deep saliency model may improve accuracy, but it increases compute cost and reduces explainability.

Expected question:

**Where can this fail?**

Answer:

It can fail when the background has more motion than the subject, when the important content is static, or when multiple regions are active. In such cases, future work could use object detection, face detection, or learned saliency.

### Slide 7: Multimodal Signal Extraction

Say:

The system extracts three main evidence sources. Audio is transcribed using Whisper. OCR is performed on the original video because overlay text may be outside the cropped area. Vision captioning is performed on sampled frames from the cropped video because it should describe the retained content.

Expected question:

**Why OCR on original video but vision on cropped video?**

Answer:

OCR on the original video preserves all source overlay text, including labels or titles that may be near edges. Vision captioning on the cropped video focuses the model on the region that will actually appear in the final reel.

Expected question:

**Why is OCR important in your system?**

Answer:

In many short-form or repost-style videos, the strongest semantic clue is on-screen text. The benchmark confirms this: OCR-only achieved an average keyword overlap of 0.560, much higher than transcript-only at 0.048 and vision-only at 0.167.

### Slide 8: Evidence Fusion

Say:

The fusion module scores each source using content amount, lexical diversity, meaningful-word count, source bias, and noise penalties. It then ranks evidence into primary, supporting, and weak sources. Vision can be penalized when it conflicts with stronger text evidence.

Expected question:

**Why not just concatenate all modalities and send them to the LLM?**

Answer:

Blind concatenation can amplify noise. If the vision model hallucinates or the transcript is unrelated, the LLM may generate an incorrect caption. Ranking evidence before generation gives the LLM a clearer instruction about which sources are reliable.

Expected question:

**Is your fusion learned or rule-based?**

Answer:

It is rule-based. This was intentional because the project focused on local feasibility and explainability with limited data. A learned fusion model would require a larger annotated dataset, which is listed as future work.

### Slide 9: LLM Generation

Say:

The local LLM receives structured evidence and generates a hook, caption, and hashtags. The output is validated for hook length, caption completeness, hashtag count, and overall quality. Weak outputs are salvaged or replaced by fallback behavior.

Expected question:

**Why use a local LLM?**

Answer:

Local execution supports privacy, lower recurring cost, offline experimentation, and easier control over the pipeline. The tradeoff is that local models may be weaker than cloud models, so the system compensates using structured prompts and validation.

Expected question:

**How do you control hallucination?**

Answer:

The system limits hallucination by ranking evidence, explicitly marking weak evidence, penalizing conflicting vision outputs, validating generated outputs, and using fallback behavior when confidence is low. It does not eliminate hallucination completely, but it reduces the chance of trusting an unreliable source.

### Slides 11-13: Evaluation

Say:

Evaluation was done at two levels: submodule benchmarking and system-level fusion benchmarking. For transcription, the average WER was 0.119. For OCR, preprocessing and semantic cleanup improved F1 from 0.312 to 0.632. For vision captioning, ROUGE-L was low at 0.054 because generated captions were more descriptive than ground truth, but keyword score was 0.461, showing semantic usefulness.

For fusion, the average keyword overlap was: transcript-only 0.048, OCR-only 0.560, vision-only 0.167, and fusion 0.595. So fusion performed best overall.

Expected question:

**Why is the vision ROUGE-L score so low?**

Answer:

ROUGE-L depends on lexical overlap and sequence similarity. The ground truth captions were short, such as "baseball player hits ball", while the model generated longer descriptive captions. This reduces ROUGE-L even when the semantic content is partly correct. Therefore, keyword overlap was also used.

Expected question:

**Your fusion score is only slightly better than OCR. Is fusion still useful?**

Answer:

Yes, because OCR dominates in the selected text-rich videos, but fusion improves robustness across cases. In the Knight's Tour example, OCR and vision individually scored 0.50, while fusion scored 0.75. Fusion also helps when one modality fails completely. The goal is not always large improvement over the strongest modality, but reliable behavior across varied inputs.

Expected question:

**Is the benchmark dataset large enough?**

Answer:

No, the benchmark is limited and should be expanded. The current evaluation demonstrates feasibility and gives evidence of module behavior, but a larger dataset and human evaluation rubric would be needed for stronger generalization claims.

### Slide 15: Limitations

Say:

The main limitations are noisy or multilingual audio, weak temporal reasoning in sampled-frame vision, rule-based fusion, residual OCR noise, and the need for user context in difficult clips.

Strong answer pattern:

This is a limitation of the current implementation, not of the overall architecture. Because the system is modular, stronger ASR, OCR, vision, or fusion models can be inserted later.

### Slide 16: Conclusion

Say:

The work successfully demonstrates a local-first multimodal system for automated reel preparation. The key result is that evidence-driven multimodal fusion improves robustness over relying on transcript, OCR, or vision alone. The pipeline produces a usable final video output, not only metadata.

## 5. Most Likely Viva Questions and Strong Answers

### Q1. What exactly is novel in your dissertation?

The novelty is in the system-level design and integration: a local-first pipeline that performs active-region cropping, multimodal extraction, evidence ranking, local LLM generation, and final reel rendering. The individual models are existing tools, but the contribution is how they are coordinated and evaluated for automated social media repurposing.

### Q2. Why did you choose this topic?

Short-form video production is common but repetitive. Existing source videos require cropping, interpretation, captions, hooks, hashtags, and branding. This made it a good applied problem where computer vision, NLP, and generative AI can be combined into one practical workflow.

### Q3. Why did OCR outperform transcript and vision?

The production videos used in the benchmark are text-rich. In such videos, the on-screen text often directly states the topic, while audio may be unrelated and vision may describe generic visual objects without understanding the concept. Therefore OCR had the strongest standalone score.

### Q4. If OCR is strongest, why use audio and vision?

OCR is not always available or clean. Audio can explain context when no text is present. Vision can identify objects, scenes, and actions. Fusion is useful because the strongest modality changes depending on the video.

### Q5. What happens when modalities conflict?

The system scores and ranks evidence sources. Textual sources such as OCR and transcript are usually trusted more when they contain meaningful topic words. Vision is treated cautiously because lightweight vision models can hallucinate or provide generic descriptions. Conflicting weak evidence is penalized.

### Q6. What are the main algorithms used?

For cropping, temporal pixel variance and contour detection are used. For OCR, frame preprocessing and Tesseract are used. For ASR, Whisper is used. For vision, sampled-frame captioning is used. For generation, a local instruct LLM through Ollama is used. For rendering, FFmpeg and PIL/Pilmoji are used.

### Q7. Why did you use keyword overlap for fusion evaluation?

The system output is semantic and generative, so exact string matching is too strict. Keyword overlap checks whether the generated caption captures essential concepts from the ground truth, such as "ammonium", "dichromate", "volcano", or "knight", "chessboard", "sequence".

### Q8. What is the difference between captioning and your system?

Captioning only describes content. This system performs the full reel-preparation workflow: crop, analyze multimodal evidence, generate social-media-ready hook/caption/hashtags, apply branding, and render the final video.

### Q9. Could this work in real time?

The current implementation is offline/batch-oriented. Some modules, such as frame sampling and cropping, are lightweight, but ASR, vision captioning, and local LLM generation add latency. With optimization, caching, and faster models, near-real-time processing may be possible, but real-time was not the objective.

### Q10. What are the ethical or legal concerns?

The system should be used only with authorized source videos. It can help reduce repetitive editing work, but generated captions should still be reviewed before publishing, especially for sensitive topics. A local-first pipeline also helps privacy because media does not need to be sent to external APIs.

### Q11. What would you improve first?

I would improve evaluation first by adding a larger, more diverse benchmark and human scoring for relevance, factuality, and social-media quality. Technically, I would add region-aware OCR and better temporal video understanding.

### Q12. How do you measure final reel quality?

The current evaluation measures semantic correctness through submodule and fusion metrics. Final reel quality can be further evaluated using human ratings for relevance, hook quality, visual framing, brand consistency, readability, and publishability.

## 6. Numbers to Memorize

| Area | Result |
| --- | --- |
| Transcription average WER | 0.119 |
| Raw OCR F1 | 0.312 |
| Proposed OCR F1 | 0.632 |
| Vision ROUGE-L | 0.054 |
| Vision keyword score | 0.461 |
| Transcript-only fusion score | 0.048 |
| OCR-only fusion score | 0.560 |
| Vision-only fusion score | 0.167 |
| Proposed fusion score | 0.595 |

Interpretation to remember:

- Lower WER is better.
- Higher F1 is better.
- ROUGE-L is low because outputs are descriptive and ground truths are short.
- OCR is strongest in text-rich videos.
- Fusion is best overall because it improves robustness.

## 7. Defense Lines for Weak Points

### Small benchmark size

The current benchmark demonstrates feasibility and module behavior. A larger dataset is future work. The system is modular, so the evaluation can be scaled without redesigning the pipeline.

### Rule-based fusion

Rule-based fusion was selected for explainability and local feasibility. It makes the decision process inspectable. A learned fusion model would be valuable later, but it requires more labeled training data.

### Vision hallucination

The system recognizes this risk and does not blindly trust vision. Vision is useful as supporting evidence, but it is penalized when it conflicts with stronger text evidence.

### Local model limitations

Local models reduce cost and improve privacy, but they are weaker than some cloud models. The pipeline compensates using structured prompts, validation, and fallback behavior.

### OCR-biased results

The evaluated production videos are text-rich, so OCR performs strongly. This is realistic for many social media clips. However, the architecture does not depend only on OCR and can use audio or vision when text is absent.

## 8. Closing Script

To conclude, this dissertation demonstrates that automated social media reel creation can be approached as a multimodal pipeline rather than as a single caption-generation task. The system integrates active-region cropping, ASR, OCR, visual captioning, evidence fusion, local LLM generation, and rendering into a working local-first workflow.

The evaluation shows that individual modalities vary in reliability, with OCR performing strongly in text-rich cases, while the proposed fusion approach gives the best overall robustness. The main contribution is therefore an evidence-driven, modular, and practical system for transforming source videos into branded short-form content under local hardware constraints.

Thank you.

