from .base_case import BaseSubtitleCase
from moviepy import TextClip, CompositeVideoClip
from pathlib import Path
from typing import List, Dict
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

    def create_text_clip(self, words: List[Dict], start_time: float, end_time: float) -> TextClip:
        """Create a text clip for a group of words"""
        scaled_y = self.scale_position(self.theme_options['y_position'])

        # Join words with space
        text = ' '.join(word['word'] for word in words)
        
        text_clip = TextClip(
            text=text,
            color=self.theme_options['color'],
            # bg_color=self.theme_options['bg_color'],
            font=str(self.font_path) if self.font_path else None,
            method='caption',
            text_align='center',
            size=(self.video.w, int(self.video.h * 0.2)),
            font_size=self.theme_options['font_size'],
            stroke_color=self.theme_options['stroke_color'],
            stroke_width=self.theme_options['stroke_width']
        )
        
        return (text_clip
                .with_position(('center', scaled_y))
                .with_start(start_time)
                .with_end(end_time))

    def group_words(self, words: List[Dict], size: int):
        """Group words into chunks of specified size with validation"""
        # Use the unified validation function
        return SubtitleValidator.validate(words, self.theme_options, size)

    def process(self, output_path: Path | str) -> Path:
        """Process the video and add subtitles in groups"""
        output_path = Path(output_path)
        text_clips: List[TextClip] = []
        
        # Get word groups with validation
        group_size = self.theme_options.get('group_size', 3)
        word_groups = self.group_words(self.transcription['words'], group_size)
        
        # Create clips for each word group
        for group in word_groups:
            # Use first word's start time and last word's end time for the group
            start_time = group[0]['start']
            end_time = group[-1]['end']
            
            text_clip = self.create_text_clip(group, start_time, end_time)
            text_clips.append(text_clip)
        
        # Add watermark if enabled
        watermark = create_watermark(self.video, self.theme_options, self.watermark_font_path)
        if watermark:
            text_clips.append(watermark)
        
        # Combine video with text clips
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
