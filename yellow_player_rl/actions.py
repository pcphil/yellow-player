"""Action index to PyBoy WindowEvent mapping."""

from pyboy.utils import WindowEvent

# 8 discrete actions
ACTION_A = 0
ACTION_B = 1
ACTION_START = 2
ACTION_SELECT = 3
ACTION_UP = 4
ACTION_DOWN = 5
ACTION_LEFT = 6
ACTION_RIGHT = 7

NUM_ACTIONS = 8

# (press_event, release_event) pairs
ACTION_MAP = [
    (WindowEvent.PRESS_BUTTON_A, WindowEvent.RELEASE_BUTTON_A),
    (WindowEvent.PRESS_BUTTON_B, WindowEvent.RELEASE_BUTTON_B),
    (WindowEvent.PRESS_BUTTON_START, WindowEvent.RELEASE_BUTTON_START),
    (WindowEvent.PRESS_BUTTON_SELECT, WindowEvent.RELEASE_BUTTON_SELECT),
    (WindowEvent.PRESS_ARROW_UP, WindowEvent.RELEASE_ARROW_UP),
    (WindowEvent.PRESS_ARROW_DOWN, WindowEvent.RELEASE_ARROW_DOWN),
    (WindowEvent.PRESS_ARROW_LEFT, WindowEvent.RELEASE_ARROW_LEFT),
    (WindowEvent.PRESS_ARROW_RIGHT, WindowEvent.RELEASE_ARROW_RIGHT),
]

ACTION_NAMES = ["A", "B", "Start", "Select", "Up", "Down", "Left", "Right"]
