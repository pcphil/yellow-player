"""Manual play with keyboard input and reward display.

Requires: pygame (install with `uv pip install pygame`)

Usage:
    uv run python scripts/test_keyboard.py

Controls:
    Arrow keys: Move
    Z: A button
    X: B button
    Enter: Start
    Backspace: Select
    Q: Quit
"""

import sys
from pathlib import Path

import numpy as np

try:
    import pygame
except ImportError:
    print("pygame is required: uv pip install pygame")
    sys.exit(1)

from yellow_player_rl.env import PokemonYellowEnv
from yellow_player_rl.actions import (
    ACTION_A, ACTION_B, ACTION_START, ACTION_SELECT,
    ACTION_UP, ACTION_DOWN, ACTION_LEFT, ACTION_RIGHT,
    ACTION_NAMES,
)

# Keyboard mapping
KEY_MAP = {
    pygame.K_z: ACTION_A,
    pygame.K_x: ACTION_B,
    pygame.K_RETURN: ACTION_START,
    pygame.K_BACKSPACE: ACTION_SELECT,
    pygame.K_UP: ACTION_UP,
    pygame.K_DOWN: ACTION_DOWN,
    pygame.K_LEFT: ACTION_LEFT,
    pygame.K_RIGHT: ACTION_RIGHT,
}

SCALE = 3
GB_WIDTH = 160
GB_HEIGHT = 144


def main():
    pygame.init()
    screen = pygame.display.set_mode((GB_WIDTH * SCALE, GB_HEIGHT * SCALE))
    pygame.display.set_caption("Pokemon Yellow - Manual Play")
    clock = pygame.time.Clock()

    env = PokemonYellowEnv(render_mode="rgb_array")
    obs, info = env.reset()

    total_reward = 0.0
    step_count = 0
    running = True

    print("Playing! Use arrow keys to move, Z=A, X=B, Enter=Start, Backspace=Select, Q=Quit")

    while running:
        action = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                elif event.key in KEY_MAP:
                    action = KEY_MAP[event.key]

        if action is not None:
            obs, reward, terminated, truncated, info = env.step(action)
            total_reward += reward
            step_count += 1

            if reward != 0:
                print(f"Step {step_count} | {ACTION_NAMES[action]} | reward={reward:+.1f} | total={total_reward:.1f}")

            if terminated or truncated:
                print("Episode ended!")
                break

        # Render
        frame = env.render()
        if frame is not None:
            # PyBoy returns (H, W, 4) RGBA, pygame wants (W, H, 3) RGB
            frame_rgb = frame[:, :, :3]
            surface = pygame.surfarray.make_surface(np.transpose(frame_rgb, (1, 0, 2)))
            scaled = pygame.transform.scale(surface, (GB_WIDTH * SCALE, GB_HEIGHT * SCALE))
            screen.blit(scaled, (0, 0))
            pygame.display.flip()

        clock.tick(30)

    print(f"\nFinal stats: {step_count} steps, total reward={total_reward:.1f}")
    print(f"Unique tiles: {len(env.reward_calc.visited_coords)}")

    env.close()
    pygame.quit()


if __name__ == "__main__":
    main()
