import cv2
import time
from typing import Dict
import tempfile
import os
import subprocess
from .output.output_handler import OutputHandler

class VideoProcessor:
    def __init__(self, input_path: str):
        self.cap = None  # Initialize cap to None
        self.temp_dir = None  # Initialize temp_dir to None
        self.input_path = input_path  # Store input path
        self.WINDOW_NAME = "Video Preview"  # Add constant for window name
        
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Video file not found: {input_path}")

        self.cap = cv2.VideoCapture(input_path)
        if not self.cap.isOpened():
            raise ValueError(f"Could not open video file: {input_path}")

        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        if self.fps <= 0:
            self.fps = 30.0  # fallback to standard fps if detection fails
            
        self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if self.frame_count <= 0:
            # Try to count frames manually if automatic detection fails
            self.frame_count = 0
            while True:
                ret, _ = self.cap.read()
                if not ret:
                    break
                self.frame_count += 1
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset to beginning
            
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.temp_dir = tempfile.mkdtemp()
        self.duration = self.frame_count / self.fps
        self.output_handler = OutputHandler()

    def _resize_frame_to_screen(self, frame):
        """Resize frame to fit screen while maintaining aspect ratio"""
        # Get screen resolution
        screen_height = 800  # Default target height
        screen_width = 1200  # Default target width
        
        # Calculate aspect ratio
        aspect_ratio = frame.shape[1] / frame.shape[0]
        
        # Calculate new dimensions maintaining aspect ratio
        if screen_width / screen_height > aspect_ratio:
            # Screen is wider than video
            new_height = screen_height
            new_width = int(screen_height * aspect_ratio)
        else:
            # Screen is taller than video
            new_width = screen_width
            new_height = int(screen_width / aspect_ratio)
        
        return cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)

    def process_video(self, output_path: str, timeline: 'Timeline',
                     audio_manager: 'AudioManager' = None,
                     output_settings: Dict = None,
                     preview: bool = False,
                     preview_fps: float = None) -> None:
        try:
            # Extract original audio if audio_manager is provided
            if audio_manager is not None and not preview:
                audio_manager.extract_audio_from_video(self.input_path)

            # Process frames with OpenCV
            temp_video_path = None if preview else self.output_handler.get_temp_path('temp_video.mp4')
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = None if preview else cv2.VideoWriter(temp_video_path, fourcc, self.fps,
                                (self.width, self.height))

            # Calculate frame delay for preview (in milliseconds)
            if preview and preview_fps:
                frame_delay = int(1000 / preview_fps)  # Use preview fps if specified
            else:
                frame_delay = int(1000 / self.fps)  # Use original video fps

            if preview:
                cv2.namedWindow(self.WINDOW_NAME, cv2.WINDOW_NORMAL)
                cv2.resizeWindow(self.WINDOW_NAME, 1200, 800)

                target_fps = preview_fps if preview_fps else self.fps
                frame_time = 1.0 / target_fps  # Time per frame in seconds
                next_frame_time = time.time()  # Initialize the first frame time

            frame_number = 0
            while self.cap.isOpened():
                if preview:
                    # Skip frames if we're falling behind
                    current_time = time.time()
                    if current_time > next_frame_time + frame_time:
                        # We're behind schedule, skip frames to catch up
                        frames_behind = int((current_time - next_frame_time) / frame_time)
                        for _ in range(frames_behind):
                            ret, _ = self.cap.read()
                            if not ret:
                                break
                            frame_number += 1
                        next_frame_time = current_time

                ret, frame = self.cap.read()
                if not ret:
                    break

                processed_frame = timeline.process_frame(frame, frame_number)

                if preview:
                    display_frame = self._resize_frame_to_screen(processed_frame)
                    cv2.imshow(self.WINDOW_NAME, display_frame)

                    # Calculate remaining wait time
                    current_time = time.time()
                    wait_time = max(1, int((next_frame_time - current_time) * 1000))
                    next_frame_time += frame_time

                    key = cv2.waitKey(wait_time) & 0xFF
                    if key == ord('q') or key == 27:  # q or ESC
                        break
                else:
                    out.write(processed_frame)
                frame_number += 1

            if not preview:
                out.release()
                self.cap.release()

                # Mix audio if needed
                temp_audio_path = None
                if audio_manager is not None:
                    try:
                        audio_manager.mix_audio(self.duration, self.fps)
                        if audio_manager.final_audio is not None:
                            temp_audio_path = os.path.join(self.temp_dir, 'temp_audio.wav')
                            audio_manager.final_audio.write_audiofile(temp_audio_path, fps=int(self.fps))
                    except Exception as e:
                        print(f"Warning: Audio processing failed: {e}")
                        temp_audio_path = None

                # Create final output with proper audio path and fps
                self.output_handler.create_final_output(
                    video_path=temp_video_path,
                    output_path=output_path,
                    audio_path=temp_audio_path,
                    output_settings={**(output_settings or {}), 'fps': int(self.fps)}
                )
            else:
                cv2.destroyAllWindows()

        finally:
            # Ensure resources are properly released
            if hasattr(self, 'cap') and self.cap is not None:
                self.cap.release()
            if out is not None:
                out.release()
            cv2.destroyAllWindows()
            if audio_manager is not None:
                audio_manager.cleanup()

    def __del__(self):
        try:
            if hasattr(self, 'cap') and self.cap is not None:
                self.cap.release()
            if hasattr(self, 'temp_dir') and self.temp_dir is not None and os.path.exists(self.temp_dir):
                import shutil
                shutil.rmtree(self.temp_dir)
        except Exception:
            pass  # Suppress errors during cleanup
