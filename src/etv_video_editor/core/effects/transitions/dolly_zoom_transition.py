import cv2
import numpy as np
from enum import Enum
from .transition_base import BaseTransition, TransitionDirection

class DollyMode(Enum):
    PUSH_IN = "push_in"      # Zoom in on current frame, zoom out on previous
    PULL_OUT = "pull_out"    # Zoom out on current frame, zoom in on previous
    OPPOSING = "opposing"    # One zooms in while other zooms out
    RESET = "reset"         # Start zoomed and return to original size

class DollyZoomTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.NONE,
                 duration: float = 0.5, mode: DollyMode = DollyMode.PUSH_IN,
                 intensity: float = 1.5, focus_center: bool = True,
                 blur_amount: float = 2.0):
        super().__init__(direction, duration)
        self.mode = mode
        self.intensity = max(1.1, min(2.0, intensity))
        self.focus_center = focus_center
        self.blur_amount = max(0.0, min(5.0, blur_amount))

    def _calculate_zoom_factors(self, progress: float) -> tuple:
        """Calculate complementary zoom factors for dolly effect"""
        # Use smooth easing for more natural movement
        smooth_progress = 0.5 - np.cos(progress * np.pi) * 0.5
        
        if self.mode == DollyMode.RESET:
            # Start zoomed and smoothly return to original size
            zoom_factor = 1.0 + (self.intensity - 1.0) * (1.0 - smooth_progress)
            return zoom_factor, zoom_factor  # Both frames use same zoom
        elif self.mode == DollyMode.PUSH_IN:
            current_zoom = 1.0 + (self.intensity - 1.0) * smooth_progress
            previous_zoom = 1.0 + (self.intensity - 1.0) * (1 - smooth_progress)
        elif self.mode == DollyMode.PULL_OUT:
            current_zoom = 1.0 + (self.intensity - 1.0) * (1 - smooth_progress)
            previous_zoom = 1.0 + (self.intensity - 1.0) * smooth_progress
        else:  # OPPOSING
            current_zoom = 1.0 + (self.intensity - 1.0) * smooth_progress
            previous_zoom = current_zoom  # Both frames zoom equally but in opposite directions
            
        return current_zoom, previous_zoom

    def _apply_dolly_zoom(self, frame: np.ndarray, zoom_factor: float) -> np.ndarray:
        """Apply dolly zoom effect to a single frame"""
        height, width = frame.shape[:2]
        
        # Calculate zoomed dimensions
        zoomed_width = int(width * zoom_factor)
        zoomed_height = int(height * zoom_factor)
        
        # Resize frame for zoom effect
        zoomed = cv2.resize(frame, (zoomed_width, zoomed_height))
        
        if self.focus_center:
            # Keep center in focus
            crop_width = width
            crop_height = height
            
            start_x = (zoomed_width - crop_width) // 2
            start_y = (zoomed_height - crop_height) // 2
            
            # Ensure we stay within bounds
            start_x = max(0, min(start_x, zoomed_width - crop_width))
            start_y = max(0, min(start_y, zoomed_height - crop_height))
            
            cropped = zoomed[start_y:start_y + crop_height, 
                           start_x:start_x + crop_width]
        else:
            # Scale entire frame
            cropped = cv2.resize(zoomed, (width, height))
        
        return cropped

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        if previous_frame is None:
            return current_frame
            
        # Ensure progress stays within valid range
        progress = max(0.001, min(1.0, progress))
        
        # Calculate zoom factors
        current_zoom, previous_zoom = self._calculate_zoom_factors(progress)
        
        # Apply dolly zoom to both frames
        current_dolly = self._apply_dolly_zoom(current_frame, current_zoom)
        previous_dolly = self._apply_dolly_zoom(previous_frame, previous_zoom)
        
        # Apply motion blur based on zoom speed
        if self.blur_amount > 0:
            zoom_speed = abs(current_zoom - previous_zoom)
            blur_size = int(max(1, min(15, zoom_speed * self.blur_amount * 20)))
            if blur_size % 2 == 0:
                blur_size += 1
            if blur_size > 1:
                current_dolly = cv2.GaussianBlur(current_dolly, (blur_size, blur_size), 0)
                previous_dolly = cv2.GaussianBlur(previous_dolly, (blur_size, blur_size), 0)
        
        # Special handling for RESET mode
        if self.mode == DollyMode.RESET:
            # For reset mode, we only use the current frame
            zoom_factor, _ = self._calculate_zoom_factors(progress)
            result = self._apply_dolly_zoom(current_frame, zoom_factor)
            
            # Apply motion blur if enabled
            if self.blur_amount > 0:
                zoom_speed = abs(zoom_factor - 1.0)
                blur_size = int(max(1, min(15, zoom_speed * self.blur_amount * 20)))
                if blur_size % 2 == 0:
                    blur_size += 1
                if blur_size > 1:
                    result = cv2.GaussianBlur(result, (blur_size, blur_size), 0)
                    
            return result
        
        # Blend frames
        result = cv2.addWeighted(
            current_dolly, progress,
            previous_dolly, 1 - progress,
            0
        )
        
        return result.astype(np.uint8)
