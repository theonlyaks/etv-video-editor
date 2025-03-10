from typing import Dict, Any, List, Tuple
from moviepy.editor import VideoClip, CompositeVideoClip
import numpy as np

from .base import BaseMode
from ..theme.base import BaseTheme

class MultiProgressiveMode(BaseMode):
    """Mode that reveals words progressively within pre-rendered groups"""
    
    def __init__(self, video: VideoClip, transcript: Dict[str, Any], 
                 theme: BaseTheme, y_position: float, group_size: int = 4):
        super().__init__(video, transcript, theme, y_position)
        self.group_size = group_size
        # Get hidden text opacity from theme options (default 0.3)
        self.hidden_opacity = theme.options.get('hidden_opacity', 0.3)
    
    def render(self) -> VideoClip:
        """Render groups with progressive word reveals"""
        clips = [self.video]
        words = self.transcript.get('words', [])
        
        # Process words in groups
        for i in range(0, len(words), self.group_size):
            group = words[i:i + self.group_size]
            if not group:
                break
            
            # Get group timing
            group_start = group[0].get('start', 0)
            group_end = min(group[-1].get('end', 0), self.video.duration)
            
            if group_start >= self.video.duration or group_end <= group_start:
                continue
            
            # Create the full group text first
            full_text = " ".join(word.get('word', '') for word in group)
            
            # Pre-render the full text clip once
            base_clip = self.theme.render_text(
                full_text,
                group_start,
                group_end - group_start,
                (0, 0),
                False
            )
            
            # Calculate center position once
            text_width, text_height = base_clip.size
            center_x = self._calculate_center(text_width)
            
            # Add hidden full text clip first (with reduced opacity)
            hidden_clip = self.theme.render_text(
                full_text,
                group_start,
                group_end - group_start,
                (center_x, self.y_position),
                False
            ).set_opacity(self.hidden_opacity)
            clips.append(hidden_clip)
            
            # Process each word
            visible_words = []
            for idx, word_data in enumerate(group):
                word = word_data.get('word', '')
                word_start = word_data.get('start', 0)
                if idx == len(group) - 1:
                    word_end = group_end
                else:
                    word_end = min(group[idx + 1].get('start', 0), self.video.duration)
                
                # Add current word to visible words
                visible_words.append(word)
                current_text = " ".join(visible_words)
                
                # Create clip for current visible text
                text_clip = self.theme.render_text(
                    current_text,
                    word_start,
                    word_end - word_start,
                    (center_x, self.y_position),
                    False
                )
                clips.append(text_clip)
        
        # Combine all clips
        return CompositeVideoClip(clips)
