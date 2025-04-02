from abc import ABC, abstractmethod
from typing import Dict, Any, Union, AnyStr, Optional
from moviepy import VideoFileClip
from pathlib import Path
import os

class BaseSubtitleCase(ABC):
    def __init__(self, 
                 video_path: Union[Path, str, os.PathLike[AnyStr]], 
                 transcription: Dict[str, Any],  # Changed from str to Dict
                 theme_options: Dict[str, Any],
                 font_path: Optional[Union[Path, str, os.PathLike[AnyStr]]] = None,
                 watermark_font_path: Optional[Union[Path, str, os.PathLike[AnyStr]]] = None,
                 temp_dir: Optional[Union[Path, str, os.PathLike[AnyStr]]] = None,
                 **kwargs):
        # Normalize path handling for any input type
        self.video_path = Path(os.path.normpath(video_path))
        self.font_path = Path(os.path.normpath(font_path)) if font_path else None
        self.temp_dir = Path(temp_dir) if temp_dir else Path.cwd() / "temp"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.transcription = transcription
        self.theme_options = theme_options
        self.kwargs = kwargs
        self.video = VideoFileClip(str(self.video_path))
        self.watermark_font_path = Path(os.path.normpath(watermark_font_path)) if watermark_font_path else None


    @abstractmethod
    def process(self, output_path: Path | str) -> Path:
        """Process the video and return the output path"""
        pass

    def get_temp_path(self, suffix: str) -> Path:
        """Generate a temporary file path"""
        return self.temp_dir / f"temp_{os.urandom(4).hex()}{suffix}"

    def cleanup(self):
        """Cleanup resources"""
        if hasattr(self, 'video'):
            self.video.close()
        
        # Cleanup temp files if needed
        if self.temp_dir.exists() and self.temp_dir.name == "temp":
            for file in self.temp_dir.glob("temp_*"):
                try:
                    file.unlink()
                except OSError:
                    pass
