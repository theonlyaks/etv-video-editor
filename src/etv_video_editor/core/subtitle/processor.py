import json
import os
from typing import Dict, Any, Optional, Type, Union

from moviepy.editor import VideoFileClip
from moviepy.config import change_settings

from .theme.base import BaseTheme
from .mode.base import BaseMode
from .theme import THEMES
from .mode import MODES

# Configure ImageMagick
# change_settings({
#     "IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.1-Q16-HDRI\magick.exe"
# })
if os.name == 'nt':
    change_settings({
        "IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.1-Q16-HDRI\magick.exe"
    })

class SubtitleProcessor:
    """
    Unified processor for adding subtitles to videos with flexible mode and theme selection
    """
    
    def __init__(self):
        """Initialize the processor"""
        self.video = None
        self.video_path = None
        self.final_clip = None
    
    @classmethod
    def add_subtitle_to_video(cls, 
                             video_path: str,
                             output_path: str,
                             transcript: Dict[str, Any],
                             y_position: float,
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
            mode: Mode name ('single', etc.)
            theme: Theme name ('default', etc.)
            theme_options: Options for theme customization
            **kwargs: Additional options (codec, bitrate, etc.)
        """
        processor = cls()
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
        
        # Automatically add video height to theme options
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
        
        # Save output
        self.final_clip.write_videofile(
            output_path,
            codec=codec,
            bitrate=bitrate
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
        """Clean up resources"""
        if self.video:
            self.video.close()
        if self.final_clip and self.final_clip != self.video:
            self.final_clip.close()
            
    def __enter__(self):
        """Support for context manager"""
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Clean up on exit"""
        self.close()
