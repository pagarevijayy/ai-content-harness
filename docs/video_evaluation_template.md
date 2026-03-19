# Video Evaluation Template

Use this sheet while testing multiple videos so model and pipeline decisions are based on evidence, not one sample.

## Suggested Scale

- `Low`
- `Medium`
- `High`

For final output quality, you can also use:
- `Poor`
- `Okay`
- `Good`
- `Strong`

## Evaluation Table

| Video ID | Category | Transcript Usefulness | OCR Usefulness | Vision Usefulness | Dominant Signal | Hook Quality | Caption Quality | Hashtag Quality | Runtime | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| video1 | science explainer | High | High | Medium | OCR + transcript | Okay | Okay | Okay | ~40s full pipeline | Baby / glass-floor example. OCR and transcript were both useful. Vision varied by backend; Moondream was best, SmolVLM often hallucinated. |
| video2 | chemistry experiment | Low | High | High | OCR + vision | Pending | Pending | Pending | Vision-only test | Ammonium dichromate volcano. Transcript was unusable noise. OCR-guided vision recovered the correct experiment well. |
| video3 | math / chess puzzle | Low | High | High | OCR + vision | Pending | Pending | Pending | Vision-only test | Knight's Tour example. OCR gave the core puzzle topic. Vision caption stayed aligned to that topic and was useful. |
| video4 | DIY / fabrication / reuse | Low | Medium | Low | OCR | Pending | Pending | Pending | Vision-only test | Empty-cylinder stove / reuse video. Transcript unusable. OCR gave a partial clue. Vision misread the scene as soil or mud handling. |
| video5 | news / reporting | Medium | High | Low | OCR + transcript | Pending | Pending | Pending | Vision-only test | LPG shortage / supply-stability example. OCR and transcript carried topic meaning; vision mostly described the presenter. |

## Detailed Per-Video Notes

### Video ID:
- Category: science explainer
- Short description: Baby hesitates on a glass floor, illustrating early depth perception / fear of heights.
- Transcript summary: Strong. Transcript explicitly mentioned instinctive fear of heights, infant hesitation, and the idea that the scene may be unsafe.
- OCR summary: Strong. OCR extracted the topic about babies stopping on a glass floor and linked it to depth perception / fear of heights.
- Vision caption summary: Mixed. Better backends recovered baby + glass floor, but lighter models often hallucinated chessboard / game-like scenes.
- Final hook: Pending final evaluation run
- Final caption: Pending final evaluation run
- Final hashtags: Pending final evaluation run
- What worked: OCR + transcript together gave strong topic grounding. OCR-guided prompting improved visual captioning.
- What failed: SmolVLM and BLIP were not reliable for subtle scene understanding on this clip.
- Best modality: OCR + transcript
- Improvement idea: Use Moondream as quality mode for subtle science clips where scene semantics matter.

---

### Video ID:
- Category: chemistry experiment
- Short description: Ammonium dichromate volcano experiment with bright orange eruption and lab setting.
- Transcript summary: Poor. Whisper output was mostly unusable multilingual/noisy text.
- OCR summary: Strong. OCR captured `ammonium dichromate volcano` cleanly.
- Vision caption summary: Strong. OCR-guided vision described a volcano-like experiment, orange-red eruption, and people in lab coats.
- Final hook: Pending full pipeline run
- Final caption: Pending full pipeline run
- Final hashtags: Pending full pipeline run
- What worked: OCR-guided vision substantially reduced hallucination and grounded the model to the actual experiment.
- What failed: Transcript did not contribute meaningful context.
- Best modality: OCR, then vision
- Improvement idea: Test full pipeline output quality and check if caption generation correctly turns this context into an informative chemistry reel caption.

---

### Video ID:
- Category: math / chess puzzle
- Short description: Knight's Tour sequence on a chessboard, where the knight must visit every square exactly once.
- Transcript summary: Poor. Audio transcription was noisy and not useful.
- OCR summary: Strong. OCR captured the Knight's Tour puzzle statement clearly.
- Vision caption summary: Good. Vision caption stayed aligned with the OCR hint and described the chessboard puzzle correctly, though with some repetition.
- Final hook: Pending full pipeline run
- Final caption: Pending full pipeline run
- Final hashtags: Pending full pipeline run
- What worked: OCR-guided vision recovered the actual puzzle topic even when transcript was unusable.
- What failed: Category hints remained a bit generic (`science`) instead of something closer to math / puzzle / chess.
- Best modality: OCR
- Improvement idea: Expand category hint vocabulary with `math`, `chess`, and `puzzle` so downstream caption generation can specialize hashtags and framing more accurately.

---

### Video ID:
- Category: DIY / fabrication / reuse
- Short description: A person appears to be reusing an empty cylinder to make a stove or stove-like setup.
- Transcript summary: Poor. Audio transcription was essentially unusable.
- OCR summary: Medium. OCR captured a partial but useful clue: `man reuses empty cylinder make stove`.
- Vision caption summary: Weak. Vision misread the scene as hands holding mud/soil in a natural environment.
- Final hook: Pending full pipeline run
- Final caption: Pending full pipeline run
- Final hashtags: Pending full pipeline run
- What worked: OCR still provided enough topical direction to suggest the general reuse / build context.
- What failed: Vision grounding was poor for this process-oriented clip.
- Best modality: OCR
- Improvement idea: Add more evaluation examples from DIY/process videos and check whether OCR should receive stronger weight when vision confidence is low.

---

### Video ID:
- Category: news / reporting
- Short description: A reporting/news-style clip about LPG shortage concerns and supply stability in India.
- Transcript summary: Medium. The transcript was noisy/multilingual but still conveyed ideas like cylinder booking, panic booking, and supply reassurance.
- OCR summary: Strong. OCR captured `LPG shortage India` and `supply remains stable across the country`.
- Vision caption summary: Weak. Vision mostly described the presenter and microphones instead of the topic.
- Final hook: Pending full pipeline run
- Final caption: Pending full pipeline run
- Final hashtags: Pending full pipeline run
- What worked: OCR and transcript together captured the real meaning of the clip well.
- What failed: Vision focused on the visible speaker rather than the news topic.
- Best modality: OCR + transcript
- Improvement idea: For reporting/news videos, reduce dependence on vision and prioritize transcript/OCR more strongly.

## Questions To Watch Across Videos

- Does OCR-guided vision help more when transcript is weak?
- Does the chosen vision backend change output quality meaningfully?
- Which video types benefit most from user context?
- Are hooks strong even when caption quality is only moderate?
- Do lighter vision backends fail in consistent ways?
- Is runtime acceptable for offline batch processing?

## Use In Dissertation

This template can feed directly into:
- experimental observations section
- limitations section
- future work section
- comparative runtime/quality table
