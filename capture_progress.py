"""Capture a real startup frame using SDL's offscreen display."""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import argparse
import asyncio
from pathlib import Path
import sys
import pygame
import last_echo_game

parser = argparse.ArgumentParser()
parser.add_argument("--seed", type=int, default=12345)
parser.add_argument("--wave", type=int, default=5)
parser.add_argument("--output", required=True)
args = parser.parse_args()
sys.argv = ["last_echo_game.py", "--seed", str(args.seed), "--wave", str(args.wave)]
original_flip = pygame.display.flip
frames = 0


def capture_frame():
    global frames
    original_flip()
    frames += 1
    # Wait until the loading screen has finished and the game is visible.
    if frames == 120:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(pygame.display.get_surface(), args.output)
        pygame.event.post(pygame.event.Event(pygame.QUIT))


pygame.display.flip = capture_frame
asyncio.run(last_echo_game.main())
print("Saved", args.output)
