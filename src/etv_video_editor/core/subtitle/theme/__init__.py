from .base import BaseTheme
from .default import SubtitleTheme
from .background import BackgroundTheme

# Registry of available themes
THEMES = {
    'default': SubtitleTheme,
    'background': BackgroundTheme
}

__all__ = ['BaseTheme', 'SubtitleTheme', 'BackgroundTheme', 'THEMES']
