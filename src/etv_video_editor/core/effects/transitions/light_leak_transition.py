import cv2
import numpy as np
from .transition_base import BaseTransition, TransitionDirection

class LightLeakTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.RIGHT, duration: float = 0.5,
                 color: tuple = (255, 255, 255), intensity: float = 0.95, 
                 flash_count: int = 3, flash_pattern: str = 'quick'):
        super().__init__(direction, duration)
        self.color = np.array(color, dtype=np.float32)
        self.intensity = intensity
        self.flash_count = flash_count
        self.flash_pattern = flash_pattern

    def _create_flash_pattern(self, progress: float) -> float:
        if self.flash_pattern == 'quick':
            flashes = np.sin(progress * np.pi * self.flash_count * 2) ** 2
            flashes = np.power(flashes, 0.5)
            
        elif self.flash_pattern == 'pulse':
            flashes = np.exp(-((progress - 0.5) ** 2) / 0.1)
            
        elif self.flash_pattern == 'stutter':
            flashes = 0
            for i in range(self.flash_count):
                center = i / (self.flash_count - 1)
                flashes += np.exp(-((progress - center) ** 2) / 0.02)
            flashes = np.minimum(flashes, 1.0)
            
        return flashes

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        if previous_frame is None:
            return current_frame
            
        progress = max(0.001, min(0.999, progress))
        
        # Convert frames to float32
        current_float = current_frame.astype(np.float32)
        previous_float = previous_frame.astype(np.float32)
        
        # Create flash intensity
        flash_intensity = self._create_flash_pattern(progress)
        
        # Create the flash effect
        flash = np.ones_like(current_float) * self.color.reshape(1, 1, 3)
        
        # Blend frames with flash
        blend_weight = np.clip(2 * abs(progress - 0.5), 0, 1)
        base_blend = current_float * progress + previous_float * (1 - progress)
        
        # Apply flash with intensity
        flash_contribution = flash * flash_intensity * self.intensity
        result = np.clip(base_blend + flash_contribution, 0, 255)
        
        # Add subtle contrast boost during flash
        if flash_intensity > 0.2:
            result = np.power(result / 255.0, 0.95) * 255.0
        
        return result.astype(np.uint8)
