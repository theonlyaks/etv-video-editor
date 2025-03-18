from .word_group import SubtitleCase as WordGroupCase
from moviepy import TextClip, CompositeVideoClip, ColorClip, ImageClip
from PIL import Image, ImageDraw
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np

class SubtitleCase(WordGroupCase):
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
        # Create a transparent image with the right size
        img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Draw rounded rectangle with full opacity
        draw.rounded_rectangle([(0, 0), (width - 1, height - 1)], corner_radius, fill=(*color, 255))

        return ImageClip(np.array(img))

    def create_text_clip(self, words: List[Dict], start_time: float, end_time: float) -> TextClip:
        """Create a text clip with rounded background for a group of words"""
        scaled_y = self.scale_position(self.theme_options['y_position'])
        text = ' '.join(word['word'] for word in words)
        
        # Create temporary text clip to measure dimensions
        temp_text = TextClip(
            text=text,
            color=self.theme_options['color'],
            font=str(self.font_path) if self.font_path else None,
            font_size=self.theme_options['font_size'],
            stroke_color=self.theme_options['stroke_color'],
            stroke_width=self.theme_options['stroke_width']
        )

        # Calculate dimensions with padding
        text_width = temp_text.w + 30
        text_height = temp_text.h + 10  # Increased vertical padding only
        
        # Create background with rounded corners
        bg_color = self._get_rgb_color(self.theme_options.get('bg_color', 'black'))
        corner_radius = self.theme_options.get('corner_radius', 10)
        
        bg_clip = (self._create_rounded_rectangle(text_width, text_height, bg_color, corner_radius)
                  .with_opacity(self.theme_options.get('bg_opacity', 0.5))
                  .with_duration(end_time - start_time)
                  .with_start(start_time)
                  .with_position('center'))

        # Create final text clip
        text_clip = (temp_text
                    .with_duration(end_time - start_time)
                    .with_start(start_time)
                    .with_position('center'))
        
        # Combine background and text
        composite = CompositeVideoClip([bg_clip, text_clip])
        
        # Position the combined clip on the video
        return composite.with_position(('center', scaled_y))

    def process(self, output_path: Path | str) -> Path:
        """Process the video and add subtitles with backgrounds"""
        output_path = Path(output_path)
        text_clips: List[TextClip] = []
        
        # Get word groups
        group_size = self.theme_options.get('group_size', 3)
        word_groups = self.group_words(self.transcription['words'], group_size)
        
        # Create clips for each word group
        for group in word_groups:
            start_time = group[0]['start']
            end_time = group[-1]['end']
            
            text_clip = self.create_text_clip(group, start_time, end_time)
            text_clips.append(text_clip)
        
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
