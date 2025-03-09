import os
import json
from etv_video_editor.core.subtitle import SubtitleProcessor


def simple_example():
    """Simple usage example"""
    # Define paths
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    video_path = os.path.join(assets_dir, "sd1.mp4")
    transcript_path = os.path.join(assets_dir, "example.json")
    output_path = "output_simple.mp4"

    # Load transcript data
    with open(transcript_path, 'r') as f:
        transcript = json.load(f)

    # Add subtitles to video
    SubtitleProcessor.add_subtitle_to_video(
        video_path=video_path,
        output_path=output_path,
        transcript=transcript,  # Direct dictionary
        y_position=672,
        mode='single',  # Mode selection by name
        theme='default',  # Theme selection by name
        theme_options={
            'font': 'd.ttf',
            'font_size': 24,
            'default_color': '#FFFFFF',
            'highlight_color': '#FFCC00',
            'frontend_height': 1036,
        },
        # Additional output options
        codec='libx264',
        bitrate='8000k'
    )


def custom_styling_example():
    """Example with custom theme styling"""
    # Define paths
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    video_path = os.path.join(assets_dir, "sd1.mp4")
    transcript_path = os.path.join(assets_dir, "example.json")
    output_path = "output_styled.mp4"

    # Load transcript data
    with open(transcript_path, 'r') as f:
        transcript = json.load(f)
    
    # Customize theme options
    theme_options = {
        'font': 'd.ttf',
        'font_size': 36,
        'default_color': '#FFFFFF',
        'highlight_color': '#FFCC00',
        'frontend_height': 1036
    }
    
    # Add subtitles with custom styling
    SubtitleProcessor.add_subtitle_to_video(
        video_path=video_path,
        output_path=output_path,
        transcript=transcript,
        y_position=600,
        theme_options=theme_options
    )


def background_theme_example():
    """Example using background theme"""
    # Define paths
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    video_path = os.path.join(assets_dir, "sd1.mp4")
    transcript_path = os.path.join(assets_dir, "example.json")
    output_path = "output_background.mp4"

    # Load transcript data
    with open(transcript_path, 'r') as f:
        transcript = json.load(f)
    
    # Background theme options
    theme_options = {
        'font': 'd.ttf',
        'font_size': 30,
        'default_color': '#FFFFFF',  # Use hex color codes
        'highlight_color': '#FFCC00',
        'frontend_height': 1036,
        # Background specific options
        'background_color': '#000000',  # Black background
        'background_opacity': 0.7,      # Semi-transparent
        'background_padding': (20, 10)  # Padding around text (horizontal, vertical)
    }
    
    # Add subtitles with background theme
    SubtitleProcessor.add_subtitle_to_video(
        video_path=video_path,
        output_path=output_path,
        transcript=transcript,
        y_position=672,
        mode='single',
        theme='background',  # Use the background theme
        theme_options=theme_options
    )


def multi_word_example():
    """Example using multi-word mode"""
    # Define paths
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    video_path = os.path.join(assets_dir, "sd1.mp4")
    transcript_path = os.path.join(assets_dir, "example.json")
    output_path = "output_multi.mp4"

    # Load transcript data
    with open(transcript_path, 'r') as f:
        transcript = json.load(f)
    
    # Theme options with background
    theme_options = {
        'font': 'd.ttf',
        'font_size': 30,
        'default_color': '#FFFFFF',
        'highlight_color': '#FFCC00',
        'background_color': '#000000',
        'background_opacity': 0.7,
        'background_padding': (20, 10),
        'frontend_height': 1036,
        'group_size': 3  # Show 3 words at a time
    }
    
    # Add subtitles using multi-word mode
    SubtitleProcessor.add_subtitle_to_video(
        video_path=video_path,
        output_path=output_path,
        transcript=transcript,
        y_position=672,
        mode='multi',  # Use multi-word mode
        theme='background',
        theme_options=theme_options
    )

def highlight_mode_example():
    """Example using multi-word mode with highlighting"""
    # Define paths
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    video_path = os.path.join(assets_dir, "sd1.mp4")
    transcript_path = os.path.join(assets_dir, "example.json")
    output_path = "output_highlight.mp4"

    # Load transcript data
    with open(transcript_path, 'r') as f:
        transcript = json.load(f)
    
    # Theme options with background
    theme_options = {
        'font': 'd.ttf',
        'font_size': 30,
        'default_color': '#999999',  # Dimmer color for inactive words
        'highlight_color': '#FFFFFF',  # Bright white for active word
        'background_color': '#000000',
        'background_opacity': 0.7,
        'background_padding': (20, 10),
        'frontend_height': 1036,
        'group_size': 2  # Explicitly set to show 2 words at a time
    }
    
    # Add subtitles using highlight mode
    SubtitleProcessor.add_subtitle_to_video(
        video_path=video_path,
        output_path=output_path,
        transcript=transcript,
        y_position=672,
        mode='multihighlight',
        theme='background',
        theme_options=theme_options
    )

def background_highlight_example():
    """Example using background highlight mode"""
    # Define paths
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    video_path = os.path.join(assets_dir, "sd1.mp4")
    transcript_path = os.path.join(assets_dir, "example.json")
    output_path = "output_bghighlight.mp4"

    # Load transcript data
    with open(transcript_path, 'r') as f:
        transcript = json.load(f)
    
    # Theme options
    theme_options = {
        'font': 'd.ttf',
        'font_size': 30,
        'default_color': '#999999',  # Dim color for inactive words
        'highlight_color': '#FFFFFF',  # Bright white for active word
        'background_color': '#000000',
        'background_opacity': 0.7,
        'background_padding': (20, 10),
        'frontend_height': 1036,
        'group_size': 2
    }
    
    # Add subtitles using background highlight mode
    SubtitleProcessor.add_subtitle_to_video(
        video_path=video_path,
        output_path=output_path,
        transcript=transcript,
        y_position=672,
        mode='bghighlight',  # Use background highlight mode
        theme='background',
        theme_options=theme_options
    )

def active_highlight_example():
    """Example using active highlight mode"""
    # Define paths
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    video_path = os.path.join(assets_dir, "sd1.mp4")
    transcript_path = os.path.join(assets_dir, "example.json")
    output_path = "output_active.mp4"

    # Load transcript data
    with open(transcript_path, 'r') as f:
        transcript = json.load(f)
    
    # Theme options
    theme_options = {
        'font': 'd.ttf',
        'font_size': 30,
        'default_color': '#999999',  # Dim color for inactive words
        'highlight_color': '#FFFFFF',  # Bright white for active word
        'background_color': '#000000',
        'background_opacity': 0.7,
        'background_padding': (20, 10),
        'frontend_height': 1036,
        'group_size': 2
    }
    
    # Add subtitles using active highlight mode
    SubtitleProcessor.add_subtitle_to_video(
        video_path=video_path,
        output_path=output_path,
        transcript=transcript,
        y_position=672,
        mode='activehighlight',  # Updated mode name
        theme='background',
        theme_options=theme_options
    )

def outline_example():
    """Example using text with outline"""
    # Define paths
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    video_path = os.path.join(assets_dir, "sd1.mp4")
    transcript_path = os.path.join(assets_dir, "example.json")
    output_path = "output_outline.mp4"
    
    # Load transcript data
    with open(transcript_path, 'r') as f:
        transcript = json.load(f)
    
    # Theme options with outline
    theme_options = {
        'font': 'd.ttf',
        'font_size': 30,
        'default_color': '#FFFFFF',
        'highlight_color': '#FFCC00',
        'frontend_height': 1036,
        # Outline options
        'outline_enabled': True,
        'outline_color': '#000000',
        'outline_width': 1
    }
    
    # Add subtitles with outline
    SubtitleProcessor.add_subtitle_to_video(
        video_path=video_path,
        output_path=output_path,
        transcript=transcript,
        y_position=672,
        mode='single',
        theme='default',
        theme_options=theme_options
    )

def main():
    """Run subtitle examples"""
    # Run simple example
    # simple_example()
    
    # Background theme example
    # background_theme_example()
    
    # Optional: run custom styling example
    # custom_styling_example()

    # Run multi-word example
    # multi_word_example()

    # Run highlight mode example
    # highlight_mode_example()

    # Run background highlight example
    # background_highlight_example()

    # Run active highlight example
    # active_highlight_example()

    # Run outline example
    outline_example()

if __name__ == "__main__":
    main()
