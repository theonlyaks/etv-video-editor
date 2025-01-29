from moviepy.editor import VideoFileClip
from pydub import AudioSegment
import os
import tempfile
from pathlib import Path

class AudioManager:
    def __init__(self, temp_dir=None):
        # Use provided temp_dir, or create in system's temp directory
        if temp_dir:
            self.temp_dir = Path(temp_dir)
        else:
            self.temp_dir = Path(tempfile.gettempdir()) / 'etv_video_editor'
        
        os.makedirs(self.temp_dir, exist_ok=True)
            
        self.original_audio_path = None
        self.final_audio_path = None
        self.video_clip = None
        self.additional_audio = []

    def get_temp_dir(self) -> str:
        """Get the current temporary directory path"""
        return self.temp_dir

    def set_temp_dir(self, temp_dir: str) -> None:
        """Set a custom temporary directory path"""
        if self.original_audio_path or self.final_audio_path:
            raise RuntimeError("Cannot change temp directory while audio files exist")
        
        os.makedirs(temp_dir, exist_ok=True)
        self.temp_dir = temp_dir

    def extract_audio_from_video(self, video_path: str):
        """Extract audio from video and save to temp file"""
        print(f"Extracting audio from: {video_path}")
        self.video_clip = VideoFileClip(video_path)
        
        if self.video_clip.audio is not None:
            self.original_audio_path = os.path.join(self.temp_dir, "original_audio.wav")
            # Write directly to WAV file
            self.video_clip.audio.write_audiofile(self.original_audio_path)
            self.final_audio_path = self.original_audio_path
            print(f"Saved original audio to: {self.original_audio_path}")
            return True
        else:
            print("Warning: Video has no audio track")
            return False

    def add_audio(self, audio_path: str, start_time: float = 0, duration: float = None):
        """Add additional audio track to be mixed"""
        if not os.path.exists(audio_path):
            print(f"Audio file not found: {audio_path}")
            return False
            
        self.additional_audio.append({
            'path': audio_path,
            'start_time': start_time,
            'duration': duration
        })
        print(f"Added audio track: {audio_path} at {start_time}s")
        
        # Mix immediately if we have original audio
        if self.original_audio_path:
            self._mix_audio()
        return True

    def _mix_audio(self):
        """Mix all audio tracks using pydub"""
        try:
            # Load original audio
            final_audio = AudioSegment.from_wav(self.original_audio_path)
            
            # Mix in additional tracks
            for track in self.additional_audio:
                audio_segment = AudioSegment.from_file(track['path'])
                
                # Apply duration limit if specified
                if track['duration']:
                    audio_segment = audio_segment[:int(track['duration'] * 1000)]
                
                # Convert start time to milliseconds
                start_ms = int(track['start_time'] * 1000)
                
                # Overlay the audio at specified position
                final_audio = final_audio.overlay(audio_segment, position=start_ms)
            
            # Save final mixed audio
            self.final_audio_path = os.path.join(self.temp_dir, "final_mixed_audio.wav")
            final_audio.export(self.final_audio_path, format="wav")
            print(f"Saved mixed audio to: {self.final_audio_path}")
            
        except Exception as e:
            print(f"Error mixing audio: {e}")
            self.final_audio_path = self.original_audio_path  # Fallback to original audio

    def cleanup(self):
        """Cleanup resources"""
        if self.video_clip:
            self.video_clip.close()
        
        # Convert paths to strings for comparison
        temp_dir_str = str(self.temp_dir)
        temp_root_str = str(Path(tempfile.gettempdir()))
        
        # Only remove directory if it's the default temp location
        if os.path.exists(temp_dir_str) and temp_dir_str.startswith(temp_root_str):
            import shutil
            shutil.rmtree(temp_dir_str)

    def __del__(self):
        self.cleanup()
