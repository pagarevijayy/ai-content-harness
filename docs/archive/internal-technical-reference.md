# Final Report Phase 1 Updates: Technical Scoring and Evaluation Details

This document contains copy-paste-ready sections to add into the final report without modifying the archived markdowns. The goal is to strengthen the report around:

1. preprocessing and cleanup details,
2. modality scoring logic,
3. evidence fusion mathematics,
4. prompt construction,
5. output validation and ranking,
6. evaluation methodology and benchmark setup.

---

## Suggested Placement in Final Report

Use these insertions as follows:

1. Add **Section A** under `4.4 OCR Extraction and Cleaning`.
2. Add **Section B** under `4.5 Vision Caption Generation`.
3. Replace or expand `4.6 Evidence Fusion` using **Section C**.
4. Expand `4.7 Low-Confidence Handling` using **Section D**.
5. Expand `4.8 Local LLM Text Generation` using **Section E**.
6. Add **Section F** under `5. Current Observations & Progress`, preferably after current observations.
7. Add **Section G** under `6. Future Plan` or as a new subsection before future plan.

---

# Section A: OCR Cleanup and Signal Structuring Details

The OCR module does not directly pass raw Tesseract output to the caption-generation stage. Raw OCR text from short-form videos is often noisy because it may contain source handles, repost credits, repeated title overlays, punctuation artifacts, or partial words caused by compression and motion blur. Therefore, the system performs several cleanup and signal-structuring steps before using OCR as evidence.

The OCR preprocessing pipeline operates as follows:

1. Sample frames from the original video at fixed intervals.
2. Convert each sampled frame to grayscale.
3. Resize the grayscale frame to improve text readability.
4. Apply Gaussian blur to reduce minor noise.
5. Apply Otsu thresholding to create a binary image.
6. Run Tesseract OCR on the processed frame.
7. Normalize whitespace and remove low-information artifacts.

After OCR extraction, the raw text is converted into structured OCR signals:

1. `topic_text`: the most useful topic-bearing phrase or sentence.
2. `category_hints`: short category-level cues such as science, news, technology, physics, or health.
3. `branding_noise`: source handles, credits, or platform-related noise when detected.

The cleanup logic is heuristic and explainable. It includes:

1. removing obvious URLs, handles, source labels, and platform boilerplate,
2. removing very short OCR fragments,
3. detecting repeated source prefixes,
4. preserving concise topic phrases,
5. removing duplicated or near-duplicated OCR chunks,
6. using string similarity to avoid repeated variants of the same title.

For near-duplicate handling, the implementation uses a similarity score based on `SequenceMatcher`. If two OCR chunks are highly similar, only one version is retained. This helps reduce repeated overlays such as the same title appearing across many sampled frames.

This design is intentionally lightweight. A learned OCR-cleanup model could be used in the future, but the current implementation favors deterministic, interpretable rules that can be explained and debugged.

---

# Section B: Visual Frame Selection and Vision Captioning Details

The vision module does not perform true temporal video understanding. Instead, it uses sampled-frame image understanding as a practical local-hardware compromise.

Candidate frames are selected from multiple anchor points in the video. Each candidate frame is scored using visual quality heuristics:

```text
FrameScore =
    0.6 × Sharpness
  + 120 × EdgeDensity
  + 80 × BrightnessVariation
  + 60 × CenterBrightnessVariation
```

Where:

1. `Sharpness` is estimated using variance of the Laplacian.
2. `EdgeDensity` is computed from Canny edge detection.
3. `BrightnessVariation` measures contrast variation in the frame.
4. `CenterBrightnessVariation` gives additional weight to information near the central portion of the frame.

The intuition is that useful frames are usually sharper, visually structured, and contain meaningful contrast. This does not guarantee semantic correctness, but it avoids blindly captioning a random or blurred frame.

The selected frame is resized before inference to reduce memory usage. OCR context may also be passed as a textual hint to the vision backend. This is useful because small local vision-language models can hallucinate or misinterpret visual scenes. OCR hints help ground the visual description when source overlays contain useful topic information.

The current system supports pluggable vision backends such as SmolVLM, Moondream, and BLIP. Based on practical testing, stronger vision models can improve scene understanding but increase memory pressure. Therefore, the implemented system treats vision captioning as one evidence source, not as the sole source of truth.

---

# Section C: Evidence Fusion and Input Source Scoring

The caption-generation stage receives four possible evidence sources:

1. transcript from speech,
2. OCR topic text and category hints,
3. visual caption,
4. optional user guidance.

The system does not concatenate all sources blindly. Instead, each source is cleaned, compressed, scored, and ranked.

## C.1 Source Quality Score

Each source is assigned a heuristic score:

```text
SourceScore =
    LengthScore
  + DiversityScore
  + LongWordScore
  + MeaningfulWordScore
  + SourceBias
  - FillerPenalty
  - ShortTextPenalty
  - GenericContextPenalty
```

The scoring components are:

| Component | Meaning |
|---|---|
| `LengthScore` | Rewards sources with enough usable words |
| `DiversityScore` | Rewards sources with higher lexical diversity |
| `LongWordScore` | Rewards sources with several content-heavy words |
| `MeaningfulWordScore` | Rewards non-stopword content words |
| `SourceBias` | Adds practical prior based on source reliability |
| `FillerPenalty` | Penalizes low-information terms such as filler speech or social media noise |
| `ShortTextPenalty` | Penalizes very short sources |
| `GenericContextPenalty` | Penalizes generic user context such as “make a good caption” |

Current source bias values are:

| Source | Bias |
|---|---|
| Transcript | `0` |
| OCR | `+2` |
| Vision | `+1` |
| User Context | `+2` |

OCR receives a positive bias because testing showed that repost-style educational clips often contain their strongest topic clue in on-screen text. User context also receives a positive bias because it is usually intentional human guidance.

## C.2 Vision Disagreement Penalty

Vision is treated carefully because small local vision models can hallucinate. The system compares vision keywords with transcript, OCR, and user-context keywords.

Let:

```text
VisionKeywords = keywords extracted from visual caption
TextKeywords = keywords extracted from transcript, OCR, and user context
OverlapRatio = |VisionKeywords ∩ TextKeywords| / |VisionKeywords|
```

If vision has very low overlap with stronger text evidence, a penalty is applied:

```text
AdjustedVisionScore = VisionScore - VisionPenalty
```

In stronger contradiction cases, the visual evidence may be dropped from the prompt entirely. This prevents a misleading visual caption from overriding stronger OCR or transcript evidence.

## C.3 Evidence Ranking

After scoring:

1. Sources with score above a minimum threshold are retained as useful evidence.
2. Sources are sorted by descending score.
3. The top source is labeled `Primary evidence`.
4. Other close-scoring sources are labeled `Supporting evidence`.
5. Lower-scoring sources are labeled `Weak evidence`.

This ranked evidence is passed to the language model as structured context. The LLM therefore receives an ordered view of the available signals rather than a noisy flat text dump.

Example prompt context:

```text
Primary evidence (On-screen topic text): ammonium dichromate volcano
Supporting evidence (Visual scene): volcano-like chemical reaction with orange foam
Weak evidence (Spoken content): noisy or low-information transcript
```

This structure improves explainability and reduces the chance that weak sources dominate the final caption.

---

# Section D: Low-Confidence Detection

Some videos have weak or contradictory evidence across all modalities. For example:

1. transcript may be noisy or unrelated,
2. OCR may contain only a partial title,
3. vision may misinterpret the scene,
4. no user context may be available.

To handle such cases, the system marks the input as low-confidence when evidence scores are weak or when no strong source is available.

The system uses a rule similar to:

```text
LowConfidence = True
if TopEvidenceScore < StrongEvidenceThreshold
or if no strong source is available and only limited useful evidence exists
```

When low-confidence mode is active, the prompt instructs the LLM to:

1. stay plain and factual,
2. avoid unsupported explanations,
3. avoid hidden cause or motive inference,
4. describe only what is directly supported by available evidence.

This design reduces the risk of confident but incorrect captions. It is especially useful for ambiguous process videos and noisy reposts.

---

# Section E: Output Validation, Ranking, and Fallback Logic

The system does not directly trust the first LLM output. After generation, the returned text is parsed, validated, scored, and selected.

## E.1 Prompt Constraints

The prompt asks the model to produce:

1. one hook,
2. one caption,
3. exactly one hashtag set.

It also instructs the model to:

1. avoid unsupported claims,
2. avoid generic filler,
3. prefer concrete nouns from the evidence,
4. keep the caption complete,
5. avoid mentioning source handles or credits,
6. use conservative wording in low-confidence cases.

## E.2 Post-Generation Parsing

The output is parsed into:

```text
Hook:
Caption:
Hashtags:
```

If the output does not follow this structure, the system attempts to recover the fields from line-level patterns.

## E.3 Structural Validation

The output is considered structurally valid only if:

1. the hook has acceptable length,
2. the caption has acceptable length,
3. the hashtag count is within the expected range,
4. the caption is not incomplete,
5. the hook and caption do not contain obvious formatting artifacts.

The system specifically rejects captions that end mid-sentence or do not form a complete thought.

## E.4 Output Scoring

Valid outputs are ranked using a heuristic score:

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

The score rewards:

1. appropriate hook length,
2. appropriate caption length,
3. relevant hashtags,
4. explanatory wording,
5. meaningful content words,
6. overlap with ranked evidence.

The score penalizes:

1. excessive hedging,
2. generic hashtags,
3. too many unsupported generated keywords,
4. too many emojis,
5. low overlap with context.

## E.5 Unsupported Keyword Drift

Unsupported keyword drift is used to reduce hallucinated or irrelevant outputs.

Let:

```text
ContextKeywords = keywords from ranked evidence
GeneratedKeywords = keywords from hook and caption
UnsupportedKeywords = GeneratedKeywords - ContextKeywords
DriftRatio = |UnsupportedKeywords| / |GeneratedKeywords|
```

If the generated output introduces too many unsupported keywords, it receives a penalty:

```text
UnsupportedDriftPenalty = f(UnsupportedKeywords, DriftRatio)
```

This does not automatically reject the output, but it makes that candidate less likely to be selected.

## E.6 Candidate Selection

The system currently generates a bounded number of candidates rather than looping indefinitely. Each candidate is:

1. parsed,
2. validated,
3. scored,
4. ranked.

The best-scoring valid candidate is selected.

If no valid candidate is available, the system uses salvage and fallback logic.

## E.7 Salvage and Fallback

Salvage logic attempts to:

1. clean malformed hook text,
2. retain only complete caption sentences,
3. generate fallback hashtags if necessary,
4. produce a safer context-derived caption.

Fallback logic is used when generated outputs are not reliable. In this case, the system produces a simpler and safer output instead of returning an overconfident wrong answer.

---

# Section F: Evaluation Methodology and Benchmark Dataset Plan

The final evaluation will use a small curated benchmark dataset of short-form videos selected from multiple content categories. The purpose is not to claim state-of-the-art video understanding, but to evaluate whether the proposed multimodal fusion pipeline performs better than simpler single-source baselines.

## F.1 Proposed Benchmark Categories

The benchmark set will include representative videos from categories such as:

| Category | Example Type | Reason for Inclusion |
|---|---|---|
| Science explainer | infant depth perception | Tests transcript + OCR usefulness |
| Chemistry experiment | ammonium dichromate volcano | Tests OCR-dominant understanding |
| Puzzle / math | Knight’s Tour | Tests on-screen topic text and visual grounding |
| DIY / reuse | empty cylinder stove | Tests ambiguous process videos |
| News / reporting | LPG shortage clip | Tests transcript + OCR over visual evidence |
| Medical / rescue | steel bowl rescue clip | Tests noisy OCR and misleading vision |

## F.2 Baseline Comparisons

To make the evaluation more rigorous, the proposed fused system can be compared against simpler baselines:

1. `Transcript-only generation`
2. `OCR-only generation`
3. `Vision-only generation`
4. `Full fused system generation`
5. Optional: `Fused system with user context`

This allows the report to show whether multimodal fusion improves reliability compared with using only one source.

## F.3 Human Evaluation Rubric

Primary output quality will be evaluated using a structured human rubric:

| Criterion | Score Range | Meaning |
|---|---|---|
| Topic correctness | 1-5 | Does the system identify the correct video topic? |
| Hook relevance | 1-5 | Is the hook attention-worthy and aligned with the topic? |
| Caption factuality | 1-5 | Does the caption avoid unsupported claims? |
| Caption usefulness | 1-5 | Does the caption add useful explanation or insight? |
| Hashtag relevance | 1-5 | Are hashtags specific and topic-aligned? |
| Publishability | 1-5 | Would the output be acceptable for posting with minimal edits? |

The final quality score can be computed as:

```text
QualityScore =
    TopicCorrectness
  + HookRelevance
  + CaptionFactuality
  + CaptionUsefulness
  + HashtagRelevance
  + Publishability
```

Maximum score = `30`.

## F.4 Technical Metrics

Along with human scoring, the following technical metrics will be recorded:

1. end-to-end runtime,
2. transcription time,
3. OCR extraction time,
4. vision-captioning time,
5. LLM generation time,
6. final render time,
7. whether low-confidence mode was triggered,
8. whether user context was needed.

## F.5 Modality Usefulness Annotation

For each video, modality usefulness will also be marked as:

| Modality | Usefulness Values |
|---|---|
| Transcript | Low / Medium / High |
| OCR | Low / Medium / High |
| Vision | Low / Medium / High |
| User Context | Not Used / Helpful / Required |

This directly supports the system’s core claim that different video types depend on different modalities.

## F.6 Evaluation Rationale

Automatic metrics such as BLEU or ROUGE are not sufficient for this task because social media captions do not have a single correct reference answer. Therefore, the primary evaluation is human-centered. The rubric evaluates correctness, usefulness, factuality, and publishability, which are more aligned with the actual goal of the system.

The evaluation strategy is therefore:

```text
Primary evaluation: structured human rubric
Secondary evaluation: runtime and modality usefulness observations
Baseline comparison: transcript-only, OCR-only, vision-only, fused system
```

This gives a clear and defensible evaluation methodology for the final report.

---

# Section G: Suggested Future Work Additions

The following future-work points can be added to the final report:

1. Build a larger benchmark dataset across more video categories.
2. Compare the fused system against transcript-only, OCR-only, and vision-only baselines.
3. Add automatic confidence reporting for each generated output.
4. Improve multilingual ASR performance using larger Whisper models or language-specific ASR models.
5. Improve OCR by detecting text-bearing regions before running Tesseract.
6. Add a lightweight human review interface for low-confidence outputs.
7. Explore hybrid local-plus-cloud operation for difficult edge cases.
8. Convert the final dissertation into a technical paper focused on local-first multimodal content automation.

---

# Short Viva-Ready Explanation of Scoring

If asked in viva, the scoring can be explained as:

> The system scores each modality using heuristic signals such as amount of content, lexical diversity, meaningful-word count, source-specific reliability bias, and noise penalties. OCR and user context receive a positive bias because they often provide strong topic clues. Vision is additionally checked for agreement with OCR, transcript, and user context. After ranking, the strongest signal becomes primary evidence, and the others become supporting or weak evidence. The LLM output is also validated and scored using format, relevance, context overlap, hashtag quality, and unsupported keyword drift. If confidence is low, the system shifts to safer factual generation instead of producing overconfident explanations.
