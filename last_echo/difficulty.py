"""Difficulty levels. Steel mode only; Normal keeps the baseline balance."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Difficulty:
    key: str
    enemy_damage: float = 1.0
    enemy_health: float = 1.0
    warning_time: float = 1.0      # Never below 1: warnings stay readable.
    attack_group: int = 0          # Added to steel_attack_group().
    counter_picks: int = 1         # Enemies chosen against the player's habits.
    start_cores: int = 0
    max_cores: int = 1
    repairs_per_shop: int | None = None

    @property
    def label(self):
        return self.key.upper()


DIFFICULTIES = {level.key: level for level in (
    Difficulty("easy", enemy_damage=.80, warning_time=1.15, attack_group=-1,
               start_cores=1, max_cores=2),
    Difficulty("normal"),
    Difficulty("hard", enemy_damage=1.10, attack_group=1, counter_picks=2,
               repairs_per_shop=2),
    Difficulty("hardcore", enemy_damage=1.20, enemy_health=1.10, attack_group=1,
               counter_picks=3, max_cores=0, repairs_per_shop=1),
)}
DEFAULT_DIFFICULTY = "normal"

# Echo Core: the only revive in Steel mode.
CORE_PROTECTION_SECONDS = 1.2


def difficulty(key):
    """Return a level; unknown or damaged saved values fall back to Normal."""
    return DIFFICULTIES.get(key if isinstance(key, str) else None,
                            DIFFICULTIES[DEFAULT_DIFFICULTY])


def cycle(key, step=1):
    keys = list(DIFFICULTIES)
    return keys[(keys.index(difficulty(key).key) + step) % len(keys)]
