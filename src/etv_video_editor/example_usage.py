import asyncio
import os
from core.video_processor import VideoProcessor
from core.timeline import Timeline
from core.audio.audio_manager import AudioManager
from core.effects.video_clip_effect import VideoClipEffect
from core.effects.photo_overlay_effect import PhotoOverlayEffect
from core.effects.screen_shake_effect import ScreenShakeEffect
from core.effects.slide_up_overlay import SlideUpOverlay
from core.icons.manager import IconManager
from core.icons.providers.iconfinder import IconFinderProvider
from core.footage.manager import FootageManager
from core.footage.pexels import PexelsProvider
from core.photos.manager import PhotoManager
from core.photos.providers.pexels import PexelsPhotoProvider
from etv_video_editor.core.effects.animated_image_overlay import AnimatedImageOverlay
from etv_video_editor.core.effects.video_overlay_effect import VideoOverlayEffect
from etv_video_editor.core.photo_gen import GeneratorManager, DalleGenerator

PEXELS_API_KEY = "bxlmmXqonVXEyyS3xXQnOkz0PFhquLSztmVZTbUDIIpo6rsfUO8jV9z6"  # Replace with your API key

def process_video_recipe(recipe_json, video_path, assets_dir):
    try:
        icon_manager = IconManager()
        icon_manager.add_provider("iconfinder",
                                  IconFinderProvider(
                                      api_key="Mbp9h2KoxKaszkG1xFUMGq7qo52G0W817yEA9hCnbuqFiC5uWkHkJwvQA2yDIjpY"))


        photo_manager = PhotoManager()

        # Add Pexels photo provider
        pexels_provider = PexelsPhotoProvider(api_key=PEXELS_API_KEY)
        photo_manager.add_provider("pexels", pexels_provider)

        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
        video_path = os.path.join(assets_dir, "sd1.mp4")


        # Initialize components
        video_proc = VideoProcessor(video_path)
        timeline = Timeline()
        timeline.set_fps(video_proc.fps)
        audio_manager = AudioManager()

        # Create a mapping of layer names to indices for easier lookup
        layer_map = {}

        # Process layers
        layers = recipe_json.get("layers", [{"name": "main_layer"}])
        for i, layer_config in enumerate(layers):
            layer = timeline.add_layer(layer_config["name"])
            layer_map[layer_config["name"]] = i
            # Set layer properties if specified
            if "visible" in layer_config:
                layer.visible = layer_config["visible"]
            if "opacity" in layer_config:
                layer.opacity = layer_config["opacity"]

        # Extract original audio if needed
        if recipe_json.get("extract_original_audio", False):
            audio_manager.extract_audio_from_video(video_path)

        # Process audio additions if any
        if "audio_effects" in recipe_json:
            for audio in recipe_json["audio_effects"]:
                audio_manager.add_audio(
                    os.path.join(assets_dir, audio["file"]),
                    start_time=audio["start_time"],
                    duration=audio.get("duration", None)
                )

        # Process visual effects with layer support
        if "visual_effects" in recipe_json:
            for effect in recipe_json["visual_effects"]:
                # Get layer index from name, default to first layer if not specified
                layer_name = effect.get("layer", "main_layer")
                layer_index = layer_map.get(layer_name, 0)

                if effect["type"] == "video_clip":
                    clip_effect = VideoClipEffect(
                        video_path=os.path.join(assets_dir, effect["file"]),
                        start_time=effect["start_time"],
                        duration=effect["duration"]
                    )
                    timeline.add_effect(layer_index, clip_effect,
                                        start_time=effect["start_time"],
                                        duration=effect["duration"])

                elif effect["type"] == "photo_overlay":
                    photo_effect = PhotoOverlayEffect(
                        image_path=os.path.join(assets_dir, effect["file"]),
                        start_time=effect["start_time"],
                        duration=effect["duration"]
                    )
                    parameters = {}
                    if "opacity" in effect:
                        parameters['opacity'] = effect["opacity"]
                    timeline.add_effect(layer_index, photo_effect,
                                        start_time=effect["start_time"],
                                        duration=effect["duration"],
                                        parameters=parameters)
                elif effect["type"] == "SlideUpOverlay":

                    icon_path = asyncio.run(icon_manager.get_icon(
                        query=effect["keyword"],
                        filepath=os.path.join(assets_dir, f"{effect["keyword"]}.png")
                    ))

                    if icon_path:  # Add check for successful icon download
                        slide_effect = SlideUpOverlay(icon_path)
                        slide_effect.parameters.update({
                            'start_time': effect["start_time"],
                            'duration': effect["duration"],
                            'animation_duration': 0.1,
                            'width_percentage': 0.45
                        })
                        timeline.add_effect(layer_index, slide_effect,
                                            start_time=effect["start_time"],
                                            duration=effect["duration"])
                elif effect["type"] == "AnimatedImageOverlay":
                    try:
                        # Debug print
                        print(f"Attempting to get photo for keyword: {effect['keyword']}")
                        
                        # Ensure the provider is properly initialized before each use
                        photo_manager = PhotoManager()
                        pexels_provider = PexelsPhotoProvider(api_key=PEXELS_API_KEY)
                        photo_manager.add_provider("pexels", pexels_provider)
                        
                        # Get photo with explicit provider
                        photo_path = asyncio.run(photo_manager.get_photo(
                            query=effect["keyword"],
                            filepath=os.path.join(assets_dir, f"{effect['keyword']}.jpg"),
                            provider="pexels",
                            orientation="vertical",
                        ))
                        
                        print(f"Downloaded photo path: {photo_path}")

                        if photo_path and os.path.exists(photo_path):  # Verify file exists
                            animated_overlay = AnimatedImageOverlay(photo_path)
                            animated_overlay.parameters.update({
                                'start_time': effect["start_time"],
                                'duration': effect["duration"],
                                'zoom_range': 0.15,
                                'zoom_speed': 1.0
                            })
                            timeline.add_effect(layer_index, animated_overlay,
                                              start_time=effect["start_time"],
                                              duration=effect["duration"])
                        else:
                            print(f"Failed to get valid photo path for {effect['keyword']}")
                            
                    except Exception as e:
                        print(f"Error in AnimatedImageOverlay effect: {str(e)}")

                elif effect["type"] == "AnimatedGenerativeImageOverlay":
                    try:
                        # Debug print
                        print(f"Attempting to get photo for keyword: {effect['keyword']}")

                        # Ensure the provider is properly initialized before each use
                        OPENAI_API_KEY = "<YOUR_OPENAI_API_KEY>"

                        gen_manager = GeneratorManager()
                        dalle_gen = DalleGenerator(api_key=OPENAI_API_KEY)
                        gen_manager.add_generator("dalle", dalle_gen)

                        photo_path = asyncio.run(gen_manager.get_image(
                            prompt=effect["keyword"],
                            provider="dalle",
                            size="1024x1792",
                            quality="standard"
                        ))
                        print(f"Downloaded AI image to: {photo_path}")

                        if photo_path and os.path.exists(photo_path):  # Verify file exists
                            animated_overlay = AnimatedImageOverlay(photo_path)
                            animated_overlay.parameters.update({
                                'start_time': effect["start_time"],
                                'duration': effect["duration"],
                                'zoom_range': 0.15,
                                'zoom_speed': 1.0
                            })
                            timeline.add_effect(layer_index, animated_overlay,
                                                start_time=effect["start_time"],
                                                duration=effect["duration"])
                        else:
                            print(f"Failed to get valid photo path for {effect['keyword']}")

                    except Exception as e:
                        print(f"Error in AnimatedImageOverlay effect: {str(e)}")
                elif effect["type"] == "VideoOverlayEffect":
                    try:
                        # Debug print
                        print(f"Attempting to get photo for keyword: {effect['keyword']}")

                        # Ensure the provider is properly initialized before each use
                        footage_manager = FootageManager()

                        # Add Pexels provider (replace with your API key)
                        pexels_provider = PexelsProvider(
                            api_key="bxlmmXqonVXEyyS3xXQnOkz0PFhquLSztmVZTbUDIIpo6rsfUO8jV9z6")
                        footage_manager.add_provider("pexels", pexels_provider)

                        video_path = asyncio.run(footage_manager.get_video(
                            query=effect["keyword"],
                            orientation="portrait",
                            size="small"
                        ))
                        print(f"Downloaded photo path: {video_path}")

                        if video_path and os.path.exists(video_path):  # Verify file exists

                            video_overlay_effect = VideoOverlayEffect(video_path, start_time=effect["start_time"], duration=effect["duration"])


                            timeline.add_effect(layer_index, video_overlay_effect,
                                                start_time=effect["start_time"],
                                                duration=effect["duration"])
                        else:
                            print(f"Failed to get valid photo path for {effect['keyword']}")

                    except Exception as e:
                        print(f"Error in AnimatedImageOverlay effect: {str(e)}")

                elif effect["type"] == "screen_shake":
                    shake_effect = ScreenShakeEffect(
                        intensity=effect.get("intensity", 10)
                    )
                    timeline.add_effect(layer_index, shake_effect,
                                        start_time=effect["start_time"],
                                        duration=effect["duration"])

        # Output settings
        output_settings = {
            'codec': 'libx264',
            'audio_codec': 'aac',
            'bitrate': '10000k',
            'crf': 17,
            'preset': 'slow',
            'audio_bitrate': '320k'
        }

        # Process video
        video_proc.process_video(
            output_path=recipe_json.get("output_path", "final_output.mp4"),
            timeline=timeline,
            audio_manager=audio_manager,
            output_settings=output_settings,
            preview=False
        )

        # Cleanup
        audio_manager.cleanup()

    except Exception as e:
        print(f"Error processing video recipe: {e}")
        raise


def main():


    recipe =  {
  "layers": [
    {
      "name": "overlays",
      "visible": True,
      "opacity": 1
    }
  ],
  "extract_original_audio": True,
  "audio_effects": [

  ],
  "visual_effects": [
    {
      "type": "AnimatedGenImageOverlay",
      "file": "image.jpg",
      "start_time": 1,
      "duration": 5,
      "opacity": 1,
      "layer": "overlays",
      "keyword": "A dramatic digital illustration of an astronaut tumbling into a massive black hole, with Jupiter's distinctive red and orange bands visible in the background. The black hole's accretion disk glows with intense blue-white light, creating a stark contrast against the dark void of space. The astronaut's spacesuit reflects the light from both Jupiter and the black hole, while their body appears to be stretching and distorting as they approach the event horizon. Highly detailed, cinematic lighting, space photography style.",
      "intensity": 1
    }
  ],
  "output_path": "enhanced_video.mp4"
}

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets")
    video_path = os.path.join(assets_dir, "sd1.mp4")

    process_video_recipe(recipe, video_path, assets_dir)


if __name__ == "__main__":
    main()