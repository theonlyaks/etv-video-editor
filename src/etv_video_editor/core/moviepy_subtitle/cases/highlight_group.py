from .base_case import BaseSubtitleCase  # Change to extend BaseSubtitleCase directly
from moviepy import TextClip, CompositeVideoClip
from pathlib import Path
from typing import List, Dict, Tuple
from ..validators import SubtitleValidator
from ..watermark import create_watermark

class SubtitleCase(BaseSubtitleCase):  # Change to extend BaseSubtitleCase directly
    def scale_position(self, y_position: float) -> float:
        """Scale position based on frontend/backend resolution difference"""
        if self.theme_options.get('frontend_height') and self.video:
            frontend_height = self.theme_options['frontend_height']
            height_scale = self.video.h / frontend_height
            scaled_y = y_position * height_scale
            adjustment = self.video.h * 0.05
            adjusted_y = scaled_y - adjustment
            return min(max(0, adjusted_y), self.video.h)
        return min(max(0, y_position), self.video.h) if self.video else y_position
    
    def group_words(self, words: List[Dict], size: int):
        """Group words into chunks of specified size with validation"""
        return SubtitleValidator.validate(words, self.theme_options, size)

    def measure_text(self, word: str) -> Tuple[int, int]:
        """Measure text dimensions without creating a clip"""
        temp = TextClip(
            text=word,
            font=str(self.font_path) if self.font_path else None,
            font_size=self.theme_options['font_size'],
            method='label'  # Use label just for measurement
        )
        w, h = temp.size
        temp.close()
        return w, h

    def create_group_clips(self, words: List[Dict], start_time: float, end_time: float) -> List[TextClip]:
        """Create clips for each word in the group with proper timing and highlighting"""
        scaled_y = self.scale_position(self.theme_options['y_position'])
        clips = []
        
        # First pass: measure all words
        measurements = []
        total_width = 0
        for word in words:
            width, height = self.measure_text(word['word'])
            measurements.append((word, width))
            total_width += width + 10  # Space between words
        
        # Calculate starting position
        start_x = (self.video.w - total_width) / 2
        current_x = start_x
        max_height = int(self.video.h * 0.1)  # 10% of video height
        
        # Create and position clips with consistent approach
        for word, width in measurements:
            # Follow word_group.py positioning pattern: position first, then timing
            
            # Base clip (non-highlighted)
            base_clip = TextClip(
                text=word['word'], 
                color='white',
                font=str(self.font_path) if self.font_path else None,
                font_size=self.theme_options['font_size'],
                stroke_color=self.theme_options['stroke_color'],
                stroke_width=self.theme_options['stroke_width'],
                method='caption',
                size=(width + 20, int(self.video.h * 0.2)),  # Match word_group.py height
                text_align='center'
            )
            
            # Position first, then timing
            base = (base_clip
                   .with_position(('center', scaled_y))   # Center alignment first
                   .with_start(start_time)                # Start time second
                   .with_end(end_time))                   # End time third
            
            # Adjust horizontal position
            base = base.with_position((current_x, scaled_y))
            
            # Highlighted version - same approach
            highlight_clip = TextClip(
                text=word['word'],
                color=self.theme_options.get('highlight_color', '#ffff00'),
                font=str(self.font_path) if self.font_path else None,
                font_size=self.theme_options['font_size'],
                stroke_color=self.theme_options['stroke_color'],
                stroke_width=self.theme_options['stroke_width'],
                method='caption',
                size=(width + 20, int(self.video.h * 0.2)),  # Match word_group.py height
                text_align='center'
            )
            
            # Position first, then timing
            highlight = (highlight_clip
                        .with_position(('center', scaled_y))
                        .with_start(word['start'])
                        .with_end(word['end']))
            
            # Adjust horizontal position
            highlight = highlight.with_position((current_x, scaled_y))
            
            clips.extend([base, highlight])
            current_x += width + 10
        
        return clips

    def process(self, output_path: Path | str) -> Path:
        output_path = Path(output_path)
        text_clips: List[TextClip] = []
        
        # Apply validation and get word groups directly using the validator
        group_size = self.theme_options.get('group_size', 3)
        word_groups = SubtitleValidator.validate(
            self.transcription['words'],
            self.theme_options,
            group_size
        )
        
        # Create clips for each word group
        for group in word_groups:
            start_time = group[0]['start']
            end_time = group[-1]['end']
            
            group_clips = self.create_group_clips(group, start_time, end_time)
            text_clips.extend(group_clips)
        
        # Add watermark if enabled
        watermark = create_watermark(self.video, self.theme_options, self.watermark_font_path)
        if watermark:
            text_clips.append(watermark)
            print("Watermark added to text_clips in highlight_group.py")
        else:
            print("No watermark was returned in highlight_group.py")
        
        # Combine video with all text clips
        final_video = CompositeVideoClip([self.video] + text_clips)
        
        # Use temp path for audio processing
        temp_audio = self.get_temp_path(".m4a")
        
        final_video.write_videofile(
            str(output_path),
            codec=self.kwargs.get('codec', 'libx264'),
            audio_codec=self.kwargs.get('audio_codec', 'aac'),
            temp_audiofile=str(temp_audio)
        )
        
        self.cleanup()
        return output_path
