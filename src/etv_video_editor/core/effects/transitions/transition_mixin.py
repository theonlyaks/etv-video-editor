from .transition_base import BaseTransition, TransitionDirection

class TransitionMixin:
    def init_transition(self, transition: BaseTransition = None):
        self.transition = transition
        if hasattr(self, 'parameter_specs'):
            self.parameter_specs.update({
                'transition_duration': {'type': float, 'min': 0.1, 'max': 2.0}
            })
            
    def apply_transition(self, current_frame, previous_frame, progress):
        if self.transition:
            return self.transition.apply(current_frame, previous_frame, progress)
        return current_frame
