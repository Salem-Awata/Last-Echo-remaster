"""Run in a fresh interpreter against the checkout selected by the gate."""
import json
import math
import os
from pathlib import Path
import random
import sys
import time

sys.path.insert(0, os.getcwd())


class Failures:
    def __init__(self):
        self.items = []

    def pytest_runtest_logreport(self, report):
        if report.failed:
            name = report.nodeid
            if report.when != "call":
                name += f"[{report.when}]"
            ctx = getattr(report, "context", None)
            if ctx is not None:
                name += "[" + ",".join(f"{k}={v}" for k, v in sorted(ctx.kwargs.items())) + "]"
            self.items.append(name)


def tests(output):
    import pytest
    failures = Failures()
    result = pytest.main(["-q", "--color=no", "-p", "no:cacheprovider"], plugins=[failures])
    Path(output).write_text(json.dumps(failures.items), encoding="utf8")
    return int(result)


def benchmark():
    import last_echo_game as game
    game.init_display(42)
    if bool(game.steel) != (os.environ["LAST_ECHO_ART"] == "steel"):
        raise RuntimeError("Benchmark renderer mismatch")
    timings = []
    for wave in (2, 5):
        random.seed(42)
        g = game.Game(42, wave)
        rm = game.RenderMap(g.generator, 42)
        cam = game.play_camera()
        cam.set_zoom(1)
        p = g.player
        for tick in range(270):
            if tick % 10 == 0:
                if not sys.stdin.readline():
                    return
                timings.clear()
            start = time.perf_counter_ns()
            if g.enemies:
                e = min(g.enemies, key=lambda e: math.hypot(e.x-p.x, e.y-p.y))
                aim = e.x, e.y
            else:
                aim = p.x + 1, p.y
            g.update(1/60, (0, 0), True, aim, tick == 70)
            cam.center_on(p.x, p.y)
            game.draw_playfield(g, rm, cam, 1/60, None, False, True, False, tick/60)
            game.present()
            if tick >= 30:
                timings.append(time.perf_counter_ns() - start)
            if tick % 10 == 9:
                print(json.dumps(timings), flush=True)
    game.pygame.quit()


if __name__ == "__main__":
    if sys.argv[1] == "tests":
        raise SystemExit(tests(sys.argv[2]))
    if sys.argv[1] == "benchmark":
        benchmark()
    elif sys.argv[1] == "generate":
        import generate
        generate.OUT = Path(sys.argv[2])
        generate.main()
