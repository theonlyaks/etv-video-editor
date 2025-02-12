# PageTurnTransition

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
