from typing import Dict, Any, List, Tuple
from moviepy.editor import VideoClip, CompositeVideoClip, TextClip, ColorClip

from .base import BaseMode
from ..theme.base import BaseTheme
from ..theme.background import BackgroundTheme


class MultiHighlightMode(BaseMode):
    """Mode that displays multiple words with the active word highlighted"""
    
    def __init__(self, video: VideoClip, transcript: Dict[str, Any], 
                 theme: BaseTheme, y_position: float, group_size: int = 4):
        super().__init__(video, transcript, theme, y_position)
        self.group_size = group_size
        self.min_duration = 0.1  # Minimum duration for any clip

    def render(self) -> VideoClip:
        """Render word groups with active word highlighting"""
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
            
            # Create background if using background theme
            if isinstance(self.theme, BackgroundTheme):
                bg_clip = self._create_background(
                    total_width, group_start, group_duration, center_x)
                clips.append(bg_clip)
            
            # Process each word in the group
            for idx, word_data in enumerate(valid_group):
                word = word_data["word"]
                word_x_offset, _ = word_positions[idx]
                word_x = center_x + word_x_offset
                
                # Create clips for this word
                word_clips = self._create_word_clips(
                    word=word,
                    word_x=word_x,
                    word_data=word_data,
                    group_start=group_start,
                    group_duration=group_duration
                )
                clips.extend(word_clips)
        
        return CompositeVideoClip(clips)

    def _validate_group_timings(self, group: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate and adjust word timings in a group"""
        valid_words = []
        last_end = 0
        
        for word_data in group:
            start_time = word_data.get("start", 0)
            end_time = min(word_data.get("end", 0), self.video.duration)
            
            # Skip words beyond video duration
            if start_time >= self.video.duration:
                continue
                
            # Ensure minimum duration and no overlaps
            if end_time <= start_time:
                end_time = start_time + self.min_duration
                
            # Ensure sequential timing
            if start_time < last_end:
                start_time = last_end
                end_time = start_time + self.min_duration
            
            # Update word data with validated timings
            valid_word = word_data.copy()
            valid_word["start"] = start_time
            valid_word["end"] = end_time
            valid_words.append(valid_word)
            
            last_end = end_time
            
        return valid_words

    def _create_background(self, total_width: float, start_time: float, 
                         duration: float, center_x: float) -> VideoClip:
        """Create background for entire word group"""
        h_pad, v_pad = self.theme.background_padding
        height = self.theme.font_size + 2*v_pad
        
        bg_clip = ColorClip(
            size=(total_width + 2*h_pad, height),
            color=self.theme.background_color,
            duration=duration
        ).set_opacity(self.theme.background_opacity)\
         .set_start(start_time)\
         .set_position((center_x - h_pad, self.y_position - v_pad))
         
        return bg_clip

    def _create_word_clips(self, word: str, word_x: float, word_data: Dict[str, Any],
                          group_start: float, group_duration: float) -> List[VideoClip]:
        """Create all necessary clips for a word (inactive, active, shadow)"""
        clips = []
        start_time = word_data["start"]
        end_time = word_data["end"]
        word_duration = end_time - start_time
        
        # Create inactive (dim) clip
        inactive = TextClip(
            word,
            fontsize=self.theme.font_size,
            color=self.theme.default_color,
            font=self.theme.font,
            method='label'
        ).set_start(group_start)\
         .set_duration(group_duration)\
         .set_position((word_x, self.y_position))
        
        # Create active (highlighted) clip
        active = TextClip(
            word,
            fontsize=self.theme.font_size,
            color=self.theme.highlight_color,
            font=self.theme.font,
            method='label'
        ).set_start(start_time)\
         .set_duration(word_duration)\
         .set_position((word_x, self.y_position))
        
        clips.append(inactive)
        clips.append(active)
        
        return clips
        
    def _calculate_word_positions(self, group: List[Dict[str, Any]]) -> Tuple[float, List[Tuple[float, float]]]:
        """Calculate horizontal positions for words in a group"""
        positions = []
        total_width = 0
        
        # Measure each word's width
        for word_data in group:
            word = word_data.get('word', '')
            
            # Create temporary clip to measure width
            temp_clip = TextClip(
                word,
                fontsize=self.theme.font_size,
                font=self.theme.font
            )
            width, _ = temp_clip.size
            positions.append((total_width, width))
            
            # Add word width plus spacing
            total_width += width + 5  # 5px gap between words
            temp_clip.close()
        
        # Remove the last gap
        if positions:
            total_width -= 5
            
        return total_width, positions
