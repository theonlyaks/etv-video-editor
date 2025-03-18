from typing import Dict, Any, Union, AnyStr, Optional
from pathlib import Path
import os
from .cases import AVAILABLE_CASES

class MoviePySubtitleProcessor:
    def __init__(self):
        self.cases = AVAILABLE_CASES

    def process(self, case_name: str, *args, **kwargs) -> Path:
        """Process video with subtitles based on the specified case"""
        if case_name not in self.cases:
            available = ", ".join(self.cases.keys())
            raise ValueError(f"Unknown case: {case_name}. Available cases: {available}")

        # Set default theme options
        default_theme = {
            'font_size': 70,
            'color': 'white',
            'bg_color': 'black',
            'bg_opacity': 0.5,  # Add opacity for background
            'stroke_color': None,
            'stroke_width': None,
            'frontend_height': None,
            'y_position': 0,
            'group_size': 3,  # Default number of words per group
            'corner_radius': 10,  # Add corner radius option
            'highlight_color': '#ffff00',  # Yellow highlight by default
            'inactive_opacity': 0.3,  # Add opacity control for inactive words
            'active_scale': 1.2,  # Scale factor for active word font size
        }

        # Extract theme options and merge with defaults
        theme_options = kwargs.pop('theme_options', {}) or {}
        theme_options = {**default_theme, **theme_options}

        # Extract required paths
        video_path = Path(kwargs.pop('video_path'))
        output_path = Path(kwargs.pop('output_path'))
        font_path = kwargs.pop('font_path', None)
        temp_dir = kwargs.pop('temp_dir', None)
        transcription = kwargs.pop('transcription', {})

        # Create case handler with cleaned arguments
        case_handler = self.cases[case_name](
            video_path=video_path,
            transcription=transcription,
            theme_options=theme_options,
            font_path=font_path,
            temp_dir=temp_dir,
            **kwargs  # Pass any remaining kwargs
        )

        return case_handler.process(output_path)
