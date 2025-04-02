from .base_case import BaseSubtitleCase
from moviepy import TextClip, CompositeVideoClip
from pathlib import Path
from typing import List, Dict, Tuple
from itertools import islice
from ..validators import SubtitleValidator
from ..watermark import create_watermark

class SubtitleCase(BaseSubtitleCase):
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
        # Use the unified validation function
        return SubtitleValidator.validate(words, self.theme_options, size)

    def measure_text(self, word: str) -> Tuple[int, int]:
        """Measure text dimensions"""
        temp = TextClip(
            text=word,
            font=str(self.font_path) if self.font_path else None,
            font_size=self.theme_options['font_size'],
            method='label'  # Use label for measurement only
        )
        w, h = temp.size
        temp.close()
        return w, h

    def create_word_clip(self, word: Dict, width: int, height: int, is_active: bool) -> TextClip:
        """Create a text clip with proper sizing and opacity"""
        opacity = 1.0 if is_active else self.theme_options.get('inactive_opacity', 0.3)
        
        # Use same size settings as word_group.py for consistency
        text_clip = TextClip(
            text=word['word'],
            color=self.theme_options['color'],
            font=str(self.font_path) if self.font_path else None,
            font_size=self.theme_options['font_size'],
            stroke_color=self.theme_options['stroke_color'],
            stroke_width=self.theme_options['stroke_width'],
            method='caption',
            size=(width + 20, int(self.video.h * 0.2)),  # Match word_group.py height
            text_align='center'
        )
        
        return text_clip.with_opacity(opacity)

    def create_group_clips(self, words: List[Dict], group_start: float, group_end: float) -> List[TextClip]:
        """Create clips for a group with progressive fade"""
        scaled_y = self.scale_position(self.theme_options['y_position'])
        clips = []
        
        # First pass: measure all words
        measurements = []
        total_width = 0
        max_height = int(self.video.h * 0.1)  # 10% of video height
        
        for word in words:
            width, _ = self.measure_text(word['word'])
            measurements.append((word, width))
            total_width += width + 10
        
        # Calculate starting position
        start_x = (self.video.w - total_width) / 2
        current_x = start_x
        
        # Second pass: create clips with proper timing and positioning
        for word, width in measurements:
            # Follow word_group.py positioning pattern: position first, then timing
            faded_clip = self.create_word_clip(word, width, max_height, False)
            visible_clip = self.create_word_clip(word, width, max_height, True)
            
            # Position first, then set timing - exactly like word_group.py
            faded = (faded_clip
                    .with_position(('center', scaled_y))  # Center alignment first
                    .with_start(group_start)              # Start time second
                    .with_end(word['start']))             # End time third
            
            # Set horizontal position without changing vertical
            faded = faded.with_position((current_x, scaled_y))
            
            # Same approach for visible clip
            visible = (visible_clip
                     .with_position(('center', scaled_y))  # Center alignment first
                     .with_start(word['start'])            # Start time second
                     .with_end(group_end))                 # End time third
            
            # Set horizontal position without changing vertical
            visible = visible.with_position((current_x, scaled_y))
            
            clips.extend([faded, visible])
            current_x += width + 10
        
        return clips

    def process(self, output_path: Path | str) -> Path:
        """Process the video and add subtitles"""
        output_path = Path(output_path)
        text_clips: List[TextClip] = []
        
        # Get word groups with validation
        group_size = self.theme_options.get('group_size', 3)
        word_groups = self.group_words(self.transcription['words'], group_size)
        
        # Process each group
        for group in word_groups:
            group_start = group[0]['start']
            group_end = group[-1]['end']
            
            group_clips = self.create_group_clips(group, group_start, group_end)
            text_clips.extend(group_clips)
        
        # Add watermark if enabled
        watermark = create_watermark(self.video, self.theme_options, self.watermark_font_path)
        if watermark:
            text_clips.append(watermark)
        
        # Create final video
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
