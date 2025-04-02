from .base_case import BaseSubtitleCase
from moviepy import TextClip, CompositeVideoClip
from pathlib import Path
from typing import List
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

    def create_text_clip(self, word_info: dict) -> TextClip:
        """Create a text clip for a specific word"""
        scaled_y = self.scale_position(self.theme_options['y_position'])
        
        # Make each word larger and more prominent
        text_clip = TextClip(
            text=word_info['word'],
            color=self.theme_options['color'],
            bg_color=None,
            font=str(self.font_path) if self.font_path else None,
            method='caption',
            size=(self.video.w, int(self.video.h * 0.2)),
            font_size=self.theme_options['font_size'],
            stroke_color=self.theme_options['stroke_color'],
            stroke_width=self.theme_options['stroke_width']
        )
        
        # Add timing for the specific word
        return (text_clip
                .with_position(('center', scaled_y))
                .with_start(word_info['start'])
                .with_end(word_info['end']))

    def process(self, output_path: Path | str) -> Path:
        """Process the video and add subtitles"""
        output_path = Path(output_path)
        text_clips: List[TextClip] = []
        
        # Create clips for each word
        for word in self.transcription['words']:
            text_clip = self.create_text_clip(word)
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
