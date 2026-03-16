"""Gymnasium environment wrapping PyBoy for Pokemon Yellow."""

from __future__ import annotations

from pathlib import Path

import gymnasium as gym
import numpy as np
from gymnasium import spaces
from pyboy import PyBoy

from yellow_player_rl import ram_map
from yellow_player_rl.actions import ACTION_MAP, NUM_ACTIONS
from yellow_player_rl.rewards import RewardCalculator

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ROM = PROJECT_ROOT / "pYellow.gbc"
DEFAULT_STATE = PROJECT_ROOT / "states" / "initial_state.state"


class PokemonYellowEnv(gym.Env):
    metadata = {"render_modes": ["human", "rgb_array"], "render_fps": 60}

    def __init__(
        self,
        rom_path: str | Path = DEFAULT_ROM,
        state_path: str | Path = DEFAULT_STATE,
        render_mode: str | None = None,
        frame_skip: int = 24,
        max_steps: int = 40960,
    ):
        super().__init__()
        self.rom_path = Path(rom_path)
        self.state_path = Path(state_path)
        self.render_mode = render_mode
        self.frame_skip = frame_skip
        self.max_steps = max_steps

        # Action space: 8 discrete buttons
        self.action_space = spaces.Discrete(NUM_ACTIONS)

        # Observation space: dict of RAM-derived values
        self.observation_space = spaces.Dict({
            "map_id": spaces.Box(0, 255, shape=(), dtype=np.uint8),
            "player_y": spaces.Box(0, 255, shape=(), dtype=np.uint8),
            "player_x": spaces.Box(0, 255, shape=(), dtype=np.uint8),
            "party_count": spaces.Box(0, 6, shape=(), dtype=np.uint8),
            "party_hp": spaces.Box(0, 999, shape=(6,), dtype=np.int16),
            "party_max_hp": spaces.Box(0, 999, shape=(6,), dtype=np.int16),
            "party_levels": spaces.Box(0, 100, shape=(6,), dtype=np.uint8),
            "badges": spaces.Box(0, 255, shape=(), dtype=np.uint8),
            "money": spaces.Box(0, 999999, shape=(), dtype=np.int32),
            "pokedex_count": spaces.Box(0, 152, shape=(), dtype=np.uint8),
            "event_flag_count": spaces.Box(0, 2560, shape=(), dtype=np.int16),
        })

        # Init PyBoy
        window = "SDL2" if render_mode == "human" else "null"
        self.pyboy = PyBoy(str(self.rom_path), window=window, cgb=True)

        self.reward_calc = RewardCalculator()
        self.step_count = 0

    def _get_obs(self) -> dict:
        map_id, y, x = ram_map.read_position(self.pyboy)
        party_hp_data = ram_map.read_party_hp(self.pyboy)
        party_levels = ram_map.read_party_levels(self.pyboy)
        party_count = ram_map.read_party_count(self.pyboy)

        # Pad to 6 slots
        hp = np.zeros(6, dtype=np.int16)
        max_hp = np.zeros(6, dtype=np.int16)
        levels = np.zeros(6, dtype=np.uint8)
        for i, (h, m) in enumerate(party_hp_data):
            hp[i] = h
            max_hp[i] = m
        for i, lv in enumerate(party_levels):
            levels[i] = lv

        return {
            "map_id": np.uint8(map_id),
            "player_y": np.uint8(y),
            "player_x": np.uint8(x),
            "party_count": np.uint8(party_count),
            "party_hp": hp,
            "party_max_hp": max_hp,
            "party_levels": levels,
            "badges": np.uint8(ram_map.read_badges_raw(self.pyboy)),
            "money": np.int32(ram_map.read_money_bcd(self.pyboy)),
            "pokedex_count": np.uint8(ram_map.read_pokedex_count(self.pyboy)),
            "event_flag_count": np.int16(ram_map.read_event_flag_count(self.pyboy)),
        }

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)

        if not self.state_path.exists():
            raise FileNotFoundError(
                f"Save state not found: {self.state_path}\n"
                "Run scripts/create_initial_state.py to create it."
            )

        with open(self.state_path, "rb") as f:
            self.pyboy.load_state(f)

        self.step_count = 0
        self.reward_calc.reset()
        self.reward_calc.initialize(self.pyboy)

        obs = self._get_obs()
        return obs, {}

    def step(self, action: int):
        press, release = ACTION_MAP[action]

        # Press button
        self.pyboy.send_input(press)
        # Tick for frame_skip frames
        for _ in range(self.frame_skip):
            self.pyboy.tick(count=1, render=self.render_mode == "human")
        # Release button
        self.pyboy.send_input(release)

        self.step_count += 1
        obs = self._get_obs()
        reward = self.reward_calc.compute_reward(self.pyboy)
        terminated = False
        truncated = self.step_count >= self.max_steps

        return obs, reward, terminated, truncated, {}

    def render(self):
        if self.render_mode == "rgb_array":
            return np.array(self.pyboy.screen.ndarray)
        # "human" mode is handled by SDL2 window
        return None

    def close(self):
        self.pyboy.stop()
