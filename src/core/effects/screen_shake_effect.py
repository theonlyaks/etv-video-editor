from .base_effect import BaseEffect
import cv2
import numpy as np
import random

class ScreenShakeEffect(BaseEffect):
    def __init__(self, intensity=10):
        super().__init__()
        self.parameter_specs = {
            'intensity': {
                'type': int,
                'min': 1,
                'max': 50
            }
        }

        self.parameters = {
            'intensity': intensity
        }

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        height, width = frame.shape[:2]

        if 'start_frame' in self.parameters and 'end_frame' in self.parameters:
            # Get the frame timing
            intensity = self.parameters['intensity']

            # Generate random displacement
            dx = random.randint(-intensity, intensity)
            dy = random.randint(-intensity, intensity)

            # Create translation matrix
            matrix = np.float32([[1, 0, dx], [0, 1, dy]])

            # Apply translation to create shake effect
            # Using BORDER_REPLICATE to avoid black edges
            shaken_frame = cv2.warpAffine(frame, matrix, (width, height),
                                        borderMode=cv2.BORDER_REPLICATE)

            return shaken_frame

        return frame