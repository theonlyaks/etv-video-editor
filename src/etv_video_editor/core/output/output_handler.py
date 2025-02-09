import os
import tempfile
from typing import Optional, Dict
from moviepy.editor import VideoFileClip, AudioFileClip, CompositeVideoClip
import shutil
import time

class OutputHandler:
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
        
    def create_final_output(
        self,
        video_path: str,
        output_path: str,
        audio_path: Optional[str] = None,
        output_settings: Dict = None
    ) -> str:
        """Creates final video output with audio"""
        settings = {
            'codec': 'libx264',
            'audio_codec': 'aac',
            'bitrate': '8000k',
            'audio_bitrate': '192k',
            'fps': None,
            'threads': 4,
            'preset': 'medium'
        }
        if output_settings:
            settings.update(output_settings)

        processed_video = VideoFileClip(video_path)
        
        if audio_path:
            audio_clip = AudioFileClip(audio_path)
            final_clip = processed_video.set_audio(audio_clip)
        else:
            final_clip = processed_video
            
        # Export with FFmpeg
        final_clip.write_videofile(
            output_path,
            codec=settings['codec'],
            audio_codec=settings['audio_codec'],
            bitrate=settings['bitrate'],
            audio_bitrate=settings['audio_bitrate'],
            fps=settings['fps'],
            threads=settings['threads'],
            preset=settings['preset'],
            temp_audiofile=os.path.join(self.temp_dir, 'temp_audio.m4a'),
            remove_temp=True
        )
        
        # Cleanup
        processed_video.close()
        if audio_path:
            audio_clip.close()
            
        return output_path
        
    def get_temp_path(self, filename: str) -> str:
        """Get temporary file path"""
        return os.path.join(self.temp_dir, filename)
        
    def __del__(self):
        """Cleanup temporary directory"""
        try:
            if hasattr(self, 'temp_dir') and self.temp_dir and os.path.exists(self.temp_dir):
                # Wait a moment to ensure files are released
                time.sleep(0.1)
                # Try multiple times to remove the directory
                for _ in range(3):
                    try:
                        shutil.rmtree(self.temp_dir)
                        break
                    except PermissionError:
                        time.sleep(0.5)
        except Exception:
            pass
