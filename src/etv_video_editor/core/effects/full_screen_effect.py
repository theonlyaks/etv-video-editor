import cv2
import numpy as np
import math
from .base_effect import BaseEffect
from .transitions import TransitionMixin, SlideTransition, TransitionDirection

class FullScreenEffect(BaseEffect, TransitionMixin):
    def __init__(self, media_path: str, start_time: float, duration: float,
                 is_video: bool = True, pan_amplitude: int = 0,
                 zoom_factor: float = 1.2, zoom_speed: float = 0.0002,
                 transition_direction: TransitionDirection = TransitionDirection.NONE,
                 transition_duration: float = 0.5):
        super().__init__()
        self.init_transition(SlideTransition(transition_direction, transition_duration))
        
        # Initialize fps with a default value, will be overridden by Timeline
        self.fps = 30.0
        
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
            'zoom_speed': {'type': float, 'min': 0.0, 'max': 0.001},
            'transition_direction': {'type': TransitionDirection, 'default': TransitionDirection.NONE},
            'transition_duration': {'type': float, 'min': 0.1, 'max': 2.0}
        }
        
        self.parameters = {
            'start_time': start_time,
            'duration': duration,
            'pan_amplitude': pan_amplitude,
            'zoom_factor': zoom_factor,
            'zoom_speed': zoom_speed,
            'transition_direction': transition_direction,
            'transition_duration': transition_duration
        }

    def _calculate_pan_offset(self, frame_number: int) -> int:
        """Calculate horizontal pan offset based on frame number"""
        if self.parameters['pan_amplitude'] == 0:
            return 0
        return int(math.sin(frame_number * 0.1) * self.parameters['pan_amplitude'])

    def _calculate_dynamic_zoom(self, frame_number: int) -> float:
        """Calculate progressive zoom factor based on frame number"""
        base_zoom = max(0.1, self.parameters['zoom_factor'])
        zoom_speed = self.parameters['zoom_speed']
        
        if zoom_speed == 0:
            return base_zoom
            
        # Calculate frames since effect start
        effect_start_frame = int(self.parameters['start_time'] * self.fps)
        frames_since_start = frame_number - effect_start_frame
        
        # Only apply zoom after effect starts
        if frames_since_start <= 0:
            return base_zoom
            
        additional_zoom = frames_since_start * zoom_speed
        return base_zoom + additional_zoom

    def _apply_zoom_and_pan(self, frame: np.ndarray, target_width: int, target_height: int, 
                           pan_offset: int, frame_number: int) -> np.ndarray:
        """Apply zoom and pan effect to the frame"""
        zoom = self._calculate_dynamic_zoom(frame_number)
        
        # Calculate zoomed dimensions
        zoomed_width = int(target_width * zoom)
        zoomed_height = int(target_height * zoom)
        
        # Ensure minimum dimensions of 1 pixel
        zoomed_width = max(1, zoomed_width)
        zoomed_height = max(1, zoomed_height)
        
        # Resize frame to zoomed size
        zoomed = cv2.resize(frame, (zoomed_width, zoomed_height))
        
        # Create a black background frame
        result = np.zeros((target_height, target_width, frame.shape[2]), dtype=frame.dtype)
        
        # Calculate center crop/padding
        if zoom < 1.0:
            # Calculate padding for smaller zoom
            pad_x = (target_width - zoomed_width) // 2
            pad_y = (target_height - zoomed_height) // 2
            
            # Apply pan offset to horizontal padding
            pad_x += pan_offset
            
            # Ensure padding doesn't go out of bounds
            pad_x = max(0, min(pad_x, target_width - zoomed_width))
            
            # Place zoomed frame on black background
            result[pad_y:pad_y + zoomed_height, pad_x:pad_x + zoomed_width] = zoomed
            return result
        else:
            # Original cropping logic for zoom > 1.0
            start_x = (zoomed_width - target_width) // 2
            start_y = (zoomed_height - target_height) // 2
            
            # Apply pan offset to horizontal position
            start_x += pan_offset
            
            # Ensure we don't go out of bounds
            start_x = max(0, min(start_x, zoomed_width - target_width))
            
            return zoomed[start_y:start_y + target_height, start_x:start_x + target_width]

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        current_time = frame_number / self.fps  # Use self.fps instead of hardcoded value
        
        if current_time < self.parameters['start_time'] or \
           current_time > self.parameters['start_time'] + self.parameters['duration']:
            return frame
            
        target_height, target_width = frame.shape[:2]
        
        # Calculate transition progress
        time_since_start = current_time - self.parameters['start_time']
        time_until_end = self.parameters['start_time'] + self.parameters['duration'] - current_time
        
        transition_duration = self.parameters['transition_duration']
        transition_in_progress = min(time_since_start / transition_duration, 1.0)
        transition_out_progress = min(time_until_end / transition_duration, 1.0)
        
        # Get base frame (either video or image)
        if self.is_video:
            # Handle video overlay (keeping raw video playback)
            time_into_clip = current_time - self.parameters['start_time']
            frame_in_clip = int((time_into_clip % (self.total_frames / self.fps)) * self.fps)
            
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_in_clip)
            ret, processed_frame = self.cap.read()
            
            if not ret:
                return frame
                
            processed_frame = cv2.resize(processed_frame, (target_width, target_height))
        else:
            # Handle image with pan and zoom effects
            pan_offset = self._calculate_pan_offset(frame_number)
            processed_frame = self._apply_zoom_and_pan(
                cv2.resize(self.overlay_image, (target_width, target_height)),
                target_width,
                target_height,
                pan_offset,
                frame_number
            )

        # Apply transitions
        if time_since_start < transition_duration:
            processed_frame = self.apply_transition(processed_frame, frame, transition_in_progress)
        # elif time_until_end < transition_duration:
        #     processed_frame = self.apply_transition(processed_frame, frame, transition_out_progress)
            
        return processed_frame

    def __del__(self):
        if hasattr(self, 'cap') and self.cap is not None:
            self.cap.release()
