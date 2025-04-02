import os
import json
# from etv_video_editor.core.subtitle import SubtitleProcessor
from etv_video_editor.core.moviepy_subtitle.processor import MoviePySubtitleProcessor

#
# def simple_example():
#     """Simple usage example"""
#     # Define paths
#     assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
#     video_path = os.path.join(assets_dir, "sd1.mp4")
#     transcript_path = os.path.join(assets_dir, "example.json")
#     output_path = "output_simple.mp4"
#
#     # Load transcript data
#     with open(transcript_path, 'r') as f:
#         transcript = json.load(f)
#
#     # Add subtitles to video
#     SubtitleProcessor.add_subtitle_to_video(
#         video_path=video_path,
#         output_path=output_path,
#         transcript=transcript,  # Direct dictionary
#         y_position=672,
#         mode='single',  # Mode selection by name
#         theme='default',  # Theme selection by name
#         theme_options={
#             'font': 'd.ttf',
#             'font_size': 24,
#             'default_color': '#FFFFFF',
#             'highlight_color': '#FFCC00',
#             'frontend_height': 1036,
#         },
#         # Additional output options
#         codec='libx264',
#         bitrate='8000k'
#     )
#
#
# def custom_styling_example():
#     """Example with custom theme styling"""
#     # Define paths
#     assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
#     video_path = os.path.join(assets_dir, "q.mp4")
#     transcript_path = os.path.join(assets_dir, "example.json")
#     output_path = "output_styled.mp4"
#     temp_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "temp")
#
#     # Load transcript data
#     with open(transcript_path, 'r') as f:
#         transcript = json.load(f)
#
#     # Customize theme options
#     # for fulls egmnet
#     theme_options = {
#         'font': 'd.ttf',
#         'font_size': 36,
#         'default_color': '#FFFFFF',
#         'highlight_color': '#FFCC00',
#         'frontend_height': 622.2916259765625,
#         'group_size': 3 ,
#         'outline_enabled': True,
#         'outline_color': '#000000',
#         'outline_width': 1
#      }
#         # for background minimal
#
#     #     theme_options = {
#     #     'font': 'd.ttf',
#     #     'font_size': 36,
#     #     'default_color': '#FFFFFF',
#     #     'background_color': '#000000',  # Black background
#     #     'background_opacity': 0.4,      # Semi-transparent
#     #     'frontend_height': 1036,
#     #     'group_size': 3,
#     #     'border_radius': 15,  # Radius in pixels (will be scaled based on video resolution)
#     #     'background_padding': (20, 10)
#     # }
#         # for progressive hihglight
#
#         # theme_options = {
#         #     'font': 'd.ttf',
#         #     'font_size': 36,
#         #     'default_color': '#FFFFFF',
#         #     'background_color': '#000000',  # Black background
#         #     'background_opacity': 0.4,  # Semi-transparent
#         #     'frontend_height': 1036,
#         #     'group_size': 3,
#         #     'border_radius': 15,  # Radius in pixels (will be scaled based on video resolution)
#         #     'background_padding': (20, 10),
#         #     'hidden_opacity': 0.2,  # Control opacity of hidden text (0.0 to 1.0)
#         # }
#         # for progressive
#
#         # theme_options = {
#         #     'font': 'd.ttf',
#         #     'font_size': 36,
#         #     'default_color': '#FFFFFF',
#         #     'background_color': '#000000',  # Black background
#         #     'background_opacity': 0.5,  # Semi-transparent
#         #     'frontend_height': 1036,
#         #     'group_size': 3,
#         #     'border_radius': 15,  # Radius in pixels (will be scaled based on video resolution)
#         #     'background_padding': (20, 10),
#         #     'hidden_opacity': 0.4,  # Control opacity of hidden text (0.0 to 1.0)
#         # }
#
#         # for word highlight
#
#         # theme_options = {
#         #     'font': 'd.ttf',
#         #     'font_size': 36,
#         #     'default_color': '#FFFFFF',
#         #     'background_color': '#000000',  # Black background
#         # 'highlight_color': '#FFFF00',  # Bright white for active word
#         #     'background_opacity': 0.4,  # Semi-transparent
#         #     'frontend_height': 1036,
#         #     'group_size': 3,
#         #     'border_radius': 15,  # Radius in pixels (will be scaled based on video resolution)
#         #     'background_padding': (20, 10),
#         #     'hidden_opacity': 0,
#         #
#         # }
#
#     # Add subtitles with custom styling
#     SubtitleProcessor.add_subtitle_to_video(
#         video_path=video_path,
#         output_path=output_path,
#         transcript=transcript,
#         y_position=135.14581298828125,
#         temp_dir=temp_dir,
#         mode='multi',  # Use the new progressive mode
#         theme_options=theme_options
#     )
#
#
# def background_theme_example():
#     """Example using background theme"""
#     # Define paths
#     assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
#     video_path = os.path.join(assets_dir, "sd1.mp4")
#     transcript_path = os.path.join(assets_dir, "example.json")
#     output_path = "output_background.mp4"
#
#     # Load transcript data
#     with open(transcript_path, 'r') as f:
#         transcript = json.load(f)
#
#     # Background theme options
#     theme_options = {
#         'font': 'd.ttf',
#         'font_size': 30,
#         'default_color': '#999999',  # Use hex color codes
#         'highlight_color': '#FFCC00',
#         'frontend_height': 1036,
#         # Background specific options
#
#     }
#
#     # Add subtitles with background theme
#     SubtitleProcessor.add_subtitle_to_video(
#         video_path=video_path,
#         output_path=output_path,
#         transcript=transcript,
#         y_position=672,
#         mode='single',
#         theme='background',  # Use the background theme
#         theme_options=theme_options
#     )
#
#
# def multi_word_example():
#     """Example using multi-word mode"""
#     # Define paths
#     assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
#     video_path = os.path.join(assets_dir, "sd1.mp4")
#     transcript_path = os.path.join(assets_dir, "example.json")
#     output_path = "output_multi.mp4"
#
#     # Load transcript data
#     with open(transcript_path, 'r') as f:
#         transcript = json.load(f)
#
#     # Theme options with background
#     theme_options = {
#         'font': 'd.ttf',
#         'font_size': 30,
#         'default_color': '#FFFFFF',
#         'highlight_color': '#FFCC00',
#         'background_color': '#000000',
#         'background_opacity': 0.7,
#         'background_padding': (20, 10),
#         'frontend_height': 1036,
#         'group_size': 3  # Show 3 words at a time
#     }
#
#     # Add subtitles using multi-word mode
#     SubtitleProcessor.add_subtitle_to_video(
#         video_path=video_path,
#         output_path=output_path,
#         transcript=transcript,
#         y_position=672,
#         mode='multi',  # Use multi-word mode
#         theme='background',
#         theme_options=theme_options
#     )
#
# def highlight_mode_example():
#     """Example using multi-word mode with highlighting"""
#     # Define paths
#     assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
#     video_path = os.path.join(assets_dir, "sd1.mp4")
#     transcript_path = os.path.join(assets_dir, "example.json")
#     output_path = "output_highlight.mp4"
#
#     # Load transcript data
#     with open(transcript_path, 'r') as f:
#         transcript = json.load(f)
#
#     # Theme options with background
#     theme_options = {
#         'font': 'd.ttf',
#         'font_size': 30,
#         'default_color': '#999999',  # Dimmer color for inactive words
#         'highlight_color': '#FFFFFF',  # Bright white for active word
#         'background_color': '#000000',
#         'background_opacity': 0.7,
#         'background_padding': (20, 10),
#         'frontend_height': 1036,
#         'group_size': 2  # Explicitly set to show 2 words at a time
#     }
#
#     # Add subtitles using highlight mode
#     SubtitleProcessor.add_subtitle_to_video(
#         video_path=video_path,
#         output_path=output_path,
#         transcript=transcript,
#         y_position=672,
#         mode='multihighlight',
#         theme='background',
#         theme_options=theme_options
#     )
#
# def background_highlight_example():
#     """Example using background highlight mode"""
#     # Define paths
#     assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
#     video_path = os.path.join(assets_dir, "sd1.mp4")
#     transcript_path = os.path.join(assets_dir, "example.json")
#     output_path = "output_bghighlight.mp4"
#
#     # Load transcript data
#     with open(transcript_path, 'r') as f:
#         transcript = json.load(f)
#
#     # Theme options
#     theme_options = {
#         'font': 'd.ttf',
#         'font_size': 30,
#         'default_color': '#999999',  # Dim color for inactive words
#         'highlight_color': '#FFFFFF',  # Bright white for active word
#         'background_color': '#000000',
#         'background_opacity': 0.7,
#         'background_padding': (20, 10),
#         'frontend_height': 1036,
#         'group_size': 2
#     }
#
#     # Add subtitles using background highlight mode
#     SubtitleProcessor.add_subtitle_to_video(
#         video_path=video_path,
#         output_path=output_path,
#         transcript=transcript,
#         y_position=672,
#         mode='bghighlight',  # Use background highlight mode
#         theme='background',
#         theme_options=theme_options
#     )
#
# def active_highlight_example():
#     """Example using active highlight mode"""
#     # Define paths
#     assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
#     video_path = os.path.join(assets_dir, "sd1.mp4")
#     transcript_path = os.path.join(assets_dir, "example.json")
#     output_path = "output_active.mp4"
#
#     # Load transcript data
#     with open(transcript_path, 'r') as f:
#         transcript = json.load(f)
#
#     # Theme options
#     theme_options = {
#         'font': 'd.ttf',
#         'font_size': 30,
#         'default_color': '#999999',  # Dim color for inactive words
#         'highlight_color': '#FFFFFF',  # Bright white for active word
#         'background_color': '#000000',
#         'background_opacity': 0.7,
#         'background_padding': (20, 10),
#         'frontend_height': 1036,
#         'group_size': 2
#     }
#
#     # Add subtitles using active highlight mode
#     SubtitleProcessor.add_subtitle_to_video(
#         video_path=video_path,
#         output_path=output_path,
#         transcript=transcript,
#         y_position=672,
#         mode='activehighlight',  # Updated mode name
#         theme='background',
#         theme_options=theme_options
#     )
#
# def outline_example():
#     """Example using text with outline"""
#     # Define paths
#     assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
#     video_path = os.path.join(assets_dir, "sd1.mp4")
#     transcript_path = os.path.join(assets_dir, "example.json")
#     output_path = "output_outline.mp4"
#
#     # Load transcript data
#     with open(transcript_path, 'r') as f:
#         transcript = json.load(f)
#
#     # Theme options with outline and resolution settings
#     theme_options = {
#         'font': 'd.ttf',
#         'font_size': 40,  # Base font size for 1080p
#         'default_color': '#FFFFFF',
#         'highlight_color': '#FFCC00',
#         'frontend_height': 1036,
#         # Resolution settings
#         'reference_height': 1080,  # Reference height (1080p)
#         # Outline options
#         'outline_enabled': True,
#         'outline_color': '#000000',
#         'outline_width': 1
#     }
#
#     # Add subtitles with outline
#     SubtitleProcessor.add_subtitle_to_video(
#         video_path=video_path,
#         output_path=output_path,
#         transcript=transcript,
#         y_position=672,
#         mode='single',
#         theme='default',
#         theme_options=theme_options
#     )


def test():
    """Example with custom theme styling"""
    # Define paths
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    video_path = os.path.join(assets_dir, "sd1.mp4")
    transcript_path = os.path.join(assets_dir, "example.json")
    output_path = "output_styled.mp4"
    temp_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "temp")
    font_path = os.path.join(assets_dir, "d.ttf")
    watermark_font_path = os.path.join(assets_dir, "dw.ttf")


    processor = MoviePySubtitleProcessor()
    output = processor.process(
        case_name="word_group_segment",
        video_path=video_path,
        font_path=font_path,
        watermark_font_path=watermark_font_path,
        temp_dir=temp_dir,
        transcription={
                    "text": "Hi, how's it going? I'm Rohan and today we're going to get a look at my workout. First, I begin with three quick sets of... And now I'm going to superset that with two sets of... And then finally, as a finisher, just a quick round of...",
                    "duration": 28.93000030517578,
                    "segments": [
                        {
                            "end": 3.9600000381469727,
                            "tokens": [50364, 2421, 11, 577, 311, 309, 516, 30, 286, 478, 27490, 282, 293, 965, 321, 434, 516, 281, 483, 257, 574, 412, 452, 12169, 13, 50564],
                            "text": " Hi, how's it going? I'm Rohan and today we're going to get a look at my workout.",
                            "start": 0,
                            "id": 0,
                            "avg_logprob": -0.3387046158313751,
                            "compression_ratio": 1.4658385515213013,
                            "seek": 0,
                            "no_speech_prob": 0.03123304434120655,
                            "temperature": 0
                        },
                        {
                            "end": 8.460000038146973,
                            "tokens": [50564, 2386, 11, 286, 1841, 365, 1045, 1702, 6352, 295, 485, 50714],
                            "start": 4.900000095367432,
                            "text": " First, I begin with three quick sets of...",
                            "id": 1,
                            "avg_logprob": -0.3387046158313751,
                            "compression_ratio": 1.4658385515213013,
                            "seek": 0,
                            "no_speech_prob": 0.03123304434120655,
                            "temperature": 0
                        },
                        {
                            "end": 15,
                            "start": 11.300000190734863,
                            "text": " And now I'm going to superset that with two sets of...",
                            "tokens": [50914, 400, 586, 286, 478, 516, 281, 37906, 302, 300, 365, 732, 6352, 295, 485, 51114],
                            "id": 2,
                            "avg_logprob": -0.3387046158313751,
                            "compression_ratio": 1.4658385515213013,
                            "seek": 0,
                            "no_speech_prob": 0.03123304434120655,
                            "temperature": 0
                        },
                        {
                            "end": 25.600000381469727,
                            "start": 19.020000457763672,
                            "tokens": [51314, 400, 550, 2721, 11, 382, 257, 962, 9807, 11, 445, 257, 1702, 3098, 295, 485, 51514],
                            "text": " And then finally, as a finisher, just a quick round of...",
                            "id": 3,
                            "avg_logprob": -0.3387046158313751,
                            "compression_ratio": 1.4658385515213013,
                            "seek": 0,
                            "no_speech_prob": 0.03123304434120655,
                            "temperature": 0
                        }
                    ],
                    "language": "english",
                    "words": [
                         {"end": 0.6800000071525574, "start": 0, "word": "Hit"},
                        {"end": 0.8399999737739563, "start": 0.6800000071525574, "word": "how's"},
                        {"end": 1.0199999809265137, "start": 0.8399999737739563, "word": "it"},
                        {"end": 1.0199999809265137, "start": 1.0199999809265137, "word": "GoinG"},
                         {"end": 1.399999976158142, "start": 1.2799999713897705, "word": "I'm"},
                        {"end": 1.6399999856948853, "start": 1.399999976158142, "word": "Rohan"},
                        {"end": 2, "start": 1.6399999856948853, "word": "and"},
                        {"end": 2.319999933242798, "start": 2, "word": "today"},
                        {"end": 3, "start": 2.319999933242798, "word": "we're"},
                        {"end": 3.0399999618530273, "start": 3, "word": "going"},
                        {"end": 3.1600000858306885, "start": 3.0399999618530273, "word": "to"},
                        {"end": 3.180000066757202, "start": 3.1600000858306885, "word": "get"},
                        {"end": 3.319999933242798, "start": 3.180000066757202, "word": "a"},
                        {"end": 3.359999895095825, "start": 3.319999933242798, "word": "look"},
                        {"end": 3.4600000381469727, "start": 3.359999895095825, "word": "at"},
                        {"end": 3.6600000858306885, "start": 3.4600000381469727, "word": "my"},
                        {"end": 3.9600000381469727, "start": 3.6600000858306885, "word": "workout"},
                        {"end": 4.980000019073486, "start": 4.900000095367432, "word": "First"},
                        {"end": 5.71999979019165, "start": 5.320000171661377, "word": "I"},
                        {"end": 5.840000152587891, "start": 5.71999979019165, "word": "begin"},
                        {"end": 6.639999866485596, "start": 5.840000152587891, "word": "with"},
                        {"end": 6.880000114440918, "start": 6.639999866485596, "word": "three"},
                        {"end": 7.099999904632568, "start": 6.880000114440918, "word": "quick"},
                        {"end": 7.28000020980835, "start": 7.099999904632568, "word": "sets"},
                        {"end": 8.460000038146973, "start": 7.28000020980835, "word": "of"},
                        {"end": 11.859999656677246, "start": 11.300000190734863, "word": "And"},
                        {"end": 12.039999961853027, "start": 11.859999656677246, "word": "now"},
                        {"end": 12.140000343322754, "start": 12.039999961853027, "word": "I'm"},
                        {"end": 12.279999732971191, "start": 12.140000343322754, "word": "going"},
                        {"end": 12.380000114440918, "start": 12.279999732971191, "word": "to"},
                        {"end": 12.720000267028809, "start": 12.380000114440918, "word": "superset"},
                        {"end": 13.0600004196167, "start": 12.720000267028809, "word": "that"},
                        {"end": 13.65999984741211, "start": 13.0600004196167, "word": "with"},
                        {"end": 14, "start": 13.65999984741211, "word": "two"},
                        {"end": 14.800000190734863, "start": 14, "word": "sets"},
                        {"end": 15.079999923706055, "start": 14.800000190734863, "word": "of"},
                        {"end": 19.579999923706055, "start": 19.020000457763672, "word": "And"},
                        {"end": 19.860000610351562, "start": 19.579999923706055, "word": "then"},
                        {"end": 20.239999771118164, "start": 19.860000610351562, "word": "finally"},
                        {"end": 21.219999313354492, "start": 20.299999237060547, "word": "as"},
                        {"end": 21.459999084472656, "start": 21.219999313354492, "word": "a"},
                        {"end": 21.739999771118164, "start": 21.459999084472656, "word": "finisher"},
                        {"end": 22.68000030517578, "start": 22.5, "word": "just"},
                        {"end": 22.959999084472656, "start": 22.68000030517578, "word": "a"},
                        {"end": 23.15999984741211, "start": 22.959999084472656, "word": "quick"},
                        {"end": 23.5, "start": 23.15999984741211, "word": "round"},
                        {"end": 25.600000381469727, "start": 23.5, "word": "of"}
                    ],
                    "task": "transcribe"
                },
        # theme_options={
        #     'font_size': 40,
        #     'color': '#FFFFFF',
        #     'frontend_height': 629.2940063476562,
        #     'y_position': 73.64700317382812,
        #     'stroke_color': '#00aeff',
        #     'stroke_width': 1,
        #     'bg_color': '#000000',  # Will be converted to (0, 0, 0)
        #     'bg_opacity': 0.2,
        #      'group_size': 3,
        #     'corner_radius': 10,
        #     'active_scale': 1.3,  # Scale active words to 130%
        #     'highlight_color': '#ffff00',  # Color for active word
        #     'inactive_opacity': 0.3,  # Control how faded inactive words appear
        #
        # },
        theme_options={
            'font_size': 40,  # Coming from fontSize
            'color': '#9896ff',  # Coming from color
            'frontend_height': 652.3958740234375,  # Coming from frontend_height
            'y_position': 88.19793701171875,  # Coming from y_position
            'stroke_color': '#00aeff',
            'stroke_width': 1,
            'highlight_color': '#ffff00',  # You might want to add this to theme_customization
            'group_size': 8,  # You might want to add this to theme_customization,
            'bg_color': '#000000',  # Will be converted to (0, 0, 0)
            'bg_opacity': 0.2,
            'corner_radius': 10,
            'active_scale': 1.3,  # Scale active words to 130%
            'inactive_opacity': 0.3,  # Control how faded inactive words appear
            'is_capitalise':True,
            'group_padding': 0.5,  # Add 80ms padding between groups to prevent overlap
            'group_break_character_count': 100,  # Break groups if they exceed 20 characters
            'min_word_duration': 0.05,  # Minimum duration for a word to be visible (100ms),
            'is_watermark':True
        },
        output_path="output.mp4"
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
    # outline_example()

    test()
if __name__ == "__main__":
    main()
