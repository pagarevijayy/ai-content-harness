# Refined Replacement Text for Sections 4.4 to 4.8

Use this as a **replacement** for the existing `4.4` to `4.8` sections in the final report.  
This version is intentionally shorter than the detailed phase-1 note, but still includes the technical scoring, cleanup, evidence fusion, and validation details requested in feedback.

---

## 4.4 OCR Extraction, Cleanup and Signal Structuring

OCR is performed on sampled frames from the original source video because source overlays often contain the strongest topic clue. Before OCR, each selected frame is preprocessed using grayscale conversion, resizing, mild denoising through Gaussian blur, and Otsu thresholding. This improves character contrast and helps Tesseract read compressed or low-contrast video text more reliably.

The raw OCR output is not passed directly to the caption generator because source videos often contain repeated titles, repost handles, credits, short noisy fragments, and duplicated text across frames. The OCR cleanup stage therefore applies lightweight heuristic filtering. It removes obvious handles and source-credit patterns, filters low-information fragments, collapses repeated phrases, and uses string-similarity checks to avoid keeping multiple near-identical versions of the same text.

The cleaned OCR output is structured into three signals:

1. `topic_text`: the main topic-bearing text extracted from the video.
2. `category_hints`: short category clues such as science, news, technology, physics, or health.
3. `branding_noise`: source handles, credits, or platform-related noise when detected.

This structuring makes OCR more explainable than a raw text dump and helps the evidence-fusion stage decide whether OCR should dominate, support, or be ignored.

---

## 4.5 Vision Caption Generation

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

---

## 4.6 Evidence Fusion and Input Source Scoring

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

| Source | Bias |
|---|---|
| Transcript | `0` |
| OCR | `+2` |
| Vision | `+1` |
| User context | `+2` |

Vision receives additional treatment because local vision models can hallucinate. The system compares keywords from the visual caption with transcript, OCR, and user-context keywords. If vision has very low overlap with stronger text evidence, its score is reduced. In stronger conflict cases, vision can be removed from the prompt context.

This can be summarized as:

```text
AdjustedVisionScore = VisionScore - VisionDisagreementPenalty
```

After scoring, the system ranks the available evidence:

1. highest-scoring source becomes `Primary evidence`,
2. close secondary sources become `Supporting evidence`,
3. weaker retained sources become `Weak evidence`.

This ranked evidence is then passed to the language model. Therefore, the model receives a structured context instead of an unorganized mixture of transcript, OCR, and vision text.

---

## 4.7 Low-Confidence Handling

Some videos contain weak or contradictory evidence across all modalities. For example, the transcript may be noisy, OCR may contain only a partial topic phrase, and vision may misinterpret the scene. To handle such cases, the system marks the input as low-confidence when no strong evidence source is available or when useful evidence is limited.

The low-confidence decision can be summarized as:

```text
LowConfidence = True
if TopEvidenceScore is below threshold
or if no strong evidence source is available
```

When low-confidence mode is active, the prompt is made more conservative. The language model is instructed to avoid unsupported explanations, hidden causes, or dramatic claims, and to describe only what is directly supported by the available evidence. This prevents the system from producing confident but false captions when the input signals are weak.

---

## 4.8 Local LLM Text Generation, Output Validation and Ranking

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
