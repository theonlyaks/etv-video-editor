from typing import Dict, Any, Tuple, List
from moviepy.editor import TextClip, VideoClip, CompositeVideoClip

from .base import BaseTheme

class SubtitleTheme(BaseTheme):
    """Default implementation of subtitle theme"""
    
    def render_text(self, text: str, start_time: float, duration: float, 
                   position: Tuple[float, float], highlighted: bool = False) -> VideoClip:
        """Render text with theme styling"""
        # Get color based on highlight state
        color = self.highlight_color if highlighted else self.default_color
        
        # Create outline clips if enabled
        clips = self._create_outline_clips(
            text, 
            self.get_scaled_font_size(),  # Use scaled font size
            position,
            start_time,
            duration
        )
        
        # Create main text clip with scaled font size
        main_clip = TextClip(
            text,
            fontsize=self.get_scaled_font_size(),  # Use scaled font size
            color=color,
            font=self.font,
            method='label'
        ).set_start(start_time).set_duration(duration)
        
        # Add main clip to list
        clips.append(main_clip.set_position(position))
        
        # Return single clip or composite if we have outlines
        if len(clips) == 1:
            return clips[0]
        return CompositeVideoClip(clips)
