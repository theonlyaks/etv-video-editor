from typing import Dict, Any, Tuple
from moviepy.editor import TextClip, VideoClip, CompositeVideoClip, ColorClip
import numpy as np
from PIL import Image, ImageDraw

from .base import BaseTheme


class BackgroundTheme(BaseTheme):
    """Theme that renders text with a colored background box"""
    
    def __init__(self, **options):
        super().__init__(**options)
        
        # Convert background_color to RGB tuple if it's a hex string
        bg_color = options.get('background_color', '#000000')
        self.background_color = self._convert_color(bg_color)
        self.background_opacity = min(max(0.0, options.get('background_opacity', 0.7)), 1.0)
        
        # Get base padding values
        base_padding = options.get('background_padding', (15, 8))
        # Scale padding based on resolution
        self.background_padding = (
            int(base_padding[0] * self.scale_factor),
            int(base_padding[1] * self.scale_factor)
        )
        
        # Border radius setting
        self.border_radius = int(options.get('border_radius', 10) * self.scale_factor)

    def _convert_color(self, color: str) -> Tuple[int, int, int]:
        """Convert hex color string to RGB tuple"""
        if color.startswith('#'):
            # Convert hex to RGB
            color = color.lstrip('#')
            return tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        return (0, 0, 0)  # Default to black if invalid

    def _create_rounded_mask(self, width: int, height: int) -> VideoClip:
        """Create a rounded rectangle mask as a VideoClip"""
        # Create a black image with white rounded rectangle
        mask_img = Image.new('L', (width, height), 0)
        draw = ImageDraw.Draw(mask_img)
        
        # Draw rounded rectangle
        draw.rounded_rectangle(
            [(0, 0), (width-1, height-1)],
            radius=self.border_radius,
            fill=255
        )
        
        # Convert to numpy array
        mask_array = np.array(mask_img) / 255.0
        
        # Create mask clip that returns the same mask for any time t
        return VideoClip(lambda t: mask_array, ismask=True)

    def render_text(self, text: str, start_time: float, duration: float, 
                   position: Tuple[float, float], highlighted: bool = False) -> VideoClip:
        """Render text with background"""
        # Get color based on highlight state
        color = self.highlight_color if highlighted else self.default_color
        
        # Create the text clip with scaled font size
        text_clip = TextClip(
            text,
            fontsize=self.get_scaled_font_size(),  # Use scaled font size
            color=color,
            font=self.font,
            method='label'  # Use label method for better compatibility
        ).set_start(start_time).set_duration(duration)
        
        # Get dimensions
        text_width, text_height = text_clip.size
        h_pad, v_pad = self.background_padding  # Already scaled in __init__
        
        # Create background clip
        bg_width = text_width + 2*h_pad
        bg_height = text_height + 2*v_pad
        
        # Create the mask as a proper VideoClip with ismask=True
        mask_clip = self._create_rounded_mask(bg_width, bg_height)
        
        # Create background clip with mask and opacity
        bg_clip = (ColorClip(
            size=(bg_width, bg_height),
            color=self.background_color,
            duration=duration
        )
        .set_start(start_time)
        .set_mask(mask_clip)
        .set_opacity(self.background_opacity))  # Apply opacity only to background
        
        # Position text over background with scaled padding
        text_on_bg = CompositeVideoClip(
            [bg_clip, text_clip.set_position((h_pad, v_pad))],
            size=(bg_width, bg_height)
        )  # Don't apply opacity to composite
        
        # Set final position
        return text_on_bg.set_position(position)
