import cv2
import numpy as np
from .base_effect import BaseEffect

class ImageOverlay(BaseEffect):
    def __init__(self, image_path: str, x: int, y: int):
        super().__init__()
        self.overlay_image = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
        self.x = x
        self.y = y
        
    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        if self.overlay_image is None:
            return frame
            
        # Basic implementation - can be enhanced with alpha blending
        h, w = self.overlay_image.shape[:2]
        roi = frame[self.y:self.y+h, self.x:self.x+w]
        frame[self.y:self.y+h, self.x:self.x+w] = cv2.addWeighted(roi, 0.5, self.overlay_image, 0.5, 0)
        return frame
