# ETV Video Editor

A programmatic video editing library used by the EasyToVideo backend to compose, style, and subtitle videos at scale. Wraps MoviePy + ffmpeg with a higher-level Timeline / effect model and a subtitle pipeline that supports word-level styling and watermarking.

## What it does

- **Timeline-based composition** — stack effects, overlays, and audio with frame-accurate timing.
- **Subtitle rendering** (`src/etv_video_editor/example_subtitle.py`, `core/subtitle/`) — burn styled captions onto video, with customizable fonts, colors, animations, and watermark fonts.
- **Video processing** (`core/video_processor.py`, `core/timeline.py`) — input/output, resizing, format conversion, effect stacking.
- **OpenAI-backed analysis hooks** — assistants can drive effect selection per segment.
- **Stable Diffusion bridge** — optional image generation for overlays/B-roll.

## Tech stack

Python · MoviePy · ffmpeg · OpenCV · NumPy · Pydub · librosa · OpenAI

## Getting started

```bash
# 1. Install
pip install -r requirements.txt
# system deps: ffmpeg

# 2. (Optional) configure API keys if using AI-driven effects
cp .env.example .env

# 3. Try the examples
python src/etv_video_editor/example_subtitle.py
python src/etv_video_editor/example_usage.py
```

Use `setup.py` to install as an editable package and import from another project:

```bash
pip install -e .
```

```python
from etv_video_editor.core.video_processor import VideoProcessor
from etv_video_editor.core.timeline import Timeline
```

## Project layout

```
etv-video-editor/
├── src/etv_video_editor/
│   ├── core/                  # video_processor, timeline
│   ├── example_subtitle.py    # subtitle / watermark rendering demo
│   ├── example_usage.py       # end-to-end composition demo
│   └── example_usage_backup.py
├── core/subtitle/             # subtitle engine
├── assets/                    # fonts and demo media
├── examples/                  # standalone usage scripts
├── scripts/                   # helper CLI scripts
├── requirements.txt
├── setup.py
└── .env.example
```

## Notes

- Output files (`output*.mp4`, `temp/`, `downloads/`) are gitignored.
- `.env` and any cred files are gitignored.
