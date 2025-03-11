import json
import os
import shutil
import tempfile  # Added for unique file names
from typing import Dict, Any, Optional, Type, Union

from moviepy.editor import VideoFileClip
from moviepy.config import change_settings

from .theme.base import BaseTheme
from .mode.base import BaseMode
from .theme import THEMES
from .mode import MODES

# Configure ImageMagick
if os.name == 'nt':
    change_settings({
        "IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.1-Q16-HDRI\magick.exe"
    })

class SubtitleProcessor:
    """
    Unified processor for adding subtitles to videos with flexible mode and theme selection
    """
    
    def __init__(self, temp_dir: str, output_path: Optional[str] = None):
        """
        Initialize the processor
        
        Args:
            temp_dir: Mandatory path to temporary directory for MoviePy operations
            output_path: Optional path for output video
        """
        self.video = None
        self.video_path = None
        self.final_clip = None
        self.temp_dir = temp_dir  # Store temp_dir path
        
        # Create job-specific temp directory using output filename
        if output_path:
            base_name = os.path.splitext(os.path.basename(output_path))[0]
            self.job_temp_dir = os.path.join(temp_dir, base_name)
            if not os.path.exists(self.job_temp_dir):
                os.makedirs(self.job_temp_dir)
            change_settings({
                "TEMP_DIR": self.job_temp_dir,
            })
        else:
            self.job_temp_dir = None
    
    @classmethod
    def add_subtitle_to_video(cls, 
                             video_path: str,
                             output_path: str,
                             transcript: Dict[str, Any],
                             y_position: float,
                             temp_dir: str,  # Made mandatory
                             mode: str = 'single',
                             theme: str = 'default',
                             theme_options: Optional[Dict[str, Any]] = None,
                             **kwargs) -> None:
        """
        One-line function to add subtitles to a video
        
        Args:
            video_path: Path to input video
            output_path: Path for output video 
            transcript: Transcript dictionary with word timing data
            y_position: Vertical position for subtitles
            temp_dir: Mandatory path to temporary directory for MoviePy operations
            mode: Mode name ('single', etc.)
            theme: Theme name ('default', etc.)
            theme_options: Options for theme customization
            **kwargs: Additional options (codec, bitrate, etc.)
        """
        processor = cls(temp_dir=temp_dir, output_path=output_path)
        try:
            processor._process_video(
                video_path=video_path,
                output_path=output_path,
                transcript=transcript,
                y_position=y_position,
                mode=mode,
                theme=theme,
                theme_options=theme_options,
                **kwargs
            )
        finally:
            processor.close()
    
    def _process_video(self,
                      video_path: str, 
                      output_path: str,
                      transcript: Dict[str, Any],
                      y_position: float,
                      mode: str = 'single',
                      theme: str = 'default',
                      theme_options: Optional[Dict[str, Any]] = None,
                      **kwargs) -> None:
        """Internal method to process the video"""
        # Load video
        self.video = VideoFileClip(video_path)
        self.video_path = video_path
        
        # Print video info
        print(f"Input resolution: {self.video.w}x{self.video.h}")
        print(f"Video duration: {self.video.duration} seconds")
        
        # Scale position if needed
        theme_options = theme_options or {}
        theme_options['video_height'] = self.video.h
        
        y_position = self._scale_position(y_position, theme_options)
        
        # Create theme instance with video dimensions
        theme_class = self._get_theme_class(theme)
        theme_instance = theme_class(**theme_options)
        
        # Extract group_size from theme_options
        group_size = theme_options.get('group_size', 4) if theme_options else 4
        
        # Create mode instance with explicit group_size
        mode_class = self._get_mode_class(mode)
        if mode in ['multi', 'multihighlight']:
            mode_instance = mode_class(self.video, transcript, theme_instance, y_position, group_size)
        else:
            mode_instance = mode_class(self.video, transcript, theme_instance, y_position)
        
        # Render subtitles
        self.final_clip = mode_instance.render()
        
        # Get codec and bitrate from kwargs or use defaults
        codec = kwargs.get('codec', 'libx264')
        bitrate = kwargs.get('bitrate', '8000k')
        
        # Generate unique temp audio file name in temp_dir
        temp_audio_file = os.path.join(self.temp_dir, f"temp_audio_{os.urandom(4).hex()}.mp3")
        
        # Save output with unique temp_audiofile
        self.final_clip.write_videofile(
            output_path,
            codec=codec,
            bitrate=bitrate,
            temp_audiofile=temp_audio_file
        )
        
        print(f"Video saved to {output_path}")
    
    def _get_theme_class(self, theme_name: str) -> Type[BaseTheme]:
        """Get theme class by name"""
        if theme_name not in THEMES:
            print(f"Warning: Theme '{theme_name}' not found. Using default.")
            theme_name = 'default'
        return THEMES[theme_name]
    
    def _get_mode_class(self, mode_name: str) -> Type[BaseMode]:
        """Get mode class by name"""
        if mode_name not in MODES:
            print(f"Warning: Mode '{mode_name}' not found. Using single.")
            mode_name = 'single'
        return MODES[mode_name]
    
    def _scale_position(self, y_position: float, options: Dict[str, Any]) -> float:
        """Scale position based on frontend/backend resolution difference"""
        if options.get('frontend_height') and self.video:
            frontend_height = options.get('frontend_height')
            height_scale = self.video.h / frontend_height
            scaled_y = y_position * height_scale
            print(f"Scaled y-coordinate: y={scaled_y:.2f}")
            return min(max(0, scaled_y), self.video.h)
        return min(max(0, y_position), self.video.h) if self.video else y_position
    
    @classmethod
    def register_mode(cls, name: str, mode_class: Type[BaseMode]) -> None:
        """Register a new mode"""
        MODES[name] = mode_class
        print(f"Registered mode: {name}")
    
    @classmethod
    def register_theme(cls, name: str, theme_class: Type[BaseTheme]) -> None:
        """Register a new theme"""
        THEMES[name] = theme_class
        print(f"Registered theme: {name}")
    
    def close(self):
        """Clean up resources and job-specific temporary files"""
        if self.video:
            self.video.close()
        if self.final_clip and self.final_clip != self.video:
            self.final_clip.close()
            
        # Clean up job-specific temp directory if it exists
        if self.job_temp_dir and os.path.exists(self.job_temp_dir):
            try:
                shutil.rmtree(self.job_temp_dir)
                print(f"Cleaned up temporary directory: {self.job_temp_dir}")
            except Exception as e:
                print(f"Warning: Failed to clean up temporary directory: {e}")
            
    def __enter__(self):
        """Support for context manager"""
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Clean up on exit"""
        self.close()