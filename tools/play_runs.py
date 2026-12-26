"""Run from the root with python -m tools.play_runs [--target WAVE].

A legacy-mode bot. It stops on death, after clearing the target wave, or after
18000 frames. Use tools.difficulty_sim for the Steel levels.
"""
import argparse
import math
import last_echo_game as g
from tools.qa_runner import direction


def play(seed, target=15):
    game = g.Game(seed)
    p = game.player
    for frame in range(18000):
        if game.state == "gameover" or game.wave == target and game.state == "shop":
            break
        if game.state == "shop":
            game.buy_shop_option(0)
            if p.health < 70:
                game.repair()
            wave = game.wave+1
            game.next_wave_generator = g.MapGenerator(g.make_generator_config(wave)).generate(
                g.next_wave_seed(seed,wave))
            game.leave_shop()
        move, aim, attack = (0,0), (p.x,p.y), False
        if game.enemies:
            e = min(game.enemies,key=lambda e: math.hypot(e.x-p.x,e.y-p.y))
            aim = e.x,e.y
            if math.dist(aim,(p.x,p.y)) < 1:
                attack = frame%13 == 0
            else:
                start = round(p.x),round(p.y)
                goal = round(e.x),round(e.y)
                path = g.astar_path(game.grid,start,goal) or []
                x,y = path[1] if len(path)>1 else aim
                move = direction(x-p.x,y-p.y)
        game.update(1/60,move,attack,aim)
    outcome = game.state if game.state != "shop" else "target cleared"
    print(seed,outcome,game.wave,game.score,p.health,round(frame/60,1),game.last_hit if game.state=="gameover" else "no death",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=15)
    for seed in (42,12345,7):
        play(seed, parser.parse_args().target)
