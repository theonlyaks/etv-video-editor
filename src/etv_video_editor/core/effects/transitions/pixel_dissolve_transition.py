import cv2
import numpy as np
from .transition_base import BaseTransition, TransitionDirection

class PixelDissolveTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.NONE, duration: float = 0.5,
                 block_size: int = 8, randomize: bool = True, reverse: bool = False):
        super().__init__(direction, duration)
        self.block_size = max(1, min(block_size, 32))  # Constrain block size between 1 and 32
        self.randomize = randomize
        self.reverse = reverse
        self.pattern = None
        self.last_shape = None

    def _create_dissolve_pattern(self, height: int, width: int) -> np.ndarray:
        """Create or retrieve the dissolve pattern matrix"""
        shape = (height, width)
        if self.pattern is None or self.last_shape != shape:
            blocks_h = height // self.block_size + (1 if height % self.block_size else 0)
            blocks_w = width // self.block_size + (1 if width % self.block_size else 0)
            
            if self.randomize:
                # Create random pattern
                pattern = np.random.permutation(blocks_h * blocks_w)
            else:
                # Create sequential pattern
                pattern = np.arange(blocks_h * blocks_w)
            
            if self.reverse:
                pattern = pattern[::-1]
                
            # Reshape to 2D
            pattern = pattern.reshape(blocks_h, blocks_w)
            
            # Normalize to 0-1 range
            pattern = pattern / (blocks_h * blocks_w)
            
            # Resize to match frame dimensions
            self.pattern = cv2.resize(pattern, (width, height), interpolation=cv2.INTER_NEAREST)
            self.last_shape = shape
            
        return self.pattern

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        if previous_frame is None:
            return current_frame
            
        # Ensure progress stays within valid range
        progress = max(0.001, min(1.0, progress))
        
        height, width = current_frame.shape[:2]
        
        # Get or create dissolve pattern
        pattern = self._create_dissolve_pattern(height, width)
        
        # Create mask based on progress and pattern
        mask = (pattern < progress).astype(np.float32)
        
        # Add extra dimension for RGB if needed
        if len(current_frame.shape) == 3:
            mask = np.expand_dims(mask, axis=2)
            
        # Blend frames using the mask
        result = current_frame * mask + previous_frame * (1 - mask)
        
        return result.astype(np.uint8)
