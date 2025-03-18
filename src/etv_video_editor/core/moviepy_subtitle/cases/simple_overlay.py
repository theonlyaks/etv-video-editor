from .base_case import BaseSubtitleCase
from moviepy import TextClip, CompositeVideoClip
import os
from pathlib import Path
from typing import List

class SubtitleCase(BaseSubtitleCase):
    def scale_position(self, y_position: float) -> float:
        if self.theme_options.get('frontend_height') and self.video:
            frontend_height = self.theme_options['frontend_height']
            height_scale = self.video.h / frontend_height
            scaled_y = y_position * height_scale
            adjustment = self.video.h * 0.05
            adjusted_y = scaled_y - adjustment
            return min(max(0, adjusted_y), self.video.h)
        return min(max(0, y_position), self.video.h) if self.video else y_position

    def create_text_clip(self, text: str, start_time: float, end_time: float) -> TextClip:
        """Create a text clip for a specific time range"""
        scaled_y = self.scale_position(self.theme_options['y_position'])
        
        text_clip = TextClip(
            text=text,
            color=self.theme_options['color'],
            bg_color=self.theme_options['bg_color'],
            font=str(self.font_path) if self.font_path else None,
            method='caption',
            size=(self.video.w, int(self.video.h * 0.2)),
            font_size=self.theme_options['font_size'],
            stroke_color=self.theme_options['stroke_color'],
            stroke_width=self.theme_options['stroke_width']
        )
        
        # Position the clip and set its duration
        return (text_clip
                .with_position(('center', scaled_y))
                .with_start(start_time)
                .with_end(end_time))

    def process(self, output_path: Path | str) -> Path:
        output_path = Path(output_path)
        text_clips: List[TextClip] = []
        
        # Create text clips for each word with timing
        for word in self.transcription['words']:
            text_clip = self.create_text_clip(
                text=word['word'],
                start_time=word['start'],
                end_time=word['end']
            )
            text_clips.append(text_clip)
        
        # Combine video with all text clips
        final_video = CompositeVideoClip([self.video] + text_clips)
        
        # Use temp path only for audio processing
        temp_audio = self.get_temp_path(".m4a")
        
        final_video.write_videofile(
            str(output_path),
            codec=self.kwargs.get('codec', 'libx264'),
            audio_codec=self.kwargs.get('audio_codec', 'aac'),
            temp_audiofile=str(temp_audio)
        )
        
        self.cleanup()
        return output_path
