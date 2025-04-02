from typing import Dict, Any, Union, AnyStr, Optional
from pathlib import Path
import os
from .cases import AVAILABLE_CASES
from moviepy import VideoFileClip

class MoviePySubtitleProcessor:
    def __init__(self):
        self.cases = AVAILABLE_CASES

    def scale_font_size(self, font_size: int, video_path: Union[str, Path], reference_height: int = 1080) -> int:
        """
        Scale font size based on video resolution before processing begins.
        
        Args:
            font_size: Original font size specified in theme_options
            video_path: Path to the video file for height calculation
            reference_height: Reference height for scaling (default 1080p)
            
        Returns:
            Scaled font size appropriate for the video resolution
        """
        try:
            with VideoFileClip(str(video_path)) as video:
                # Calculate scale factor based on video height
                scale_factor = video.h / reference_height
                
                # Apply scaling with reasonable limits
                scaled_size = int(font_size * scale_factor)
                
                # Ensure font size is at least 12 and not unreasonably large
                return max(12, min(scaled_size, 200))
        except Exception:
            # If we can't open the video or any other error occurs, return the original size
            return font_size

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
            'group_gap_time': 0.2,  # Default maximum gap between words in seconds
            'group_break_character_count': None,  # Default to no character limit
            'group_padding': 0.05,  # Default padding between groups (50ms)
            'min_word_duration': 0.05,  # Minimum duration for a word (50ms)
            'corner_radius': 10,  # Add corner radius option
            'highlight_color': '#ffff00',  # Yellow highlight by default
            'inactive_opacity': 0.3,  # Add opacity control for inactive words
            'active_scale': 1.2,  # Scale factor for active word font size
            'is_capitalise': False,  # Default to not capitalizing words
            'is_watermark': False,  # Default to not showing watermark
        }

        # Extract theme options and merge with defaults
        theme_options = kwargs.pop('theme_options', {}) or {}
        theme_options = {**default_theme, **theme_options}

        # Apply font size scaling based on video resolution
        if 'font_size' in theme_options:
            reference_height = theme_options.get('reference_height', 1080)
            theme_options['font_size'] = self.scale_font_size(
                theme_options['font_size'], 
                kwargs.get('video_path'),
                reference_height
            )

        # Extract required paths
        video_path = Path(kwargs.pop('video_path'))
        output_path = Path(kwargs.pop('output_path'))
        font_path = kwargs.pop('font_path', None)
        watermark_font_path = kwargs.pop('watermark_font_path', None)
        temp_dir = kwargs.pop('temp_dir', None)
        transcription = kwargs.pop('transcription', {})

        # Create case handler with cleaned arguments
        case_handler = self.cases[case_name](
            video_path=video_path,
            transcription=transcription,
            theme_options=theme_options,
            font_path=font_path,
            watermark_font_path=watermark_font_path,
            temp_dir=temp_dir,
            **kwargs  # Pass any remaining kwargs
        )

        return case_handler.process(output_path)
