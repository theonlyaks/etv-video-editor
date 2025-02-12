from moviepy.editor import VideoFileClip
from pydub import AudioSegment
import os
import tempfile
from pathlib import Path
from math import log10
import uuid

class AudioManager:
    def __init__(self, temp_dir=None):
        # Always require a temp_dir, fallback to a subdirectory in project if none provided
        if temp_dir:
            self.temp_dir = Path(temp_dir)
        else:
            # Fallback to project's temp directory
            project_root = Path(__file__).parent.parent.parent.parent.parent
            self.temp_dir = project_root / 'temp' / 'audio'
        
        # Ensure the temp directory exists
        os.makedirs(self.temp_dir, exist_ok=True)
            
        # Initialize paths within the temp directory
        self.original_audio_path = None
        self.final_audio_path = None
        self.video_clip = None
        self.additional_audio = []
        self.default_volume = 1.0

    def get_temp_dir(self) -> str:
        """Get the current temporary directory path"""
        return self.temp_dir

    def set_temp_dir(self, temp_dir: str) -> None:
        """Set a custom temporary directory path"""
        if self.original_audio_path or self.final_audio_path:
            # Move existing files to new temp directory if they exist
            new_temp_dir = Path(temp_dir)
            os.makedirs(new_temp_dir, exist_ok=True)
            
            if self.original_audio_path and os.path.exists(self.original_audio_path):
                new_path = new_temp_dir / Path(self.original_audio_path).name
                os.rename(self.original_audio_path, new_path)
                self.original_audio_path = str(new_path)
                
            if self.final_audio_path and os.path.exists(self.final_audio_path):
                new_path = new_temp_dir / Path(self.final_audio_path).name
                os.rename(self.final_audio_path, new_path)
                self.final_audio_path = str(new_path)
        
        self.temp_dir = Path(temp_dir)
        os.makedirs(self.temp_dir, exist_ok=True)

    def extract_audio_from_video(self, video_path: str) -> str:
        """Extract audio from video file and return the path to extracted audio."""
        unique_id = str(uuid.uuid4())[:8]  # First 8 chars of UUID for brevity
        audio_filename = f"original_audio_{unique_id}.wav"
        self.original_audio_path = os.path.join(self.temp_dir, audio_filename)
        
        try:
            # Extract audio using moviepy
            video = VideoFileClip(video_path)
            audio = video.audio
            if audio is not None:
                audio.write_audiofile(self.original_audio_path)
                video.close()
                return self.original_audio_path
            else:
                print("No audio found in video file")
                video.close()
                return None
        except Exception as e:
            print(f"Error extracting audio: {e}")
            return None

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
            
            # Generate unique filename for mixed audio
            unique_id = str(uuid.uuid4())[:8]
            mixed_audio_filename = f"final_mixed_audio_{unique_id}.wav"
            self.final_audio_path = os.path.join(self.temp_dir, mixed_audio_filename)
            
            # Save final mixed audio
            final_audio.export(self.final_audio_path, format="wav")
            print(f"Saved mixed audio to: {self.final_audio_path}")
            
        except Exception as e:
            print(f"Error mixing audio: {e}")
            self.final_audio_path = self.original_audio_path  # Fallback to original audio

    def cleanup(self):
        """Cleanup resources"""
        if self.video_clip:
            self.video_clip.close()
        
        # Only clean up files, not the directory itself since it was provided by user
        if self.original_audio_path and os.path.exists(self.original_audio_path):
            os.remove(self.original_audio_path)
        if self.final_audio_path and os.path.exists(self.final_audio_path):
            os.remove(self.final_audio_path)

    def __del__(self):
        self.cleanup()
