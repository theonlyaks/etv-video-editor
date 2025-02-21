from typing import List, Dict
from .effects.base_effect import BaseEffect

import cv2
class TimelineLayer:
    def __init__(self, name: str):
        self.name = name
        self.effects: List[Dict] = []
        self.visible = True
        self.opacity = 1.0

class Timeline:
    def __init__(self):
        self.layers: List[TimelineLayer] = []
        self.current_frame = 0
        self.video_fps = None

    def set_fps(self, fps):
        self.video_fps = fps

    def _time_to_frame(self, time_in_seconds):
        if self.video_fps is None:
            raise ValueError("FPS must be set before using time-based operations")
        return int(time_in_seconds * self.video_fps)

    def add_layer(self, name: str) -> TimelineLayer:
        layer = TimelineLayer(name)
        self.layers.append(layer)
        return layer

    def add_effect(self, layer_index: int, effect: BaseEffect, start_time: float,
                  end_time: float = None, duration: float = None, parameters: Dict = None):
        if self.video_fps is None:
            raise ValueError("Must set FPS before adding effects")

        # Initialize parameters if None
        if parameters is None:
            parameters = {}
            
        # Inject fps into effect if it has fps attribute
        if hasattr(effect, 'fps'):
            effect.fps = self.video_fps

        start_frame = self._time_to_frame(start_time)

        if end_time is not None:
            end_frame = self._time_to_frame(end_time)
        elif duration is not None:
            end_frame = self._time_to_frame(start_time + duration)
        else:
            raise ValueError("Must provide either end_time or duration")

        if layer_index >= len(self.layers):
            raise IndexError("Layer index out of range")

        effect_data = {
            'effect': effect,
            'start_frame': start_frame,
            'end_frame': end_frame,
            'parameters': parameters or {}
        }
        self.layers[layer_index].effects.append(effect_data)

    def process_frame(self, frame, frame_number: int):
        self.current_frame = frame_number
        result = frame.copy()

        for layer in self.layers:
            if not layer.visible:
                continue

            layer_frame = frame.copy()
            for effect_data in layer.effects:
                if effect_data['start_frame'] <= frame_number <= effect_data['end_frame']:
                    effect = effect_data['effect']
                    effect_data['parameters'].update({
                        'start_frame': effect_data['start_frame'],
                        'end_frame': effect_data['end_frame']
                    })
                    effect.parameters.update(effect_data['parameters'])
                    layer_frame = effect.apply(layer_frame, frame_number)
                    # print(effect_data['parameters'])

            # Apply layer opacity
            result = cv2.addWeighted(result, 1 - layer.opacity, layer_frame, layer.opacity, 0)  # Added gamma=0 back

        return result
