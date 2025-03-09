from abc import ABC, abstractmethod
from typing import Dict, Any
from moviepy.editor import VideoClip

from ..theme.base import BaseTheme


class BaseMode(ABC):
    """
    Abstract base class for subtitle rendering modes
    """
    
    def __init__(self, video: VideoClip, transcript: Dict[str, Any], 
                 theme: BaseTheme, y_position: float):
        """
        Initialize the mode
        
        Args:
            video: Base video clip
            transcript: Transcript data with word timing
            theme: Theme to use for rendering
            y_position: Vertical position for subtitles
        """
        self.video = video
        self.transcript = transcript
        self.theme = theme
        self.y_position = y_position
        self.video_width = video.w
        self.video_height = video.h
    
    @abstractmethod
    def render(self) -> VideoClip:
        """
        Render subtitles onto the video
        
        Returns:
            Composite video clip with subtitles
        """
        pass
    
    def _calculate_center(self, width: float) -> float:
        """Calculate center position for text"""
        return (self.video_width - width) / 2
