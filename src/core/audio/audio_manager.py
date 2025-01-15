from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip
from typing import List, Dict, Tuple
import tempfile
import os
from .audio_analysis import AudioAnalyzer

class AudioManager:
    def __init__(self):
        self.audio_tracks: List[Dict] = []
        self.sound_effects: List[Dict] = []
        self.final_audio = None
        self.final_audio_path = None
        self.temp_dir = tempfile.mkdtemp()
        self.original_audio = None
        self.analyzer = AudioAnalyzer()
        
    def extract_audio_from_video(self, video_path: str):
        """Extract audio from video and add it as a base track"""
        video = VideoFileClip(video_path)
        if video.audio is not None:
            self.audio_tracks.append({
                'audio': video.audio,
                'start_time': 0,
                'duration': video.duration
            })
        video.close()

    def add_audio(self, audio_path: str, start_time: float = 0, duration: float = None):
        """Add additional audio track"""
        try:
            audio = AudioFileClip(audio_path)
            if duration and duration > 0:
                audio = audio.subclip(0, min(duration, audio.duration))
            self.audio_tracks.append({
                'audio': audio,
                'start_time': max(0, start_time),
                'duration': duration if duration and duration > 0 else audio.duration
            })
        except Exception as e:
            print(f"Warning: Failed to add audio {audio_path}: {e}")
        
    def add_sound_effect(self, sound_effect_path: str, timestamps: List[float]):
        """Add a sound effect to be played at specific timestamps"""
        self.sound_effects.append({
            'path': sound_effect_path,
            'timestamps': timestamps
        })
    
    def mix_audio(self, video_duration: float, fps: float = None):
        """Mix all audio tracks"""
        if not self.audio_tracks:
            return None

        clips_to_mix = []
        
        for track in self.audio_tracks:
            try:
                clip = track['audio']
                if clip is None:
                    continue
                    
                start_time = track['start_time']
                duration = track['duration']
                
                if duration and duration > 0:
                    clip = clip.subclip(0, duration)
                    
                clip = clip.set_start(start_time)
                if fps:
                    clip.fps = int(fps)  # Ensure fps is an integer
                clips_to_mix.append(clip)
            except Exception as e:
                print(f"Warning: Failed to process audio track: {e}")
                continue

        if clips_to_mix:
            try:
                self.final_audio = CompositeAudioClip(clips_to_mix)
                self.final_audio.fps = int(fps) if fps else 44100
            except Exception as e:
                print(f"Warning: Failed to create composite audio: {e}")
                self.final_audio = None
        else:
            self.final_audio = None

    def analyze_audio_file(self, audio_path: str, 
                          threshold: float = 0.5, 
                          min_distance: float = 0.5) -> List[Tuple[float, float]]:
        """
        Analyze audio file for significant changes/jumps
        
        Args:
            audio_path: Path to audio file
            threshold: Sensitivity of jump detection
            min_distance: Minimum distance between jumps in seconds
            
        Returns:
            List of (timestamp, magnitude) tuples where jumps were detected
        """
        self.analyzer.load_audio(audio_path)
        return self.analyzer.detect_audio_jumps(
            threshold=threshold,
            min_distance=min_distance
        )
        
    def get_audio_segments(self, audio_path: str, 
                          threshold: float = 0.5,
                          min_distance: float = 0.5,
                          min_segment_length: float = 1.0) -> List[Tuple[float, float]]:
        """
        Get audio segments based on detected jumps
        
        Args:
            audio_path: Path to audio file
            threshold: Sensitivity of jump detection
            min_distance: Minimum distance between jumps in seconds
            min_segment_length: Minimum length of resulting segments in seconds
            
        Returns:
            List of (start_time, end_time) tuples representing audio segments
        """
        self.analyzer.load_audio(audio_path)
        jumps = self.analyzer.detect_audio_jumps(
            threshold=threshold,
            min_distance=min_distance
        )
        return self.analyzer.get_audio_segments(jumps, min_segment_length)

    def __del__(self):
        # Clean up audio clips
        for track in self.audio_tracks:
            if track['audio'] is not None:
                track['audio'].close()
            
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)
