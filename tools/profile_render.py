"""Measure offscreen render-loop times without the 60 FPS wait."""
import argparse
import asyncio
import os
import statistics
import sys
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import last_echo_game as game


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=int, default=200)
    args = parser.parse_args()
    sys.argv = ["last_echo_game.py", "--seed", "42", "--wave", "15"]
    init = game.init_display

    class FixedClock:
        def tick(self, fps):
            return 16

    def init_fixed(seed):
        init(seed)
        game.clock = FixedClock()

    game.init_display = init_fixed
    flip = pygame.display.flip
    times = []
    previous = None

    def measure():
        nonlocal previous
        flip()
        now = time.perf_counter()
        if previous is not None:
            times.append((now - previous) * 1000)
        previous = now
        if len(times) >= args.frames:
            pygame.event.post(pygame.event.Event(pygame.QUIT))

    pygame.display.flip = measure
    asyncio.run(game.main())
    measured = times[20:]
    print(f"Offscreen frames {len(measured)}, mean {statistics.mean(measured):.2f} ms, "
          f"worst {max(measured):.2f} ms")
    print("Fixed timestep, no input, display wait disabled.")
    

if __name__ == "__main__":
    main()
