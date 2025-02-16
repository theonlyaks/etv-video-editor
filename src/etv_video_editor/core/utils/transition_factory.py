from etv_video_editor.core.effects.transitions import (
    PageTurnTransition, PixelDissolveTransition, LightLeakTransition,
    RippleTransition, WipeTransition, ZoomTransition, GlitchTransition,
    SplitRevealTransition, DollyZoomTransition, WipeStyle, ZoomStyle,
    GlitchStyle, SplitStyle, DollyMode, TransitionDirection
)
import random

class TransitionFactory:
    # Define available options for each enum type
    DIRECTIONS = [TransitionDirection.LEFT, TransitionDirection.RIGHT, 
                 TransitionDirection.TOP, TransitionDirection.BOTTOM]
    
    WIPE_STYLES = [WipeStyle.CLOCK, WipeStyle.LINEAR, WipeStyle.RADIAL, 
                   ]  # Added CURTAIN twice to increase its selection probability
    
    ZOOM_STYLES = [ZoomStyle.IN, ZoomStyle.OUT, ZoomStyle.CROSS]
    
    GLITCH_STYLES = [GlitchStyle.RGB_SHIFT, GlitchStyle.DIGITAL, 
                     GlitchStyle.ANALOG]
    
    SPLIT_STYLES = [SplitStyle.HORIZONTAL, SplitStyle.VERTICAL, 
                    SplitStyle.GRID, SplitStyle.DIAGONAL, SplitStyle.CROSS]
    
    DOLLY_MODES = [DollyMode.PUSH_IN, DollyMode.PULL_OUT, DollyMode.OPPOSING, 
                   DollyMode.RESET]
                   
    FLASH_PATTERNS = ['quick', 'pulse', 'stutter']  # Add this new constant

    # Add comfortable flash colors
    COMFORT_COLORS = [
        (255, 244, 224),  # Warm soft white
        (255, 236, 209),  # Peach light
        (242, 247, 255),  # Cool soft white
        (255, 241, 230),  # Rose gold
        (240, 255, 240),  # Mint hint
    ]

    @staticmethod
    def create_transition(transition_type: str, params: dict = None):
        """
        Create a transition based on type and parameters
        
        Args:
            transition_type: String identifier for the transition
            params: Dictionary of parameters for the transition
        """
        if params is None:
            params = {}

        # Default duration if not specified
        duration = params.get('duration', 0.8)
        
        transitions = {
            'page_turn': lambda: PageTurnTransition(
                direction=params.get('direction', random.choice(TransitionFactory.DIRECTIONS)),
                duration=duration,
                curve_amplitude=params.get('curve_amplitude', 0.4),
                shadow_intensity=params.get('shadow_intensity', 0.6)
            ),
            
            'pixel_dissolve': lambda: PixelDissolveTransition(
                duration=duration,
                block_size=params.get('block_size', 16),
                randomize=params.get('randomize', True),
                reverse=params.get('reverse', False)
            ),
            
            'light_leak': lambda: LightLeakTransition(
                direction=params.get('direction', random.choice(TransitionFactory.DIRECTIONS)),
                duration=duration,
                color=params.get('color', random.choice(TransitionFactory.COMFORT_COLORS)),  # Use comfort colors
                intensity=params.get('intensity', 0.85),  # Slightly reduced intensity for comfort
                flash_count=params.get('flash_count', 1),
                flash_pattern=params.get('flash_pattern', 'pulse')
            ),
            
            'ripple': lambda: RippleTransition(
                duration=duration,
                frequency=params.get('frequency', 20.0),
                amplitude=params.get('amplitude', 0.05),
                wave_count=params.get('wave_count', 1),
                spread_speed=params.get('spread_speed', 1.5)
            ),
            
            'wipe': lambda: WipeTransition(
                duration=duration,
                style=params.get('style', random.choice(TransitionFactory.WIPE_STYLES)),  # Now includes CURTAIN
                blur_edge=params.get('blur_edge', True),
                blur_amount=params.get('blur_amount', 5.0),
                reverse=params.get('reverse', False)
            ),
            
            'zoom': lambda: ZoomTransition(
                duration=duration,
                style=params.get('style', random.choice(TransitionFactory.ZOOM_STYLES)),
                max_zoom=params.get('max_zoom', 1.5),
                blur_amount=params.get('blur_amount', 3.0),
                ease_function=params.get('ease_function', 'cubic')
            ),
            
            'glitch': lambda: GlitchTransition(
                duration=duration,
                style=params.get('style', random.choice(TransitionFactory.GLITCH_STYLES)),
                intensity=params.get('intensity', 0.8),
                frequency=params.get('frequency', 0.9),
                seed=params.get('seed', 42)
            ),
            
            'split_reveal': lambda: SplitRevealTransition(
                direction=params.get('direction', random.choice(TransitionFactory.DIRECTIONS)),
                duration=duration,
                style=params.get('style', random.choice(TransitionFactory.SPLIT_STYLES)),
                splits=params.get('splits', 2),
                gap_size=params.get('gap_size', 2),
                offset_delay=params.get('offset_delay', 0.1),
                ease=params.get('ease', True)
            ),
            
            'dolly_zoom': lambda: DollyZoomTransition(
                duration=duration,
                mode=params.get('mode', random.choice(TransitionFactory.DOLLY_MODES)),
                intensity=params.get('intensity', 2.0),
                focus_center=params.get('focus_center', True),
                blur_amount=params.get('blur_amount', 0.0)
            ),
            
            'curtain': lambda: WipeTransition(
                direction=params.get('direction', random.choice(TransitionFactory.DIRECTIONS)),
                duration=duration,
                style=WipeStyle.CLOCK,  # Always CURTAIN for this specific transition type
                blur_edge=params.get('blur_edge', True),
                blur_amount=params.get('blur_amount', 5.0),
                reverse=params.get('reverse', False),
            )
        }
        
        if transition_type not in transitions:
            raise ValueError(f"Unknown transition type: {transition_type}")
            
        return transitions[transition_type]()

    @staticmethod
    def apply_transition(effect, transition_type: str, params: dict = None):
        """
        Apply a transition to an effect
        
        Args:
            effect: The effect to apply the transition to
            transition_type: String identifier for the transition
            params: Dictionary of parameters for the transition
        """
        transition = TransitionFactory.create_transition(transition_type, params)
        effect.init_transition(transition)
        return effect
