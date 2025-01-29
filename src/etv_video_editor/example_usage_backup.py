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
import logging
import asyncio

PEXELS_API_KEY = "bxlmmXqonVXEyyS3xXQnOkz0PFhquLSztmVZTbUDIIpo6rsfUO8jV9z6"  # Replace with your API key
OPENAI_API_KEY = "<YOUR_OPENAI_API_KEY>"
async def get_stock_footage(query: str):
    # Initialize footage system
    footage_manager = FootageManager()
    
    # Add Pexels provider (replace with your API key)
    pexels_provider = PexelsProvider(api_key="bxlmmXqonVXEyyS3xXQnOkz0PFhquLSztmVZTbUDIIpo6rsfUO8jV9z6")
    footage_manager.add_provider("pexels", pexels_provider)
    
    # Get a random video from top 3 results
    video = await footage_manager.get_random_video(
        query=query,
        orientation="landscape",
        size="large",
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
        orientation="landscape",
        size="large",
        top_k=3
    )
    
    if photo:
        return photo.url
    return None

async def generate_ai_image(prompt: str):
    # Initialize generator manager
    gen_manager = GeneratorManager()
    
    # Add DALL-E generator
    dalle_gen = DalleGenerator(api_key=OPENAI_API_KEY)
    gen_manager.add_generator("dalle", dalle_gen)
    
    # Generate image
    images = await gen_manager.generate(
        prompt=prompt,
        provider="dalle",
        size="1024x1024",
        quality="standard"
    )
    
    if images:
        return images[0].url
    return None

async def test_assets():
    # Test video footage
    # video_url = await get_stock_footage("man playing golf")
    # print(f"Stock video URL: {video_url}")
    # if video_url:
    #     video_path = await download_asset(video_url)
    #     print(f"Downloaded video to: {video_path}")

    # # Test photo
    # photo_url = await get_stock_photo("paris")
    # print(f"Stock photo URL: {photo_url}")
    # if photo_url:
    #     photo_path = await download_asset(photo_url)
    #     print(f"Downloaded photo to: {photo_path}")

    # Test AI image generation
    ai_image_url = await generate_ai_image("Generate promotional attractive easy to understand photo for this feature of our video editing saas product. propmt No more choppy edits—our AI seamlessly blends scenes with smooth transitions, ensuring a polished, professional flow that keeps your audience watching. Bacground should be plain white")
    print(f"Generated AI image URL: {ai_image_url}")
    if ai_image_url:
        ai_image_path = await download_asset(ai_image_url)
        print(f"Downloaded AI image to: {ai_image_path}")

    return video_path if video_url else None

def main():
    try:
        # Test both video and photo functionality
        downloaded_video_path = asyncio.run(test_assets())
        a=2
        if downloaded_video_path:
            video_path = downloaded_video_path
        else:
            # Fallback to local video if stock footage fetch fails
            script_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(script_dir)
            assets_dir = os.path.join(project_root, "assets")
            video_path = os.path.join(assets_dir, "sd.mp4")
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)

        # Initialize components
        video_proc = VideoProcessor(video_path)
        timeline = Timeline()
        timeline.set_fps(video_proc.fps)
        audio_manager = AudioManager()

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
        # # Add additional audio tracks
        # audio_manager.add_audio("background_music.mp3", start_time=0)
        # audio_manager.add_audio(os.path.join(assets_dir, "w.wav"), start_time=2.5, duration=1.0)
        #
        # # Mix audio
        # audio_manager.mix_audio(video_duration=video_proc.duration)  # Use duration in seconds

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
