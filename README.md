# Automated Social Media Content Creation System

## Overview

This project implements an automated pipeline for transforming raw
videos into platform-ready short‑form social media content using
computer vision, speech processing, and natural language processing
techniques.

The system detects the active region of interest in a video, performs
intelligent cropping and resizing, extracts and transcribes audio, and
generates context‑aware captions.

This work is part of the **M.Tech Software Engineering Dissertation
Project (SEZG628T)** at **BITS Pilani -- Work Integrated Learning
Programme (WILP)**.

------------------------------------------------------------------------

## Problem Statement

Short‑form video platforms such as Instagram Reels and YouTube Shorts
require content to be: - Cropped to vertical formats (9:16) - Centered
around important visual regions - Accompanied by relevant captions and
hooks

Currently these steps are manual, repetitive, and dependent on
third‑party tools.

This project proposes an automated pipeline that: - Detects active
regions in videos - Crops and resizes content automatically - Extracts
and transcribes audio - Generates captions using NLP models

------------------------------------------------------------------------

## System Architecture

Raw Video → Active Region Detection (Computer Vision) → Content‑Aware
Cropping → Aspect Ratio Normalization (9:16) → Audio Extraction →
Speech‑to‑Text Transcription → Caption Generation → Final Processed
Video + Caption

------------------------------------------------------------------------

## Core Technologies

  -----------------------------------------------------------------------
  Area                    Technique               Purpose
  ----------------------- ----------------------- -----------------------
  Computer Vision         Motion variance /       Detect active video
                          saliency                region

  Video Processing        FFmpeg                  Cropping, resizing,
                                                  audio extraction

  Speech Processing       Whisper                 Convert speech to text

  NLP                     BART Transformer        Generate captions

  System Design           Modular pipeline        Integration of
                                                  components
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## Key Features

-   Automatic detection of active video regions
-   Intelligent cropping and vertical video conversion
-   Automatic speech‑to‑text transcription
-   Caption generation using transformer models
-   Modular system architecture
-   Local processing (privacy‑preserving)

------------------------------------------------------------------------

## Active Region Detection Method

The system determines the Region of Interest (ROI) using temporal motion
variance across sampled video frames.

Steps: 1. Sample frames from the video. 2. Convert frames to grayscale.
3. Compute variance across frames. 4. Regions with higher motion
variance indicate active content. 5. The bounding box of the highest
variance region is selected.

```
Requirement.txt

opencv-python
numpy
ffmpeg-python
moviepy
torch
transformers
whisper
scikit-image
scikit-learn

----------
run venv - source venv/bin/activate
```
------------------------------------------------------------------------

## Caption Generation Approach

1.  Speech‑to‑Text\
    Audio from the video is transcribed using Whisper.

2.  Text Summarization\
    The transcript is summarized using a transformer‑based
    sequence‑to‑sequence model (BART) to generate concise captions.

Example:

Transcript: "In this video we explain Newton's third law..."

Generated Caption: "Understanding Newton's Third Law in Everyday
Physics"

------------------------------------------------------------------------

## Evaluation Methodology

### Automatic Metrics

-   Caption similarity (cosine similarity / ROUGE)
-   Processing time per video

### Human Evaluation

Outputs will be rated using a 1--5 scale:

  Metric              Description
  ------------------- --------------------------------
  Cropping Accuracy   Important content retained
  Caption Relevance   Caption reflects video meaning
  Visual Quality      Overall output presentation

------------------------------------------------------------------------

## Project Structure

social_media_automation/

videos/ sample1.mp4

output/

modules/ region_detection.py\
video_processing.py\
transcription.py\
caption_generation.py\
evaluation.py

pipeline.py\
requirements.txt\
README.md

------------------------------------------------------------------------

## Installation

Install dependencies

pip install -r requirements.txt

Install FFmpeg

Ubuntu: sudo apt install ffmpeg

Mac: brew install ffmpeg

Windows: Download from https://ffmpeg.org/download.html

------------------------------------------------------------------------

## Running the Pipeline

Place videos in the `videos` folder and run:

python pipeline.py

Output will be saved inside the `output/` directory.

------------------------------------------------------------------------

## Limitations

-   Caption accuracy depends on transcription quality
-   Complex multi‑subject videos may require more advanced detection
    models
-   Sequential processing may increase runtime for large datasets

------------------------------------------------------------------------

## Future Work

-   Face‑aware cropping
-   Multi‑object saliency detection
-   Automatic hashtag generation
-   Social media API integration
-   Reinforcement learning based video reframing

------------------------------------------------------------------------

## Author

Vijay Pagare\
M.Tech Software Engineering\
BITS Pilani -- Work Integrated Learning Programme
