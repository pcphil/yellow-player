"""Verify RAM addresses against a running Pokemon Yellow ROM.

Usage:
    uv run python scripts/verify_ram.py [--state states/initial_state.state]

Without --state, boots the ROM fresh and ticks 1000 frames.
With --state, loads the save state for immediate inspection.
"""

import argparse
from pathlib import Path

from pyboy import PyBoy

from yellow_player_rl import ram_map

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ROM_PATH = PROJECT_ROOT / "pYellow.gbc"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", type=str, default=None, help="Path to save state")
    args = parser.parse_args()

    pyboy = PyBoy(str(ROM_PATH), window="null", cgb=True)

    if args.state:
        state_path = Path(args.state)
        if not state_path.is_absolute():
            state_path = PROJECT_ROOT / state_path
        with open(state_path, "rb") as f:
            pyboy.load_state(f)
        print(f"Loaded state: {state_path}")
    else:
        print("No state provided, booting ROM fresh and ticking 1000 frames...")
        for _ in range(1000):
            pyboy.tick(count=1, render=False)

    print("\n=== RAM Address Verification ===\n")

    map_id, y, x = ram_map.read_position(pyboy)
    print(f"Position: map={map_id}, y={y}, x={x}")

    party_count = ram_map.read_party_count(pyboy)
    print(f"Party count: {party_count}")

    party_hp = ram_map.read_party_hp(pyboy)
    print(f"Party HP: {party_hp}")

    levels = ram_map.read_party_levels(pyboy)
    print(f"Party levels: {levels}")

    badges = ram_map.read_badges(pyboy)
    badges_raw = ram_map.read_badges_raw(pyboy)
    print(f"Badges: {badges} (raw=0x{badges_raw:02X})")

    money = ram_map.read_money_bcd(pyboy)
    print(f"Money: {money}")

    pokedex = ram_map.read_pokedex_count(pyboy)
    print(f"Pokedex owned: {pokedex}")

    event_flags = ram_map.read_event_flag_count(pyboy)
    print(f"Event flags set: {event_flags}")

    # Walk test: tick a few frames with movement and see if position changes
    if not args.state:
        print("\n--- Walking test (pressing Down for 60 frames) ---")
        from pyboy.utils import WindowEvent
        old_y = y
        pyboy.send_input(WindowEvent.PRESS_ARROW_DOWN)
        for _ in range(60):
            pyboy.tick(count=1, render=False)
        pyboy.send_input(WindowEvent.RELEASE_ARROW_DOWN)
        _, new_y, _ = ram_map.read_position(pyboy)
        print(f"Y changed: {old_y} -> {new_y} (delta={new_y - old_y})")

    pyboy.stop()
    print("\nDone.")


if __name__ == "__main__":
    main()
