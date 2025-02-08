from typing import Dict, Any
import cv2
import os
import subprocess

class VideoClipper:
    def __init__(self):
        pass

    async def clip_video(self, video_path: str, start_time: float, end_time: float, 
                        output_path: str = None, download_dir: str = None) -> Dict[str, Any]:
        """Extract a clip from the video between start_time and end_time."""
        try:
            if not output_path and download_dir:
                video_name = os.path.splitext(os.path.basename(video_path))[0]
                output_path = os.path.join(download_dir, f"{video_name}_clip_{start_time:.1f}_{end_time:.1f}.mp4")
            elif not output_path:
                video_name = os.path.splitext(video_path)[0]
                output_path = f"{video_name}_clip_{start_time:.1f}_{end_time:.1f}.mp4"

            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            duration = end_time - start_time
            
            # Simple FFmpeg command that preserves original audio
            command = [
                'ffmpeg',
                '-i', video_path,
                '-ss', str(start_time),
                '-t', str(duration),
                '-c:v', 'libx264',  # Video codec
                '-c:a', 'aac',      # Audio codec
                '-b:a', '192k',     # Audio bitrate
                output_path
            ]
            
            # Execute FFmpeg command
            result = subprocess.run(command, capture_output=True, text=True)
            
            if result.returncode != 0:
                return {
                    "status": "error",
                    "error": f"FFmpeg error: {result.stderr}"
                }
            
            # Get video info
            cap = cv2.VideoCapture(output_path)
            fps = int(cap.get(cv2.CAP_PROP_FPS))
            total_frames = int(duration * fps)
            cap.release()
            
            return {
                "status": "success",
                "clip_path": output_path,
                "duration": duration,
                "total_frames": total_frames
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
