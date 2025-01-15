import cv2
import numpy as np
from .base_effect import BaseEffect

class VideoClipEffect(BaseEffect):
    def __init__(self, video_path: str, start_time: float, duration: float):
        super().__init__()
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.frame_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.frame_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        self.parameter_specs = {
            'start_time': {'type': float, 'min': 0.0},
            'duration': {'type': float, 'min': 0.0}
        }
        
        self.parameters = {
            'start_time': start_time,
            'duration': duration
        }
        
    def apply(self, frame: np.ndarray, frame_number: int) -> np.ndarray:
        target_height, target_width = frame.shape[:2]
        
        # Calculate current time based on frame number and FPS
        current_time = frame_number / self.fps
        clip_start_time = self.parameters['start_time']
        clip_duration = self.parameters['duration']
        
        # Check if we should be playing the clip
        if current_time < clip_start_time or current_time > clip_start_time + clip_duration:
            return frame
            
        # Calculate which frame of the clip we should be showing
        time_into_clip = current_time - clip_start_time
        frame_in_clip = int((time_into_clip % (self.total_frames / self.fps)) * self.fps)
        
        # Set the frame position and read
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_in_clip)
        ret, clip_frame = self.cap.read()
        
        if ret:
            # Resize clip frame to match target dimensions
            clip_frame = cv2.resize(clip_frame, (target_width, target_height))
            return clip_frame
        
        return frame
        
    def __del__(self):
        if self.cap is not None:
            self.cap.release()
