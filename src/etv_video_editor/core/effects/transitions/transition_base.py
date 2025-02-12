import numpy as np
from enum import Enum

class TransitionDirection(Enum):
    NONE = "none"
    LEFT = "left"
    RIGHT = "right"
    TOP = "top"
    BOTTOM = "bottom"

class BaseTransition:
    def __init__(self, direction: TransitionDirection = TransitionDirection.NONE, duration: float = 0.5):
        self.direction = direction
        self.duration = duration

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        """
        Apply transition effect
        Args:
            current_frame: Frame to transition to
            previous_frame: Frame to transition from
            progress: Transition progress (0.0 to 1.0)
        Returns:
            Processed frame with transition applied
        """
        raise NotImplementedError("Transition must implement apply method")
