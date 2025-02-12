import cv2
import numpy as np
from .transition_base import BaseTransition, TransitionDirection

class PageTurnTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.LEFT, duration: float = 0.5,
                 curve_amplitude: float = 0.3, shadow_intensity: float = 0.5):
        super().__init__(direction, duration)
        self.curve_amplitude = curve_amplitude
        self.shadow_intensity = shadow_intensity

    def _create_curl_mesh(self, width: int, height: int, progress: float) -> tuple:
        """Create mesh for page curl effect"""
        # Create coordinate matrices
        x = np.linspace(0, width-1, width)
        y = np.linspace(0, height-1, height)
        X, Y = np.meshgrid(x, y)

        # Calculate curl parameters based on direction
        if self.direction in [TransitionDirection.LEFT, TransitionDirection.RIGHT]:
            progress = 1 - progress if self.direction == TransitionDirection.LEFT else progress
            # Create sinusoidal curl
            curl_x = width * progress
            curl_factor = np.clip((X - curl_x) / (width * 0.2), -1, 1)
            displacement = np.sin(curl_factor * np.pi) * self.curve_amplitude * width
            
            # Apply displacement
            X_new = X - displacement * (1 - progress)
            Y_new = Y + displacement * 0.2
            
            # Create shadow mask
            shadow = np.clip(1 - abs(curl_factor), 0, 1) * self.shadow_intensity
            
        else:  # TOP or BOTTOM
            progress = 1 - progress if self.direction == TransitionDirection.TOP else progress
            # Create sinusoidal curl
            curl_y = height * progress
            curl_factor = np.clip((Y - curl_y) / (height * 0.2), -1, 1)
            displacement = np.sin(curl_factor * np.pi) * self.curve_amplitude * height
            
            # Apply displacement
            X_new = X + displacement * 0.2
            Y_new = Y - displacement * (1 - progress)
            
            # Create shadow mask
            shadow = np.clip(1 - abs(curl_factor), 0, 1) * self.shadow_intensity

        return X_new.astype(np.float32), Y_new.astype(np.float32), shadow

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        height, width = current_frame.shape[:2]
        result = np.copy(previous_frame) if previous_frame is not None else np.zeros_like(current_frame)
        
        # Ensure progress stays within valid range
        progress = max(0.001, min(1.0, progress))

        # Create curl mesh
        map_x, map_y, shadow = self._create_curl_mesh(width, height, progress)

        # Warp the current frame
        warped = cv2.remap(current_frame, map_x, map_y, cv2.INTER_LINEAR)

        # Create mask for blending
        mask = np.zeros((height, width), dtype=np.float32)
        if self.direction in [TransitionDirection.LEFT, TransitionDirection.RIGHT]:
            split_x = int(width * (1 - progress if self.direction == TransitionDirection.LEFT else progress))
            mask[:, :split_x] = 1 if self.direction == TransitionDirection.LEFT else 0
            mask[:, split_x:] = 0 if self.direction == TransitionDirection.LEFT else 1
        else:
            split_y = int(height * (1 - progress if self.direction == TransitionDirection.TOP else progress))
            mask[:split_y, :] = 1 if self.direction == TransitionDirection.TOP else 0
            mask[split_y:, :] = 0 if self.direction == TransitionDirection.TOP else 1

        # Apply shadow
        shadow = np.expand_dims(shadow, axis=2) if len(current_frame.shape) == 3 else shadow
        warped = warped * (1 - shadow)

        # Blend frames
        mask = np.expand_dims(mask, axis=2) if len(current_frame.shape) == 3 else mask
        result = warped * mask + result * (1 - mask)
        
        return result.astype(np.uint8)
