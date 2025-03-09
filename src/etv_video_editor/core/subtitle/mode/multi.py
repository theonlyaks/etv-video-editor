from typing import Dict, Any, List, Tuple
from moviepy.editor import VideoClip, CompositeVideoClip

from .base import BaseMode
from ..theme.base import BaseTheme


class MultiWordMode(BaseMode):
    """Mode that displays multiple words at a time"""
    
    def __init__(self, video: VideoClip, transcript: Dict[str, Any], 
                 theme: BaseTheme, y_position: float, group_size: int = 4):
        super().__init__(video, transcript, theme, y_position)
        self.group_size = group_size
    
    def render(self) -> VideoClip:
        """Render groups of words"""
        clips = [self.video]
        words = self.transcript.get('words', [])
        
        # Process words in groups
        for i in range(0, len(words), self.group_size):
            # Get current group of words
            group = words[i:i + self.group_size]
            if not group:
                break
            
            # Calculate group timing
            group_start = group[0].get('start', 0)
            group_end = min(group[-1].get('end', 0), self.video.duration)
            
            # Skip invalid groups
            if group_start >= self.video.duration or group_end <= group_start:
                continue
            
            # Combine words with spaces
            group_text = " ".join(word.get('word', '') for word in group)
            duration = group_end - group_start
            
            # Create text clip for the group
            text_clip = self.theme.render_text(
                group_text,
                group_start,
                duration,
                (0, 0),  # Temporary position
                False     # Not highlighted
            )
            
            # Calculate center position
            text_width, _ = text_clip.size
            center_x = self._calculate_center(text_width)
            
            # Position the text
            positioned_clip = text_clip.set_position((center_x, self.y_position))
            clips.append(positioned_clip)
        
        # Combine all clips
        return CompositeVideoClip(clips)
