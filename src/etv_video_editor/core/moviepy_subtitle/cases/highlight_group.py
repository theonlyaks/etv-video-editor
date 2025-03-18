from .word_group import SubtitleCase as WordGroupCase
from moviepy import TextClip, CompositeVideoClip
from pathlib import Path
from typing import List, Dict, Tuple

class SubtitleCase(WordGroupCase):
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
        
        # Create and position clips
        for word, width in measurements:
            # Create single clip that changes color at word's time
            text_clip = TextClip(
                text=word['word'], 
                color='white',  # Hardcoded to white instead of using theme_options
                font=str(self.font_path) if self.font_path else None,
                font_size=self.theme_options['font_size'],
                stroke_color=self.theme_options['stroke_color'],
                stroke_width=self.theme_options['stroke_width'],
                method='caption',
                size=(width + 20, max_height),  # Add padding
                text_align='center'
            )
            
            # Base clip (non-highlighted)
            base = (text_clip
                   .with_position((current_x, scaled_y))
                   .with_duration(end_time - start_time)
                   .with_start(start_time))
            
            # Highlighted version
            highlight = TextClip(
                text=word['word'],
                color=self.theme_options.get('highlight_color', '#ffff00'),
                font=str(self.font_path) if self.font_path else None,
                font_size=self.theme_options['font_size'],
                stroke_color=self.theme_options['stroke_color'],
                stroke_width=self.theme_options['stroke_width'],
                method='caption',
                size=(width + 20, max_height),
                text_align='center'
            ).with_position((current_x, scaled_y))
            
            # Add highlight during word's time
            highlight = (highlight
                       .with_duration(word['end'] - word['start'])
                       .with_start(word['start']))
            
            clips.extend([base, highlight])
            current_x += width + 10
        
        return clips

    def process(self, output_path: Path | str) -> Path:
        output_path = Path(output_path)
        text_clips: List[TextClip] = []
        
        # Get word groups
        group_size = self.theme_options.get('group_size', 3)
        word_groups = self.group_words(self.transcription['words'], group_size)
        
        # Create clips for each word group
        for group in word_groups:
            start_time = group[0]['start']
            end_time = group[-1]['end']
            
            group_clips = self.create_group_clips(group, start_time, end_time)
            text_clips.extend(group_clips)
        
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
