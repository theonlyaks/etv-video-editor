from .base_case import BaseSubtitleCase
from moviepy import TextClip, CompositeVideoClip, ColorClip, ImageClip
from PIL import Image, ImageDraw
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np
from ..validators import SubtitleValidator
from ..watermark import create_watermark

class SubtitleCase(BaseSubtitleCase):
    def scale_position(self, y_position: float) -> float:
        """Scale position based on frontend/backend resolution difference with additional downward adjustment"""
        if self.theme_options.get('frontend_height') and self.video:
            frontend_height = self.theme_options['frontend_height']
            height_scale = self.video.h / frontend_height
            scaled_y = y_position * height_scale
            
            # Adjust downward by 2% of video height in addition to standard adjustment
            adjustment = self.video.h * 0.05  # Standard adjustment
            extra_adjustment = self.video.h * 0.07  # Additional 2% downward push
            adjusted_y = scaled_y - adjustment + extra_adjustment  # Subtract standard, add extra
            
            return min(max(0, adjusted_y), self.video.h)
        return min(max(0, y_position), self.video.h) if self.video else y_position

    def group_words(self, words: List[Dict], size: int):
        """Group words into chunks of specified size with validation"""
        return SubtitleValidator.validate(words, self.theme_options, size)

    def _get_rgb_color(self, color_name: str) -> Tuple[int, int, int]:
        """Convert common color names to RGB values"""
        color_map = {
            'black': (0, 0, 0),
            'white': (255, 255, 255),
            'red': (255, 0, 0),
            'green': (0, 255, 0),
            'blue': (0, 0, 255),
            'yellow': (255, 255, 0),
            # Add more colors as needed
        }
        return color_map.get(color_name.lower(), (0, 0, 0))  # Default to black

    def _create_rounded_rectangle(self, width: int, height: int, color: Tuple[int, int, int], corner_radius: int) -> ImageClip:
        """Create a rounded rectangle background"""
        # Ensure minimum dimensions to avoid broadcasting errors
        width = max(width, 1)
        height = max(height, 1)
        # Create a transparent image with the right size
        img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Draw rounded rectangle with full opacity
        draw.rounded_rectangle([(0, 0), (width - 1, height - 1)], corner_radius, fill=(*color, 255))

        return ImageClip(np.array(img))

    def _measure_text_width(self, text: str) -> int:
        """Measure the width of text to help determine appropriate clip size"""
        temp_clip = TextClip(
            text=text,
            font=str(self.font_path) if self.font_path else None,
            font_size=self.theme_options['font_size'],
            method='label'  # Use label for simple measurement
        )
        width = temp_clip.w
        temp_clip.close()
        return width

    def create_text_clip(self, words: List[Dict], start_time: float, end_time: float) -> TextClip:
        """Create a text clip with rounded background for a group of words"""
        scaled_y = self.scale_position(self.theme_options['y_position'])
        text = ' '.join(word['word'] for word in words)
        
        # First, measure the raw text width
        raw_text_width = self._measure_text_width(text)
        
        # Calculate a dynamic width based on content
        # Max is video width * 0.9, min is raw_text_width + padding
        max_allowed_width = int(self.video.w * 0.9)
        min_required_width = raw_text_width + 30  # Add padding
        
        # Use the smaller of the two to ensure it fits but isn't too wide
        dynamic_width = min(max_allowed_width, min_required_width)
        
        # Create text clip with the dynamic width
        text_clip = TextClip(
            text=text,
            color=self.theme_options['color'],
            font=str(self.font_path) if self.font_path else None,
            font_size=self.theme_options['font_size'],
            stroke_color=self.theme_options['stroke_color'],
            stroke_width=self.theme_options['stroke_width'],
            method='caption',
            size=(dynamic_width, None),  # Use our dynamic width calculation
            text_align='center'
        )

        # Calculate dimensions with padding
        text_width = text_clip.w + 30
        text_height = text_clip.h + 20
        
        # Create background with rounded corners
        bg_color = self._get_rgb_color(self.theme_options.get('bg_color', 'black'))
        corner_radius = self.theme_options.get('corner_radius', 10)
        
        bg_clip = (self._create_rounded_rectangle(text_width, text_height, bg_color, corner_radius)
                  .with_opacity(self.theme_options.get('bg_opacity', 0.5))
                  .with_duration(end_time - start_time)
                  .with_start(start_time)
                  .with_position('center'))

        # Position the text clip
        text_clip = (text_clip
                    .with_duration(end_time - start_time)
                    .with_start(start_time)
                    .with_position('center'))
        
        # Combine background and text
        composite = CompositeVideoClip([bg_clip, text_clip])
        
        # Apply final positioning - this ensures it's positioned exactly like word_group plus our adjustment
        return composite.with_position(('center', scaled_y))

    def process(self, output_path: Path | str) -> Path:
        """Process the video and add subtitles with backgrounds"""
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
            
            text_clip = self.create_text_clip(group, start_time, end_time)
            text_clips.append(text_clip)
        
        # Add watermark if enabled
        watermark = create_watermark(self.video, self.theme_options, self.watermark_font_path)
        if watermark:
            text_clips.append(watermark)
        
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
