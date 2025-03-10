from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple, List
from moviepy.editor import VideoClip, TextClip
import numpy as np

class BaseTheme(ABC):
    """
    Abstract base class for subtitle themes
    """
    
    def __init__(self, **options):
        """
        Initialize theme with customization options
        
        Args:
            **options: Theme configuration options
        """
        # Font settings
        self.font = options.get('font', 'd.ttf')
        self.font_size = options.get('font_size', 20)
        
        # Color settings
        self.default_color = options.get('default_color', 'white')
        self.highlight_color = options.get('highlight_color', 'yellow')
        
        # Outline settings
        self.outline_enabled = options.get('outline_enabled', False)
        self.outline_color = options.get('outline_color', 'black')
        self.outline_width = options.get('outline_width', 1)
        
        # Resolution settings
        self.reference_height = options.get('reference_height', 1080)  # Reference height for scaling
        self.video_height = options.get('video_height', 1080)  # Actual video height
        
        # Calculate scale factor
        self.scale_factor = self.video_height / self.reference_height
        
        # Store all options
        self.options = options
    
    def get_scaled_font_size(self) -> int:
        """Get font size scaled according to video resolution"""
        return int(self.font_size * self.scale_factor)
    
    @abstractmethod
    def render_text(self, text: str, start_time: float, duration: float, 
                   position: Tuple[float, float], highlighted: bool = False) -> VideoClip:
        """
        Render text with theme styling
        
        Args:
            text: Text to render
            start_time: Start time in seconds
            duration: Duration in seconds 
            position: (x,y) position
            highlighted: Whether to highlight the text
            
        Returns:
            A video clip containing the styled text
        """
        pass

    def _create_outline_clips(self, text: str, fontsize: int, position: Tuple[float, float],
                            start_time: float, duration: float) -> List[VideoClip]:
        """Create outline effect clips"""
        if not self.outline_enabled:
            return []
            
        outline_clips = []
        x, y = position
        # Scale outline width with resolution
        scaled_width = max(1, int(self.outline_width * self.scale_factor))
        
        # Generate outline positions
        outline_positions = [
            (-scaled_width, -scaled_width), (0, -scaled_width), (scaled_width, -scaled_width),
            (-scaled_width,  0),                               (scaled_width,  0),
            (-scaled_width,  scaled_width), (0,  scaled_width), (scaled_width,  scaled_width)
        ]
        
        # Create outline clips
        for offset_x, offset_y in outline_positions:
            outline_clip = TextClip(
                text,
                fontsize=self.get_scaled_font_size(),  # Use scaled font size
                color=self.outline_color,
                font=self.font,
                method='label'
            ).set_position((x + offset_x, y + offset_y)
            ).set_start(start_time).set_duration(duration)
            outline_clips.append(outline_clip)
            
        return outline_clips


class SubtitleTheme(BaseTheme):
    """
    Basic theme for rendering subtitle text
    """
    
    def render_text(self, text: str, start_time: float, duration: float, 
                   position: Tuple[float, float], highlighted: bool = False) -> VideoClip:
        """
        Render text with theme styling
        
        Args:
            text: Text to render
            start_time: Start time in seconds
            duration: Duration in seconds 
            position: (x,y) position
            highlighted: Whether to highlight the text
            
        Returns:
            A video clip containing the styled text
        """
        # Get color based on highlight state
        color = self.highlight_color if highlighted else self.default_color
        
        # Create text clip
        text_clip = TextClip(
            text,
            fontsize=self.get_scaled_font_size(),  # Use scaled font size
            color=color,
            font=self.font
        ).set_start(start_time).set_duration(duration)
        
        # Set position and return
        return text_clip.set_position(position)
