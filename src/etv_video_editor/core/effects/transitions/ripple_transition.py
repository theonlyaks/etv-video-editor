import cv2
import numpy as np
from .transition_base import BaseTransition, TransitionDirection

class RippleTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.NONE, duration: float = 0.5,
                 frequency: float = 20.0, amplitude: float = 0.05, 
                 wave_count: int = 2, spread_speed: float = 1.5):
        super().__init__(direction, duration)
        self.frequency = frequency  # Number of ripples
        self.amplitude = amplitude  # Strength of the ripple effect
        self.wave_count = wave_count  # Number of concurrent waves
        self.spread_speed = spread_speed  # How fast the ripples spread
        self.cached_pattern = None
        self.last_shape = None
        
    def _create_ripple_pattern(self, height: int, width: int, progress: float) -> tuple:
        """Generate displacement maps for ripple effect"""
        y, x = np.mgrid[0:height, 0:width].astype(np.float32)
        
        # Convert coordinates to center origin
        center_y, center_x = height / 2, width / 2
        y = y - center_y
        x = x - center_x
        
        # Calculate polar coordinates
        r = np.sqrt(x*x + y*y)
        max_r = np.sqrt(center_x*center_x + center_y*center_y)
        
        # Create ripple pattern
        phase = progress * 2 * np.pi * self.spread_speed
        normalized_r = r / max_r
        
        # Generate multiple waves with different frequencies
        displacement = np.zeros_like(r)
        for i in range(self.wave_count):
            wave_progress = (progress + i/self.wave_count) % 1.0
            wave = np.sin(normalized_r * self.frequency - phase * (i + 1))
            displacement += wave * np.exp(-normalized_r * 2) * (1 - wave_progress)
        
        displacement *= self.amplitude * max_r
        
        # Calculate displacement maps
        theta = np.arctan2(y, x)
        dx = displacement * np.cos(theta)
        dy = displacement * np.sin(theta)
        
        # Create sampling maps
        map_x = (x + dx + center_x).astype(np.float32)
        map_y = (y + dy + center_y).astype(np.float32)
        
        # Ensure coordinates stay within bounds
        map_x = np.clip(map_x, 0, width - 1)
        map_y = np.clip(map_y, 0, height - 1)
        
        return map_x, map_y
        
    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        if previous_frame is None:
            return current_frame
            
        # Ensure progress stays within valid range
        progress = max(0.001, min(1.0, progress))
        
        height, width = current_frame.shape[:2]
        
        # Generate ripple displacement maps
        map_x, map_y = self._create_ripple_pattern(height, width, progress)
        
        # Apply displacement to both frames
        current_warped = cv2.remap(current_frame, map_x, map_y, cv2.INTER_LINEAR)
        previous_warped = cv2.remap(previous_frame, map_x, map_y, cv2.INTER_LINEAR)
        
        # Blend between frames
        result = cv2.addWeighted(
            previous_warped, 1 - progress,
            current_warped, progress,
            0
        )
        
        # Add subtle blur based on displacement intensity
        blur_amount = int(5 * self.amplitude * (1 - abs(progress - 0.5) * 2))
        if blur_amount > 0:
            result = cv2.GaussianBlur(result, (0, 0), blur_amount)
        
        return result
