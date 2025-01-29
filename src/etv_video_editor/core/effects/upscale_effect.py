from .base_effect import BaseEffect
import cv2
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class UpscaleEffect(BaseEffect):
    def __init__(self, scale_factor=2.0):
        super().__init__()
        logger.info(f"Initializing UpscaleEffect with scale_factor={scale_factor}")

        self.parameter_specs = {
            'scale_factor': {
                'type': float,
                'min': 1.0,
                'max': 4.0
            },
            'interpolation': {
                'type': int,
                'values': [
                    cv2.INTER_LINEAR,
                    cv2.INTER_CUBIC,
                    cv2.INTER_LANCZOS4
                ]
            }
        }

        # Store original parameters separately
        self._original_parameters = {
            'scale_factor': scale_factor,
            'interpolation': cv2.INTER_LANCZOS4
        }

        self.parameters = self._original_parameters.copy()
        logger.info(f"Initial parameters set: {self.parameters}")

    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        logger.info(f"Applying upscale effect on frame {frame_number}")

        # Merge timeline parameters with original parameters
        self.parameters.update(self._original_parameters)
        logger.info(f"Current parameters: {self.parameters}")

        height, width = frame.shape[:2]
        logger.info(f"Input frame dimensions: {width}x{height}")

        if ('start_frame' in self.parameters and
                'end_frame' in self.parameters):

            scale = self.parameters['scale_factor']
            interpolation = self.parameters['interpolation']

            new_width = int(width * scale)
            new_height = int(height * scale)
            logger.info(f"Target dimensions: {new_width}x{new_height}")

            try:
                upscaled_frame = cv2.resize(
                    frame,
                    (new_width, new_height),
                    interpolation=interpolation
                )
                logger.info("Frame upscaled successfully")
                return upscaled_frame
            except Exception as e:
                logger.error(f"Error during upscaling: {str(e)}")
                return frame
        else:
            logger.warning("Missing timing parameters, returning original frame")
            return frame