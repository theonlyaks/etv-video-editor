import os
import logging
from etv_video_editor.core.video_processor import VideoProcessor
from etv_video_editor.core.timeline import Timeline
from etv_video_editor.core.audio.audio_manager import AudioManager
from etv_video_editor.core.effects.video_clip_effect import VideoClipEffect
from etv_video_editor.core.effects.photo_overlay_effect import PhotoOverlayEffect
from etv_video_editor.core.effects.screen_shake_effect import ScreenShakeEffect

def process_video_recipe(recipe_json, video_path, assets_dir):
    try:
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
    recipe = {
        "layers": [
            {
                "name": "background",
                "visible": True,
                "opacity": 1.0
            },
            {
                "name": "overlays",
                "visible": True,
                "opacity": 1
            }
        ],
        "extract_original_audio": True,
        "audio_effects": [
            {
                "file": "w.wav",
                "start_time": 2.5,
                "duration": 1.0
            }
        ],
        "visual_effects": [
            {
                "type": "photo_overlay",
                "file": "p.jpeg",
                "start_time": 4.0,
                "duration": 3.0,
                "opacity": 1.0,
                "layer": "overlays"
            },
            {
                "type": "screen_shake",
                "start_time": 4.0,
                "duration": 3.0,
                "intensity": 10,
                "layer": "overlays"
            }
        ],
        "output_path": "final_output.mp4"
    }

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    assets_dir = os.path.join(project_root, "assets")
    video_path = os.path.join(assets_dir, "sd.mp4")

    process_video_recipe(recipe, video_path, assets_dir)


if __name__ == "__main__":
    main()