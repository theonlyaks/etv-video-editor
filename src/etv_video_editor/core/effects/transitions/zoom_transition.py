import cv2
import numpy as np
from enum import Enum
from .transition_base import BaseTransition, TransitionDirection

class ZoomStyle(Enum):
    IN = "in"      # Zoom in to new frame
    OUT = "out"    # Zoom out from old frame
    CROSS = "cross"  # Cross-zoom between frames

class ZoomTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.NONE,
                 duration: float = 0.5, style: ZoomStyle = ZoomStyle.CROSS,
                 max_zoom: float = 1.5, blur_amount: float = 3.0,
                 ease_function: str = "cubic"):
        super().__init__(direction, duration)
        self.style = style
        self.max_zoom = max(1.1, min(3.0, max_zoom))
        self.blur_amount = max(0.0, min(5.0, blur_amount))
        self.ease_function = ease_function
        
    def _ease(self, x: float) -> float:
        """Apply easing function to make zoom smooth"""
        if self.ease_function == "cubic":
            return x * x * (3 - 2 * x)
        elif self.ease_function == "quartic":
            return 1 - (1 - x) * (1 - x) * (1 - x) * (1 - x)
        return x  # Linear
        
    def _zoom_frame(self, frame: np.ndarray, zoom_factor: float, center_offset: tuple = (0, 0)) -> np.ndarray:
        """Apply zoom to frame with optional center offset"""
        height, width = frame.shape[:2]
        
        # Calculate zoomed dimensions
        zoomed_width = int(width * zoom_factor)
        zoomed_height = int(height * zoom_factor)
        
        # Apply zoom
        if zoom_factor != 1.0:
            frame = cv2.resize(frame, (zoomed_width, zoomed_height))
            
            # Calculate crop region
            start_x = (zoomed_width - width) // 2 + int(center_offset[0] * width)
            start_y = (zoomed_height - height) // 2 + int(center_offset[1] * height)
            
            # Ensure bounds
            start_x = max(0, min(start_x, zoomed_width - width))
            start_y = max(0, min(start_y, zoomed_height - height))
            
            # Crop to original size
            frame = frame[start_y:start_y + height, start_x:start_x + width]
        
        return frame

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        if previous_frame is None:
            return current_frame
            
        # Ensure progress stays within valid range
        progress = max(0.001, min(1.0, progress))
        
        # Apply easing
        eased_progress = self._ease(progress)
        
        # Calculate zoom factors based on style
        if self.style == ZoomStyle.IN:
            current_zoom = 1.0 + (self.max_zoom - 1.0) * (1 - eased_progress)
            previous_zoom = 1.0
        elif self.style == ZoomStyle.OUT:
            current_zoom = 1.0
            previous_zoom = 1.0 + (self.max_zoom - 1.0) * eased_progress
        else:  # CROSS
            current_zoom = 1.0 + (self.max_zoom - 1.0) * (1 - eased_progress)
            previous_zoom = 1.0 + (self.max_zoom - 1.0) * eased_progress
            
        # Apply zoom to both frames
        current_zoomed = self._zoom_frame(current_frame, current_zoom)
        previous_zoomed = self._zoom_frame(previous_frame, previous_zoom)
        
        # Apply optional blur based on zoom factor
        if self.blur_amount > 0:
            blur_size = int(max(1, self.blur_amount * abs(current_zoom - 1.0)))
            if blur_size > 1:
                current_zoomed = cv2.GaussianBlur(current_zoomed, (0, 0), blur_size)
                previous_zoomed = cv2.GaussianBlur(previous_zoomed, (0, 0), blur_size)
        
        # Blend frames
        result = cv2.addWeighted(
            current_zoomed, progress,
            previous_zoomed, 1 - progress,
            0
        )
        
        return result.astype(np.uint8)
