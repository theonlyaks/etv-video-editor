from typing import Dict, Any, Tuple
from moviepy.editor import TextClip, VideoClip, CompositeVideoClip, ColorClip
import numpy as np

from .base import BaseTheme


class BackgroundTheme(BaseTheme):
    """Theme that renders text with a colored background box"""
    
    def __init__(self, **options):
        super().__init__(**options)
        
        # Convert background_color to RGB tuple if it's a hex string
        bg_color = options.get('background_color', '#000000')
        self.background_color = self._convert_color(bg_color)
        self.background_opacity = min(max(0.0, options.get('background_opacity', 0.7)), 1.0)
        self.background_padding = options.get('background_padding', (15, 8))

    def _convert_color(self, color: str) -> Tuple[int, int, int]:
        """Convert hex color string to RGB tuple"""
        if color.startswith('#'):
            # Convert hex to RGB
            color = color.lstrip('#')
            return tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        return (0, 0, 0)  # Default to black if invalid

    def render_text(self, text: str, start_time: float, duration: float, 
                   position: Tuple[float, float], highlighted: bool = False) -> VideoClip:
        """Render text with background"""
        # Get color based on highlight state
        color = self.highlight_color if highlighted else self.default_color
        
        # Create the text clip
        text_clip = TextClip(
            text,
            fontsize=self.font_size,
            color=color,
            font=self.font,
            method='label'  # Use label method for better compatibility
        ).set_start(start_time).set_duration(duration)
        
        # Get dimensions
        text_width, text_height = text_clip.size
        h_pad, v_pad = self.background_padding
        
        # Create background clip
        bg_width = text_width + 2*h_pad
        bg_height = text_height + 2*v_pad
        
        bg_clip = ColorClip(
            size=(bg_width, bg_height),
            color=self.background_color,
            duration=duration
        ).set_start(start_time).set_opacity(self.background_opacity)
        
        # Position text over background
        text_on_bg = CompositeVideoClip(
            [bg_clip, text_clip.set_position((h_pad, v_pad))],
            size=(bg_width, bg_height)
        )
        
        # Set final position
        return text_on_bg.set_position(position)
