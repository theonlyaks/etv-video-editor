from .base_case import BaseSubtitleCase
from moviepy import TextClip, CompositeVideoClip
from pathlib import Path
from typing import List, Dict, Tuple
import re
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

    def split_into_words(self, text: str) -> List[str]:
        """Split text into words, handling multiple spaces"""
        return [word for word in re.split(r'\s+', text.strip()) if word]

    def create_word_timings(self, words: List[str], segment_start: float, segment_end: float, 
                           group_size: int) -> List[Dict]:
        """Create timing for each word in the segment"""
        total_words = len(words)
        total_duration = segment_end - segment_start
        
        # Essential check to prevent division by zero
        if total_words == 0:
            return []
        
        if total_duration <= 0:
            total_duration = 0.1  # Set a minimum duration to avoid division by zero
        
        # Calculate time per word to ensure even distribution
        time_per_word = total_duration / total_words
        
        word_timings = []
        current_time = segment_start
        
        for i, word in enumerate(words):
            word_start = segment_start + (i * time_per_word)
            word_end = word_start + time_per_word
            
            # Ensure last word ends exactly at segment end
            if i == total_words - 1:
                word_end = segment_end
            
            word_timings.append({
                'word': word,
                'start': word_start,
                'end': word_end
            })
        
        return word_timings

    def create_text_clip(self, words: List[Dict], start_time: float, end_time: float) -> TextClip:
        """Create a text clip for a group of words"""
        scaled_y = self.scale_position(self.theme_options['y_position'])
        text = ' '.join(word['word'] for word in words)

        # Create the text clip with proper positioning
        text_clip = TextClip(
            text=text,
            color=self.theme_options['color'],
            font=str(self.font_path) if self.font_path else None,
            method='caption',
            text_align='center',
            size=(int(self.video.w * 0.7) , int(self.video.h * 0.2)),
            font_size=self.theme_options['font_size'],
            stroke_color=self.theme_options['stroke_color'],
            stroke_width=self.theme_options['stroke_width']
        )
        
        # Ensure text is positioned consistently with word_group.py
        # The key is to use with_position last after setting duration and timing
        return (text_clip
                .with_start(start_time)
                .with_end(end_time)
                .with_position(('center', scaled_y)))

    def process_segment(self, segment: Dict) -> List[TextClip]:
        """Process a single segment into groups of word clips"""
        group_size = self.theme_options.get('group_size', 3)
        
        # Basic validation for empty text
        if not segment.get('text', '').strip():
            return []
            
        words = self.split_into_words(segment['text'])
        
        # Skip if no words
        if not words:
            return []
        
        # Create word timings with even distribution
        word_timings = self.create_word_timings(
            words,
            segment.get('start', 0),
            segment.get('end', 0),
            group_size
        )
        
        # Skip if no word timings were created
        if not word_timings:
            return []
        
        # Apply validations
        if self.theme_options.get('is_capitalise', False):
            word_timings = SubtitleValidator.capitalize_words(word_timings)

        # Apply minimum word duration validation
        min_duration = self.theme_options.get('min_word_duration', 0.05)
        word_timings = SubtitleValidator.validate_word_duration(word_timings, min_duration)
        
        clips = []
        # Process words in groups
        for i in range(0, len(word_timings), group_size):
            group = word_timings[i:i + group_size]
            if group:
                # Use exact word timings for start and end
                start_time = group[0]['start']
                # For end time, use either the last word's end or the next group's start
                if i + group_size < len(word_timings):
                    end_time = word_timings[i + group_size]['start']
                else:
                    end_time = group[-1]['end']
                
                clip = self.create_text_clip(group, start_time, end_time)
                clips.append(clip)
        
        return clips

    def process(self, output_path: Path | str) -> Path:
        """Process the video and add subtitles"""
        output_path = Path(output_path)
        text_clips: List[TextClip] = []
        
        # Process each segment
        for segment in self.transcription.get('segments', []):
            segment_clips = self.process_segment(segment)
            text_clips.extend(segment_clips)
        
        # Add watermark if enabled
        watermark = create_watermark(self.video, self.theme_options, self.watermark_font_path)
        if watermark:
            text_clips.append(watermark)
        
        # Create final video
        final_video = CompositeVideoClip([self.video] + text_clips)
        temp_audio = self.get_temp_path(".m4a")
        
        final_video.write_videofile(
            str(output_path),
            codec=self.kwargs.get('codec', 'libx264'),
            audio_codec=self.kwargs.get('audio_codec', 'aac'),
            temp_audiofile=str(temp_audio)
        )
        
        self.cleanup()
        return output_path
