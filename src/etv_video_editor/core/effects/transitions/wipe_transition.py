import cv2
import numpy as np
from enum import Enum
from .transition_base import BaseTransition, TransitionDirection

class WipeStyle(Enum):
    CLOCK = "clock"
    LINEAR = "linear"
    RADIAL = "radial"

class WipeTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.RIGHT, 
                 duration: float = 0.5, style: WipeStyle = WipeStyle.CLOCK,
                 blur_edge: bool = True, blur_amount: float = 5.0,
                 reverse: bool = False):
        super().__init__(direction, duration)
        self.style = style
        self.blur_edge = blur_edge
        self.blur_amount = blur_amount
        self.reverse = reverse
        self.cached_mask = None
        self.last_shape = None
        
    def _create_clock_mask(self, height: int, width: int, progress: float) -> np.ndarray:
        """Create circular clock wipe mask"""
        center = (width // 2, height // 2)
        radius = int(np.sqrt(width * width + height * height))
        angle = 360 * progress
        
        mask = np.zeros((height, width), dtype=np.float32)
        axes = (width, height)
        
        # Draw circular sector
        if progress > 0:
            cv2.ellipse(mask, center, (radius, radius), 
                       -90, 0, angle if not self.reverse else -angle,
                       1, -1)
            
        return mask
        
    def _create_linear_mask(self, height: int, width: int, progress: float) -> np.ndarray:
        """Create linear wipe mask"""
        mask = np.zeros((height, width), dtype=np.float32)
        
        if self.direction in [TransitionDirection.LEFT, TransitionDirection.RIGHT]:
            position = int(width * progress)
            if self.direction == TransitionDirection.LEFT:
                mask[:, :position] = 1 if self.reverse else 0
                mask[:, position:] = 0 if self.reverse else 1
            else:
                mask[:, :position] = 0 if self.reverse else 1
                mask[:, position:] = 1 if self.reverse else 0
        else:
            position = int(height * progress)
            if self.direction == TransitionDirection.TOP:
                mask[:position, :] = 1 if self.reverse else 0
                mask[position:, :] = 0 if self.reverse else 1
            else:
                mask[:position, :] = 0 if self.reverse else 1
                mask[position:, :] = 1 if self.reverse else 0
                
        return mask
        
    def _create_radial_mask(self, height: int, width: int, progress: float) -> np.ndarray:
        """Create radial wipe mask"""
        center = (width // 2, height // 2)
        y, x = np.ogrid[:height, :width]
        
        # Calculate distances from center
        distances = np.sqrt((x - center[0])**2 + (y - center[1])**2)
        max_distance = np.sqrt(width * width + height * height) / 2
        
        # Create radial mask
        if self.reverse:
            mask = distances >= (max_distance * progress)
        else:
            mask = distances <= (max_distance * progress)
            
        return mask.astype(np.float32)

    def _apply_edge_blur(self, mask: np.ndarray) -> np.ndarray:
        """Apply blur to mask edges"""
        if self.blur_edge:
            mask = cv2.GaussianBlur(mask, (0, 0), self.blur_amount)
        return mask

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        if previous_frame is None:
            return current_frame
            
        # Scale progress based on duration
        # For example, if duration is 2 seconds, progress should move twice as slow
        scaled_progress = progress / self.duration if self.duration > 0 else progress
        
        # Ensure progress stays within valid range
        scaled_progress = max(0.001, min(1.0, scaled_progress))
        
        height, width = current_frame.shape[:2]
        
        # Create appropriate mask based on style
        if self.style == WipeStyle.CLOCK:
            mask = self._create_clock_mask(height, width, scaled_progress)
        elif self.style == WipeStyle.LINEAR:
            mask = self._create_linear_mask(height, width, scaled_progress)
        else:  # RADIAL
            mask = self._create_radial_mask(height, width, scaled_progress)
            
        # Apply edge blur if enabled
        mask = self._apply_edge_blur(mask)
        
        # Add channel dimension for RGB if needed
        if len(current_frame.shape) == 3:
            mask = np.expand_dims(mask, axis=2)
            
        # Blend frames using mask
        result = current_frame * mask + previous_frame * (1 - mask)
        
        return result.astype(np.uint8)
