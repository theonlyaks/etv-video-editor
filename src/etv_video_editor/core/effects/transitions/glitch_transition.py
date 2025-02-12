import cv2
import numpy as np
from enum import Enum
from .transition_base import BaseTransition, TransitionDirection

class GlitchStyle(Enum):
    RGB_SHIFT = "rgb_shift"    # Color channel separation
    DIGITAL = "digital"        # Digital block corruption
    ANALOG = "analog"         # VHS-style glitch

class GlitchTransition(BaseTransition):
    def __init__(self, direction: TransitionDirection = TransitionDirection.NONE,
                 duration: float = 0.5, style: GlitchStyle = GlitchStyle.RGB_SHIFT,
                 intensity: float = 0.5, frequency: float = 0.2,
                 seed: int = None):
        super().__init__(direction, duration)
        self.style = style
        self.intensity = max(0.1, min(1.0, intensity))
        self.frequency = max(0.1, min(1.0, frequency))
        self.seed = seed if seed is not None else np.random.randint(0, 1000)
        self.last_shifts = None
        
    def _apply_rgb_shift(self, frame: np.ndarray, progress: float) -> np.ndarray:
        """Apply RGB channel shifting effect"""
        # Split channels
        b, g, r = cv2.split(frame)
        
        # Calculate shift amounts based on progress
        max_shift = int(20 * self.intensity)
        noise = np.random.RandomState(self.seed).rand(3, 2)
        
        # Create periodic shifts
        t = progress * 2 * np.pi
        shifts = []
        for i in range(3):
            x_shift = int(max_shift * (noise[i, 0] * np.sin(t * self.frequency + noise[i, 1] * np.pi)))
            y_shift = int(max_shift * (noise[i, 0] * np.cos(t * self.frequency + noise[i, 1] * np.pi)))
            shifts.append((x_shift, y_shift))
        
        # Apply shifts with interpolation
        height, width = frame.shape[:2]
        channels = []
        for channel, (x_shift, y_shift) in zip([b, g, r], shifts):
            matrix = np.float32([[1, 0, x_shift], [0, 1, y_shift]])
            channels.append(cv2.warpAffine(channel, matrix, (width, height)))
            
        # Merge channels
        return cv2.merge(channels)

    def _apply_digital_glitch(self, frame: np.ndarray, progress: float) -> np.ndarray:
        """Apply digital corruption effect"""
        height, width = frame.shape[:2]
        result = frame.copy()
        
        # Number of glitch blocks
        num_blocks = int(10 * self.intensity * (np.sin(progress * np.pi) + 1))
        
        for _ in range(num_blocks):
            # Random block position and size
            x = np.random.randint(0, width - 50)
            y = np.random.randint(0, height - 50)
            w = np.random.randint(20, 100)
            h = np.random.randint(10, 30)
            
            # Ensure bounds
            w = min(w, width - x)
            h = min(h, height - y)
            
            if np.random.random() < 0.5:
                # Block shift
                block = result[y:y+h, x:x+w].copy()
                shift = np.random.randint(-20, 20)
                if x + w + shift < width and shift > 0:
                    result[y:y+h, x+shift:x+w+shift] = block
            else:
                # Color distortion
                block = result[y:y+h, x:x+w].astype(np.float32)
                noise = np.random.normal(0, 30, block.shape).astype(np.float32)
                # Add noise and ensure values stay within valid range
                block = np.clip(block + noise, 0, 255).astype(np.uint8)
                result[y:y+h, x:x+w] = block

        return result

    def _apply_analog_glitch(self, frame: np.ndarray, progress: float) -> np.ndarray:
        """Apply VHS-style analog glitch effect"""
        height, width = frame.shape[:2]
        result = frame.copy().astype(np.float32)  # Convert to float32 for calculations
        
        # Wave distortion
        for y in range(height):
            wave = int(10 * self.intensity * np.sin(y * 0.1 + progress * 2 * np.pi))
            if wave != 0:
                result[y] = np.roll(result[y], wave)
                
        # Scanlines
        scanlines = np.sin(np.arange(height) * 0.3 + progress * 2 * np.pi) * 0.007
        scanlines = np.tile(scanlines.reshape(-1, 1), (1, width))
        scanlines = np.repeat(scanlines[:, :, np.newaxis], 3, axis=2)  # Expand to 3 channels
        
        # Apply scanlines effect
        result = result * (1 + scanlines)
        
        # Random noise
        if np.random.random() < self.frequency:
            noise_y = np.random.randint(0, height - 5)
            noise_h = np.random.randint(1, 5)
            result[noise_y:noise_y+noise_h] = np.random.randint(0, 255, result[noise_y:noise_y+noise_h].shape)

        # Ensure values stay within valid range and convert back to uint8
        return np.clip(result, 0, 255).astype(np.uint8)

    def apply(self, current_frame: np.ndarray, previous_frame: np.ndarray, progress: float) -> np.ndarray:
        if previous_frame is None:
            return current_frame
            
        # Ensure progress stays within valid range
        progress = max(0.001, min(1.0, progress))
        
        # Blend frames based on progress
        blend = cv2.addWeighted(previous_frame, 1 - progress, current_frame, progress, 0)
        
        # Apply selected glitch style
        if self.style == GlitchStyle.RGB_SHIFT:
            result = self._apply_rgb_shift(blend, progress)
        elif self.style == GlitchStyle.DIGITAL:
            result = self._apply_digital_glitch(blend, progress)
        else:  # ANALOG
            result = self._apply_analog_glitch(blend, progress)
            
        # Ensure the effect is strongest in the middle of the transition
        glitch_intensity = np.sin(progress * np.pi)
        return cv2.addWeighted(blend, 1 - glitch_intensity * self.intensity, 
                             result, glitch_intensity * self.intensity, 0)
