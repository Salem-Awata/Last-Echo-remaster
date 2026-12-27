"""Can the player read enemy warnings in a crowd? Lab only: the game cannot reach this file.

    python -m tools.warning_lab                     # play it, E switches the raised edge
    python -m tools.warning_lab --blind             # hidden rounds, as today and raised
    python -m tools.warning_lab --measure           # same fight, edge and interior, frame time
    python -m tools.warning_lab --capture DIR       # two clips and pictures of one same fight

The rules, enemies and drawing are the live ones. Four things differ from play: the number of
enemies is held (a killed one comes back), the player cannot die, hits are counted, and the
raised edge can be switched on. That edge draws the pale outline of every warning once more,
after all bodies. "line" raises only that pale line, "band" also the red band under it. Floor
traps are pictures without this outline and stay as they are.
The limit of the real game stays 40. No profile or score is read or written.
"""
import argparse
from contextlib import contextmanager
import math
import os
from pathlib import Path
import random
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch

import pygame

import last_echo_game as lg
from tools import weapon_lab as lab

COUNTS = 40, 60, 80             # 40 is the limit of the real game.
SEEDS = 310, 311, 312
WAVE = 15                       # The kinds of this wave without its boss, repeated.
FROST, TICK = (204, 228, 232), (244, 255, 255)
GRAY_STEP = 32                  # A pixel must differ this much in gray to count as visible there.
EDGES = "today", "line", "band"
ALARM = 144, 45, 66           # The red band when the enemy has no color of its own.
FEET = 16                       # Pixels above the foot where the edge may cover the player.
HELP = """LEFT attack   RIGHT or SPACE dash   WASD move   E edge: today, line, band   1 2 3 enemies 40 60 80
P pause   N one frame   C clean   BACKSPACE reset   ESC quit"""


class CrowdFight(lg.Game):
    """A real fight whose crowd never shrinks and whose player never dies."""

    def __init__(self, count=40, seed=42):
        super().__init__(seed, WAVE)
        self.count, self.luck, self.hits, self.hit_by = count, random.Random(seed), 0, {}
        room = max(self.rooms, key=lambda r: r.w*r.h)
        p = self.player
        p.x, p.y = map(float, room.center)
        self.home = p.x, p.y
        kinds = [e.kind for e in self.enemies if e.kind != "architect"]
        # Every ninth is a sentry, the specialist that has to be found in the crowd.
        self.kinds = ["ranger" if i % 9 == 4 else kinds[i % len(kinds)] for i in range(count)]
        self.places = sorted(((x, y) for x in range(self.grid.width) for y in range(self.grid.height)
                              if self.walkable_at(x, y, .4) and self.on_screen(x, y)
                              and math.dist((x, y), self.home) > 1.5),
                             key=lambda c: math.dist(c, self.home))
        self.enemies = []
        for i, kind in enumerate(self.kinds):
            self.add(kind, self.places[i*len(self.places)//count])

    def on_screen(self, x, y):
        dx, dy = x-self.home[0], y-self.home[1]
        return abs(dx-dy)*lg.HALF_WIDTH < lg.SCREEN_WIDTH/2-20 and abs(dx+dy)*lg.HALF_HEIGHT < lg.SCREEN_HEIGHT/2-20

    def add(self, kind, place):
        enemy = self.make_enemy(*place, kind)
        enemy.spawn_timer = 0
        self.enemies.append(enemy)

    def check_wave(self, dt):
        """The wave never ends. Killed enemies return at one of the far places."""
        alive = [e.kind for e in self.enemies]
        while len(self.enemies) < self.count:
            missing = next((k for k in self.kinds if alive.count(k) < self.kinds.count(k)), "stalker")
            self.add(missing, self.luck.choice(self.places[len(self.places)//2:]))
            alive.append(missing)
        del self.enemies[self.count:]           # Helpers that a drone or a support unit called.

    def _lose_player_health(self, amount):
        self.hits += 1
        self.hit_by[self.last_hit] = self.hit_by.get(self.last_hit, 0)+1
        super()._lose_player_health(min(amount, self.player.health-1))
        self.player.health = self.player.max_health

    def state_line(self):
        """Everything the rules decided, for comparing two runs tick by tick."""
        p = self.player
        return (p.x, p.y, p.health, p.dash_time, p.attack_time, self.hits, self.rewards.coins,
                tuple((e.kind, e.x, e.y, e.health, getattr(e, "attack_phase", ""),
                       getattr(e, "phase_time", 0)) for e in self.enemies))


def script(game, tick):
    """Fixed input: walk in a circle, always attack the nearest, dash every three seconds."""
    p, angle = game.player, tick/60
    goal = game.home[0]+1.5*math.cos(angle), game.home[1]+1.5*math.sin(angle)
    dx, dy = goal[0]-p.x, goal[1]-p.y
    far = math.hypot(dx, dy) or 1
    near = min(game.enemies, key=lambda e: math.dist((e.x, e.y), (p.x, p.y)))
    game.update(1/60, (dx/far, dy/far), True, (near.x, near.y), tick % 180 == 0)


# ---- The raised edge. Drawing only. ----

def edge(dst, points):
    """The pale line and its marks, exactly where SteelArt.warning puts them."""
    pygame.draw.lines(dst, FROST, True, points, 1)
    for (u, v), (x, y) in zip(points, points[1:]+points[:1]):
        length = math.hypot(x-u, y-v)
        if length >= 12:
            for d in range(6, int(length), 12):
                t = d/length
                pygame.draw.rect(dst, TICK, (round(u+(x-u)*t), round(v+(y-v)*t), 2, 2))


def head_mask(player, cam):
    """The player's body above the knees, with its place on screen."""
    z = int(cam.zoom)
    key, index, row, _ = lg.steel.player_frame(player)
    pivot = lg.steel.entries[key]["pivot"]
    x, y = lg.actor_foot_anchor(player, cam)
    mask = lg.steel.sprite_mask(key, z, row, index).copy()
    knees = (pivot[1]-FEET)*z
    width, height = mask.get_size()
    mask.erase(pygame.mask.Mask((width, height-knees), fill=True), (0, knees))
    return mask, (round(x)-z*pivot[0], round(y)-z*pivot[1])


def raise_edges(shapes, player, cam, band):
    """Draw every edge again on the finished bodies, then put the player's upper body back."""
    mask, at = head_mask(player, cam)
    kept = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    kept.blit(lg.screen, (0, 0), (*at, *mask.get_size()))
    if band:                    # All bands first, so that none covers the line of another warning.
        for points, _, color in shapes:
            pygame.draw.lines(lg.screen, color or ALARM, True, points, 3)
    for points, _, _ in shapes:
        edge(lg.screen, points)
    lg.screen.blit(mask.to_surface(setsurface=kept, unsetcolor=(0, 0, 0, 0)), at)


@contextmanager
def warnings(style="today", hidden=False):
    """Collect every warning outline of a frame, and raise or hide them if asked.

    The edges go in after the last body and before the outlines of covered actors, which
    therefore stay on top. The list is emptied after each frame, also when drawing fails.
    """
    shapes, art = [], lg.steel
    warn, queue, item, field = art.warning, lg.build_render_queue, lg.draw_render_item, lg.draw_playfield

    def warning(dst, points, progress, color=None):
        shapes.append((points, progress, color))
        if not hidden:
            warn(dst, points, progress, color)

    def build_render_queue(render, game, *args):
        items = queue(render, game, *args)
        return items+[SimpleNamespace(kind="raised_edges", data=game.player, foot_anchor=(0, 0))] if style != "today" else items

    def draw_render_item(it, cam, animations=None):
        if it.kind != "raised_edges":
            return item(it, cam, animations)
        if shapes:
            raise_edges(shapes, it.data, cam, style == "band")

    def draw_playfield(*args, **kwargs):
        shapes.clear()
        try:
            field(*args, **kwargs)
            draw_playfield.shapes = list(shapes)
        finally:
            shapes.clear()
    draw_playfield.shapes = []
    with patch.object(art, "warning", warning), patch.object(lg, "build_render_queue", build_render_queue), \
            patch.object(lg, "draw_render_item", draw_render_item), patch.object(lg, "draw_playfield", draw_playfield):
        yield draw_playfield


def draw(game, render, cam, dt, clean=True):
    with patch.object(lg, "draw_hud", lambda *a: None):
        lg.draw_playfield(game, render, cam, dt, "preview" if clean else None, False, True, False, game.player.clock)


def play_fight(count, seed, ticks, style="today", every=0, look=None):
    """The scripted fight with drawing. look(tick, game, render, cam) runs on every n-th frame."""
    random.seed(seed)
    game = CrowdFight(count, seed)
    render, states = lab_map(game), []
    with warnings(style):
        for tick in range(ticks):
            script(game, tick)
            cam = lab.lab_camera(game)
            draw(game, render, cam, 1/60)
            states.append(game.state_line())
            if every and tick % every == 0:
                look(tick, game, render, cam)
    return states


def lab_map(game):
    return lab.lab_map(game, "cold")


# ---- Measuring ----

def pixels(surface):
    import numpy as np
    return pygame.surfarray.array3d(surface).astype(np.int32)


def gray(a):
    return (299*a[..., 0]+587*a[..., 1]+114*a[..., 2])//1000


def alone(shapes, one=None):
    """The warnings without any body, on a color that they never use."""
    surface = pygame.Surface(lg.screen.get_size())
    surface.fill((255, 0, 255))
    for shape in [one] if one else shapes:
        lg.steel.warning(surface, *shape)
    return pixels(surface)


def share(seen, region):
    return 100*int((seen & region).sum())/int(region.sum())


def compare(game, render, cam):
    """This same moment drawn without warnings, as today and with both raised edges."""
    views = {}
    for name, options in (("off", {"hidden": True}), *((s, {"style": s}) for s in EDGES)):
        with warnings(**options) as field:
            draw(game, render, cam, 0)
            views[name], shapes = pixels(lg.screen), field.shapes
    if not shapes:
        return None
    empty, every = alone([]), alone(shapes)
    painted = (every != empty).any(2)
    lines = pygame.Surface(lg.screen.get_size())
    lines.fill((255, 0, 255))
    for points, _, _ in shapes:
        edge(lines, points)
    lines = pixels(lines)
    rim = (lines != empty).any(2)
    # The dark red band under the pale line belongs to neither.
    fill = painted & ~rim
    head, at = head_mask(game.player, cam)
    guard = pygame.Surface(lg.screen.get_size())
    guard.fill((0, 0, 0))
    guard.blit(head.to_surface(setcolor=(255, 255, 255), unsetcolor=(0, 0, 0)), at)
    head = pixels(guard)[..., 0] > 0
    if not rim.any() or not fill.any():
        return None
    result = {"warnings": len(shapes), "head": int(((views["band"] != views["today"]).any(2) & head).sum())}
    lost = rim & ~((views["line"] != views["off"]).any(2) & (views["line"] == lines).all(2))
    pale = lost & ~head & (views["off"] == lines).all(2)
    result["lost"] = {"player": share(lost & head, rim), "pale": share(pale, rim), "effects": share(lost & ~head & ~pale, rim)}
    bodies = sentries(game, render, cam)
    result["sentry"] = share((views["band"] != views["today"]).any(2), bodies) if bodies.any() else 0
    for name in EDGES:
        changed = (views[name] != views["off"]).any(2)
        strong = abs(gray(views[name])-gray(views["off"])) >= GRAY_STEP
        line = changed & (views[name] == lines).all(2)
        inside = changed & (views[name] == every).all(2)
        result[name] = {"edge": share(line, rim), "edge_gray": share(line & strong, rim),
                        "fill": share(inside, fill), "fill_gray": share(inside & strong, fill)}
    return result


def sentries(game, render, cam):
    """Pixels of every sentry body, whether something covers it or not."""
    surface = pygame.Surface(lg.screen.get_size())
    z = int(cam.zoom)
    for enemy in game.active_enemies:
        pose = render.enemy_animations.pose_for(enemy) if enemy.kind == "ranger" else None
        if pose:
            key, index, row, _ = lg.steel.enemy_frame(pose, enemy)
            mask = lg.steel.sprite_mask(key, z, row, index)
            x, y = lg.actor_foot_anchor(enemy, cam)
            u, v = lg.steel.entries[key]["pivot"]
            mask.to_surface(surface, setcolor=(255, 255, 255), unsetcolor=None, dest=(round(x)-z*u, round(y)-z*v))
    return pixels(surface)[..., 0] > 0


def median(values):
    values = sorted(values)
    return (values[(len(values)-1)//2]+values[len(values)//2])/2


def visibility(count, seed, ticks):
    rows = []

    def look(tick, game, render, cam):
        row = compare(game, render, cam)
        if row:
            rows.append({"count": count, "seed": seed, "tick": tick, **row})
    play_fight(count, seed, ticks, every=10, look=look)
    return rows


def frame_times(count, frames, seed=42):
    """Work per frame, all versions in turn, so that they see the same load of the computer."""
    random.seed(seed)
    game = CrowdFight(count, seed)
    render, work, rules = lab_map(game), {style: [] for style in EDGES}, []
    for tick in range(frames+60):
        pygame.event.pump()
        start = time.perf_counter()
        script(game, tick)
        ruled = time.perf_counter()-start
        cam = lab.lab_camera(game)
        spent = {}
        for turn in range(len(EDGES)):
            style = EDGES[(tick+turn) % len(EDGES)]
            with warnings(style):
                start = time.perf_counter()
                draw(game, render, cam, 1/60 if len(spent) else 0)
                lg.present()
                spent[style] = ruled+time.perf_counter()-start
        if tick >= 60:
            rules.append(ruled*1000)
            for style, seconds in spent.items():
                work[style].append(seconds*1000)
    return {name: (median(times), sorted(times)[int(.95*(len(times)-1))]) for name, times in work.items()}


def report(counts, seeds, ticks, frames):
    lines = ["# Raised warning edge, measured", "",
             f"{ticks} scripted ticks per fight, every 10th looked at. Python {sys.version.split()[0]}, "
             f"pygame-ce {pygame.version.ver}, video {pygame.display.get_driver()}.",
             "Edge and interior: share of the warning's own pixels that reach the player, all warnings of a picture "
             "together. Gray also needs a clear step in brightness.", "",
             "| Enemies | Seed | Same fight | Pictures | Edge today | Edge as line | Edge as band | Line in gray, worst | "
             "Interior | Pictures under 80%: today, line, band | Player's head changed | Sentries covered by the band, worst |",
             "|---:|---:|---|---:|---|---|---|---:|---|---|---:|---:|"]
    everything = []

    def spread(rows, name, field):
        values = [r[name][field] for r in rows]
        return f"{sum(values)/len(values):.1f}%, worst {min(values):.1f}%"
    for count in counts:
        for seed in seeds:
            fight = play_fight(count, seed, ticks)
            same = all(play_fight(count, seed, ticks, style) == fight for style in EDGES[1:])
            rows = visibility(count, seed, ticks)
            everything += rows
            if not rows:
                lines.append(f"| {count} | {seed} | {'yes' if same else 'NO'} | 0 | no warning seen ||||||||")
                continue
            lines.append(
                f"| {count} | {seed} | {'yes' if same else 'NO'} | {len(rows)} | "
                f"{' | '.join(spread(rows, s, 'edge') for s in EDGES)} | {min(r['line']['edge_gray'] for r in rows):.1f}% | "
                f"{spread(rows, 'today', 'fill')} | {', '.join(str(sum(r[s]['edge'] < 80 for r in rows)) for s in EDGES)} | "
                f"{max(r['head'] for r in rows)} px | {max(r['sentry'] for r in rows):.1f}% |")
    if everything:
        lost = {k: sum(r["lost"][k] for r in everything)/len(everything) for k in ("player", "pale", "effects")}
        lines += ["", f"Of the raised line, {lost['player']:.1f}% is kept off the player's upper body, {lost['pale']:.1f}% falls on "
                  f"pixels that already have its color, and {lost['effects']:.1f}% lies under effects or later marks."]
    lines += ["", "Work per frame, median and where the slowest 5% begin.", "",
              "| Enemies | As today | Line | Band | Added at the slow end: line, band |", "|---:|---:|---:|---:|---:|"]
    for count in counts:
        t = frame_times(count, frames)
        lines.append(f"| {count} | {' | '.join(f'{t[s][0]:.1f} / {t[s][1]:.1f} ms' for s in EDGES)} | "
                     f"{', '.join(f'{t[s][1]-t[EDGES[0]][1]:+.2f} ms' for s in EDGES[1:])} |")
    return "\n".join(lines)+"\n", everything


def capture(folder, count, seed, ticks=360):
    """The same fight three times as a clip, and the picture where today's edge is covered most."""
    from PIL import Image
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)

    def picture():
        return Image.frombytes("RGB", lg.screen.get_size(), pygame.image.tobytes(lg.screen, "RGB"))
    worst = min(visibility(count, seed, ticks), key=lambda r: r["today"]["edge"], default=None)
    for name in EDGES:
        frames = []

        def look(tick, game, render, cam):
            if tick % 4 == 0:
                frames.append(picture().quantize(96, dither=0))
            if worst and tick == worst["tick"]:
                picture().save(folder/f"{name}_{count}_{seed}_tick{tick}.png")
        play_fight(count, seed, ticks, name, 1, look)
        frames[0].save(folder/f"{name}_{count}_{seed}.gif", save_all=True, append_images=frames[1:], duration=67, loop=0)
        print("Saved", folder/f"{name}_{count}_{seed}.gif")


# ---- Playing ----

class Blind:
    """Four short rounds, two of each version in a hidden order."""

    def __init__(self, seconds, style="band", luck=None):
        self.seconds, self.style = seconds, style
        self.order = [True, False, False, True]         # True is the raised edge.
        if (luck or random).random() < .5:
            self.order = [not r for r in self.order]
        self.rounds = []

    @property
    def done(self):
        return len(self.rounds) == len(self.order)

    @property
    def now(self):
        return self.style if self.order[len(self.rounds)] else "today"

    def finish(self, game):
        self.rounds.append((self.order[len(self.rounds)], game.hits, dict(game.hit_by)))

    def text(self, count):
        lines = ["# Blind warning test", "", f"{count} enemies, {self.seconds:g} seconds a round, one player.", "",
                 "| Round | Version | Times hit | By |", "|---:|---|---:|---|"]
        lines += [f"| {i} | {'raised '+self.style if raised else 'as today'} | {hits} | "
                  f"{', '.join(f'{k} {v}' for k, v in sorted(by.items())) or 'nothing'} |"
                  for i, (raised, hits, by) in enumerate(self.rounds, 1)]
        total = {r: sum(h for raised, h, _ in self.rounds if raised == r) for r in (True, False)}
        return "\n".join(lines+["", f"Hit {total[False]} times as today and {total[True]} times with the raised edge."])+"\n"


def play(args):
    lg.init_display(42)
    pygame.display.set_caption("Last Echo - warning lab (not the game)")
    count, style, clean, paused, frame, seed = args.count, args.edge, False, False, 0, args.seed
    blind = Blind(args.seconds, "band" if style == "today" else style) if args.blind else None
    running = True

    def reset():
        # Both versions of the blind test get the same fights.
        game = CrowdFight(count, seed+(len(blind.rounds)//2 if blind else 0))
        return game, lab_map(game)
    game, render = reset()
    while running and (args.frames is None or frame < args.frames):
        frame += 1
        dt = min(.05, lg.clock.tick(60)/1000)
        clicked = dash = step = fresh = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                clicked, dash = clicked or event.button == 1, dash or event.button == 3
            elif event.type == pygame.KEYDOWN:
                key = event.key
                if key == pygame.K_ESCAPE:
                    running = False
                elif key == pygame.K_SPACE:
                    dash = True
                elif key == pygame.K_p:
                    paused = not paused
                elif key == pygame.K_c:
                    clean = not clean
                elif blind:                     # Nothing else may give the version away.
                    continue
                elif key == pygame.K_e:
                    style = EDGES[(EDGES.index(style)+1) % len(EDGES)]
                elif key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    count, fresh = COUNTS[key-pygame.K_1], True
                elif key == pygame.K_BACKSPACE:
                    fresh = True
                elif key == pygame.K_n:
                    paused = step = True
        if blind and game.player.clock >= blind.seconds:
            blind.finish(game)
            if blind.done:
                break
            fresh = True
        if fresh:
            game, render = reset()
        if blind:
            style = blind.now
        keys = pygame.key.get_pressed()
        dx, dy = int(keys[pygame.K_d])-int(keys[pygame.K_a]), int(keys[pygame.K_s])-int(keys[pygame.K_w])
        length = math.hypot(dx, dy) or 1
        move = (dx/length+2*dy/length)/2, (2*dy/length-dx/length)/2
        aim = lab.aim_from(lab.lab_camera(game), lg.pointer())
        if not paused or step:
            game.update(1/60 if step else dt, move, clicked or pygame.mouse.get_pressed()[0], aim, dash)
        with warnings(style):
            draw(game, render, lab.lab_camera(game), 0 if paused and not step else dt, clean=False)
        if not clean:
            if blind:
                left = max(0, blind.seconds-game.player.clock)
                lab.write(f"ROUND {len(blind.rounds)+1} OF {len(blind.order)}   {left:3.0f} S", 8, 8, (255, 213, 121))
            else:
                lab.write(f"WARNING LAB - NOT THE GAME   {count} ENEMIES   EDGE {style.upper()}"
                          f"   TIMES HIT {game.hits}{'   PAUSED' if paused else ''}", 8, 8, (255, 213, 121))
                for i, line in enumerate(HELP.splitlines()):
                    lab.write(line, 8, 374+11*i, (135, 167, 184))
        lg.present()
    pygame.quit()
    if blind and blind.done:
        save(args.out or "build/warning_blind.md", blind.text(count))
    elif blind:
        print("Closed before the last round, no result.")


def save(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf8")
    print(text)
    print("Saved", path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=" ".join(HELP.split()))
    parser.add_argument("--count", type=int, choices=COUNTS, default=40)
    parser.add_argument("--seed", type=int, default=310)
    parser.add_argument("--edge", choices=EDGES, default="today", help="first version; with --blind, the one compared with today")
    parser.add_argument("--blind", action="store_true", help="four rounds with the version hidden")
    parser.add_argument("--seconds", type=float, default=45, help="length of a blind round")
    parser.add_argument("--measure", action="store_true", help="write the measured table and exit (needs NumPy)")
    parser.add_argument("--ticks", type=int, default=600, help="length of a measured fight")
    parser.add_argument("--capture", help="write clips and pictures here and exit (needs Pillow)")
    parser.add_argument("--out", help="file for the result")
    parser.add_argument("--frames", type=int, help="close the lab, or stop timing, after this many frames")
    args = parser.parse_args()
    os.environ["LAST_ECHO_ART"] = "steel"
    if args.capture:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        lg.init_display(42)
        return capture(args.capture, args.count, args.seed)
    if args.measure:
        lg.init_display(42)
        text, _ = report(COUNTS, SEEDS, args.ticks, args.frames or 300)
        return save(args.out or "build/warnings.md", text)
    play(args)


if __name__ == "__main__":
    main()
