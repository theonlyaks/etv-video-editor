import cv2
import numpy as np
from .base_effect import BaseEffect
from .transitions import TransitionMixin, SlideTransition, TransitionDirection
import math

class SquareFrameEffect(BaseEffect, TransitionMixin):
    def __init__(self, start_time: float, duration: float, media_path: str = None, 
                 is_video: bool = True, padding_percent: float = 20, 
                 background_opacity: float = 0.3, corner_radius: int = 30, 
                 pan_amplitude: int = 0, zoom_factor: float = 1.2, 
                 zoom_speed: float = 0.0002, height_percent: float = None,
                 transition_direction: TransitionDirection = TransitionDirection.NONE,
                 transition_duration: float = 0.5):
        super().__init__()
        self.init_transition(SlideTransition(transition_direction, transition_duration))
        
        # Initialize fps with a default value, will be overridden by Timeline
        self.fps = 30.0
        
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
            'zoom_speed': {'type': float, 'min': 0.0, 'max': 0.001},
            'transition_direction': {'type': TransitionDirection, 'default': TransitionDirection.NONE},
            'transition_duration': {'type': float, 'min': 0.1, 'max': 2.0}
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
            'zoom_speed': zoom_speed,
            'transition_direction': transition_direction,
            'transition_duration': transition_duration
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

    def _apply_zoom_and_pan(self, frame: np.ndarray, target_width: int, target_height: int, pan_offset: int, frame_number: int) -> np.ndarray:
        """Apply zoom and pan effect to the frame"""
        # First resize frame to target size (full screen)
        base_frame = cv2.resize(frame, (target_width, target_height))
        
        # Calculate zoom factor
        zoom = self._calculate_dynamic_zoom(frame_number)
        zoomed_width = int(target_width * zoom)
        zoomed_height = int(target_height * zoom)
        
        # Ensure minimum dimensions of 1 pixel
        zoomed_width = max(1, zoomed_width)
        zoomed_height = max(1, zoomed_height)
        
        if zoom < 1.0:
            # For zoom out, create smaller frame
            small_frame = cv2.resize(base_frame, (zoomed_width, zoomed_height))
            
            # Create output frame with same dimensions as target
            result = np.zeros((target_height, target_width, frame.shape[2]), dtype=frame.dtype)
            
            # Calculate padding
            pad_x = (target_width - zoomed_width) // 2
            pad_y = (target_height - zoomed_height) // 2
            
            # Apply pan offset to horizontal padding
            pad_x += pan_offset
            
            # Ensure padding doesn't go out of bounds
            pad_x = max(0, min(pad_x, target_width - zoomed_width))
            
            # Place small frame on black background
            result[pad_y:pad_y + zoomed_height, pad_x:pad_x + zoomed_width] = small_frame
            return result
        else:
            # For zoom in, create larger frame
            zoomed = cv2.resize(base_frame, (zoomed_width, zoomed_height))
            
            # Calculate crop position
            start_x = (zoomed_width - target_width) // 2
            start_y = (zoomed_height - target_height) // 2
            
            # Apply pan offset
            start_x += pan_offset
            
            # Ensure we don't go out of bounds
            start_x = max(0, min(start_x, zoomed_width - target_width))
            
            # Return cropped portion
            return zoomed[start_y:start_y + target_height, start_x:start_x + target_width]

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        current_time = frame_number / self.fps  # Use self.fps instead of hardcoded value
        
        # For debugging, you might want to print these values
        if frame_number % 30 == 0:  # Print every second (assuming 30fps)
            print(f"Frame: {frame_number}, Time: {current_time:.2f}, Start: {self.parameters['start_time']}")
        
        # Return original frame if outside effect time range
        if current_time < self.parameters['start_time'] or \
           current_time > self.parameters['start_time'] + self.parameters['duration']:
            return frame

        # Calculate transition progress
        time_since_start = current_time - self.parameters['start_time']
        time_until_end = self.parameters['start_time'] + self.parameters['duration'] - current_time
        
        transition_duration = self.parameters['transition_duration']
        transition_in_progress = min(time_since_start / transition_duration, 1.0)
        transition_out_progress = min(time_until_end / transition_duration, 1.0)
        
        # Process the square frame effect
        processed_frame = self._process_square_frame(frame, frame_number, current_time)
        
        # Apply transitions
        if time_since_start < transition_duration:
            processed_frame = self.apply_transition(processed_frame, frame, transition_in_progress)
        # elif time_until_end < transition_duration:
        #     processed_frame = self.apply_transition(processed_frame, frame, transition_out_progress)
        #
        return processed_frame

    def _process_square_frame(self, frame: np.ndarray, frame_number: int, current_time: float) -> np.ndarray:
        """Process the square frame effect without transitions"""
        height, width = frame.shape[:2]
        padding = int(width * (self.parameters['padding_percent'] / 100))
        
        # Calculate frame dimensions
        frame_width = min(height, width - 2 * padding)
        if self.parameters['height_percent']:
            frame_height = int(height * (self.parameters['height_percent'] / 100))
            frame_width = int(frame_height * (4/3))
            frame_width = min(frame_width, width - 2 * padding)
        else:
            frame_height = frame_width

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
