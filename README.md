# 🎬 Social Media Reel Automation System (Computer Vision & NLP powered)

## 🚀 Overview
This project is a **local AI-powered pipeline** that transforms raw videos into **Instagram-ready reels** automatically.

It combines:
- 🎥 Video processing (FFmpeg)
- 🧠 AI-based caption & hook generation (LLMs)
- 👁️ OCR + vision understanding
- 🎨 Visual overlay rendering (production-style UI)

---

## 🎯 Features

### ✅ Video Processing
- Convert videos to **9:16 vertical format**
- Smart scaling and cropping
- Optional intelligent cropping (extensible)

### ✅ AI Content Generation
- Hook generation (short attention-grabbing line)
- Caption generation (engaging paragraph)
- Hashtag generation

### ✅ OCR + Audio + Vision
- Extract text from video frames (OCR)
- Transcribe audio (Whisper)
- Generate visual captions (BLIP / vision model)

### ✅ Reel Rendering
- Hook overlay (top)
- CTA overlay (bottom)
- Clean UI layout (centered, readable)
- Multiline support via text files (no FFmpeg escaping issues)

---

## 🏗️ Project Structure

```
src/
│
├── modules/
│   ├── caption_generation.py
│   ├── transcription.py
│   ├── ocr_extraction.py
│   ├── video_overlay.py
│
├── test_caption.py
├── test_video_overlay.py
│
├── assets/
│   └── fonts/
│
├── output/
└── data/
```

---

## ⚙️ Tech Stack

- Python 3.10+
- FFmpeg
- OpenCV
- Tesseract OCR
- Whisper (audio transcription)
- HuggingFace Transformers / Ollama (LLM)
- BLIP (image captioning)

---

## 📦 Python Dependencies (requirements.txt)

```
opencv-python
pytesseract
whisper
transformers
torch
numpy
Pillow
```

---

## ⚠️ System Dependencies (VERY IMPORTANT)

These are NOT in requirements.txt — must be installed manually.

---

### 🔥 1. FFmpeg (MANDATORY)

Used for:
- video processing
- audio extraction
- text overlay rendering

#### Install (Mac):
```
brew install ffmpeg
```

⚠️ Ensure `drawtext` is available:
```
ffmpeg -filters | grep drawtext
```

---

### 🔥 2. Tesseract OCR

Used for extracting text from video frames.

#### Install:
```
brew install tesseract
```

Verify:
```
tesseract --version
```

---

### 🔥 3. Fonts (CRITICAL for rendering)

System fonts may cause issues (missing glyphs ▢)

#### Recommended:
- NotoSans-Bold.ttf
- Poppins-Bold.ttf

Place inside:
```
assets/fonts/
```

---

### 🔥 4. Whisper Model

Downloaded automatically on first run.

Location:
```
~/.cache/whisper/
```

---

### 🔥 5. HuggingFace / Ollama Models

Used for caption generation.

#### Options:
- Ollama (recommended for local)
- HuggingFace Transformers

---

## 🧠 How It Works (Pipeline)

```
Raw Video Input
   ↓
Active Region Detection → Video Cropping → Sanitized Video Output
   ↓
Audio Extraction → Whisper → Transcript
   ↓
Frame Sampling → OCR (Tesseract)
   ↓
Vision Model → Visual Caption
   ↓
Context Fusion
   ↓
LLM → Hook + Caption + Hashtags
   ↓
Video Rendering (FFmpeg)
   ↓
Final Reel Output 🎉
```

---

## 🎬 Running the Project

### Step 1: Activate environment
```
source venv/bin/activate

# To install local dependencies: 
# pip install -r requirements.txt   
```

### Step 2: Run local llm
```
ollama serve

```

### Step 3: Generate reel 
```
# Raw pipeline: 
python final_pipeline.py 

# CLI:
python run.py --video video1
```

---

## 🎨 Rendering Details

- Uses `textfile=` instead of inline text (avoids escaping issues)
- Dynamic text formatting (1–2 lines)
- Clean centered layout
- CTA positioned at bottom
- Video scaled + cropped to fill frame

---

## 🚧 Known Challenges (Solved)

| Problem | Solution |
|--------|--------|
| FFmpeg text escaping | use textfile |
| Newline rendering | real \n handling |
| Missing glyphs ▢ | proper fonts |
| Static layouts | dynamic Python calculation |
| Black padding | scale + crop |

---

## 🚀 Future Enhancements

- 🎥 Animated overlays (fade, slide)
- 🧠 Smart crop using OpenCV / object detection
- 🎨 Multiple UI templates (viral, minimal, luxury)
- 📱 Mobile-first layout tuning
- ⚡ Faster rendering pipeline
- 🤖 Fully automated posting

---

## 💡 Design Philosophy

- Local-first (privacy + cost-efficient)
- Lightweight (works on low-resource machines)
- Modular (easy to extend)
- Practical (real-world usable)

---

## 🧠 Author Notes

This project is designed as a **production-grade system**, not a toy project.

It demonstrates:
- AI + CV integration
- Video processing pipelines
- Real-world system design
- Automation for content creation

---

## 📌 Final Output

🎬 Clean, engaging, publish-ready reels with:
- hook
- caption
- hashtags
- proper UI layout

---

## 📜 License

MIT License (or your choice)
