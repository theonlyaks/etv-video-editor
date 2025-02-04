from enum import Enum
import numpy as np

class TransitionType(Enum):
    NONE = "none"
    SLIDE_LEFT = "slide_left"
    SLIDE_RIGHT = "slide_right"
    SLIDE_UP = "slide_up"
    SLIDE_DOWN = "slide_down"
    FADE = "fade"
    ZOOM_IN = "zoom_in"
    ZOOM_OUT = "zoom_out"

class Transition:
    def __init__(self):
        pass

    def get_transform(self, progress: float, frame_size: tuple) -> dict:
        """Returns transformation parameters for single frame transition"""
        return {'offset_x': 0, 'offset_y': 0, 'scale': 1.0, 'alpha': 1.0}

class SlideTransition(Transition):
    def __init__(self, direction: TransitionType):
        super().__init__()
        self.direction = direction
        print(f"Created SlideTransition with direction: {direction}")  # Debug log

    def get_transform(self, progress: float, frame_size: tuple) -> dict:
        """
        Args:
            progress: Float from 0.0 to 1.0 indicating transition progress
            frame_size: Tuple of (width, height)
        """
        width, height = frame_size
        print(f"Getting transform for size: {frame_size}")  # Debug log
        
        if self.direction == TransitionType.SLIDE_UP:
            offset_y = int(height * (1 - progress))
            return {'offset_x': 0, 'offset_y': offset_y, 'scale': 1.0, 'alpha': 1.0}
        elif self.direction == TransitionType.SLIDE_DOWN:
            offset_y = int(-height * (1 - progress))
            return {'offset_x': 0, 'offset_y': offset_y, 'scale': 1.0, 'alpha': 1.0}
        elif self.direction == TransitionType.SLIDE_LEFT:
            offset_x = int(width * (1 - progress))
            return {'offset_x': offset_x, 'offset_y': 0, 'scale': 1.0, 'alpha': 1.0}
        elif self.direction == TransitionType.SLIDE_RIGHT:
            offset_x = int(-width * (1 - progress))
            return {'offset_x': offset_x, 'offset_y': 0, 'scale': 1.0, 'alpha': 1.0}
            
        return {'offset_x': 0, 'offset_y': 0, 'scale': 1.0, 'alpha': 1.0}

class FadeTransition(Transition):
    def get_transform(self, progress: float, frame_size: tuple) -> dict:
        return {'offset_x': 0, 'offset_y': 0, 'scale': 1.0, 'alpha': progress}

class ZoomTransition(Transition):
    def __init__(self, transition_type: TransitionType):
        super().__init__()
        self.zoom_in = transition_type == TransitionType.ZOOM_IN

    def get_transform(self, progress: float, frame_size: tuple) -> dict:
        if self.zoom_in:
            scale = 1.0 + (0.5 * (1 - progress))
        else:
            scale = 0.5 + (0.5 * progress)
        return {'offset_x': 0, 'offset_y': 0, 'scale': scale, 'alpha': 1.0}

def create_transition(transition_type: TransitionType) -> Transition:
    if transition_type in [TransitionType.SLIDE_LEFT, TransitionType.SLIDE_RIGHT, 
                          TransitionType.SLIDE_UP, TransitionType.SLIDE_DOWN]:
        return SlideTransition(transition_type)
    elif transition_type == TransitionType.FADE:
        return FadeTransition()
    elif transition_type in [TransitionType.ZOOM_IN, TransitionType.ZOOM_OUT]:
        return ZoomTransition(transition_type)
    return Transition()
