import os
from pathlib import Path
from typing import Dict, Optional
from moviepy import TextClip, VideoFileClip

def create_watermark(
    video: VideoFileClip,
    theme_options: Dict,
    font_path: Optional[Path] = None
) -> Optional[TextClip]:
    """
    Create a watermark TextClip if watermarking is enabled
    
    Args:
        video: The video clip to which the watermark will be added
        theme_options: Theme options containing watermark configuration
        font_path: Optional font path for the watermark text
        
    Returns:
        TextClip of the watermark or None if watermarking is disabled
    """
    # Skip watermark creation if disabled
    if not theme_options.get('is_watermark', False):
        return None

    # Add debug print to verify theme_options is correctly passed
    print(f"Creating watermark with is_watermark={theme_options.get('is_watermark')}")
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    font_path = os.path.join(assets_dir, "poppins-regular.ttf")
    # Scale watermark font size based on video resolution
    base_font_size = 16
    scaled_font_size = base_font_size
    
    # Scale font based on video resolution if frontend_height is provided
    if theme_options.get('frontend_height') and video:
        frontend_height = theme_options['frontend_height']
        height_scale = video.h / frontend_height
        scaled_font_size = int(base_font_size * height_scale)
    
    # Create watermark text with scaled font size
    watermark = TextClip(
        text="E a s y t o V i d e o",
        color="white",
        font_size=scaled_font_size,
        font=str(font_path) if font_path else None,
        stroke_color="black",
        stroke_width=1
    ).with_position((25, 20))  # Position in top left with padding
    
    # Set duration to match video length and add opacity
    watermark = (watermark
                .with_duration(video.duration)
                .with_opacity(0.1))
    
    return watermark
