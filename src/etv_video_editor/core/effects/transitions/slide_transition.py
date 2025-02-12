import numpy as np
from .transition_base import BaseTransition, TransitionDirection

class SlideTransition(BaseTransition):
    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        height, width = current_frame.shape[:2]
        result = np.copy(previous_frame) if previous_frame is not None else np.zeros_like(current_frame)
        
        # Ensure progress stays within valid range
        progress = max(0.001, min(1.0, progress))
        
        # Calculate offsets ensuring minimum visible area
        offset = int((1 - progress) * width)  # for LEFT/RIGHT
        v_offset = int((1 - progress) * height)  # for TOP/BOTTOM
        
        # Ensure minimum visible area of 1 pixel
        offset = min(width - 1, offset)
        v_offset = min(height - 1, v_offset)
        
        if self.direction == TransitionDirection.LEFT:
            visible_width = max(1, width - offset)
            frame_part = current_frame[:, offset:offset+visible_width]
            result[:, :visible_width] = frame_part
            if previous_frame is not None:
                result[:, visible_width:] = previous_frame[:, visible_width:]
                
        elif self.direction == TransitionDirection.RIGHT:
            visible_width = max(1, width - offset)
            frame_part = current_frame[:, :visible_width]
            result[:, -visible_width:] = frame_part
            if previous_frame is not None:
                result[:, :-visible_width] = previous_frame[:, :-visible_width]
                
        elif self.direction == TransitionDirection.TOP:
            visible_height = max(1, height - v_offset)
            # Ensure we have at least 1 row of pixels
            v_offset = min(v_offset, height - 1)
            frame_part = current_frame[v_offset:, :]
            result[:height-v_offset, :] = frame_part
            if previous_frame is not None:
                result[height-v_offset:, :] = previous_frame[height-v_offset:, :]
                
        elif self.direction == TransitionDirection.BOTTOM:
            visible_height = max(1, height - v_offset)
            # Ensure we have at least 1 row of pixels
            visible_height = min(visible_height, height)
            frame_part = current_frame[:visible_height, :]
            result[-visible_height:, :] = frame_part
            if previous_frame is not None:
                result[:-visible_height, :] = previous_frame[:-visible_height, :]
                
        return result
