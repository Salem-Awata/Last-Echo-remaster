"""The Breach Shotgun in a test room. Lab only: the game cannot reach this file.

    python -m tools.shotgun_lab                   # play it
    python -m tools.shotgun_lab --capture DIR     # write a clean clip and a debug clip
    python -m tools.shotgun_lab --package B09.zip # play it as Longshot, B switches the body
    python -m tools.shotgun_lab --package B09.zip --board DIR   # Longshot in eight directions

All numbers in Shotgun are drafts to try out. The look is a code-drawn stand-in, the real
weapon art is Codex One's. Longshot is a body only: same rules, no passive or curse yet. The local profile and scores are never read or written.
"""
import argparse
import copy
from dataclasses import dataclass, replace
import math
import os
from pathlib import Path
import random
import tempfile
from unittest.mock import patch

import pygame

import last_echo_game as lg
from last_echo import weapons
from last_echo.grid_flags import CellFlags
from tools import art_preview, projectiles, review_package as review, weapon_lab as lab


@dataclass(frozen=True)
class Shotgun:
    pellets: int = 6
    spread: float = 15.0        # Half angle of the fan, degrees.
    speed: float = 14.0         # Cells per second.
    range: float = 3.0          # Cells.
    damage: float = .5          # Per pellet, as a share of the player's damage.
    full_until: float = .9      # Cells flown with full damage.
    far_damage: float = .35     # Share left at the end of the range.
    cooldown: float = .55       # Seconds between shots.
    shells: int = 4
    reload: float = .40         # Seconds for each shell.
    knockback: float = .05      # Cells per pellet.


GUN = Shotgun()
BUFFER = .22                    # The same patience as the sword's press.
RECOIL = .12                    # Seconds of kick, drawing only.
HELP = """LEFT shoot   R reload   WASD move   SPACE or RIGHT dash   TAB scene   F1 debug   C clean
P pause   N one frame   V speed   WHEEL zoom   B body   BACKSPACE reset   ESC quit"""

# Enemy kind and place, then walls. Everything relative to the player's start.
SCENES = {
    "range": ([("stalker", *lab.toward("right", .9)), ("stalker", *lab.toward("left", 1.8)),
               ("stalker", *lab.toward("up", 2.7)), ("brute", *lab.toward("down", 2.1))], []),
    "crowd": ([("stalker", *lab.toward("right", 1.1+.35*(i//3), )) if i % 3 == 0 else
               ("stalker", 1.0+.3*(i//3)+(.35 if i % 3 == 1 else -.35), -1.0-.3*(i//3)+(.35 if i % 3 == 1 else -.35))
               for i in range(9)], []),
    "corner": ([("stalker", 1.7, 0), ("stalker", 1.7, 1.1), ("stalker", -1.7, 0)], [(1, 0)]),
    "shield": ([("sentinel", 1.2, 0), ("stalker", -1.2, 0)], []),
}
WAVE = 3
REVIVE = 1.5                    # Seconds until a killed target returns.


class Gun:
    """Shells, cooldown and reload on one clock. It knows nothing about the world.

    Reload is one shell at a time. A new press with a loaded shell ends it, a held button
    does not. A dash restarts the shell in hand. Loaded shells are never lost.
    """

    def __init__(self, spec=GUN):
        self.spec, self.shells = spec, spec.shells
        self.wait, self.loading, self.patience, self.shots = 0.0, None, 0.0, 0

    def step(self, dt, held=False, pressed=False, reload=False, dashing=False):
        """Advance the clock. Returns the seconds left in this frame at each shot."""
        fired, left = [], dt
        if pressed:
            self.patience = BUFFER
        if self.loading is None and self.shells < self.spec.shells and (reload or not self.shells):
            self.loading = self.spec.reload
        if dashing and self.loading is not None:
            self.loading = self.spec.reload
        while True:
            wants = self.patience > 0 or held and self.loading is None
            if wants and self.shells and self.wait <= 1e-9:
                self.shells, self.wait, self.patience = self.shells-1, self.spec.cooldown, 0
                self.shots += 1
                self.loading = None if self.shells else self.spec.reload
                fired.append(left)
                continue
            if left <= 1e-9:
                return fired
            busy = self.loading is not None and not dashing
            step = min([left]+[t for t in (self.wait, self.patience, self.loading if busy else 0) if t > 1e-9])
            left -= step
            self.wait, self.patience = max(0, self.wait-step), max(0, self.patience-step)
            if busy:
                self.loading -= step
                if self.loading <= 1e-9:
                    self.shells += 1
                    self.loading = self.spec.reload if self.shells < self.spec.shells else None


def fan(spec, aim, seed, shot):
    """Bearings of one shot in radians: an even fan, turned a little by the shot's own number.

    The same seed and shot number always give the same fan. The game's own luck is not touched.
    """
    gap = 2*spec.spread/spec.pellets
    turn = random.Random(f"{seed} {shot}").uniform(-.4, .4)*gap
    return [aim+math.radians(-spec.spread+gap*(i+.5)+turn) for i in range(spec.pellets)]


def falloff(spec, flown):
    """Share of the damage left after this distance. This is the close-range advantage."""
    far = (flown-spec.full_until)/(spec.range-spec.full_until)
    return 1-(1-spec.far_damage)*max(0, min(1, far))


class ShotgunGame(lab.LabGame):
    def __init__(self, scene="range", seed=42, spec=GUN):
        super().__init__("open", seed=seed)
        self.scene, self.seed, self.spec, self.gun = scene, seed, spec, Gun(spec)
        self.pellets, self.fallen, self.marks, self.log = [], [], [], []
        self.reload_pressed, self.trigger_down, self.kick = False, False, 0.0
        targets, walls = SCENES[scene]
        p = self.player
        for x, y in walls:
            self.grid.set_flag(round(p.x)+x, round(p.y)+y, CellFlags("wall", True, True, True))
        for kind, x, y in targets:
            self.place(kind, p.x+x, p.y+y)

    def place(self, kind, x, y):
        enemy = self.make_enemy(x, y, kind, wave=WAVE)
        enemy.home, enemy.hits, enemy.spawn_timer = (x, y), 0, 0
        if kind == "sentinel":
            dx, dy = self.player.x-x, self.player.y-y
            length = math.hypot(dx, dy) or 1
            enemy.guard, enemy.attack_phase = (dx/length, dy/length), "ready"
        self.enemies.append(enemy)
        return enemy

    def update_player(self, dt, move, attack, aim, dash=False):
        # The sword never swings here. Walking, dashing and aiming stay the live ones.
        # Game.update() has already stored the press for the sword, so take it back first.
        p = self.player
        p.buffer = 0
        super().update_player(dt, move, False, aim, dash)
        pressed = attack and not self.trigger_down
        self.trigger_down = bool(attack)
        for left in self.gun.step(dt, attack, pressed, self.reload_pressed, p.dash_time > 0):
            self.shoot(dt-left)
        self.reload_pressed = False
        self.kick = max(0, self.kick-dt)
        self.marks = [(x, y, kind, t-dt) for x, y, kind, t in self.marks if t > dt]

    def fly_pellets(self, dt, walked=None):
        """Move the pellets by one frame. walked: the cells each target went during this frame."""
        walked = walked or {}
        self.pellets = projectiles.fly(self.pellets, dt, self.grid,
                                       lambda: [e for e in self.enemies if e.spawn_timer <= 0], self.landed,
                                       lambda enemy: walked.get(enemy, (0, 0)))

    def shoot(self, delay):
        p, spec, shot = self.player, self.spec, self.gun.shots
        for number, angle in enumerate(fan(spec, math.atan2(p.aim_y, p.aim_x), self.seed, shot)):
            # From the middle of the body, so nothing between body and barrel can be skipped.
            self.pellets.append(projectiles.Pellet(p.x, p.y, math.cos(angle), math.sin(angle), spec.speed,
                                                   spec.range, delay=delay, shot=shot, number=number))
        self.kick = RECOIL

    def landed(self, pellet, kind, thing):
        """One line in the log for every pellet: where it ended and what it did."""
        dealt = 0
        if kind == "enemy":
            dealt = self.pellet_damage(pellet, thing)
            if not dealt:
                kind = "shield"
        self.marks.append((pellet.x, pellet.y, kind, .25))
        self.log.append({"shot": pellet.shot, "pellet": pellet.number, "end": kind,
                         "flown": round(pellet.flown, 6), "damage": round(dealt, 6)})

    def pellet_damage(self, pellet, enemy):
        """Use the live damage code, as if the player stood where the pellet is."""
        ghost = copy.copy(self.player)
        ghost.x, ghost.y, ghost.attack_direction = pellet.x, pellet.y, (pellet.dx, pellet.dy)
        ghost.slash_hits, ghost.swing, ghost.special = set(), "Attack1", False
        ghost.damage = self.player.damage*self.spec.damage*falloff(self.spec, pellet.flown)
        ghost.weapon = replace(weapons.WEAPONS["capacitor"], id="breach_shotgun", knockback=self.spec.knockback)
        health, place = enemy.health, (enemy.kind, *enemy.home)
        # The flight already proved that no wall is between them.
        with patch.object(lg, "clear_view", lambda *a: True):
            lab.WeaponGame.apply_player_slash(self, ghost, enemy)
        self.freeze = 0         # Six pellets would stop the picture six times.
        self.rewards.drops.clear()      # Targets come back, so their coins would pile up.
        enemy.hits += enemy.health < health
        if enemy not in self.enemies:
            self.fallen.append((REVIVE, place))
        return health-max(0, enemy.health)

    def update_enemies(self, dt):
        """Walk first, then fly, so that pellets meet the targets where they are at that moment."""
        before = {enemy: (enemy.x, enemy.y) for enemy in self.enemies}
        super().update_enemies(dt)
        walked = {enemy: (enemy.x-x, enemy.y-y) for enemy, (x, y) in before.items()}
        self.fly_pellets(dt, walked)
        waiting, self.fallen = self.fallen, []
        for left, place in waiting:
            if left > dt:
                self.fallen.append((left-dt, place))
            else:
                self.place(*place)


def last_shot(game):
    """Every pellet of the newest shot, counted once."""
    shot = game.gun.shots
    ends = [line for line in game.log if line["shot"] == shot]
    count = {kind: sum(line["end"] == kind for line in ends) for kind in ("enemy", "shield", "wall", "range")}
    return {**count, "air": sum(p.shot == shot for p in game.pellets), "damage": sum(line["damage"] for line in ends)}


# ---- Drawing. Nothing below changes a rule. ----

DARK, STEEL, LIGHT, HOT = (12, 20, 33), (103, 137, 160), (204, 228, 232), (255, 213, 121)


def longshot_kit(package, scratch):
    """The live kit with Longshot's body, or the live kit and the reason why not.

    All five sheets must pass. One missing sheet would turn it into the Service Unit mid-move.
    """
    found = review.review_packages([package], scratch, ranged=("longshot",))
    accepted = found.accepted()
    keys = {a: f"player/longshot_{a}" for a in review.CORE_ACTIONS}
    bad = [f"{key} {'; '.join(found.items[key].problems) if key in found.items else 'missing'}"
           for key in keys.values() if key not in accepted]
    if found.errors or bad:
        return lg.steel, "LONGSHOT NOT SHOWN: "+", ".join(found.errors+bad)
    return art_preview.dressed(lg.steel, {f"player/service_unit_{a}": (accepted[key], None)
                                          for a, key in keys.items()}), ""


def screen_bearing(p):
    x, y = p.aim_x-p.aim_y, (p.aim_x+p.aim_y)/2
    length = math.hypot(x, y) or 1
    return x/length, y/length


def draw_gun(dst, hand, p, z, kick):
    """A short fat barrel in place of the blade, pushed back by the recoil."""
    dx, dy = screen_bearing(p)
    x, y = hand[0]-dx*4*kick*z, hand[1]-dy*4*kick*z

    def bar(start, end, width, color):
        pygame.draw.line(dst, color, (x+dx*start*z, y+dy*start*z), (x+dx*end*z, y+dy*end*z), width*z)
    bar(-6, 14, 5, DARK)
    bar(-5, 13, 3, STEEL)
    bar(4, 9, 3, HOT)
    bar(11, 13, 3, LIGHT)
    if kick > .6:
        muzzle = x+dx*18*z, y+dy*18*z
        pygame.draw.circle(dst, HOT, muzzle, 5*z)
        pygame.draw.circle(dst, (255, 255, 255), muzzle, 2*z)


def in_air(cam, x, y):
    """Screen place of a pellet at the height of the hand."""
    sx, sy = lg.render_world_to_screen(x, y, cam)
    return sx, sy+round(cam.zoomed_half_height)-14*cam.zoom


def draw(game, render, cam, dt, debug=True, clean=False, note=""):
    art, original, p = lg.steel, lg.steel.blit, game.player
    kick = game.kick/RECOIL

    def blit(dst, key, pos, z=1, *args, **kwargs):
        if key in ("weapons/capacitor_blade", "weapons/energized"):
            return draw_gun(dst, pos, p, z, kick)
        return original(dst, key, pos, z, *args, **kwargs)
    with patch.object(art, "blit", blit), patch.object(lg, "draw_hud", lambda *a: None):
        lg.draw_playfield(game, render, cam, dt, "preview" if clean else None, False, False, False, p.clock)
    for pellet in game.pellets:
        tail = min(.3, pellet.flown)
        if pellet.flown > .45:          # Before that it is still inside the barrel.
            pygame.draw.line(lg.screen, HOT, in_air(cam, pellet.x-pellet.dx*tail, pellet.y-pellet.dy*tail),
                             in_air(cam, pellet.x, pellet.y), 2*cam.zoom)
    for x, y, kind, life in game.marks:
        if kind != "range" and life > .12:
            pygame.draw.circle(lg.screen, LIGHT if kind == "wall" else (72, 222, 228) if kind == "shield" else HOT,
                               in_air(cam, x, y), 2*cam.zoom)
    for i in range(game.spec.shells):   # Loaded shells are part of the clean view too.
        box = pygame.Rect(286+i*18, 372, 12, 16)
        pygame.draw.rect(lg.screen, HOT if i < game.gun.shells else DARK, box)
        pygame.draw.rect(lg.screen, LIGHT, box, 1)
    if game.gun.loading is not None:
        share = 1-game.gun.loading/game.spec.reload
        pygame.draw.rect(lg.screen, HOT, (286, 391, round(66*share), 3))
    if debug and not clean:
        draw_debug(game, cam)
    if not clean:
        lab.write("BREACH SHOTGUN LAB - NOT THE GAME - DRAFT NUMBERS"+note, 232, 14, HOT)
        for i, line in enumerate(HELP.splitlines()):
            lab.write(line, 8, 345+11*i, (135, 167, 184))


def draw_debug(game, cam):
    p, spec = game.player, game.spec
    aim = math.atan2(p.aim_y, p.aim_x)

    def arc(distance, half):
        return [(p.x+math.cos(aim+half*(i/12-1))*distance, p.y+math.sin(aim+half*(i/12-1))*distance)
                for i in range(25)]
    half = math.radians(spec.spread)
    pygame.draw.lines(lg.screen, HOT, False, lab.ground(cam, arc(spec.full_until, half)), 1)
    pygame.draw.polygon(lg.screen, (72, 222, 228), lab.ground(cam, [(p.x, p.y)]+arc(spec.range, half)), 1)
    for enemy in game.enemies:
        ring = [(enemy.x+math.cos(a*math.tau/16)*enemy.radius, enemy.y+math.sin(a*math.tau/16)*enemy.radius)
                for a in range(16)]
        pygame.draw.polygon(lg.screen, LIGHT, lab.ground(cam, ring), 1)
        x, y = lab.ground(cam, [(enemy.x, enemy.y)])[0]
        lab.write(f"{max(0, enemy.health):.0f}", x-6, y+6)
    for pellet in game.pellets:         # The exact path that was tested in this frame.
        if len(pellet.trail) > 1:
            pygame.draw.lines(lg.screen, (244, 255, 255), False, lab.ground(cam, pellet.trail), 1)
    for x, y, kind, _ in game.marks:
        color = {"enemy": HOT, "wall": (231, 66, 74), "shield": (72, 222, 228), "range": STEEL}[kind]
        pygame.draw.circle(lg.screen, color, lab.ground(cam, [(x, y)])[0], 2, 1)
    shot = last_shot(game)
    loading = "NO" if game.gun.loading is None else f"{game.gun.loading*1000:.0f} MS"
    lg.steel.panel(lg.screen, pygame.Rect(8, 8, 214, 88))
    for i, line in enumerate((f"SHOT {game.gun.shots}   SCENE {game.scene.upper()}",
                              f"SHELLS {game.gun.shells}/{spec.shells}   RELOAD {loading}",
                              f"COOLDOWN {game.gun.wait*1000:.0f} MS",
                              f"PELLETS HIT {shot['enemy']}  SHIELD {shot['shield']}  WALL {shot['wall']}",
                              f"MISSED {shot['range']}  IN THE AIR {shot['air']}",
                              f"DAMAGE {shot['damage']:.0f}")):
        lab.write(line, 16, 15+12*i, LIGHT if i else (72, 222, 228))


def camera(game, zoom=1):
    """The lab camera, kicked back a little after a shot."""
    cam = lab.lab_camera(game, zoom)
    dx, dy = screen_bearing(game.player)
    push = 3*game.kick/RECOIL
    cam.x, cam.y = cam.x+round(dx*push), cam.y+round(dy*push)
    return cam


def play(args):
    """The interactive room."""
    lg.init_display(42)
    pygame.display.set_caption("Last Echo - shotgun lab (not the game)")
    live, kit, problem = lg.steel, lg.steel, ""
    if args.package:
        with tempfile.TemporaryDirectory() as scratch:
            kit, problem = longshot_kit(args.package, scratch)
        if problem:
            print(problem)
    lg.steel = kit
    scene, debug, clean, paused, speed, zoom, frame = args.scene, True, False, False, 1.0, 1, 0
    game = ShotgunGame(scene)
    render, running = lab.lab_map(game), True
    while running and (args.frames is None or frame < args.frames):
        frame += 1
        dt = min(.05, lg.clock.tick(60)/1000)*speed
        clicked = dash = step = fresh = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                clicked, dash = clicked or event.button == 1, dash or event.button == 3
            elif event.type == pygame.MOUSEWHEEL and event.y:
                zoom = 2 if event.y > 0 else 1
            elif event.type == pygame.KEYDOWN:
                key = event.key
                if key == pygame.K_ESCAPE:
                    running = False
                elif key == pygame.K_TAB:
                    scene, fresh = list(SCENES)[(list(SCENES).index(scene)+1) % len(SCENES)], True
                elif key == pygame.K_BACKSPACE:
                    fresh = True
                elif key == pygame.K_r:
                    game.reload_pressed = True
                elif key == pygame.K_SPACE:
                    dash = True
                elif key == pygame.K_F1:
                    debug = not debug
                elif key == pygame.K_c:
                    clean = not clean
                elif key == pygame.K_b:
                    lg.steel = live if lg.steel is kit else kit
                elif key == pygame.K_p:
                    paused = not paused
                elif key == pygame.K_n:
                    paused = step = True
                elif key == pygame.K_v:
                    speed = {1.0: .25, .25: .1, .1: 1.0}[speed]
        if fresh:
            game = ShotgunGame(scene)
            render = lab.lab_map(game)
        keys = pygame.key.get_pressed()
        dx, dy = int(keys[pygame.K_d])-int(keys[pygame.K_a]), int(keys[pygame.K_s])-int(keys[pygame.K_w])
        length = math.hypot(dx, dy) or 1
        move = (dx/length+2*dy/length)/2, (2*dy/length-dx/length)/2
        aim = lab.aim_from(lab.lab_camera(game, zoom), lg.pointer())
        if not paused or step:
            game.update(1/60 if step else dt, move, clicked or pygame.mouse.get_pressed()[0], aim, dash)
        note = "   LONGSHOT, PREVIEW ART" if lg.steel is not live else "   LONGSHOT NOT SHOWN, SEE TERMINAL" if problem else ""
        note += ("   PAUSED" if paused else "")+(f"   SPEED {speed:g}" if speed != 1 else "")
        draw(game, render, camera(game, zoom), 0 if paused and not step else dt, debug, clean, note)
        lg.present()
    pygame.quit()


def by_distance(shots=40):
    """Average pellets and damage on one sturdy standing target, per distance to its middle."""
    rows = []
    for tenth in range(5, 36, 5):
        game = ShotgunGame()
        game.enemies = []
        p, dealt, hits = game.player, 0, 0
        for shot in range(1, shots+1):
            enemy = game.place("stalker", p.x+tenth/10, p.y)
            enemy.health = enemy.max_health = 10**6
            game.pellets = [projectiles.Pellet(p.x, p.y, math.cos(a), math.sin(a), GUN.speed, GUN.range)
                            for a in fan(GUN, 0, 42, shot)]
            projectiles.fly(game.pellets, 1, game.grid, lambda: game.enemies, game.landed)
            dealt, hits = dealt+10**6-enemy.health, hits+enemy.hits
            game.enemies = []
        rows.append((tenth/10, hits/shots, dealt/shots))
    health = game.make_enemy(0, 0, wave=WAVE).health
    lines = ["# Breach Shotgun by distance", "",
             f"SIMULATED, {shots} shots each at one standing stalker. Its wave {WAVE} health is {health:.1f}. Draft numbers.", "",
             f"| Cells | Pellets hit, of {GUN.pellets} | Damage per shot | Shots to kill |", "|---:|---:|---:|---:|"]
    lines += [f"| {d} | {h:.1f} | {total:.1f} | {math.ceil(health/total) if total else 'out of range'} |" for d, h, total in rows]
    return "\n".join(lines)+"\n"


def demo(scene="range"):
    """A fixed 9 second script: near, middle and far, a broken-off reload, a dash, then a crowd."""
    game = ShotgunGame(scene)
    p = game.player
    for tick in range(9*60):
        at = tick/60
        name = "right" if at < 1.5 else "left" if at < 2.8 else "up" if at < 4.2 else "down" if at < 6.6 else "right"
        dx, dy = lab.world_direction(*lab.SCREEN_DIRECTIONS[name])
        press = tick in (30, 72, 108, 140, 280, 340, 410, 450, 485)
        dash = tick == 380
        game.update(1/60, (0, 0), press, (p.x+4*dx, p.y+4*dy), dash)
        yield tick, game


def capture(folder):
    """Two clips of the same script. The clean one shows only what a player would see."""
    from PIL import Image
    lg.init_display(42)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for name, clean in (("clean", True), ("debug", False)):
        frames, render, old = [], None, None
        for tick, game in demo():
            if game is not old:
                render, old = lab.lab_map(game), game
            draw(game, render, camera(game, 2 if clean else 1), 1/60, True, clean)
            if tick % 3 == 0:
                picture = Image.frombytes("RGB", lg.screen.get_size(), pygame.image.tobytes(lg.screen, "RGB"))
                frames.append(picture.quantize(96, dither=0))
        frames[0].save(folder/f"shotgun_{name}.gif", save_all=True, append_images=frames[1:], duration=50, loop=0)
        print("Saved", folder/f"shotgun_{name}.gif")


BOARD = (("idle", 0), ("run", .1), ("run", .3), ("run", .5), ("dash", .2), ("dash", .8), ("kick", 0), ("hurt", .5))


def posed(moment, share, direction):
    """A room whose player stands, runs, dashes, shoots or is hurt towards this screen direction."""
    game = ShotgunGame()
    game.enemies, p = [], game.player
    p.clock, game.started, p.visual_move_requested = 10.0, -99, moment == "run"
    p.aim_x, p.aim_y = lab.world_direction(*lab.SCREEN_DIRECTIONS[direction])
    if moment == "run":
        p.clock, p.visual_motion = 10.24+.64*share, (.05*p.aim_x, .05*p.aim_y)      # 16 loops, then this share.
    elif moment == "dash":
        p.dash_time = (1-share)*p.dash_duration
    elif moment == "kick":
        game.kick = RECOIL
    elif moment == "hurt":
        p.visual_hurt = (1-share)*.15
    lg.steel.observe(game, 0)
    return game


def body_board(package, folder):
    """Every moment of BOARD, one column per direction, drawn by the real renderer."""
    lg.init_display(42)
    with tempfile.TemporaryDirectory() as scratch:
        kit, problem = longshot_kit(package, scratch)
    if problem:
        raise SystemExit(problem)
    size, live = 112, lg.steel
    sheet = pygame.Surface((size*len(lab.SCREEN_DIRECTIONS), size*len(BOARD)))
    for name, art in (("service_unit", live), ("longshot", kit)):
        with patch.object(lg, "steel", art):
            for row, (moment, share) in enumerate(BOARD):
                for column, direction in enumerate(lab.SCREEN_DIRECTIONS):
                    game = posed(moment, share, direction)
                    cam = lab.lab_camera(game, 2)
                    draw(game, lab.lab_map(game), cam, 0, clean=True)
                    x, y = lg.actor_foot_anchor(game.player, cam)
                    sheet.blit(lg.screen, (column*size, row*size), (round(x)-size//2, round(y)-86, size, size))
        path = Path(folder)/f"{name}_eight_directions.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(sheet, str(path))
        print("Saved", path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=" ".join(HELP.split()))
    parser.add_argument("--scene", choices=SCENES, default="range")
    parser.add_argument("--capture", help="write two clips here and exit (needs Pillow)")
    parser.add_argument("--package", help="art folder or ZIP with Longshot's body")
    parser.add_argument("--board", help="write Longshot in eight directions here and exit, needs --package")
    parser.add_argument("--measure", action="store_true", help="print damage by distance and exit")
    parser.add_argument("--frames", type=int, help="close after this many frames")
    args = parser.parse_args()
    os.environ["LAST_ECHO_ART"] = "steel"
    if args.board:
        if not args.package:
            parser.error("--board needs --package")
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        return body_board(args.package, args.board)
    if args.capture:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        return capture(args.capture)
    if args.measure:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        lg.init_display(42)
        return print(by_distance())
    play(args)


if __name__ == "__main__":
    main()
