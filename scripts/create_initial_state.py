"""Launch Pokemon Yellow with SDL2 window and save state manually.

Play through the intro sequence, then press F1 to save state and exit.
The state is saved to states/initial_state.state.

Usage:
    uv run python scripts/create_initial_state.py
"""

from pathlib import Path

from pyboy import PyBoy
from pyboy.utils import WindowEvent

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ROM_PATH = PROJECT_ROOT / "pYellow.gbc"
STATE_DIR = PROJECT_ROOT / "states"
STATE_PATH = STATE_DIR / "initial_state.state"


def main():
    STATE_DIR.mkdir(exist_ok=True)

    print("Starting Pokemon Yellow...")
    print("Play through the intro sequence.")
    print("Press F1 to save state and exit.")
    print()

    pyboy = PyBoy(str(ROM_PATH), window="SDL2", cgb=True)

    running = True
    while running:
        pyboy.tick(count=1, render=True)

        # Check for F1 key to save state
        for event in pyboy.events:
            if hasattr(event, "event") and event.event == WindowEvent.STATE_SAVE:
                # PyBoy handles F1/F5 internally for state save/load
                pass

        # Check if window was closed
        if not pyboy.tick(count=0, render=False):
            running = False
            break

    # If we haven't saved yet, save now
    if not STATE_PATH.exists():
        print("Window closed without saving. Use the method below instead.")

    pyboy.stop()


def save_state_interactive():
    """Alternative: run with manual save trigger."""
    STATE_DIR.mkdir(exist_ok=True)

    print("Starting Pokemon Yellow...")
    print("Play through the intro. Close the window when ready to save.")
    print()

    pyboy = PyBoy(str(ROM_PATH), window="SDL2", cgb=True)

    try:
        while pyboy.tick(render=True):
            pass
    except KeyboardInterrupt:
        pass

    print(f"Saving state to {STATE_PATH}...")
    with open(STATE_PATH, "wb") as f:
        pyboy.save_state(f)

    pyboy.stop()
    print("State saved! You can now use the environment.")


if __name__ == "__main__":
    save_state_interactive()
