from typing import Dict, Any, Union, AnyStr, Optional
from pathlib import Path
import importlib.util
import os
import logging

class MoviePySubtitleProcessor:
    def __init__(self):
        self.cases = {}
        self._load_cases()
        if not self.cases:
            print(f"Current directory: {os.getcwd()}")
            print(f"Module location: {__file__}")
            print(f"Cases directory: {Path(__file__).parent / 'cases'}")
            print(f"Directory contents: {list((Path(__file__).parent / 'cases').glob('*.py'))}")

    def _load_cases(self):
        """Load all case modules from the cases directory"""
        try:
            # Get absolute path to cases directory
            module_dir = Path(__file__).resolve().parent
            cases_dir = module_dir / "cases"
            
            print(f"Loading cases from: {cases_dir}")
            
            # Make sure cases directory exists in package
            if not cases_dir.exists():
                cases_dir.mkdir(parents=True, exist_ok=True)
                print(f"Created cases directory at: {cases_dir}")
            
            # Load each .py file in the cases directory
            for file in cases_dir.glob("*.py"):
                if file.stem.startswith("_"):
                    continue
                    
                try:
                    # Use the same approach as effects loading
                    module_name = f"etv_video_editor.core.moviepy_subtitle.cases.{file.stem}"
                    spec = importlib.util.find_spec(module_name)
                    if spec:
                        module = importlib.import_module(module_name)
                        if hasattr(module, "SubtitleCase"):
                            self.cases[file.stem] = module.SubtitleCase
                            print(f"Loaded case: {file.stem}")
                except Exception as e:
                    print(f"Error loading {file.stem}: {str(e)}")

        except Exception as e:
            print(f"Error in _load_cases: {str(e)}")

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
