import cv2
import numpy as np
from .base_effect import BaseEffect

class AnimatedImageOverlay(BaseEffect):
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
            'zoom_range': {'type': float, 'min': 0.1, 'max': 0.3},
            'zoom_speed': {'type': float, 'min': 0.1, 'max': 2.0},
            'slide_direction': {'type': str, 'options': ['left', 'right', 'top', 'bottom']},
            'transition_duration': {'type': float, 'min': 0.1, 'max': 1.0}
        }
        
        self.parameters = {
            'start_time': 0.0,
            'duration': 3.0,
            'zoom_range': 0.15,       # Zoom in/out by 15%
            'zoom_speed': 1.0,        # Speed of zoom animation
            'slide_direction': 'left',
            'transition_duration': 0.1  # 0.3 seconds for transition
        }

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        fps = getattr(self, 'fps', 30)
        current_time = frame_number / fps

        # Early return if outside time range
        if current_time < self.parameters['start_time'] or \
           current_time > self.parameters['start_time'] + self.parameters['duration']:
            return frame

        # Calculate transition progress
        time_in_effect = current_time - self.parameters['start_time']
        transition_time = self.parameters['transition_duration']
        end_transition_start = self.parameters['duration'] - transition_time
        
        # Calculate slide progress
        slide_progress = 0
        if time_in_effect < transition_time:
            # Entry transition
            slide_progress = 1.0 - (time_in_effect / transition_time)
        elif time_in_effect > end_transition_start:
            # Exit transition
            slide_progress = (time_in_effect - end_transition_start) / transition_time

        # Regular effect calculations
        time_progress = time_in_effect / self.parameters['duration']

        # Calculate zoom animation
        zoom_oscillation = np.sin(time_progress * 2 * np.pi * self.parameters['zoom_speed'])
        zoom_factor = 1.0 + self.parameters['zoom_range'] * (abs(zoom_oscillation))

        # Get frame dimensions
        frame_height, frame_width = frame.shape[:2]

        # Calculate dimensions ensuring the image always covers the full frame
        img_height, img_width = self.original_image.shape[:2]
        frame_aspect = frame_width / frame_height
        img_aspect = img_width / img_height

        # Always choose the larger scaling factor to ensure full coverage
        if frame_aspect > img_aspect:
            target_width = int(frame_width * zoom_factor)
            target_height = int(target_width / img_aspect)
            if target_height < frame_height:
                target_height = int(frame_height * zoom_factor)
                target_width = int(target_height * img_aspect)
        else:
            target_height = int(frame_height * zoom_factor)
            target_width = int(target_height * img_aspect)
            if target_width < frame_width:
                target_width = int(frame_width * zoom_factor)
                target_height = int(target_width / img_aspect)

        # Resize image with current zoom factor
        overlay = cv2.resize(self.original_image, (target_width, target_height))

        # Calculate slide offset
        slide_offset_x = 0
        slide_offset_y = 0
        if self.parameters['slide_direction'] == 'left':
            slide_offset_x = int(frame_width * slide_progress)
        elif self.parameters['slide_direction'] == 'right':
            slide_offset_x = int(-frame_width * slide_progress)
        elif self.parameters['slide_direction'] == 'top':
            slide_offset_y = int(frame_height * slide_progress)
        elif self.parameters['slide_direction'] == 'bottom':
            slide_offset_y = int(-frame_height * slide_progress)

        # Update position with slide offset
        x_position = (frame_width - target_width) // 2 + slide_offset_x
        y_position = (frame_height - target_height) // 2 + slide_offset_y

        # Create result frame
        result = frame.copy()

        # Extract alpha channel and normalize to 0-1
        alpha = overlay[:, :, 3] / 255.0
        alpha = np.expand_dims(alpha, axis=-1)

        # Get RGB channels
        overlay_rgb = overlay[:, :, :3]

        # Create a larger canvas that can hold the entire overlay
        canvas = np.zeros((max(frame_height, target_height),
                           max(frame_width, target_width), 3),
                          dtype=np.uint8)
        alpha_canvas = np.zeros((max(frame_height, target_height),
                                 max(frame_width, target_width), 1))

        # Place the overlay on the canvas
        y_start = max(0, -y_position)
        y_end = min(target_height, frame_height - y_position)
        x_start = max(0, -x_position)
        x_end = min(target_width, frame_width - x_position)

        canvas_y_start = max(0, y_position)
        canvas_y_end = min(frame_height, y_position + target_height)
        canvas_x_start = max(0, x_position)
        canvas_x_end = min(frame_width, x_position + target_width)

        canvas[canvas_y_start:canvas_y_end, canvas_x_start:canvas_x_end] = \
            overlay_rgb[y_start:y_end, x_start:x_end]
        alpha_canvas[canvas_y_start:canvas_y_end, canvas_x_start:canvas_x_end] = \
            alpha[y_start:y_end, x_start:x_end]

        # Crop the canvas back to frame size
        overlay_rgb = canvas[:frame_height, :frame_width]
        alpha = alpha_canvas[:frame_height, :frame_width]

        # Blend images
        result = result * (1 - alpha) + overlay_rgb * alpha

        return result.astype(np.uint8)