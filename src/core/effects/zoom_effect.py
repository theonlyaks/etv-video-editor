from .base_effect import BaseEffect
import cv2
import numpy as np

class ZoomEffect(BaseEffect):
    def __init__(self, max_zoom=1.5):
        super().__init__()
        self.parameter_specs = {
            'max_zoom': {
                'type': float,
                'min': 1.0,
                'max': 3.0
            }
        }

        self.parameters = {
            'max_zoom': max_zoom
        }

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        height, width = frame.shape[:2]
        center = (width // 2, height // 2)

        # Get frame timing from parameters
        if 'start_frame' in self.parameters and 'end_frame' in self.parameters:
            start_frame = self.parameters['start_frame']
            end_frame = self.parameters['end_frame']

            # Calculate progress
            total_frames = end_frame - start_frame
            current_pos = frame_number - start_frame
            progress = current_pos / total_frames if total_frames > 0 else 0

            # Calculate zoom factor with smooth easing
            max_zoom = self.parameters['max_zoom']
            zoom_factor = 1 + (max_zoom - 1) * (1 - abs(2 * progress - 1))

            # Apply zoom
            matrix = cv2.getRotationMatrix2D(center, 0, zoom_factor)
            zoomed_frame = cv2.warpAffine(frame, matrix, (width, height),
                                        borderMode=cv2.BORDER_REPLICATE)

            return zoomed_frame

        return frame