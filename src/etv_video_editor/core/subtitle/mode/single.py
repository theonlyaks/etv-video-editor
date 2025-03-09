from typing import Dict, Any
from moviepy.editor import VideoClip, CompositeVideoClip

from .base import BaseMode
from ..theme.base import BaseTheme


class SingleWordMode(BaseMode):
    """
    Mode that displays one word at a time
    """
    
    def render(self) -> VideoClip:
        """
        Render subtitles onto the video
        
        Returns:
            Composite video clip with subtitles
        """
        clips = [self.video]  # Start with base video
        
        # Process each word in the transcript
        for word_data in self.transcript.get('words', []):
            word = word_data.get('word', '')
            start_time = word_data.get('start', 0)
            end_time = min(word_data.get('end', 0), self.video.duration)
            
            # Skip invalid timing
            if start_time >= self.video.duration or end_time <= start_time:
                continue
            
            duration = end_time - start_time
            
            # Create text clip with the theme
            text_clip = self.theme.render_text(
                word,
                start_time,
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
