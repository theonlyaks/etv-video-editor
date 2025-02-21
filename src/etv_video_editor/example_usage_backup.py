import os
from core.video_processor import VideoProcessor
from core.timeline import Timeline
from core.audio.audio_manager import AudioManager
from core.footage.manager import FootageManager
from core.footage.pexels import PexelsProvider
from core.photos.manager import PhotoManager
from core.photos.providers.pexels import PexelsPhotoProvider
from core.photo_gen import GeneratorManager, DalleGenerator  # Updated import path
from core.utils.download import download_asset
from etv_video_editor.core.photo_gen import StableDiffusionGenerator
from etv_video_editor.core.utils.transition_factory import TransitionFactory

import logging
import asyncio
from core.effects.photo_overlay_effect import PhotoOverlayEffect
from core.effects.image_overlay import ImageOverlay
from core.effects.slide_up_overlay import SlideUpOverlay
from core.icons.manager import IconManager
from core.icons.providers.iconfinder import IconFinderProvider
from core.effects.animated_image_overlay import AnimatedImageOverlay
from etv_video_editor.core.effects.brand_kit_effect import BrandKitEffect, Position
from etv_video_editor.core.effects.plain_effect import PlainEffect
from etv_video_editor.core.effects.square_frame_effect import SquareFrameEffect

from etv_video_editor.core.effects.full_screen_effect import FullScreenEffect, TransitionDirection
from etv_video_editor.core.effects.transitions import PageTurnTransition, PixelDissolveTransition, LightLeakTransition, \
    RippleTransition, WipeTransition, WipeStyle, ZoomTransition, ZoomStyle, \
    GlitchTransition, GlitchStyle, SplitRevealTransition, SplitStyle, DollyZoomTransition, DollyMode
from etv_video_editor.core.effects.video_overlay_effect import VideoOverlayEffect
from etv_video_editor.core.effects.split_screen_effect import SplitScreenEffect
from etv_video_editor.core.utils.thumbnail_extractor import ThumbnailExtractor
from etv_video_editor.core.utils.video_clipper import VideoClipper

PEXELS_API_KEY = "bxlmmXqonVXEyyS3xXQnOkz0PFhquLSztmVZTbUDIIpo6rsfUO8jV9z6"  # Replace with your API key
OPENAI_API_KEY = "<YOUR_OPENAI_API_KEY>"
STABILITY_API_KEY = "your-stability-api-key-here"  # Add this near other API keys at the top

async def get_stock_footage(query: str):
    # Initialize footage system
    footage_manager = FootageManager()

    # Add Pexels provider (replace with your API key)
    pexels_provider = PexelsProvider(api_key="bxlmmXqonVXEyyS3xXQnOkz0PFhquLSztmVZTbUDIIpo6rsfUO8jV9z6")
    footage_manager.add_provider("pexels", pexels_provider)

    # Get a random video from top 3 results
    video = await footage_manager.get_random_video(
        query=query,
        orientation="portrait",
        size="small",
        top_k=3
    )

    if video:
        return video.url
    return None

async def get_stock_photo(query: str):
    # Initialize photo system
    photo_manager = PhotoManager()

    # Add Pexels photo provider
    pexels_provider = PexelsPhotoProvider(api_key=PEXELS_API_KEY)
    photo_manager.add_provider("pexels", pexels_provider)

    # Get a random photo from top 3 results
    photo = await photo_manager.get_random_photo(
        query=query,
        orientation="vertical",
        size="large",
        top_k=3
    )

    if photo:
        return photo.url
    return None

async def generate_ai_image(prompt: str, provider: str = "stable_diffusion"):
    # Initialize generator manager
    gen_manager = GeneratorManager()

    # Add DALL-E generator
    # dalle_gen = DalleGenerator(api_key=OPENAI_API_KEY)
    # gen_manager.add_generator("dalle", dalle_gen)

    # Add Stable Diffusion generator
    sd_gen = StableDiffusionGenerator(api_key='<YOUR_STABLE_DIFFUSION_API_KEY>')
    gen_manager.add_generator("stable_diffusion", sd_gen)

    # Generate image with specified provider
    images = await gen_manager.generate(
        prompt=prompt,
        provider=provider,
        size="1024x1024",
        aspect_ratio="16:9",
        is_url=False  # This will be passed through to download_asset
        # quality="standard"
    )

    if images:
        return images[0].url
    return None

async def test_assets():
    # Test video footage
    video_url = await get_stock_footage("sticky catastrophe rescue efforts")
    print(f"Stock video URL: {video_url}")
    exit()
    # if video_url:
    #     video_path = await download_asset(video_url)
    #     print(f"Downloaded video to: {video_path}")

    # Test photo
    # photo_url = await get_stock_photo("paris")
    # print(f"Stock photo URL: {photo_url}")
    # if photo_url:
    #     photo_path = await download_asset(photo_url)
    #     print(f"Downloaded photo to: {photo_path}")
    #     return photo_path

    # return None
    # Test AI image generation
    ai_image_url = await generate_ai_image("Two young boys joyfully batting in a backyard cricket game, sunlit suburban setting, mid-action shot, warm afternoon light, nostalgic style, ultra detailed 4K, shallow depth of field focused on players")
    print(f"Generated AI image URL: {ai_image_url}")
    if ai_image_url:
        ai_image_path = await download_asset(ai_image_url)
        print(f"Downloaded AI image to: {ai_image_path}")
    return None
    return video_path if video_url else None

async def test_thumbnail_extraction(video_path: str, download_dir: str = None):
    """Test the thumbnail extraction functionality."""
    try:
        extractor = ThumbnailExtractor()
        result = await extractor.extract_thumbnail(
            video_path=video_path,
            download_dir=download_dir
        )

        if result["status"] == "success":
            print(f"Successfully extracted thumbnail to: {result['thumbnail_path']}")
        else:
            print(f"Failed to extract thumbnail: {result['error']}")

        return result
    except Exception as e:
        print(f"Error in thumbnail extraction: {e}")
        return {"status": "error", "error": str(e)}

async def test_video_clip(video_path: str, start_time: float, end_time: float, download_dir: str = None):
    """Test the video clipping functionality."""
    try:
        clipper = VideoClipper()
        result = await clipper.clip_video(
            video_path=video_path,
            start_time=start_time,
            end_time=end_time,
            download_dir=download_dir
        )

        if result["status"] == "success":
            print(f"Successfully created clip at: {result['clip_path']}")
            print(f"Clip duration: {result['duration']:.2f} seconds")
            print(f"Total frames: {result['total_frames']}")
        else:
            print(f"Failed to create clip: {result['error']}")

        return result
    except Exception as e:
        print(f"Error in video clipping: {e}")
        return {"status": "error", "error": str(e)}

def main():
    try:
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        #
        # # Setup icon manager
        # icon_manager = IconManager()
        # icon_manager.add_provider("iconfinder",
        #     IconFinderProvider(api_key="Mbp9h2KoxKaszkG1xFUMGq7qo52G0W817yEA9hCnbuqFiC5uWkHkJwvQA2yDIjpY"))
        #
        download_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "output")

        # photo_manager = PhotoManager()
        #
        # # Add Pexels photo provider
        # pexels_provider = PexelsPhotoProvider(api_key=PEXELS_API_KEY)
        # photo_manager.add_provider("pexels", pexels_provider)
        #
        # photo_path = asyncio.run(photo_manager.get_photo(
        #     query="paris",
        #     orientation="landscape",
        #     size="large",
        #     download_dir=download_dir
        # ))
        # if photo_path:
        #     print(f"Downloaded photo to: {photo_path}")
        #
        # return

        # Get icon in one line

        # Test both video and photo functionality
        # downloaded_video_path = asyncio.run(test_assets())
        # footage_manager = FootageManager()
        # #
        # # # Add Pexels provider (replace with your API key)
        # pexels_provider = PexelsProvider(api_key="bxlmmXqonVXEyyS3xXQnOkz0PFhquLSztmVZTbUDIIpo6rsfUO8jV9z6")
        # footage_manager.add_provider("pexels", pexels_provider)
        #
        # video_path = asyncio.run(footage_manager.get_video(
        #     query="princess",
        #     orientation="portrait",
        #     size="small",
        #     download_dir=download_dir
        # ))
        # print(video_path)
        # return

        gen_manager = GeneratorManager()
        # dalle_gen = DalleGenerator(api_key=OPENAI_API_KEY)
        # gen_manager.add_generator("dalle", dalle_gen)

        # sd_gen = StableDiffusionGenerator(api_key='<YOUR_STABLE_DIFFUSION_API_KEY>')
        # gen_manager.add_generator("stable_diffusion", sd_gen)
        #
        # image_path = asyncio.run(gen_manager.get_image(
        #     prompt="Two young boys joyfully batting in a backyard cricket game, sunlit suburban setting, mid-action shot, warm afternoon light, nostalgic style, ultra detailed 4K, shallow depth of field focused on players",
        #     provider="stable_diffusion",
        #     size="1024x1024",
        #     aspect_ratio="9:16",
        #     is_url=False,
        #     quality="standard",
        #     download_dir=download_dir
        # ))
        # print(image_path)
        # return

        a=2
        if a==3:
            video_path = downloaded_video_path
        else:
            # Fallback to local video if stock footage fetch fails
            script_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(script_dir)
            assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
            download_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "downloads")

            video_path = os.path.join(assets_dir, "qq.mp4")

            # Test both thumbnail extraction and video clipping
            # thumb_result = asyncio.run(test_thumbnail_extraction(video_path, download_dir))
            # print(f"Thumbnail extraction result: {thumb_result}")

            # clip_result = asyncio.run(test_video_clip(video_path, 1.0, 3.0, download_dir))
            # print(f"Video clipping result: {clip_result}")

            # return
        # Test thumbnail extraction

        # Initialize components with temp_dir
        temp_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "temp")
        os.makedirs(temp_dir, exist_ok=True)

        # Initialize components with temp directory
        video_proc = VideoProcessor(video_path,temp_dir=temp_dir)
        timeline = Timeline()
        timeline.set_fps(video_proc.fps)
        audio_manager = AudioManager(temp_dir=temp_dir)

        layer = timeline.add_layer("Zoom Layer")

        v_path = os.path.join(assets_dir, 'aw.mp4')
        i_path = os.path.join(assets_dir, 'q.jpg')
        iw_path = os.path.join(assets_dir, 'aw.jpg')
        iww_path = os.path.join(assets_dir, 'qq.jpg')

        # Calculate total video duration in seconds
        total_duration = video_proc.duration
        #
        #

        # timeline.add_effect(0, effect, start_time=0.0, duration=5)

        # brand_effect = BrandKitEffect(
        #     logo_path=os.path.join(assets_dir, "i.png"),
        #     start_time=0.0,
        #     duration=5,  # 0.0 means show for entire video
        #     position=Position.TOP_LEFT,
        #     height_percent=15.0,
        #     padding=20,
        #     opacity=0.8
        # )

        # Add to timeline - use total video duration
        # timeline.add_effect(0, color_effect, start_time=0.0, duration=5)

        # dolly_effect = DollyZoomEffect(
        #     start_time=0.0,
        #     duration=0.3,
        #     zoom_in=True,  # Start zoomed in and zoom out
        #     intensity=1.5,  # More dramatic effect
        #     focus_center=True  # Keep center in focus
        # )
        #
        # timeline.add_effect(0, dolly_effect, start_time=0.0, duration=1.5)

        # effect = FullScreenEffect(v_path, start_time=2, duration=3.1,
        #                             is_video=True,  pan_amplitude=0,
        #                                                   zoom_factor=1,
        #                                                   zoom_speed=0.1
        #                           )
        # effect = TransitionFactory.apply_transition(
        #     effect=effect,
        #     transition_type='wipe',
        #     params={
        #         'style':WipeStyle.CLOCK,
        #         'duration': 0.5,
        #
        #     }
        # )
        # timeline.add_effect(0, effect,
        #                     start_time=2,
        #                     duration=3.1)

        # effect = FullScreenEffect(iww_path, start_time=5, duration=3,
        #                           is_video=False, pan_amplitude=0,
        #                           zoom_factor=1,
        #                           zoom_speed=0.008
        #                           )
        # effect = TransitionFactory.apply_transition(
        #     effect=effect,
        #     transition_type='wipe',
        #     params={
        #         'style': WipeStyle.CLOCK,
        #         'duration': 0.5,
        #
        #     }
        # )
        # timeline.add_effect(0, effect,
        #                     start_time=5,
        #                     duration=3)
        # timeline.add_effect(0, effect, start_time=2.0, duration=5)

        # effect.init_transition(PageTurnTransition(
        #     direction=TransitionDirection.TOP,
        #     duration=0.8,
        #     curve_amplitude=0.4,  # Controls how much the page curls (0.1 to 1.0)
        #     shadow_intensity=0.6  # Controls shadow darkness (0.0 to 1.0)
        # ))

        # effect.init_transition(PixelDissolveTransition(
        #     duration=0.8,
        #     block_size=16,  # Size of dissolve blocks (1-32)
        #     randomize=True,  # Random or sequential pattern
        #     reverse=False  # Reverse the pattern direction
        # ))

        # effect.init_transition(LightLeakTransition(
        #     direction=TransitionDirection.RIGHT,
        #     duration=0.8,
        #     color=(255, 200, 100),  # Warm orange color
        #     intensity=0.8,  # Strength of the effect (0.1 to 1.0)
        #     blur_amount=150,  # Amount of blur/glow (50 to 200)
        #     glow_size=0.3  # Size of the glow effect (0.1 to 0.5)
        # ))

        # effect.init_transition(RippleTransition(
        #     duration=0.8,
        #     frequency=20.0,  # Number of ripples (10-30)
        #     amplitude=0.05,  # Ripple strength (0.01-0.1)
        #     wave_count=1,  # Number of concurrent waves (1-4)
        #     spread_speed=1.5  # How fast ripples spread (0.5-2.0)
        # ))

        # effect.init_transition(WipeTransition(
        #     duration=0.8,
        #     style=WipeStyle.CLOCK,
        #     blur_edge=True,
        #     blur_amount=5.0,
        #     reverse=False  # False = clockwise, True = counter-clockwise
        # ))
        # effect.init_transition(ZoomTransition(
        #     duration=0.8,
        #     style=ZoomStyle.IN,  # IN, OUT, or CROSS
        #     max_zoom=1.5,  # Maximum zoom factor (1.1 to 3.0)
        #     blur_amount=3.0,  # Blur intensity (0.0 to 5.0)
        #     ease_function="cubic"  # "cubic", "quartic", or "linear"
        # ))
        # effect.init_transition(GlitchTransition(
        #     duration=0.8,
        #     style=GlitchStyle.RGB_SHIFT,  # RGB_SHIFT, DIGITAL, or ANALOG
        #     intensity=0.8,  # Effect strength (0.1 to 1.0)
        #     frequency=0.9,  # How often glitches occur (0.1 to 1.0)
        #     seed=42  # Optional: fixed seed for reproducible glitches
        # ))

        # effect.init_transition(SplitRevealTransition(
        #     direction=TransitionDirection.RIGHT,
        #     duration=0.8,
        #     style=SplitStyle.VERTICAL,  # HORIZONTAL, VERTICAL, GRID, DIAGONAL, or CROSS
        #     splits=2,  # Number of splits (2-12)
        #     gap_size=2,  # Gap between splits in pixels (0-20)
        #     offset_delay=0.1,  # Delay between split animations (0.0-0.3)
        #     ease=True  # Use easing for smoother animation
        # ))

        # effect = PlainEffect(start_time=0.0, duration=5.0)
        #
        # effect = TransitionFactory.apply_transition(
        #     effect=effect,
        #     transition_type='light_leak',
        #     params={
        #          'duration':0.3
        #     }
        # )
        # timeline.add_effect(0, effect, start_time=0.0, duration=5.0)


        # effect.init_transition(WipeTransition(
        #     direction=TransitionDirection.TOP,  # or TOP for vertical curtains
        #     duration=0.8,
        #     style=WipeStyle.CURTAIN,
        #     blur_edge=True,
        #     blur_amount=5.0,
        #     reverse=True,  # False = open curtains, True = close curtains
        #     curtain_curve=0  # Amount of curve in the curtain edges (0.0 to 0.5)
        # ))

        # effect.init_transition(DollyZoomTransition(
        #     duration=0.2,
        #     mode=DollyMode.RESET,  # PUSH_IN, PULL_OUT, or OPPOSING
        #     intensity=2.0,  # Zoom intensity (1.1 to 2.0)
        #     focus_center=True,  # Keep center in focus
        #     blur_amount=0.0  # Motion blur amount (0.0 to 5.0)
        # ))

        # effect = TransitionFactory.apply_transition(
        #                     effect=effect,
        #                     transition_type='dolly_zoom',
        #                     params={
        #                         'duration': 0.8,
        #                         'mode': DollyMode.RESET
        #                     }
        #                 )
        #
        # timeline.add_effect(0, effect,
        #                   start_time=0.0,
        #                   duration=5.0)


        # # Add split screen effect
        # effect = SplitScreenEffect(
        #     second_media_path=i_path,  # Path to your second video
        #     start_time=8.0,
        #     is_video=False,
        #     duration=5.0,
        #     gap_size=10,  # 10 pixel gap between videos
        #     gap_color=(0, 0, 0),  # White gap
        #     padding=20,  # 20 pixels padding on all sides
        #     corner_radius=15,
        #     pan_amplitude=5,
        #     zoom_speed=0.0012,
        #     zoom_factor=1,
        #     inverse = True  # second video will be on top
        # )
        # effect = TransitionFactory.apply_transition(
        #     effect=effect,
        #     transition_type='wipe',
        #     params={
        #         'style': WipeStyle.CLOCK,
        #         'duration': 0.5,
        #
        #     }
        # )
        # timeline.add_effect(0, effect, start_time=8.0, duration=5.0)
        #
        effect = SplitScreenEffect(
            second_media_path=v_path,  # Path to your second video
            start_time=1.0,
            is_video=True,
            duration=5.0,
            gap_size=10,  # 10 pixel gap between videos
            gap_color=(0, 0, 0),  # White gap
            padding=20,  # 20 pixels padding on all sides
            corner_radius=15,
            pan_amplitude=5,
            zoom_speed=0.02,
            zoom_factor=1,
            inverse=True  # second video will be on top
        )
        effect = TransitionFactory.apply_transition(
            effect=effect,
            transition_type='wipe',
            params={
                'style': WipeStyle.CLOCK,
                'duration': 0.5,

            }
        )
        timeline.add_effect(0, effect, start_time=1.0, duration=5.0)

        # # # Example 1: Square frame effect with single video
        # square_effect1 = SquareFrameEffect(
        #     start_time=2.0,
        #     duration=5.0,
        #     padding_percent=5,
        #     is_video=False,
        #     media_path=i_path,
        #     corner_radius=5,
        #     pan_amplitude=5,
        #     zoom_factor=1.0,
        #     zoom_speed=0.01,
        #     background_opacity=0.3,
        #     height_percent=70  # This will make the frame 60% of the screen height
        # )
        # square_effect1 = TransitionFactory.apply_transition(
        #     effect=square_effect1,
        #     transition_type='wipe',
        #     params={
        #         'style': WipeStyle.CLOCK,
        #         'duration': 0.5,
        #
        #     }
        # )
        # timeline.add_effect(0, square_effect1, start_time=2.0, duration=5.0)
        #
        # square_effect2 = SquareFrameEffect(
        #     start_time=8.0,
        #     duration=5.0,
        #     padding_percent=5,
        #     is_video=False,
        #     media_path=i_path,
        #     corner_radius=5,
        #     pan_amplitude=5,
        #     zoom_factor=1.0,
        #     zoom_speed=0.01,
        #     background_opacity=0.3,
        #     height_percent=70  # This will make the frame 60% of the screen height
        # )
        # square_effect2 = TransitionFactory.apply_transition(
        #     effect=square_effect2,
        #     transition_type='wipe',
        #     params={
        #         'style': WipeStyle.CLOCK,
        #         'duration': 0.5,
        #
        #     }
        # )
        # timeline.add_effect(0, square_effect2, start_time=8.0, duration=5.0)

        # Example 2: Square frame effect with picture-in-picture
        # square_effect2 = SquareFrameEffect(
        #     start_time=4.0,
        #     duration=4.0,
        #     padding_percent=5,
        #     background_opacity=0.3,
        #     media_path=v_path,
        #     is_video=True,
        #     height_percent=70
        # )
        # timeline.add_effect(0, square_effect2, start_time=4.0, duration=4.0)



        # downloaded_video_path = asyncio.run(test_assets())
        #
        # # Create animated overlay
        # animated_overlay = AnimatedImageOverlay(downloaded_video_path)
        # animated_overlay.parameters.update({
        #     'start_time': 2.0,
        #     'duration': 5.0,
        #     'zoom_range': 0.15,
        #     'zoom_speed': 1.0
        # })



        #
        # icon_path = asyncio.run(icon_manager.get_icon(
        #     query="joke",
        #     filepath=os.path.join(assets_dir, "jo23232232323ke_icon.png")
        # ))
        #
        # # icon_path = asyncio.run(icon_manager.get_icon("joke"))
        #
        # layer = timeline.add_layer("Zoom Layer")
        # image_path = os.path.join(assets_dir, 'y.png')

        # image_effect = ImageOverlay(image_path, x=100, y=100)
        # timeline.add_effect(0, image_effect, start_time=1.0, duration=5.0)  # Show overlay from 1s to 3s

        # Only add slide effect if we have an icon
        # if icon_path and os.path.exists(icon_path):
        #     slide_effect = SlideUpOverlay(icon_path)
        #     slide_effect.parameters['start_time'] = 2.0      # Start at 2 seconds
        #     slide_effect.parameters['duration'] = 5.0        # Show for 5 seconds
        #     slide_effect.parameters['animation_duration'] = 0.1  # Faster 0.3 second animation
        #     slide_effect.parameters['width_percentage'] = 0.45  # 45% of screen width
        #
        #     timeline.add_effect(0, slide_effect, start_time=2.0, duration=5.0)

        # photo_effect = ImageOverlay(
        #     image_path=os.path.join(assets_dir, 'p.jpeg'),
        #     start_time=2,
        #     duration=5
        # )
        # parameters = {}
        #
        # timeline.add_effect(0, photo_effect,
        #                     start_time=2,
        #                     duration=5,
        #                     parameters=parameters)

        # Analyze audio for jumps
        # logger.info("Starting audio analysis...")
        # jumps = audio_manager.analyze_audio_file(
        #     video_path,
        #     threshold=0.5,  # Adjust threshold to control sensitivity
        #     min_distance=1.0  # Minimum 1 second between jumps
        # )

        # logger.info(f"Found {len(jumps)} significant audio changes")

        # # Create zoom effects at each jump point
        # layer = timeline.add_layer("Audio Jump Zooms")

        # for i, (jump_time, magnitude) in enumerate(jumps, 1):
        #     # Normalize magnitude to use as zoom intensity (between 1.2 and 2.0)
        #     zoom_intensity = 1.2 + min(0.8, magnitude)

        #     # Create zoom effect
        #     zoom_effect = ZoomEffect(max_zoom=zoom_intensity)

        #     # Add effect starting at the jump time, lasting 1 second
        #     timeline.add_effect(0, zoom_effect,
        #                       start_time=jump_time,
        #                       duration=1.0,
        #                       parameters={
        #                           'max_zoom': zoom_intensity,
        #                           'start_frame': int(jump_time * video_proc.fps),
        #                           'end_frame': int((jump_time + 1.0) * video_proc.fps)
        #                       })
        #     logger.info(f"Adding zoom effect {i}/{len(jumps)} at {jump_time:.2f}s with intensity {zoom_intensity:.2f}")

        # layer = timeline.add_layer("Zoom Layer")
        # #
        # # # Create and add zoom effect
        # #
        # zoom_effect = ZoomEffect(max_zoom=1.5)
        # timeline.add_effect(0, zoom_effect, start_time=2.0, duration=2.0, parameters={
        #     'max_zoom': 1.5,
        #     'start_frame': int(1.0 * 30),  # convert time to frames
        #     'end_frame': int(3.0 * 30)  # convert time to frames
        # })
        #
        # shake_effect = ScreenShakeEffect(intensity=10)
        # timeline.add_effect(0, shake_effect, start_time=1.0, duration=0.5)

        # upscale_effect = UpscaleEffect()
        # timeline.add_effect(0, upscale_effect, start_time=1.0, duration=5.0)

        # Or with custom settings
        # upscale_effect = UpscaleEffect(scale_factor=1.5)
        # timeline.add_effect(0, upscale_effect, start_time=0.0, duration=3.0, parameters={
        #     'interpolation': cv2.INTER_CUBIC
        # })
        # Add video effects
        # layer = timeline.add_layer("m ain")
        # image_effect = ImageOverlay("overlay.png", x=100, y=100)
        # timeline.add_effect(0, image_effect, start_time=1.0, duration=2.0)  # Show overlay from 1s to 3s
        #
        # audio_manager.extract_audio_from_video(str(video_path))

        # # Add additional audio tracks
        # audio_manager.add_audio("background_music.mp3", start_time=0)
        # audio_manager.add_audio(os.path.join(assets_dir, "w.wav"), start_time=2.5, duration=1.0,   volume=0.5,
        #             loop=True)
        #
        # # Mix audio
        # audio_manager.mix_audio(video_duration=video_proc.duration)  # Use duration in seconds

        # Add animated image overlay

        # Output settings
        output_settings = {
            'codec': 'libx264',
            'audio_codec': 'aac',
            'bitrate': '10000k',
            'crf': 17,  # Lower value = higher quality (17-28 is good range)
            'preset': 'slow',
            'audio_bitrate': '320k'
        }

        # Process video with AudioManager
        video_proc.process_video(
            output_path="final_output.mp4",
            timeline=timeline,
            audio_manager=audio_manager,  # Pass the AudioManager instance
            output_settings=output_settings,
            preview=False,
        )
    except Exception as e:
        print(f"Unexpected error: {e}")
        return

if __name__ == "__main__":
    main()
