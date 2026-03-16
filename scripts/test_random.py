"""Smoke test: step the environment with random actions.

Usage:
    uv run python scripts/test_random.py [--steps 100] [--render]
"""

import argparse

from yellow_player_rl.env import PokemonYellowEnv
from yellow_player_rl.actions import ACTION_NAMES


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--render", action="store_true", help="Use SDL2 rendering")
    args = parser.parse_args()

    render_mode = "human" if args.render else None
    env = PokemonYellowEnv(render_mode=render_mode)
    obs, info = env.reset()

    print("Initial observation:")
    for k, v in obs.items():
        print(f"  {k}: {v}")
    print()

    total_reward = 0.0
    for step in range(args.steps):
        action = env.action_space.sample()
        obs, reward, terminated, truncated, info = env.step(action)
        total_reward += reward

        if reward != 0 or step % 20 == 0:
            pos = f"map={obs['map_id']}, y={obs['player_y']}, x={obs['player_x']}"
            print(f"Step {step:4d} | {ACTION_NAMES[action]:>6s} | {pos} | reward={reward:+.1f} | total={total_reward:.1f}")

        if terminated or truncated:
            print(f"Episode ended at step {step} (terminated={terminated}, truncated={truncated})")
            break

    print(f"\nTotal reward over {args.steps} steps: {total_reward:.1f}")
    print(f"Unique tiles visited: {len(env.reward_calc.visited_coords)}")
    env.close()


if __name__ == "__main__":
    main()
