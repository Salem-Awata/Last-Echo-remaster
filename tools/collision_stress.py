"""Push against generated obstacle edges and verify movement stays clear."""
import argparse
import random

from last_echo.collision import can_stand, slide_move
from last_echo_game import make_generator_config
from last_echo.mapgen import MapGenerator


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=25)
    parser.add_argument("--steps", type=int, default=1200)
    args = parser.parse_args()
    checks = 0
    for seed in range(args.seeds):
        gen = MapGenerator(make_generator_config(5)).generate(seed)
        grid = gen.grid
        edges = []
        for y in range(grid.height):
            for x in range(grid.width):
                flag = grid.flag_at(x, y)
                if flag and flag.blocks_move:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        sx, sy = x + dx, y + dy
                        if can_stand(grid, sx, sy, 0.26):
                            edges.append((sx, sy, -dx, -dy))
        if not edges:
            raise AssertionError(f"No test edges for seed {seed}")
        rng = random.Random(seed)
        for _ in range(args.steps):
            x, y, dx, dy = rng.choice(edges)
            for _ in range(12):
                x, y = slide_move(grid, x, y, dx * 0.1, dy * 0.1, 0.26)
                if not can_stand(grid, x, y, 0.26):
                    raise AssertionError(f"Overlap at seed {seed}, {x}, {y}")
                checks += 1
    print(f"Collision checks {checks} across {args.seeds} seeds")


if __name__ == "__main__":
    main()
