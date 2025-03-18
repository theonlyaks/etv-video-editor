from .one_word import SubtitleCase as OneWordCase
from .word_group import SubtitleCase as WordGroupCase
from .word_group_segment import SubtitleCase as WordGroupSegmentCase
from .highlight_group import SubtitleCase as HighlightGroupCase
from .group_progressive_active import SubtitleCase as GroupProgressiveActiveCase
from .group_progressive_fade import SubtitleCase as GroupProgressiveFadeCase
from .group_with_background import SubtitleCase as GroupWithBackgroundCase
from .simple_overlay import SubtitleCase as SimpleOverlayCase

# Map case names to their classes
AVAILABLE_CASES = {
    'one_word': OneWordCase,
    'word_group': WordGroupCase,
    'word_group_segment': WordGroupSegmentCase,
    'highlight_group': HighlightGroupCase,
    'group_progressive_active': GroupProgressiveActiveCase,
    'group_progressive_fade': GroupProgressiveFadeCase,
    'group_with_background': GroupWithBackgroundCase,
    'simple_overlay': SimpleOverlayCase
}

__all__ = [
    'AVAILABLE_CASES',
    'OneWordCase',
    'WordGroupCase',
    'WordGroupSegmentCase',
    'HighlightGroupCase',
    'GroupProgressiveActiveCase',
    'GroupProgressiveFadeCase',
    'GroupWithBackgroundCase',
    'SimpleOverlayCase'
]
