[[App Table.base]]
- Reinforcement learning agent that learns to play Pokemon Yellow from scratch

## Quick Capture
- Use a Game Boy emulator with a Python API to run Pokemon Yellow
- RL agent observes the screen (or memory state) and outputs button presses
- Train with reward shaping to guide the agent through the game
- Could stream training runs or record highlight reels

## Problem
Playing Pokemon Yellow end-to-end requires long-horizon planning, menu navigation, combat strategy, and exploration — a hard benchmark for RL agents. Most game-playing RL work targets Atari; a full RPG is a much richer challenge.

## How It Works
- **Environment**: PyBoy emulator exposes Pokemon Yellow as a Gymnasium environment. Each step sends a button press and returns the next frame + game memory.
- **Observation space**: Raw screen pixels (160x144), or structured data read directly from RAM (party HP, badges, map coordinates, etc.), or both.
- **Action space**: 8 Game Boy buttons (A, B, Start, Select, D-pad).
- **Reward shaping**: Reward for new map tiles explored, badges earned, Pokemon caught/leveled, story progress flags. Penalize excessive wandering or getting stuck.
- **Training loop**: Run many parallel emulator instances, collect rollouts, update policy. Checkpoint regularly and log metrics.

## Tech Stack
- **Emulator**: PyBoy (Game Boy emulator with Python API)
- **RL framework**: Gymnasium for the env interface, stable-baselines3 or CleanRL for algorithms (PPO is a solid starting point)
- **Observation processing**: OpenCV for frame downscaling/grayscaling, or direct RAM reads via PyBoy memory hooks
- **Compute**: Multi-env vectorized training on GPU; could scale to cloud if needed
- **Logging**: Weights & Biases or TensorBoard for training curves and video captures

## Next Steps
- [ ] Set up PyBoy with a Pokemon Yellow ROM and verify manual play via Python
- [ ] Build a Gymnasium wrapper around the emulator
- [ ] Define the reward function (start simple: exploration + badge rewards)
- [ ] Train a baseline PPO agent and see how far it gets
- [ ] Iterate on observation space and reward shaping
- [ ] Record and review agent gameplay to find failure modes

## Open Questions
- Pixels vs RAM reads vs hybrid for observations? RAM is cleaner but less generalizable.
- How to handle the long time horizons between meaningful rewards (e.g., gym badges)?
- Curriculum learning — start in specific scenarios (e.g., first gym) before full game?
- How to deal with text-heavy menus and dialogue? Skip frames or learn to navigate?
- Single long episode or episodic resets at checkpoints?
