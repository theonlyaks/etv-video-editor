import cv2
import numpy as np
from .base_effect import BaseEffect
from enum import Enum

class Position(Enum):
    TOP_LEFT = "top_left"
    TOP_RIGHT = "top_right"
    BOTTOM_LEFT = "bottom_left"
    BOTTOM_RIGHT = "bottom_right"
    CENTER = "center"

class BrandKitEffect(BaseEffect):
    def __init__(self, logo_path: str, start_time: float = 0.0, duration: float = 0.0,
                 position: Position = Position.TOP_RIGHT, 
                 height_percent: float = 15.0,  # Changed from width_percent to height_percent
                 padding: int = 20,
                 opacity: float = 1.0):
        super().__init__()
        
        self.logo = cv2.imread(logo_path, cv2.IMREAD_UNCHANGED)
        if self.logo is None:
            raise ValueError(f"Could not load logo from {logo_path}")
        
        # Convert BGR to BGRA if logo doesn't have alpha channel
        if self.logo.shape[2] == 3:
            self.logo = cv2.cvtColor(self.logo, cv2.COLOR_BGR2BGRA)
        
        self.parameter_specs = {
            'start_time': {'type': float, 'min': 0.0},
            'duration': {'type': float, 'min': 0.0},
            'position': {'type': Position, 'values': list(Position)},
            'height_percent': {'type': float, 'min': 1.0, 'max': 50.0},
            'padding': {'type': int, 'min': 0, 'max': 100},
            'opacity': {'type': float, 'min': 0.0, 'max': 1.0}
        }
        
        self.parameters = {
            'start_time': start_time,
            'duration': duration,
            'position': position,
            'height_percent': height_percent,
            'padding': padding,
            'opacity': opacity
        }

    def _resize_logo(self, frame_width: int, frame_height: int) -> np.ndarray:
        """Resize logo based on target height while maintaining aspect ratio"""
        # Calculate target height as percentage of frame height
        target_height = int(frame_height * (self.parameters['height_percent'] / 100))
        
        # Calculate width maintaining aspect ratio
        original_aspect = self.logo.shape[1] / self.logo.shape[0]  # width/height
        target_width = int(target_height * original_aspect)
        
        # If width exceeds frame width, adjust both dimensions
        if target_width > frame_width * 0.9:  # Allow up to 90% of frame width
            target_width = int(frame_width * 0.9)
            target_height = int(target_width / original_aspect)
        
        return cv2.resize(self.logo, (target_width, target_height), interpolation=cv2.INTER_LANCZOS4)

    def _get_position(self, frame_shape: tuple, logo_shape: tuple) -> tuple:
        """Calculate logo position based on selected position"""
        frame_h, frame_w = frame_shape[:2]
        logo_h, logo_w = logo_shape[:2]
        padding = self.parameters['padding']
        
        positions = {
            Position.TOP_LEFT: (padding, padding),
            Position.TOP_RIGHT: (frame_w - logo_w - padding, padding),
            Position.BOTTOM_LEFT: (padding, frame_h - logo_h - padding),
            Position.BOTTOM_RIGHT: (frame_w - logo_w - padding, frame_h - logo_h - padding),
            Position.CENTER: ((frame_w - logo_w) // 2, (frame_h - logo_h) // 2)
        }
        
        return positions[self.parameters['position']]

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        fps = 30
        current_time = frame_number / fps
        
        # Only check time range if duration is specified (greater than 0)
        if self.parameters['duration'] > 0 and (
           current_time < self.parameters['start_time'] or \
           current_time > self.parameters['start_time'] + self.parameters['duration']):
            return frame
        
        # Create a copy of the frame
        result = frame.copy()
        
        # Resize logo
        logo = self._resize_logo(frame.shape[1], frame.shape[0])
        
        # Get position
        x, y = self._get_position(frame.shape, logo.shape)
        
        # Extract alpha channel and apply opacity
        alpha = logo[:, :, 3] / 255.0 * self.parameters['opacity']
        
        # Blend logo with frame
        for c in range(3):  # BGR channels
            result[y:y + logo.shape[0], x:x + logo.shape[1], c] = \
                frame[y:y + logo.shape[0], x:x + logo.shape[1], c] * (1 - alpha) + \
                logo[:, :, c] * alpha
        
        return result
