from typing import Dict, Any, List, Tuple
from moviepy.editor import VideoClip, CompositeVideoClip, TextClip, ColorClip

from .base import BaseMode
from ..theme.base import BaseTheme
from ..theme.background import BackgroundTheme


class BackgroundHighlightMode(BaseMode):
    """Mode that displays words in a group with background only on active word"""
    
    def __init__(self, video: VideoClip, transcript: Dict[str, Any], 
                 theme: BaseTheme, y_position: float, group_size: int = 4):
        super().__init__(video, transcript, theme, y_position)
        self.group_size = group_size
        self.min_duration = 0.1

    def render(self) -> VideoClip:
        """Render word groups with background highlighting for active word"""
        clips = [self.video]
        words = self.transcript.get('words', [])
        
        # Process words in groups
        for i in range(0, len(words), self.group_size):
            group = words[i:i + self.group_size]
            if not group:
                continue
                
            # Get valid words and timings for the group
            valid_group = self._validate_group_timings(group)
            if not valid_group:
                continue
            
            group_start = valid_group[0]["start"]
            group_end = valid_group[-1]["end"]
            group_duration = group_end - group_start
            
            # Calculate layout
            total_width, word_positions = self._calculate_word_positions(valid_group)
            center_x = self._calculate_center(total_width)
            
            # Create inactive clips for all words (no background)
            for idx, word_data in enumerate(valid_group):
                word = word_data["word"]
                word_x_offset, _ = word_positions[idx]
                word_x = center_x + word_x_offset
                
                # Create inactive text (always visible, no background)
                inactive = TextClip(
                    word,
                    fontsize=self.theme.font_size,
                    color=self.theme.default_color,
                    font=self.theme.font,
                    method='label'
                ).set_start(group_start)\
                 .set_duration(group_duration)\
                 .set_position((word_x, self.y_position))
                
                clips.append(inactive)
                
                # Create active word with background
                if isinstance(self.theme, BackgroundTheme):
                    word_start = word_data["start"]
                    word_end = word_data["end"]
                    word_duration = word_end - word_start
                    
                    # Create background for active word
                    h_pad, v_pad = self.theme.background_padding
                    text_width, text_height = inactive.size
                    
                    # Background clip
                    bg_clip = ColorClip(
                        size=(text_width + 2*h_pad, text_height + 2*v_pad),
                        color=self.theme.background_color
                    ).set_opacity(self.theme.background_opacity)\
                     .set_start(word_start)\
                     .set_duration(word_duration)\
                     .set_position((word_x - h_pad, self.y_position - v_pad))
                    
                    # Active text
                    active = TextClip(
                        word,
                        fontsize=self.theme.font_size,
                        color=self.theme.highlight_color,
                        font=self.theme.font,
                        method='label'
                    ).set_start(word_start)\
                     .set_duration(word_duration)\
                     .set_position((word_x, self.y_position))
                    
                    clips.extend([bg_clip, active])
        
        return CompositeVideoClip(clips)
    
    def _validate_group_timings(self, group: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate and adjust word timings in a group"""
        # ...same as MultiHighlightMode...
        
    def _calculate_word_positions(self, group: List[Dict[str, Any]]) -> Tuple[float, List[Tuple[float, float]]]:
        """Calculate horizontal positions for words in a group"""
        # ...same as MultiHighlightMode...
