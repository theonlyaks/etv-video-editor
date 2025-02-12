import cv2
import numpy as np
from enum import Enum
from .transition_base import BaseTransition, TransitionDirection

class SplitStyle(Enum):
    HORIZONTAL = "horizontal"    # Split into horizontal bars
    VERTICAL = "vertical"        # Split into vertical bars
    GRID = "grid"               # Split into grid squares
    DIAGONAL = "diagonal"        # Split diagonally
    CROSS = "cross"             # Split from center cross

class SplitRevealTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.RIGHT,
                 duration: float = 0.5, style: SplitStyle = SplitStyle.HORIZONTAL,
                 splits: int = 4, gap_size: int = 0, offset_delay: float = 0.1,
                 ease: bool = True):
        super().__init__(direction, duration)
        self.style = style
        self.splits = max(2, min(12, splits))  # Limit splits to reasonable range
        self.gap_size = max(0, min(20, gap_size))
        self.offset_delay = max(0.0, min(0.3, offset_delay))
        self.ease = ease

    def _ease_progress(self, x: float) -> float:
        """Apply easing function for smoother animation"""
        if not self.ease:
            return x
        return x * x * (3 - 2 * x)  # Smooth step function

    def _get_split_mask(self, height: int, width: int, progress: float) -> np.ndarray:
        """Generate mask for split reveal effect"""
        mask = np.zeros((height, width), dtype=np.float32)
        full_progress = progress + self.offset_delay * self.splits

        if self.style == SplitStyle.HORIZONTAL:
            split_height = height // self.splits
            for i in range(self.splits):
                split_progress = self._ease_progress(min(1.0, max(0.0, full_progress - i * self.offset_delay)))
                split_width = int(width * split_progress)
                y_start = i * split_height
                y_end = min(y_start + split_height - self.gap_size, height)
                if self.direction == TransitionDirection.RIGHT:
                    mask[y_start:y_end, :split_width] = 1.0
                else:
                    mask[y_start:y_end, -split_width:] = 1.0

        elif self.style == SplitStyle.VERTICAL:
            split_width = width // self.splits
            for i in range(self.splits):
                split_progress = self._ease_progress(min(1.0, max(0.0, full_progress - i * self.offset_delay)))
                split_height = int(height * split_progress)
                x_start = i * split_width
                x_end = min(x_start + split_width - self.gap_size, width)
                if self.direction == TransitionDirection.BOTTOM:
                    mask[:split_height, x_start:x_end] = 1.0
                else:
                    mask[-split_height:, x_start:x_end] = 1.0

        elif self.style == SplitStyle.GRID:
            grid_size = int(np.sqrt(self.splits))
            cell_h, cell_w = height // grid_size, width // grid_size
            for i in range(grid_size):
                for j in range(grid_size):
                    delay = (i + j) * self.offset_delay
                    cell_progress = self._ease_progress(min(1.0, max(0.0, full_progress - delay)))
                    y_start = i * cell_h
                    x_start = j * cell_w
                    y_end = min(y_start + cell_h - self.gap_size, height)
                    x_end = min(x_start + cell_w - self.gap_size, width)
                    mask[y_start:y_end, x_start:x_end] = cell_progress

        elif self.style == SplitStyle.DIAGONAL:
            for i in range(self.splits * 2):
                split_progress = self._ease_progress(min(1.0, max(0.0, full_progress - i * self.offset_delay)))
                if self.direction in [TransitionDirection.RIGHT, TransitionDirection.LEFT]:
                    x = int(width * (i / self.splits - (1 - split_progress)))
                    cv2.line(mask, (x, 0), (x + height, height), 1, thickness=width//self.splits)
                else:
                    y = int(height * (i / self.splits - (1 - split_progress)))
                    cv2.line(mask, (0, y), (width, y + width), 1, thickness=height//self.splits)

        else:  # CROSS
            center_x, center_y = width // 2, height // 2
            max_dist = np.sqrt(width * width + height * height) / 2
            y, x = np.ogrid[:height, :width]
            distances = np.sqrt((x - center_x)**2 + (y - center_y)**2)
            angles = np.arctan2(y - center_y, x - center_x)
            
            for i in range(self.splits):
                angle_range = np.pi * 2 / self.splits
                angle_start = i * angle_range
                angle_mask = (angles >= angle_start) & (angles < angle_start + angle_range)
                split_progress = self._ease_progress(min(1.0, max(0.0, full_progress - i * self.offset_delay)))
                radius = max_dist * split_progress
                dist_mask = distances <= radius
                mask[angle_mask & dist_mask] = 1.0

        return cv2.GaussianBlur(mask, (3, 3), 0)

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        if previous_frame is None:
            return current_frame
            
        # Ensure progress stays within valid range
        progress = max(0.001, min(1.0, progress))
        
        height, width = current_frame.shape[:2]
        
        # Generate reveal mask
        mask = self._get_split_mask(height, width, progress)
        
        # Add channel dimension for RGB if needed
        if len(current_frame.shape) == 3:
            mask = np.expand_dims(mask, axis=2)
            
        # Blend frames using mask
        result = current_frame * mask + previous_frame * (1 - mask)
        
        return result.astype(np.uint8)
