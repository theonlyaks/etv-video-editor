from moviepy.editor import VideoFileClip
from pydub import AudioSegment
import os
import tempfile
from pathlib import Path
from math import log10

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
        self.default_volume = 1.0  # Add default volume property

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

    def add_audio(self, audio_path: str, start_time: float = 0, duration: float = None, volume: float = None, loop: bool = False):
        """
        Add additional audio track to be mixed
        
        Args:
            audio_path (str): Path to the audio file
            start_time (float): Start time in seconds
            duration (float): Duration in seconds (optional). If None and loop=True, will loop for entire video
            volume (float): Volume scale between 0 and 1 (0 = mute, 1 = original volume, 0.5 = half volume)
            loop (bool): Whether to loop the audio if duration is longer than audio length
        """
        if not os.path.exists(audio_path):
            print(f"Audio file not found: {audio_path}")
            return False
        
        # Use default volume if none specified
        if volume is None:
            volume = self.default_volume
        
        # Clamp volume between 0 and 1
        volume = max(0, min(1, volume))
            
        self.additional_audio.append({
            'path': audio_path,
            'start_time': start_time,
            'duration': duration,
            'volume': volume,
            'loop': loop
        })
        print(f"Added audio track: {audio_path} at {start_time}s with volume {volume} {'(looping)' if loop else ''}")
        
        if self.original_audio_path:
            self._mix_audio()
        return True

    def _mix_audio(self):
        """Mix all audio tracks using pydub"""
        try:
            # Load original audio
            final_audio = AudioSegment.from_wav(self.original_audio_path)
            total_duration = len(final_audio)  # Get total duration in milliseconds
            
            # Mix in additional tracks
            for track in self.additional_audio:
                audio_segment = AudioSegment.from_file(track['path'])
                original_length = len(audio_segment)
                
                # Apply volume adjustment (convert 0-1 scale to decibel reduction)
                volume = track.get('volume', 1.0)
                if volume < 1:
                    # Convert to decibel reduction (0 = -infinity dB, 1 = 0 dB)
                    if volume > 0:
                        db_reduction = 20 * log10(volume)
                        audio_segment = audio_segment + db_reduction
                    else:
                        # If volume is 0, make it silent
                        audio_segment = audio_segment - 100  # effectively mute
                
                # Handle looping if enabled and duration is specified
                if track['loop'] and (track['duration'] is None or 
                                    int(track['duration'] * 1000) > original_length):
                    # Calculate how many loops we need
                    needed_duration = total_duration - int(track['start_time'] * 1000)
                    if track['duration']:
                        needed_duration = min(needed_duration, int(track['duration'] * 1000))
                    
                    num_loops = (needed_duration + original_length - 1) // original_length
                    audio_segment = audio_segment * num_loops
                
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
