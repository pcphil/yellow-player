# yellow-player-rl

Gymnasium environment for training RL agents to play Pokemon Yellow, powered by the PyBoy Game Boy emulator.

## Setup

Requires Python 3.10+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Place your `pYellow.gbc` ROM in the project root (gitignored).

## Quick Start

### 1. Create a save state

Play through the intro manually, then close the window to save:

```bash
uv run python scripts/create_initial_state.py
```

### 2. Verify RAM addresses

Confirm the RAM map reads sensible values from your save state:

```bash
uv run python scripts/verify_ram.py --state states/initial_state.state
```

### 3. Smoke test (random agent)

```bash
uv run python scripts/test_random.py --steps 200
```

### 4. Manual play (keyboard)

```bash
uv pip install pygame
uv run python scripts/test_keyboard.py
```

Controls: Arrow keys to move, Z = A, X = B, Enter = Start, Backspace = Select, Q = Quit.

## Environment

`PokemonYellowEnv` is a standard Gymnasium env with:

- **Action space:** `Discrete(8)` — A, B, Start, Select, Up, Down, Left, Right
- **Observation space:** `Dict` of RAM-derived values (map ID, player position, party HP/levels, badges, money, pokedex count, event flags)
- **Rewards:** Delta-based — exploration (+1/tile), badges (+50), level-ups (+5), pokedex (+10), event flags (+2), HP loss (-0.1)
- **Reset:** Loads a save state past the intro sequence

```python
from yellow_player_rl import PokemonYellowEnv

env = PokemonYellowEnv()
obs, info = env.reset()

for _ in range(1000):
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        obs, info = env.reset()

env.close()
```

## Project Structure

```
pyproject.toml              # Dependencies and build config
pYellow.gbc                 # ROM (gitignored)
states/
  initial_state.state       # Save state past the intro
yellow_player_rl/
  env.py                    # Gymnasium environment
  ram_map.py                # RAM address constants + readers
  actions.py                # Action-to-button mapping
  rewards.py                # Reward computation
scripts/
  create_initial_state.py   # Manual play to create save state
  verify_ram.py             # Validate RAM addresses
  test_random.py            # Random agent smoke test
  test_keyboard.py          # Manual keyboard play
```
