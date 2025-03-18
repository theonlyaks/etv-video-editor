from typing import Dict, Any, Union, AnyStr, Optional
from pathlib import Path
import importlib.util
import os
import logging

class MoviePySubtitleProcessor:
    def __init__(self):
        self.cases = {}
        self._load_cases()

    def _load_cases(self):
        """Load all case modules directly from filesystem"""
        try:
            cases_dir = Path(__file__).parent / "cases"
            if not cases_dir.exists():
                raise ValueError(f"Cases directory not found: {cases_dir}")

            for file in cases_dir.glob("*.py"):
                if file.stem.startswith("_"):
                    continue
                
                try:
                    # Load module directly from file path
                    spec = importlib.util.spec_from_file_location(file.stem, file)
                    if spec and spec.loader:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        if hasattr(module, "SubtitleCase"):
                            self.cases[file.stem] = module.SubtitleCase
                except Exception as e:
                    logging.error(f"Failed to load case {file.stem}: {e}")
            
            if not self.cases:
                raise ValueError("No subtitle cases were loaded!")

        except Exception as e:
            logging.error(f"Error loading cases: {e}")
            raise

    def process(self, 
                case_name: str,
                video_path: Union[Path, str, os.PathLike[AnyStr]],
                transcription: Dict[str, Any],  # Changed from str to Dict
                output_path: Union[Path, str, os.PathLike[AnyStr]],
                font_path: Optional[Union[Path, str, os.PathLike[AnyStr]]] = None,
                temp_dir: Optional[Union[Path, str, os.PathLike[AnyStr]]] = None,
                theme_options: Optional[Dict[str, Any]] = None,
                **kwargs) -> Path:
        """
        Process video with subtitles based on the specified case
        """
        if case_name not in self.cases:
            raise ValueError(f"Unknown case: {case_name} {self.cases}")

        # Set default theme options
        default_theme = {
            'font_size': 70,
            'color': 'white',
            'bg_color': 'black',
            'bg_opacity': 0.5,  # Add opacity for background
            'stroke_color': None,
            'stroke_width': None,
            'frontend_height': None,
            'y_position': 0,
            'group_size': 3,  # Default number of words per group
            'corner_radius': 10,  # Add corner radius option
            'highlight_color': '#ffff00',  # Yellow highlight by default
            'inactive_opacity': 0.3,  # Add opacity control for inactive words
            'active_scale': 1.2,  # Scale factor for active word font size
        }

        # Merge provided theme options with defaults
        theme_options = {**default_theme, **(theme_options or {})}

        # Convert paths to Path objects
        video_path = Path(video_path)
        output_path = Path(output_path)

        case_handler = self.cases[case_name](
            video_path=video_path,
            transcription=transcription,
            theme_options=theme_options,
            font_path=font_path,
            temp_dir=temp_dir,
            **kwargs
        )
        return case_handler.process(output_path)
