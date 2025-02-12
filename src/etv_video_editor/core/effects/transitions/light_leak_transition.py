import cv2
import numpy as np
from .transition_base import BaseTransition, TransitionDirection

class LightLeakTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.RIGHT, duration: float = 0.5,
                 color: tuple = (255, 200, 100), intensity: float = 0.8, 
                 blur_amount: int = 150, glow_size: float = 0.3):
        super().__init__(direction, duration)
        self.color = np.array(color, dtype=np.float32)
        self.intensity = max(0.1, min(1.0, intensity))
        self.blur_amount = max(50, min(200, blur_amount))
        self.glow_size = max(0.1, min(0.5, glow_size))
        self.cached_leak = None
        self.last_shape = None

    def _create_light_leak(self, height: int, width: int, progress: float) -> np.ndarray:
        """Create the light leak pattern"""
        shape = (height, width)
        if self.cached_leak is None or self.last_shape != shape:
            self.last_shape = shape

        # Create gradient based on direction
        if self.direction in [TransitionDirection.LEFT, TransitionDirection.RIGHT]:
            x = np.linspace(0, 1, width)
            gradient = np.tile(x, (height, 1))
        else:
            y = np.linspace(0, 1, height)
            gradient = np.tile(y, (width, 1)).T

        # Adjust gradient based on direction
        if self.direction in [TransitionDirection.LEFT, TransitionDirection.TOP]:
            gradient = 1 - gradient

        # Create light leak pattern
        center_pos = progress
        falloff = self.glow_size
        leak = np.exp(-((gradient - center_pos) ** 2) / (2 * falloff ** 2))
        
        # Apply color
        leak = np.expand_dims(leak, axis=2)
        colored_leak = leak * self.color.reshape(1, 1, 3)
        
        # Apply blur for glow effect
        colored_leak = cv2.GaussianBlur(colored_leak, (0, 0), self.blur_amount)
        
        # Normalize and apply intensity
        colored_leak = colored_leak / colored_leak.max() * self.intensity
        
        return colored_leak.astype(np.float32)

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        if previous_frame is None:
            return current_frame
            
        # Ensure progress stays within valid range
        progress = max(0.001, min(1.0, progress))
        
        height, width = current_frame.shape[:2]
        
        # Create light leak effect
        light_leak = self._create_light_leak(height, width, progress)
        
        # Calculate blend weights
        blend_weight = np.clip(2 * abs(progress - 0.5), 0, 1)
        
        # Convert frames to float32
        current_float = current_frame.astype(np.float32)
        previous_float = previous_frame.astype(np.float32)
        
        # Blend frames with light leak
        blended = (current_float * progress + previous_float * (1 - progress))
        result = np.clip(blended + light_leak * 255, 0, 255)
        
        return result.astype(np.uint8)
