from typing import Dict, Any
import cv2
import os


class ThumbnailExtractor:
    def __init__(self):
        pass

    async def extract_thumbnail(self, video_path: str, output_path: str = None, download_dir: str = None) -> Dict[str, Any]:
        """Extract the first frame of the video and save it as a thumbnail.
        
        Args:
            video_path (str): Path to the source video file
            output_path (str, optional): Path where the thumbnail should be saved
            download_dir (str, optional): Directory where the thumbnail should be saved
            
        Returns:
            Dict[str, Any]: Dictionary containing status and either thumbnail path or error message
        """
        try:
            if not output_path and download_dir:
                # Generate output path in download directory
                video_name = os.path.splitext(os.path.basename(video_path))[0]
                output_path = os.path.join(download_dir, f"{video_name}_thumbnail.jpg")
            elif not output_path:
                # Use video directory if no paths specified
                output_path = os.path.splitext(video_path)[0] + "_thumbnail.jpg"

            # Ensure directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            cap = cv2.VideoCapture(video_path)
            ret, frame = cap.read()
            if not ret:
                return {"status": "error", "error": "Failed to read video frame"}
            
            cv2.imwrite(output_path, frame)
            cap.release()
            
            return {
                "status": "success",
                "thumbnail_path": output_path
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
