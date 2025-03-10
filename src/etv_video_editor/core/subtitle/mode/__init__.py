from .base import BaseMode
from .single import SingleWordMode
from .multi import MultiWordMode
from .multihighlight import MultiHighlightMode
from .activehighlight import ActiveHighlightMode  # Renamed import
from .progressive import MultiProgressiveMode

# Registry of available modes
MODES = {
    'single': SingleWordMode,
    'multi': MultiWordMode,
    'multihighlight': MultiHighlightMode,
    'activehighlight': ActiveHighlightMode,  # Renamed mode key
    'progressive': MultiProgressiveMode
}

__all__ = [
    'BaseMode',
    'SingleWordMode',
    'MultiWordMode',
    'MultiHighlightMode',
    'ActiveHighlightMode',  # Updated export
    'MODES'
]
