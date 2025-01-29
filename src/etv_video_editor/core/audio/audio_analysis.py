import librosa
import numpy as np
from typing import List, Tuple
import logging

class AudioAnalyzer:
    def __init__(self):
        self.sr = None
        self.audio_data = None
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def load_audio(self, audio_path: str):
        """Load audio file using librosa"""
        self.logger.info(f"Loading audio file: {audio_path}")
        self.audio_data, self.sr = librosa.load(audio_path)
        self.logger.info(f"Loaded audio: {len(self.audio_data)/self.sr:.2f} seconds")

    def detect_audio_jumps(self, 
                          threshold: float = 0.5, 
                          window_size: int = 2048,
                          min_distance: float = 0.5) -> List[Tuple[float, float]]:
        """
        Detect significant changes in audio amplitude that might indicate jumps
        
        Args:
            threshold: Amplitude threshold for jump detection (0.0 to 1.0)
            window_size: Size of the analysis window in samples
            min_distance: Minimum distance between detected jumps in seconds
            
        Returns:
            List of tuples containing (timestamp, jump_magnitude)
        """
        if self.audio_data is None:
            raise ValueError("No audio data loaded. Call load_audio first.")

        self.logger.info("Detecting audio jumps...")
        # Calculate RMS energy
        energy = librosa.feature.rms(y=self.audio_data, frame_length=window_size)[0]
        
        # Calculate energy differences
        energy_diff = np.diff(energy)
        total_frames = len(energy_diff)
        
        # Find peaks in energy differences
        peaks = []
        min_samples = int(min_distance * self.sr / window_size)
        
        for i in range(1, total_frames - 1):
            if i % (total_frames // 10) == 0:  # Log progress every 10%
                self.logger.info(f"Processing... {(i/total_frames)*100:.1f}%")
                
            if abs(energy_diff[i]) > threshold:
                if energy_diff[i] > energy_diff[i-1] and energy_diff[i] > energy_diff[i+1]:
                    # Check minimum distance from previous peak
                    if not peaks or (i - peaks[-1][0]) >= min_samples:
                        time = librosa.frames_to_time(i, sr=self.sr, hop_length=window_size)
                        magnitude = abs(energy_diff[i])
                        peaks.append((time, magnitude))

        self.logger.info(f"Detected {len(peaks)} audio jumps")
        if peaks:
            self.logger.info(f"First jump at {peaks[0][0]:.2f}s, last jump at {peaks[-1][0]:.2f}s")
        return peaks

    def get_audio_segments(self, jumps: List[Tuple[float, float]], min_segment_length: float = 1.0) -> List[Tuple[float, float]]:
        """
        Convert jump points into audio segments
        
        Args:
            jumps: List of (timestamp, magnitude) tuples from detect_audio_jumps
            min_segment_length: Minimum length of a segment in seconds
            
        Returns:
            List of (start_time, end_time) tuples
        """
        if not jumps:
            return [(0, librosa.get_duration(y=self.audio_data, sr=self.sr))]

        segments = []
        current_start = 0
        
        for jump_time, _ in jumps:
            if jump_time - current_start >= min_segment_length:
                segments.append((current_start, jump_time))
            current_start = jump_time

        # Add final segment
        total_duration = librosa.get_duration(y=self.audio_data, sr=self.sr)
        if total_duration - current_start >= min_segment_length:
            segments.append((current_start, total_duration))

        self.logger.info(f"Created {len(segments)} segments from {len(jumps)} jumps")
        return segments
