import cv2
import numpy as np
import math
from .base_effect import BaseEffect

class VideoOverlayEffect(BaseEffect):
    def __init__(self, media_path: str, start_time: float, duration: float,
                 is_video: bool = True, pan_amplitude: int = 0,
                 zoom_factor: float = 1.2, zoom_speed: float = 0.0002):
        super().__init__()
        self.media_path = media_path
        self.is_video = is_video
        
        if is_video:
            self.cap = cv2.VideoCapture(media_path)
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        else:
            self.overlay_image = cv2.imread(media_path)
            if self.overlay_image is None:
                raise ValueError(f"Could not load image: {media_path}")
        
        self.parameter_specs = {
            'start_time': {'type': float, 'min': 0.0},
            'duration': {'type': float, 'min': 0.0},
            'pan_amplitude': {'type': int, 'min': 0, 'max': 100},
            'zoom_factor': {'type': float, 'min': 1.0, 'max': 1.5},
            'zoom_speed': {'type': float, 'min': 0.0, 'max': 0.001}
        }
        
        self.parameters = {
            'start_time': start_time,
            'duration': duration,
            'pan_amplitude': pan_amplitude,
            'zoom_factor': zoom_factor,
            'zoom_speed': zoom_speed
        }

    def _calculate_pan_offset(self, frame_number: int) -> int:
        """Calculate horizontal pan offset based on frame number"""
        if self.parameters['pan_amplitude'] == 0:
            return 0
        return int(math.sin(frame_number * 0.1) * self.parameters['pan_amplitude'])

    def _calculate_dynamic_zoom(self, frame_number: int) -> float:
        """Calculate progressive zoom factor"""
        base_zoom = self.parameters['zoom_factor']
        zoom_speed = self.parameters['zoom_speed']
        additional_zoom = frame_number * zoom_speed
        return min(base_zoom + additional_zoom, base_zoom + 0.3)

    def _apply_zoom_and_pan(self, frame: np.ndarray, target_width: int, target_height: int, 
                           pan_offset: int, frame_number: int) -> np.ndarray:
        """Apply zoom and pan effect to the frame"""
        zoom = self._calculate_dynamic_zoom(frame_number)
        zoomed_width = int(target_width * zoom)
        zoomed_height = int(target_height * zoom)
        
        # Resize frame to zoomed size
        zoomed = cv2.resize(frame, (zoomed_width, zoomed_height))
        
        # Calculate valid pan range
        max_pan = zoomed_width - target_width
        
        # Adjust pan offset to stay within bounds
        bounded_pan = max(0, min(max_pan, (zoomed_width - target_width) // 2 + pan_offset))
        
        # Extract visible portion with horizontal pan
        start_y = (zoomed_height - target_height) // 2
        return zoomed[start_y:start_y + target_height, bounded_pan:bounded_pan + target_width]
        
    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        fps = 30  # Assuming 30 fps, adjust if needed
        current_time = frame_number / fps
        
        if current_time < self.parameters['start_time'] or \
           current_time > self.parameters['start_time'] + self.parameters['duration']:
            return frame
            
        target_height, target_width = frame.shape[:2]
        
        if self.is_video:
            # Handle video overlay (keeping raw video playback)
            time_into_clip = current_time - self.parameters['start_time']
            frame_in_clip = int((time_into_clip % (self.total_frames / self.fps)) * self.fps)
            
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_in_clip)
            ret, overlay_frame = self.cap.read()
            
            if not ret:
                return frame
                
            return cv2.resize(overlay_frame, (target_width, target_height))
        else:
            # Handle image with pan and zoom effects
            return self._apply_zoom_and_pan(
                self.overlay_image,
                target_width,
                target_height,
                self._calculate_pan_offset(frame_number),
                frame_number
            )
        
    def __del__(self):
        if hasattr(self, 'cap') and self.cap is not None:
            self.cap.release()
