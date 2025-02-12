import cv2
import numpy as np
from .base_effect import BaseEffect
import math

class SquareFrameEffect(BaseEffect):
    def __init__(self, start_time: float, duration: float, media_path: str = None, 
                 is_video: bool = True, padding_percent: float = 20, 
                 background_opacity: float = 0.3, corner_radius: int = 30, 
                 pan_amplitude: int = 0, zoom_factor: float = 1.2, 
                 zoom_speed: float = 0.0002, height_percent: float = None):
        super().__init__()
        
        self.media_path = media_path
        self.is_video = is_video
        
        if media_path:
            if is_video:
                self.square_video = cv2.VideoCapture(media_path)
                self.square_fps = self.square_video.get(cv2.CAP_PROP_FPS)
                self.total_frames = int(self.square_video.get(cv2.CAP_PROP_FRAME_COUNT))
            else:
                self.square_image = cv2.imread(media_path)
                if self.square_image is None:
                    raise ValueError(f"Could not load image: {media_path}")
        
        self.parameter_specs = {
            'start_time': {'type': float, 'min': 0.0},
            'duration': {'type': float, 'min': 0.0},
            'padding_percent': {'type': float, 'min': 0.0, 'max': 40.0},
            'background_opacity': {'type': float, 'min': 0.0, 'max': 1.0},
            'corner_radius': {'type': int, 'min': 0, 'max': 100},
            'height_percent': {'type': float, 'min': 0.0, 'max': 80.0}  # New parameter
        }
        
        self.parameter_specs.update({
            'pan_amplitude': {'type': int, 'min': 0, 'max': 100},
            'zoom_factor': {'type': float, 'min': 1.0, 'max': 1.5},
            'zoom_speed': {'type': float, 'min': 0.0, 'max': 0.001}
        })
        
        self.parameters = {
            'start_time': start_time,
            'duration': duration,
            'padding_percent': padding_percent,
            'background_opacity': background_opacity,
            'corner_radius': corner_radius,
            'height_percent': height_percent  # New parameter
        }

        self.parameters.update({
            'pan_amplitude': pan_amplitude,
            'zoom_factor': zoom_factor,
            'zoom_speed': zoom_speed
        })

    def _create_rounded_mask(self, width: int, height: int, radius: int) -> np.ndarray:
        """Create a mask with rounded corners"""
        mask = np.zeros((height, width), dtype=np.uint8)
        
        # Draw filled rectangle with rounded corners
        cv2.rectangle(mask, (radius, 0), (width-radius, height), 255, -1)
        cv2.rectangle(mask, (0, radius), (width, height-radius), 255, -1)
        
        # Draw corners
        corners = [
            (radius, radius),                    # Top-left
            (width-radius, radius),              # Top-right
            (radius, height-radius),             # Bottom-left
            (width-radius, height-radius)        # Bottom-right
        ]
        
        for corner in corners:
            cv2.circle(mask, corner, radius, 255, -1)
            
        return mask

    def _resize_maintain_ratio(self, frame: np.ndarray, target_width: int, target_height: int) -> np.ndarray:
        """Resize frame to fill rectangle while maintaining aspect ratio"""
        h, w = frame.shape[:2]
        target_ratio = target_width / target_height
        current_ratio = w / h

        if current_ratio > target_ratio:
            # Image is wider than target - scale by height
            new_height = target_height
            new_width = int(target_height * current_ratio)
            resized = cv2.resize(frame, (new_width, new_height))
            # Crop center to target width
            start_x = (new_width - target_width) // 2
            return resized[:, start_x:start_x + target_width]
        else:
            # Image is taller than target - scale by width
            new_width = target_width
            new_height = int(target_width / current_ratio)
            resized = cv2.resize(frame, (new_width, new_height))
            # Crop center to target height
            start_y = (new_height - target_height) // 2
            return resized[start_y:start_y + target_height, :]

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

    def _apply_zoom_and_pan(self, frame: np.ndarray, target_width: int, target_height: int, pan_offset: int, frame_number: int) -> np.ndarray:
        """Apply zoom and pan effect to the frame"""
        zoom = self._calculate_dynamic_zoom(frame_number)
        zoomed_width = int(target_width * zoom)
        zoomed_height = int(target_height * zoom)
        
        # Resize frame to zoomed size while maintaining aspect ratio
        h, w = frame.shape[:2]
        current_ratio = w / h
        target_ratio = target_width / target_height
        
        # Calculate dimensions to maintain aspect ratio
        if current_ratio > target_ratio:
            new_width = int(zoomed_height * current_ratio)
            new_height = zoomed_height
        else:
            new_width = zoomed_width
            new_height = int(zoomed_width / current_ratio)
            
        zoomed = cv2.resize(frame, (new_width, new_height))
        
        # Calculate crop positions
        start_y = (new_height - target_height) // 2
        start_x = (new_width - target_width) // 2 + pan_offset
        
        # Ensure bounds
        start_x = max(0, min(start_x, new_width - target_width))
        start_y = max(0, min(start_y, new_height - target_height))
        
        # Extract rectangular portion
        return zoomed[start_y:start_y + target_height, start_x:start_x + target_width]

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        fps = 30  # Assuming 30 fps, adjust if needed
        current_time = frame_number / fps
        
        # Return original frame if outside effect time range
        if current_time < self.parameters['start_time'] or \
           current_time > self.parameters['start_time'] + self.parameters['duration']:
            return frame
            
        height, width = frame.shape[:2]
        padding = int(width * (self.parameters['padding_percent'] / 100))
        
        # Calculate frame dimensions
        frame_width = min(height, width - 2 * padding)
        if self.parameters['height_percent']:
            frame_height = int(height * (self.parameters['height_percent'] / 100))
            # Adjust width to maintain reasonable proportions
            frame_width = int(frame_height * (4/3))  # Using 4:3 ratio as default
            # Ensure width doesn't exceed screen bounds
            frame_width = min(frame_width, width - 2 * padding)
        else:
            frame_height = frame_width  # Default to square if height_percent not specified
        
        if self.media_path:
            if self.is_video:
                # Handle video overlay (keeping raw video playback)
                time_into_clip = current_time - self.parameters['start_time']
                frame_in_clip = int((time_into_clip % (self.total_frames / self.square_fps)) * self.square_fps)
                
                self.square_video.set(cv2.CAP_PROP_POS_FRAMES, frame_in_clip)
                ret, overlay_frame = self.square_video.read()
                
                if ret:
                    background_frame = cv2.resize(overlay_frame, (width, height))
                    background = cv2.GaussianBlur(background_frame, (25, 25), 0)
                    background = background.astype(float) * self.parameters['background_opacity']
                    frame_content = self._resize_maintain_ratio(overlay_frame, frame_width, frame_height)
                else:
                    return frame
            else:
                # Handle image overlay with effects
                background = cv2.GaussianBlur(frame, (25, 25), 0)
                background = background.astype(float) * self.parameters['background_opacity']
                
                # Apply zoom and pan effects to image
                frame_content = self._apply_zoom_and_pan(
                    self.square_image, 
                    frame_width,
                    frame_height,
                    self._calculate_pan_offset(frame_number),
                    frame_number
                )
        else:
            # Use original frame with effects
            background = cv2.GaussianBlur(frame, (25, 25), 0)
            background = background.astype(float) * self.parameters['background_opacity']
            frame_content = self._apply_zoom_and_pan(
                frame, 
                frame_width,
                frame_height,
                self._calculate_pan_offset(frame_number),
                frame_number
            )
        
        # Create frame position
        y_offset = (height - frame_height) // 2
        x_offset = (width - frame_width) // 2
        
        # Create rounded corner mask for rectangle
        corner_radius = min(self.parameters['corner_radius'], min(frame_width, frame_height) // 4)
        mask = self._create_rounded_mask(frame_width, frame_height, corner_radius)
        mask = mask.astype(float) / 255.0
        
        # Apply mask to frame content
        if len(frame_content.shape) == 3:
            mask = np.expand_dims(mask, axis=2)
            mask = np.repeat(mask, 3, axis=2)
        
        frame_content = frame_content * mask
        background_portion = background[y_offset:y_offset + frame_height, 
                                     x_offset:x_offset + frame_width] * (1 - mask)
        frame_content = frame_content + background_portion
        
        # Create output frame
        result = background.astype(np.uint8)
        result[y_offset:y_offset + frame_height, 
               x_offset:x_offset + frame_width] = frame_content
        
        return result

    def __del__(self):
        if hasattr(self, 'square_video') and self.square_video is not None:
            self.square_video.release()
