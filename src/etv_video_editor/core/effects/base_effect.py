from abc import ABC, abstractmethod
import numpy as np
from typing import Dict, Any

class BaseEffect:
    def __init__(self):
        self.parameters = {}
        self.parameter_specs = {}
        
    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        """
        Apply the effect to the frame
        
        Args:
            frame: The input frame to process
            frame_number: The current frame number
            
        Returns:
            The processed frame
        """
        raise NotImplementedError("Effect must implement apply method")
        
    def set_parameter(self, key: str, value: Any):
        if key not in self.parameter_specs:
            raise KeyError(f"Unknown parameter: {key}")
            
        spec = self.parameter_specs[key]
        if not self._validate_parameter(value, spec):
            raise ValueError(f"Invalid value for parameter {key}")
            
        self.parameters[key] = value
        
    def _validate_parameter(self, value: Any, spec: Dict) -> bool:
        param_type = spec.get('type')
        min_val = spec.get('min')
        max_val = spec.get('max')
        allowed_values = spec.get('values')
        
        if not isinstance(value, param_type):
            return False
            
        if min_val is not None and value < min_val:
            return False
            
        if max_val is not None and value > max_val:
            return False
            
        if allowed_values is not None and value not in allowed_values:
            return False
            
        return True
        
    def save_preset(self, name: str) -> Dict:
        return {
            'name': name,
            'parameters': self.parameters.copy()
        }
        
    def load_preset(self, preset: Dict):
        for key, value in preset['parameters'].items():
            self.set_parameter(key, value)
