"""Review recipes. Add a task here before running gate.py. No gameplay imports."""
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Scene:
    name: str
    wave: int = 1
    seed: int = 42
    ticks: int = 10
    attack: bool = False
    dash: bool = False
    angle: float = 0  # world degrees
    setup: Callable | None = None  # (game module, game, camera) after centering


@dataclass(frozen=True)
class Task:
    scenes: tuple[Scene, ...]
    sheets: tuple[str, ...] = ()  # manifest keys, including optional and reserved sheets
    base: str | None = None  # optional pre-task commit for a multi-commit task


def open_shop(module, game, camera):
    game.state = "shop"
    game.shop_options = module.shop_choices(game.seed, game.wave)


def coin(module, game, camera):
    game.rewards.drop(game.player.x + 2, game.player.y)


def architect(module, game, camera):
    boss = next(e for e in game.enemies if e.kind == "architect")
    camera.center_on(boss.x, boss.y)


def traps(module, game, camera):
    camera.center_on(*sorted(game.traps)[0])
    game.player.clock = game.started + 0.68 * 3  # Wave 2 warning


# Frozen cases for the independent, default-camera flag-off comparison.
REFERENCE = (
    Scene("idle", ticks=40),
    Scene("swing", attack=True),
    Scene("dash", ticks=4, dash=True),
    Scene("shop", setup=open_shop),
    Scene("warning", wave=2, setup=traps),
    Scene("boss", wave=5),
)

TASKS = {
    # Existing clips exercise the review pipeline without adding any art.
    "T00": Task(REFERENCE + (Scene("coin", setup=coin), Scene("architect", wave=5, setup=architect)),
                ("player/service_unit_run", "enemies/fork_scout_windup",
                 "weapons/cut_1", "loot/salvage_coin"),
                base="e8d50ccc46abaebbefdac7961bcb247b62239053"),
}
