import cv2
import numpy as np
from .base_effect import BaseEffect

class PhotoOverlayEffect(BaseEffect):
    def __init__(self, image_path: str, start_time: float, duration: float):
        super().__init__()
        # Load the image
        self.image = cv2.imread(image_path)
        if self.image is None:
            raise ValueError(f"Could not load image from {image_path}")
            
        self.parameter_specs = {
            'start_time': {'type': float, 'min': 0.0},
            'duration': {'type': float, 'min': 0.0},
            'opacity': {'type': float, 'min': 0.0, 'max': 1.0}
        }
        
        self.parameters = {
            'start_time': start_time,
            'duration': duration,
            'opacity': 1.0  # Default full opacity
        }
        
    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        target_height, target_width = frame.shape[:2]
        
        # Calculate current time based on frame number and FPS
        # Assuming FPS is set in timeline
        fps = getattr(self, 'fps', 30)  # Default to 30 if not set
        current_time = frame_number / fps
        
        # Check if we should be showing the photo
        start_time = self.parameters['start_time']
        duration = self.parameters['duration']
        
        if current_time < start_time or current_time > start_time + duration:
            return frame
            
        # Resize image to match frame dimensions
        resized_image = cv2.resize(self.image, (target_width, target_height))
        
        # Apply opacity if it's not 1.0 (full opacity)
        opacity = self.parameters['opacity']
        if opacity < 1.0:
            return cv2.addWeighted(frame, 1 - opacity, resized_image, opacity, 0)
        else:
            return resized_image  # Return full photo when opacity is 1.0
