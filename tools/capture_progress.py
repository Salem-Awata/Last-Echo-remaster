"""Capture a real startup frame using SDL's offscreen display.

The game is endless and no longer reaches a victory. --scene win stages the old
wave 15 victory screen on purpose, to compare with the captures in docs/progress.
"""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import argparse
import asyncio
from pathlib import Path
import sys
import pygame
import last_echo_game

last_echo_game.save = lambda data: None  # Captures never touch the local profile.

parser = argparse.ArgumentParser()
parser.add_argument("--seed", type=int, default=12345)
parser.add_argument("--wave", type=int, default=5)
parser.add_argument("--output", required=True)
parser.add_argument("--scene", choices=("game", "shop", "title", "pause", "win"), default="game")
args = parser.parse_args()
sys.argv = ["last_echo_game.py", "--seed", str(args.seed)]
if args.scene != "title":
    sys.argv.extend(["--wave", str(15 if args.scene == "win" else args.wave)])
original_flip = pygame.display.flip
frames = 0


def capture_frame():
    global frames
    original_flip()
    frames += 1
    # Wait until the loading screen has finished and the game is visible.
    if args.scene == "pause" and frames == 20:
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    if frames == 120:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(pygame.display.get_surface(), args.output)
        pygame.event.post(pygame.event.Event(pygame.QUIT))


if args.scene == "shop":
    original_load = last_echo_game.load_game_with_intro

    async def load_shop(*args, **kwargs):
        game = await original_load(*args, **kwargs)
        game.enemies.clear()
        game.check_wave(1 / 60)
        game.check_wave(4)
        return game

    last_echo_game.load_game_with_intro = load_shop

if args.scene == "win":
    original_load = last_echo_game.load_game_with_intro

    async def load_win(*args, **kwargs):
        game = await original_load(*args, **kwargs)
        game.enemies.clear()
        game.check_wave(1 / 60)
        game.state = "won"  # Historical screen: no live rule sets this any more.
        return game

    last_echo_game.load_game_with_intro = load_win

pygame.display.flip = capture_frame
asyncio.run(last_echo_game.main())
print("Saved", args.output)
