import cv2
import numpy as np
from .base_effect import BaseEffect
import math

class SplitScreenEffect(BaseEffect):
    def __init__(self, second_media_path: str, is_video: bool, start_time: float, duration: float, 
                 gap_size: int = 0, gap_color: tuple = (255, 255, 255),
                 inverse: bool = False, padding: int = 0, corner_radius: int = 0,
                 pan_amplitude: int = 0, zoom_factor: float = 1.2,
                 zoom_speed: float = 0.0002):  # Add zoom_speed parameter
        super().__init__()
        
        self.is_video = is_video
        if self.is_video:
            self.second_video = cv2.VideoCapture(second_media_path)
            self.second_fps = self.second_video.get(cv2.CAP_PROP_FPS)
            self.total_frames = int(self.second_video.get(cv2.CAP_PROP_FRAME_COUNT))
        else:
            self.second_image = cv2.imread(second_media_path)
            if self.second_image is None:
                raise ValueError(f"Could not load image: {second_media_path}")
        
        self.parameter_specs = {
            'start_time': {'type': float, 'min': 0.0},
            'duration': {'type': float, 'min': 0.0},
            'gap_size': {'type': int, 'min': 0, 'max': 50},
            'gap_color': {'type': tuple},
            'inverse': {'type': bool},
            'padding': {'type': int, 'min': 0, 'max': 100},
            'corner_radius': {'type': int, 'min': 0, 'max': 100},
            'pan_amplitude': {'type': int, 'min': 0, 'max': 100},
            'zoom_factor': {'type': float, 'min': 1.0, 'max': 1.5},
            'zoom_speed': {'type': float, 'min': 0.0, 'max': 0.001}
        }
        
        self.parameters = {
            'start_time': start_time,
            'duration': duration,
            'gap_size': gap_size,
            'gap_color': gap_color,
            'inverse': inverse,
            'padding': padding,
            'corner_radius': corner_radius,
            'pan_amplitude': pan_amplitude,
            'zoom_factor': zoom_factor,
            'zoom_speed': zoom_speed
        }

    def _create_rounded_mask(self, width: int, height: int, radius: int) -> np.ndarray:
        """Create a mask with rounded corners"""
        mask = np.zeros((height, width), dtype=np.uint8)
        
        # Draw filled rectangle with rounded corners
        cv2.rectangle(mask, (radius, 0), (width-radius, height), 255, -1)
        cv2.rectangle(mask, (0, radius), (width, height-radius), 255, -1)
        
        # Draw corners
        corners = [
            (radius, radius),
            (width-radius, radius),
            (radius, height-radius),
            (width-radius, height-radius)
        ]
        
        for corner in corners:
            cv2.circle(mask, corner, radius, 255, -1)
            
        return mask

    def _resize_maintain_ratio(self, frame: np.ndarray, target_width: int, target_height: int) -> np.ndarray:
        """Resize frame maintaining aspect ratio and center crop to target size"""
        h, w = frame.shape[:2]
        target_ratio = target_width / target_height
        current_ratio = w / h

        if current_ratio > target_ratio:
            # Image is wider - scale by height
            new_height = target_height
            new_width = int(target_height * current_ratio)
            resized = cv2.resize(frame, (new_width, new_height))
            # Crop center
            start_x = (new_width - target_width) // 2
            return resized[:, start_x:start_x + target_width]
        else:
            # Image is taller - scale by width
            new_width = target_width
            new_height = int(target_width / current_ratio)
            resized = cv2.resize(frame, (new_width, new_height))
            # Crop center
            start_y = (new_height - target_height) // 2
            return resized[start_y:start_y + target_height, :]

    def _calculate_pan_offset(self, frame_number: int) -> int:
        """Calculate horizontal pan offset based on frame number"""
        if self.parameters['pan_amplitude'] == 0:
            return 0
        # Slower, smoother panning motion
        return int(math.sin(frame_number * 0.1) * self.parameters['pan_amplitude'])

    def _calculate_dynamic_zoom(self, frame_number: int) -> float:
        """Calculate progressive zoom factor"""
        base_zoom = self.parameters['zoom_factor']
        zoom_speed = self.parameters['zoom_speed']
        additional_zoom = frame_number * zoom_speed
        return min(base_zoom + additional_zoom, base_zoom + 0.3)  # Limit max zoom

    def _apply_zoom_and_pan(self, frame: np.ndarray, target_width: int, target_height: int, pan_offset: int, frame_number: int) -> np.ndarray:
        """Apply zoom and pan effect to the frame"""
        # Calculate zoomed dimensions with dynamic zoom
        zoom = self._calculate_dynamic_zoom(frame_number)
        zoomed_width = int(target_width * zoom)
        zoomed_height = int(target_height * zoom)
        
        # Resize frame to zoomed size
        zoomed = cv2.resize(frame, (zoomed_width, zoomed_height))
        
        # Calculate valid pan range
        max_pan = zoomed_width - target_width
        
        # Adjust pan offset to stay within bounds
        bounded_pan = max(0, min(max_pan, (zoomed_width - target_width) // 2 + pan_offset))
        
        # Extract visible portion
        return zoomed[
            (zoomed_height - target_height) // 2:(zoomed_height + target_height) // 2,
            bounded_pan:bounded_pan + target_width
        ]

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        fps = 30  # Assuming 30 fps, adjust if needed
        current_time = frame_number / fps
        
        # Return original frame if outside effect time range
        if current_time < self.parameters['start_time'] or \
           current_time > self.parameters['start_time'] + self.parameters['duration']:
            return frame
        
        # Get second media frame (video or image)
        if self.is_video:
            # Calculate which frame of second video to show
            time_into_clip = current_time - self.parameters['start_time']
            frame_in_clip = int((time_into_clip % (self.total_frames / self.second_fps)) * self.second_fps)
            
            # Read frame from second video
            self.second_video.set(cv2.CAP_PROP_POS_FRAMES, frame_in_clip)
            ret, second_frame = self.second_video.read()
            
            if not ret:
                return frame
            pan_offset = 0
        else:
            second_frame = self.second_image.copy()
            pan_offset = self._calculate_pan_offset(frame_number)
            
        height, width = frame.shape[:2]
        gap = self.parameters['gap_size']
        padding = self.parameters['padding']
        corner_radius = self.parameters['corner_radius']
        
        # Calculate dimensions accounting for padding
        usable_width = width - (2 * padding)
        usable_height = height - (2 * padding) - gap
        half_height = usable_height // 2
        
        # Resize both frames maintaining aspect ratio
        first_frame = self._resize_maintain_ratio(frame, usable_width, half_height)
        if self.is_video:
            second_frame = self._resize_maintain_ratio(second_frame, usable_width, half_height)
        else:
            second_frame = self._resize_maintain_ratio(second_frame, usable_width, half_height)
            second_frame = self._apply_zoom_and_pan(second_frame, usable_width, half_height, pan_offset, frame_number)
        
        # Create rounded corner masks if needed
        if corner_radius > 0:
            mask1 = self._create_rounded_mask(usable_width, half_height, corner_radius)
            mask2 = mask1.copy()
            mask1 = mask1.astype(float) / 255.0
            mask2 = mask2.astype(float) / 255.0
            
            if len(first_frame.shape) == 3:
                mask1 = np.expand_dims(mask1, axis=2)
                mask2 = np.expand_dims(mask2, axis=2)
                mask1 = np.repeat(mask1, 3, axis=2)
                mask2 = np.repeat(mask2, 3, axis=2)
            
            first_frame = first_frame * mask1
            second_frame = second_frame * mask2
        
        # Create output frame
        result = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Fill gap with specified color
        gap_y = padding + half_height
        result[gap_y:gap_y + gap, padding:width-padding] = self.parameters['gap_color']
        
        # Apply shake offset to the image placement
        if self.parameters['inverse']:
            result[padding:padding + half_height, padding:padding + usable_width] = second_frame
            result[padding + half_height + gap:height - padding, padding:padding + usable_width] = first_frame
        else:
            result[padding:padding + half_height, padding:padding + usable_width] = first_frame
            result[padding + half_height + gap:height - padding, padding:padding + usable_width] = second_frame
        
        return result

    def __del__(self):
        if hasattr(self, 'second_video') and self.second_video is not None:
            self.second_video.release()
