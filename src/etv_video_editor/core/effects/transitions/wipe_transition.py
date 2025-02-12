import cv2
import numpy as np
from enum import Enum
from .transition_base import BaseTransition, TransitionDirection

class WipeStyle(Enum):
    CLOCK = "clock"
    LINEAR = "linear"
    RADIAL = "radial"
    CURTAIN = "curtain"    # New curtain style

class WipeTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.RIGHT, 
                 duration: float = 0.5, style: WipeStyle = WipeStyle.CLOCK,
                 blur_edge: bool = True, blur_amount: float = 5.0,
                 reverse: bool = False, curtain_curve: float = 0.3):  # Added curtain_curve parameter
        super().__init__(direction, duration)
        self.style = style
        self.blur_edge = blur_edge
        self.blur_amount = blur_amount
        self.reverse = reverse
        self.cached_mask = None
        self.last_shape = None
        self.curtain_curve = max(0.0, min(0.5, curtain_curve))  # Control curtain curve amount
        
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
                position = width - position if not self.reverse else position
                mask[:, :position] = 1
            else:
                position = position if not self.reverse else width - position
                mask[:, -position:] = 1
        else:
            position = int(height * progress)
            if self.direction == TransitionDirection.TOP:
                position = height - position if not self.reverse else position
                mask[:position, :] = 1
            else:
                position = position if not self.reverse else height - position
                mask[-position:, :] = 1
                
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
            mask = distances <= (max_distance * (1 - progress))
        else:
            mask = distances <= (max_distance * progress)
            
        return mask.astype(np.float32)

    def _create_curtain_mask(self, height: int, width: int, progress: float) -> np.ndarray:
        """Create curtain-style wipe mask"""
        mask = np.zeros((height, width), dtype=np.float32)
        
        if self.direction in [TransitionDirection.LEFT, TransitionDirection.RIGHT]:
            # Horizontal curtains (opening from center to sides)
            center_x = width // 2
            curtain_width = int(width * progress / 2)
            
            # Create curved edges using sine function
            y_coords = np.arange(height)
            curve = np.sin(y_coords * np.pi / height) * self.curtain_curve * curtain_width
            
            for y in range(height):
                curve_offset = int(curve[y])
                if self.reverse:
                    # Close curtains (move from sides to center)
                    left_edge = center_x - curtain_width + curve_offset
                    right_edge = center_x + curtain_width - curve_offset
                    mask[y, left_edge:right_edge] = 1.0
                else:
                    # Open curtains (move from center to sides)
                    mask[y, :center_x-curtain_width-curve_offset] = 1.0
                    mask[y, center_x+curtain_width+curve_offset:] = 1.0
                    
        else:  # TOP or BOTTOM
            # Vertical curtains (opening from center to top/bottom)
            center_y = height // 2
            curtain_height = int(height * progress / 2)
            
            # Create curved edges using sine function
            x_coords = np.arange(width)
            curve = np.sin(x_coords * np.pi / width) * self.curtain_curve * curtain_height
            
            for x in range(width):
                curve_offset = int(curve[x])
                if self.reverse:
                    # Close curtains (move from top/bottom to center)
                    top_edge = center_y - curtain_height + curve_offset
                    bottom_edge = center_y + curtain_height - curve_offset
                    mask[top_edge:bottom_edge, x] = 1.0
                else:
                    # Open curtains (move from center to top/bottom)
                    mask[:center_y-curtain_height-curve_offset, x] = 1.0
                    mask[center_y+curtain_height+curve_offset:, x] = 1.0
        
        return mask

    def _apply_edge_blur(self, mask: np.ndarray) -> np.ndarray:
        """Apply blur to mask edges"""
        if self.blur_edge:
            mask = cv2.GaussianBlur(mask, (0, 0), self.blur_amount)
        return mask

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        if previous_frame is None:
            return current_frame
            
        # Ensure progress stays within valid range
        progress = max(0.001, min(1.0, progress))
        
        height, width = current_frame.shape[:2]
        
        # Create appropriate mask based on style
        if self.style == WipeStyle.CLOCK:
            mask = self._create_clock_mask(height, width, progress)
        elif self.style == WipeStyle.LINEAR:
            mask = self._create_linear_mask(height, width, progress)
        elif self.style == WipeStyle.CURTAIN:
            mask = self._create_curtain_mask(height, width, progress)
        else:  # RADIAL
            mask = self._create_radial_mask(height, width, progress)
            
        # Apply edge blur if enabled
        mask = self._apply_edge_blur(mask)
        
        # Add channel dimension for RGB if needed
        if len(current_frame.shape) == 3:
            mask = np.expand_dims(mask, axis=2)
            
        # Blend frames using mask
        result = current_frame * mask + previous_frame * (1 - mask)
        
        return result.astype(np.uint8)
