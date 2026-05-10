# Egyptian Arabic Synthetic Speech Data Pipeline (SSDP)

## Overview

This project implements an end-to-end synthetic speech data pipeline for Egyptian Arabic.

The pipeline generates Egyptian Arabic prompts, synthesizes speech using TTS, performs automated and human quality review, and exports a structured dataset ready for downstream Speech-to-Text (STT) training workflows.

The goal of the project is to simulate a practical synthetic data engineering workflow for low-resource dialectal Arabic speech systems.

---

# Pipeline Architecture

```text
Prompt Generation
        ↓
TTS Synthesis
        ↓
Automated Quality Checks
        ↓
Human Review Interface
        ↓
Training-Ready Dataset Export
```

---

# Features

## Prompt Generation
- Egyptian Arabic conversational prompts
- Slang and informal speech
- Numbers and dates
- Arabic-English code-switching
- Edge-case expressions

## TTS Synthesis
- Async synthesis pipeline
- Retry handling
- Resumability / caching
- Manifest tracking

## Automated Quality Checks
- Duration validation
- RMS volume analysis
- Silence ratio estimation
- Automatic review flagging

## Human Review
- Streamlit review interface
- Audio playback
- Approval / rejection workflow
- Reviewer notes

## Dataset Export
- JSONL manifest export
- Metadata-rich training records
- STT-friendly structure

---

# Project Structure

```text
olimi-ssdp-egyptian-arabic/
│
├── README.md
├── requirements.txt
├── config.yaml
├── .gitignore
│
├── data/
│   ├── prompts/
│   ├── audio/
│   ├── reviewed/
│   └── final/
│
├── manifests/
├── logs/
├── src/
└── tests/
```

---

# Installation

## Create virtual environment

### Windows
```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS
```bash
python3 -m venv venv
source venv/bin/activate
```

## Install dependencies

```bash
pip install -r requirements.txt
```

---

# Running The Pipeline

## 1. Generate prompts

```bash
python src/generate_prompts.py
```

## 2. Synthesize speech

```bash
python src/synthesize_tts.py
```

## 3. Run automated quality checks

```bash
python src/quality_checks.py
```

## 4. Launch review interface

```bash
streamlit run src/review_app.py
```

## 5. Export reviewed dataset

```bash
python src/export_dataset.py
```

---

# Running Tests

```bash
python -m pytest
```

---

# Output Dataset Format

Example record:

```json
{
  "audio_filepath": "data/audio/utt_0001.mp3",
  "text": "عامل إيه يا صاحبي؟",
  "duration_sec": 2.84,
  "sample_rate": 24000,
  "dialect": "egyptian_arabic",
  "category": "daily_conversation",
  "source": "synthetic_tts_reviewed",
  "tts_voice": "ar-EG-SalmaNeural"
}
```

---

# Design Decisions

## Why Egyptian Arabic?
Egyptian Arabic presents challenges for speech systems because of dialect variation, informal grammar, slang, and frequent code-switching with English.

## Why Edge TTS?
Edge TTS provides a lightweight and accessible synthesis solution with Arabic voice support suitable for rapid prototyping.

## Why JSONL?
JSONL is scalable and stream-friendly. Each sample can be processed independently while preserving metadata.

## Why Human Review?
Synthetic speech may contain pronunciation artifacts, robotic pacing, or dialect inconsistencies. Human review acts as a quality gate before training export.

## Why Automated Quality Checks?
Automatic checks help prioritize suspicious samples for manual inspection and reduce review overhead.

---

# Observed Quality Issues

During review, several common synthetic speech issues were observed:

- Some outputs sounded overly formal or closer to Modern Standard Arabic
- Some slang pronunciations were unnatural
- English code-switched words were inconsistently pronounced
- Some clips had robotic pacing or unnatural pauses

---

# Reliability Features

The pipeline includes:
- Retry logic
- Resumability
- Manifest tracking
- Externalized configuration
- Intermediate artifacts
- Automated testing

---

# Limitations

- Synthetic speech does not fully capture real human variability
- TTS quality varies across slang and informal expressions
- Edge TTS is not specifically optimized for Egyptian Arabic dialects
- Human review remains necessary for high-quality datasets

---

# Future Improvements

- Multi-speaker synthesis
- Speaker diversity augmentation
- Forced alignment validation
- Pronunciation scoring
- GPU-based local TTS models
- Better dialect-specific voices

---

# Technologies Used

- Python 3.10
- Edge TTS
- Streamlit
- Librosa
- Pandas
- PyTest

---