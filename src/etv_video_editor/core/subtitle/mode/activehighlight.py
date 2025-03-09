from typing import Dict, Any, List, Tuple
from moviepy.editor import VideoClip, CompositeVideoClip, TextClip, ColorClip

from .base import BaseMode
from ..theme.base import BaseTheme
from ..theme.background import BackgroundTheme


class ActiveHighlightMode(BaseMode):
    """Mode that displays all words but only highlights the active one with background"""
    
    def __init__(self, video: VideoClip, transcript: Dict[str, Any], 
                 theme: BaseTheme, y_position: float, group_size: int = 4):
        super().__init__(video, transcript, theme, y_position)
        self.group_size = group_size
        self.min_duration = 0.1

    def render(self) -> VideoClip:
        clips = [self.video]
        words = self.transcript.get('words', [])
        
        for i in range(0, len(words), self.group_size):
            group = words[i:i + self.group_size]
            if not group:
                continue
            
            # Validate and adjust timings
            valid_group = self._validate_group_timings(group)
            if not valid_group:
                continue
            
            # Get group timing
            group_start = valid_group[0]["start"]
            group_end = valid_group[-1]["end"]
            group_duration = group_end - group_start
            
            # Calculate positions
            total_width, word_positions = self._calculate_word_positions(valid_group)
            center_x = self._calculate_center(total_width)
            
            # Create text clips for each word
            for idx, word_data in enumerate(valid_group):
                word = word_data["word"]
                word_start = word_data["start"]
                word_end = word_data["end"]
                word_duration = word_end - word_start
                
                # Get position for this word
                word_x_offset, word_width = word_positions[idx]
                word_x = center_x + word_x_offset
                
                # Create base (inactive) text
                base_text = TextClip(
                    word,
                    fontsize=self.theme.font_size,
                    color=self.theme.default_color,
                    font=self.theme.font,
                    method='label'
                ).set_start(group_start)\
                 .set_duration(group_duration)\
                 .set_position((word_x, self.y_position))
                
                clips.append(base_text)
                
                # Create active version with background
                if isinstance(self.theme, BackgroundTheme):
                    h_pad, v_pad = self.theme.background_padding
                    
                    # Background for active word
                    bg = ColorClip(
                        size=(word_width + 2*h_pad, self.theme.font_size + 2*v_pad),
                        color=self.theme.background_color
                    ).set_opacity(self.theme.background_opacity)\
                     .set_start(word_start)\
                     .set_duration(word_duration)\
                     .set_position((word_x - h_pad, self.y_position - v_pad))
                    
                    # Active text overlay
                    active_text = TextClip(
                        word,
                        fontsize=self.theme.font_size,
                        color=self.theme.highlight_color,
                        font=self.theme.font,
                        method='label'
                    ).set_start(word_start)\
                     .set_duration(word_duration)\
                     .set_position((word_x, self.y_position))
                    
                    clips.extend([bg, active_text])
        
        return CompositeVideoClip(clips)
    
    def _validate_group_timings(self, group: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate and adjust word timings in a group"""
        valid_words = []
        last_end = 0
        
        for word_data in group:
            start_time = word_data.get("start", 0)
            end_time = min(word_data.get("end", 0), self.video.duration)
            
            if start_time >= self.video.duration:
                continue
                
            if end_time <= start_time:
                end_time = start_time + self.min_duration
                
            if start_time < last_end:
                start_time = last_end
                end_time = start_time + self.min_duration
            
            valid_word = word_data.copy()
            valid_word["start"] = start_time
            valid_word["end"] = end_time
            valid_words.append(valid_word)
            
            last_end = end_time
            
        return valid_words
    
    def _calculate_word_positions(self, group: List[Dict[str, Any]]) -> Tuple[float, List[Tuple[float, float]]]:
        positions = []
        total_width = 0
        
        for word_data in group:
            word = word_data.get('word', '')
            temp_clip = TextClip(
                word,
                fontsize=self.theme.font_size,
                font=self.theme.font,
                method='label'
            )
            width, _ = temp_clip.size
            positions.append((total_width, width))
            total_width += width + 5  # 5px gap
            temp_clip.close()
        
        if positions:
            total_width -= 5  # Remove last gap
            
        return total_width, positions
