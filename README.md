# ETV Video Editor

A scalable video editing library with support for effects, image overlays, and audio mixing.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from core.video_processor import VideoProcessor
from core.timeline import Timeline
from core.effects.image_overlay import ImageOverlay

# Initialize video processor
video_proc = VideoProcessor("input_video.mp4")
timeline = Timeline()

# Add effects
image_effect = ImageOverlay("overlay.png", x=100, y=100)
timeline.add_effect(image_effect, start_frame=30, end_frame=60)

# Process video
video_proc.process_video("output_video.mp4", timeline)
```

## Project Structure

```
etv-video-editor/
├── src/
│   ├── core/
│   │   ├── effects/
│   │   │   ├── base_effect.py
│   │   │   └── image_overlay.py
│   │   ├── audio/
│   │   │   └── audio_manager.py
│   │   ├── video_processor.py
│   │   └── timeline.py
│   └── example_usage.py
├── tests/
│   └── core/
├── requirements.txt
├── setup.py
└── README.md
```

## Features

- Video processing with OpenCV
- Timeline-based effect system
- Extensible effects framework
- Audio mixing support
- Image overlay capabilities

## Development

To add new effects, create a new class in the `effects` directory that inherits from `BaseEffect`:

```python
from core.effects.base_effect import BaseEffect

class NewEffect(BaseEffect):
    def apply(self, frame, frame_number):
        # Implement effect logic here
        return processed_frame
```
