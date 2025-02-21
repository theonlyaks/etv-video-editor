import cv2
import numpy as np
from .base_effect import BaseEffect
from .transitions import TransitionMixin, SlideTransition, TransitionDirection
import math

class SplitScreenEffect(BaseEffect, TransitionMixin):
    def __init__(self, second_media_path: str, is_video: bool, start_time: float, duration: float, 
                 gap_size: int = 0, gap_color: tuple = (255, 255, 255),
                 inverse: bool = False, padding: int = 0, corner_radius: int = 0,
                 pan_amplitude: int = 0, zoom_factor: float = 1.2,
                 zoom_speed: float = 0.0002,
                 transition_direction: TransitionDirection = TransitionDirection.NONE,
                 transition_duration: float = 0.5):
        super().__init__()
        self.init_transition(SlideTransition(transition_direction, transition_duration))
        
        # Initialize fps with a default value, will be overridden by Timeline
        self.fps = 30.0
        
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
            'zoom_speed': {'type': float, 'min': 0.0, 'max': 0.001},
            'transition_direction': {'type': TransitionDirection, 'default': TransitionDirection.NONE},
            'transition_duration': {'type': float, 'min': 0.1, 'max': 2.0}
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
            'zoom_speed': zoom_speed,
            'transition_direction': transition_direction,
            'transition_duration': transition_duration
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

    def _resize_maintain_ratio(self, frame: np.ndarray, target_width: int, target_height: int, crop_top: bool = False) -> np.ndarray:
        """
        Resize frame maintaining aspect ratio
        Args:
            frame: Input frame
            target_width: Desired width
            target_height: Desired height
            crop_top: If True, crop from 40-90% of frame height
        """
        h, w = frame.shape[:2]
        target_ratio = target_width / target_height
        current_ratio = w / h

        if current_ratio > target_ratio:
            # Image is wider - scale by height
            new_height = target_height
            new_width = int(target_height * current_ratio)
            resized = cv2.resize(frame, (new_width, new_height))
            # Crop center horizontally
            start_x = (new_width - target_width) // 2
            return resized[:, start_x:start_x + target_width]
        else:
            # Image is taller - scale by width
            new_width = target_width
            new_height = int(target_width / current_ratio)
            resized = cv2.resize(frame, (new_width, new_height))
            
            # Crop from specified vertical region if crop_top is True
            if crop_top:
                frame_height = resized.shape[0]
                # Calculate start and end positions (40-90% from bottom)
                start_y = int(frame_height * 0.1)  # 10% from top (90% from bottom)
                end_y = int(frame_height * 0.6)    # 60% from top (40% from bottom)
                crop_height = end_y - start_y
                
                # If crop height is larger than target, adjust it
                if crop_height > target_height:
                    # Center the crop within the 40-90% region
                    middle_y = (start_y + end_y) // 2
                    start_y = middle_y - (target_height // 2)
                    end_y = start_y + target_height
                else:
                    # If crop height is smaller, center it in target
                    pad_top = (target_height - crop_height) // 2
                    result = np.zeros((target_height, target_width, 3), dtype=frame.dtype)
                    result[pad_top:pad_top + crop_height, :] = resized[start_y:end_y, :]
                    return result
                
                return resized[start_y:end_y, :]
            else:
                # Standard center crop for second frame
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
        # First resize frame to target size
        base_frame = cv2.resize(frame, (target_width, target_height))
        
        # Calculate zoomed dimensions with dynamic zoom
        zoom = self._calculate_dynamic_zoom(frame_number)
        zoomed_width = int(target_width * zoom)
        zoomed_height = int(target_height * zoom)
        
        # Ensure minimum dimensions of 1 pixel
        zoomed_width = max(1, zoomed_width)
        zoomed_height = max(1, zoomed_height)
        
        if zoom < 1.0:
            # For zoom out, create smaller frame
            small_frame = cv2.resize(base_frame, (zoomed_width, zoomed_height))
            
            # Create a black background frame
            result = np.zeros((target_height, target_width, base_frame.shape[2]), dtype=base_frame.dtype)
            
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
            
            return zoomed[start_y:start_y + target_height, start_x:start_x + target_width]

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        current_time = frame_number / self.fps  # Use self.fps instead of hardcoded value
        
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
        
        # Process the split screen effect
        processed_frame = self._process_split_screen(frame, frame_number)
        
        # Apply transitions
        if time_since_start < transition_duration:
            processed_frame = self.apply_transition(processed_frame, frame, transition_in_progress)
        # elif time_until_end < transition_duration:
        #     processed_frame = self.apply_transition(processed_frame, frame, transition_out_progress)
            
        return processed_frame

    def _process_split_screen(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        """Process the split screen effect without transitions"""
        # Move the original split screen processing code here
        height, width = frame.shape[:2]
        
        # Get second media frame
        if self.is_video:
            # Calculate which frame of second video to show
            time_into_clip = frame_number / 30 - self.parameters['start_time']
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
        first_frame = self._resize_maintain_ratio(frame, usable_width, half_height, crop_top=True)  # Original video takes top portion
        if self.is_video:
            second_frame = self._resize_maintain_ratio(second_frame, usable_width, half_height)  # Second video stays centered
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
        
        return result  # The final composited split screen frame

    def __del__(self):
        if hasattr(self, 'second_video') and self.second_video is not None:
            self.second_video.release()
