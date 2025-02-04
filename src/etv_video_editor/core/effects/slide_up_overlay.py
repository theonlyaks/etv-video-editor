import cv2
import numpy as np
from .base_effect import BaseEffect

class SlideUpOverlay(BaseEffect):
    def __init__(self, image_path: str):
        super().__init__()
        # Load image with alpha channel
        self.original_image = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
        if self.original_image is None:
            raise ValueError(f"Could not load image from {image_path}")
        # Convert BGR to BGRA if image doesn't have alpha channel
        if self.original_image.shape[-1] == 3:
            self.original_image = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2BGRA)
        
        self.parameter_specs = {
            'start_time': {'type': float, 'min': 0.0},
            'duration': {'type': float, 'min': 0.0},
            'animation_duration': {'type': float, 'min': 0.1, 'max': 10.0},
            'width_percentage': {'type': float, 'min': 0.1, 'max': 0.8}  # Add width control
        }
        
        self.parameters = {
            'start_time': 0.0,
            'duration': 2.0,
            'animation_duration': 0.5,
            'width_percentage': 0.45  # 45% of screen width is typically good for 9:16
        }

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        fps = getattr(self, 'fps', 30)
        current_time = frame_number / fps
        
        if current_time < self.parameters['start_time'] or \
           current_time > self.parameters['start_time'] + self.parameters['duration']:
            return frame

        # Get frame dimensions (assuming 9:16 aspect ratio)
        frame_height, frame_width = frame.shape[:2]
        
        # Calculate overlay width as percentage of frame width (default 45%)
        overlay_width = int(frame_width * self.parameters['width_percentage'])
        
        # For 1080x1920 video, this gives us roughly 486x486 for a square image
        # or maintains aspect ratio for non-square images
        aspect_ratio = self.original_image.shape[1] / self.original_image.shape[0]
        overlay_height = int(overlay_width / aspect_ratio)
        
        # Resize image maintaining alpha channel
        self.image = cv2.resize(self.original_image, (overlay_width, overlay_height))
        
        # Calculate animation progress
        time_since_start = current_time - self.parameters['start_time']
        progress = min(1.0, time_since_start / self.parameters['animation_duration'])
        
        # Position calculations
        target_y = int(frame_height * 0.8) - overlay_height  # Final Y position at 80% height
        start_y = frame_height  # Start from bottom
        current_y = int(start_y - (start_y - target_y) * progress)
        
        # Center horizontally
        x_position = (frame_width - overlay_width) // 2
        
        # Create result frame
        result = frame.copy()
        
        # Handle transparency
        if current_y + overlay_height > frame_height:
            visible_height = frame_height - current_y
            if visible_height <= 0:
                return result
                
            # Get alpha channel for visible portion
            alpha = self.image[:visible_height, :, 3] / 255.0
            alpha = np.expand_dims(alpha, axis=-1)
            
            # Blend with alpha
            overlay_region = self.image[:visible_height, :, :3]
            frame_region = result[current_y:frame_height, x_position:x_position + overlay_width]
            blended = frame_region * (1 - alpha) + overlay_region * alpha
            result[current_y:frame_height, x_position:x_position + overlay_width] = blended
        else:
            # Get alpha channel
            alpha = self.image[:, :, 3] / 255.0
            alpha = np.expand_dims(alpha, axis=-1)
            
            # Blend with alpha
            overlay_region = self.image[:, :, :3]
            frame_region = result[current_y:current_y + overlay_height, x_position:x_position + overlay_width]
            blended = frame_region * (1 - alpha) + overlay_region * alpha
            result[current_y:current_y + overlay_height, x_position:x_position + overlay_width] = blended
        
        return result
