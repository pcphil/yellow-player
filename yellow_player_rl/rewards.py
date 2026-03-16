"""Delta-based reward computation for Pokemon Yellow."""

from __future__ import annotations

from yellow_player_rl import ram_map


class RewardCalculator:
    """Tracks game state deltas and computes rewards."""

    # Reward weights
    EXPLORATION_REWARD = 1.0
    BADGE_REWARD = 50.0
    LEVEL_REWARD = 5.0
    POKEDEX_REWARD = 10.0
    EVENT_FLAG_REWARD = 2.0
    HP_LOSS_PENALTY = -0.1

    def __init__(self):
        self.reset()

    def reset(self):
        self.visited_coords: set[tuple[int, int, int]] = set()
        self.prev_badges = 0
        self.prev_total_level = 0
        self.prev_pokedex_count = 0
        self.prev_event_flag_count = 0
        self.prev_total_hp = 0

    def initialize(self, pyboy):
        """Capture initial state after env reset."""
        pos = ram_map.read_position(pyboy)
        self.visited_coords.add(pos)

        self.prev_badges = ram_map.read_badges(pyboy)
        self.prev_total_level = sum(ram_map.read_party_levels(pyboy))
        self.prev_pokedex_count = ram_map.read_pokedex_count(pyboy)
        self.prev_event_flag_count = ram_map.read_event_flag_count(pyboy)
        self.prev_total_hp = sum(hp for hp, _ in ram_map.read_party_hp(pyboy))

    def compute_reward(self, pyboy) -> float:
        """Compute reward based on state deltas. Call once per step."""
        reward = 0.0

        # Exploration
        pos = ram_map.read_position(pyboy)
        if pos not in self.visited_coords:
            reward += self.EXPLORATION_REWARD
            self.visited_coords.add(pos)

        # Badges
        badges = ram_map.read_badges(pyboy)
        if badges > self.prev_badges:
            reward += (badges - self.prev_badges) * self.BADGE_REWARD
        self.prev_badges = badges

        # Levels
        total_level = sum(ram_map.read_party_levels(pyboy))
        if total_level > self.prev_total_level:
            reward += (total_level - self.prev_total_level) * self.LEVEL_REWARD
        self.prev_total_level = total_level

        # Pokedex
        pokedex_count = ram_map.read_pokedex_count(pyboy)
        if pokedex_count > self.prev_pokedex_count:
            reward += (pokedex_count - self.prev_pokedex_count) * self.POKEDEX_REWARD
        self.prev_pokedex_count = pokedex_count

        # Event flags
        event_flag_count = ram_map.read_event_flag_count(pyboy)
        if event_flag_count > self.prev_event_flag_count:
            reward += (event_flag_count - self.prev_event_flag_count) * self.EVENT_FLAG_REWARD
        self.prev_event_flag_count = event_flag_count

        # HP loss penalty
        total_hp = sum(hp for hp, _ in ram_map.read_party_hp(pyboy))
        if total_hp < self.prev_total_hp:
            reward += (total_hp - self.prev_total_hp) * abs(self.HP_LOSS_PENALTY)
        self.prev_total_hp = total_hp

        return reward
