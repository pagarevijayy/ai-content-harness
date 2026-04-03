# Social Media Reel Automation System

Local AI pipeline for turning source videos into platform-ready vertical reels with:
- cropped/reframed video
- branded hook overlay
- generated caption and hashtags

The system is designed for short-form repost / explainer workflows where transcript, OCR, and visuals may each contribute different parts of the final understanding.

## Current Pipeline

```text
Input Video
  -> Active Region Detection
  -> Cropping / 9:16 Reframing
  -> Audio Extraction
  -> Whisper Transcription
  -> OCR on Original Video
  -> Vision Caption on Cropped Video
  -> Context Fusion
  -> Local LLM Caption Generation
  -> Final Reel Rendering
```

## Core Design Choices

- `OCR` runs on the original video so source overlays can provide topic hints.
- `Vision` runs on the cropped video so branding/UI clutter is reduced.
- `Caption generation` fuses transcript, OCR, vision, and optional user context.
- The pipeline is local-first and modular.
- Heavy models are unloaded after use where possible to reduce RAM pressure on 8GB machines.

## Current AI Stack

### Text Generation
- `Ollama` for hook / caption / hashtag generation
- default model in code: `qwen2.5:3b-instruct`

### Audio Transcription
- `openai-whisper`
- default model in code: `base`

### OCR
- `Tesseract OCR`
- OCR signals are compressed into:
  - `topic_text`
  - `category_hints`
  - `branding_noise`

### Vision Captioning
The current vision module supports multiple backends:
- `SmolVLM-500M-Instruct`
- `Moondream2`
- `BLIP`

Current default:
- `SmolVLM-500M-Instruct`

Current practical recommendation:
- `Moondream` for better quality on stronger hardware
- `SmolVLM` as lighter middle-ground
- `BLIP` as fallback

## Memory Management

The pipeline now includes partial memory cleanup for serial execution:

- `Whisper` model is unloaded after transcription
- `Vision` backend is loaded lazily and unloaded after visual captioning
- OCR frame intermediates are released after use
- `gc.collect()` is called in heavy steps
- `torch.mps.empty_cache()` is used on Apple Silicon where applicable

This is especially useful on 8GB Apple Silicon machines.

## Repository Structure

```text
src/
  modules/
    caption_generation.py
    text_audio_transcription.py
    text_ocr_extraction.py
    text_vision_caption.py
    video_region_detection.py
    video_cropping.py
    video_edits_overlay.py
    utilities.py

  run.py
  final_pipeline.py
  test_caption.py

docs/
  midsem_dissertation_report_draft.md
  midsem_dissertation_report_college_format.md
  video_evaluation_template.md
```

## Setup

### Python
- Python `3.10+` recommended for the main pipeline
- Some experimental vision backends may require their own pinned env

Install project deps:

```bash
pip install -r src/requirements.txt
```

### System Dependencies

Install:

```bash
brew install ffmpeg-full
# brew install tesseract # Note - ffmpeg-full installs tesseract as a dependency.
# Note: while using moondream VLM - libvips dependency.
# brew install libvips
# brew install python@3.11

# Install ollama if not installed already
# curl -fsSL https://ollama.com/install.sh | sh
```

Verify:

```bash
ffmpeg -version
tesseract --version
```

### Ollama

Start Ollama:

```bash
ollama serve
```

Pull the default caption model if needed:

```bash
ollama pull qwen2.5:3b-instruct
```

### Hugging Face Token

Recommended for model downloads:

```bash
export HF_TOKEN=your_token_here
```

This improves authenticated rate limits and download reliability but does not remove limits entirely.

## Running

### Full pipeline

From `src/`:

```bash
python run.py --video video1
```

Optional extra topic guidance:

```bash
python run.py --video video1 --context "science explainer about infant depth perception"
```

`--context` is optional, but strongly recommended for ambiguous or low-signal clips where transcript, OCR, and vision are all partial or noisy. It is especially useful for:
- DIY / reuse videos
- reposted clips with weak audio
- videos where the main action is visually subtle
- cases where you already know the intended angle and want the generated caption to stay grounded

### Vision caption test

```bash
python test_caption.py
```

Useful env vars:

```bash
VISION_BACKEND=smolvlm
VISION_DEBUG=1
VISION_SAMPLES=1
VISION_CANDIDATES=3
VISION_MAX_SIDE=384
OLLAMA_MODEL=qwen2.5:3b-instruct
WHISPER_MODEL=base
```

## Vision Backends

### SmolVLM
- default backend in the current code
- lower memory than Moondream
- can still hallucinate on subtle scenes

### Moondream
- better scene understanding in some explainers / science clips
- significantly heavier on 8GB RAM
- often better as a quality mode than a default mode on constrained hardware

### BLIP
- most stable / lightweight fallback
- weakest semantic understanding

## Current Limitations

- small local vision models can hallucinate or misread subtle scenes
- transcript quality varies heavily by source audio
- OCR can still include noisy source text
- some videos remain ambiguous without human grounding, so optional user context can materially improve output quality
- performance is acceptable for offline/batch use, not instant interactive editing
- best backend may vary by video category

## Recommended Evaluation Strategy

Do not judge the system on one video only.

Evaluate across multiple categories:
- speech-heavy explainers
- OCR-heavy science reels
- silent process videos
- commentary/news clips

Track for each video:
- transcript usefulness
- OCR usefulness
- vision usefulness
- final output quality
- runtime

Use the evaluation template in:

[docs/video_evaluation_template.md](/Users/pagarevijayy/Documents/BITS%20-%20MTech/Sem-4%20Dissertation/code-smva/docs/video_evaluation_template.md)

## Dissertation Notes

This project is best described as a multimodal content automation system, not just a transcript summarizer.

Key architectural idea:
- transcript, OCR, and vision are noisy observers of the same video
- their relative usefulness changes by video type
- the system should fuse them dynamically instead of trusting one source blindly

This framing is already reflected in the dissertation drafts in `docs/`.
