import numpy as np
from .base_effect import BaseEffect
from .transitions import TransitionMixin

class PlainEffect(BaseEffect, TransitionMixin):
    """
    A simple effect that doesn't modify the video content.
    Used primarily as a container for transitions when you want to apply
    transitions to the original video without any other effects.
    """
    def __init__(self, start_time: float, duration: float):
        super().__init__()
        self.init_transition()  # Initialize transition support
        
        self.parameter_specs = {
            'start_time': {'type': float, 'min': 0.0},
            'duration': {'type': float, 'min': 0.0}
        }
        
        self.parameters = {
            'start_time': start_time,
            'duration': duration
        }
        
    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        """
        Simply returns the frame unmodified, but handles transitions if configured
        
        Args:
            frame: Input video frame
            frame_number: Current frame number
            
        Returns:
            The input frame, possibly with transition applied
        """
        fps = 30  # Assuming 30 fps, adjust if needed
        current_time = frame_number / fps
        
        # Skip if outside effect time range
        if current_time < self.parameters['start_time'] or \
           current_time > self.parameters['start_time'] + self.parameters['duration']:
            return frame
            
        # If no transition is set, return frame unmodified
        if not hasattr(self, 'transition') or self.transition is None:
            return frame
            
        # Calculate transition progress
        time_since_start = current_time - self.parameters['start_time']
        time_until_end = self.parameters['start_time'] + self.parameters['duration'] - current_time
        
        transition_duration = self.transition.duration
        
        # Apply entrance transition
        if time_since_start < transition_duration:
            progress = time_since_start / transition_duration
            # Use empty frame (black) as previous frame for entrance
            previous_frame = np.zeros_like(frame)
            return self.apply_transition(frame, previous_frame, progress)
            
        # Apply exit transition
        # elif time_until_end < transition_duration:
        #     progress = time_until_end / transition_duration
        #     # Use empty frame (black) as target frame for exit
        #     next_frame = np.zeros_like(frame)
        #     return self.apply_transition(next_frame, frame, progress)
            
        return frame
