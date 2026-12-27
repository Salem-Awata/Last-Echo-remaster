"""Opt-in weapon preview. Nothing here is reachable from the game itself.

    python -m tools.weapon_lab --lab                            # compare the weapons in a test room
    python -m tools.weapon_lab --lab --package FOLDER_OR_ZIP    # the same with reviewed preview art
    python -m tools.weapon_lab --weapon stackbreaker            # play a whole run with one weapon (Steel)
    python -m tools.weapon_lab --weapon rail_lance --shots DIR  # eight-direction board
    python -m tools.weapon_lab --shots DIR                      # all boards and test scenes

Draft weapons use the sword's art, with the real hit shape drawn on the floor.
The local profile and scores are never written. Lab keys are listed in LAB_HELP.
"""
import argparse
import asyncio
from contextlib import contextmanager
import copy
import math
import os
from pathlib import Path
import sys
import tempfile
import textwrap
import time
from unittest.mock import patch

import pygame

import last_echo_game as lg
from last_echo import weapons
from last_echo.collision import slide_move
from last_echo.constants import SLASH_DAMAGE_END, SLASH_DAMAGE_START
from last_echo.grid_flags import CellFlags

SCREEN_DIRECTIONS = {"right": (1, 0), "down_right": (1, 1), "down": (0, 1), "down_left": (-1, 1),
                     "left": (-1, 0), "up_left": (-1, -1), "up": (0, -1), "up_right": (1, -1)}


def world_direction(screen_x, screen_y):
    """Unit world bearing that looks like the given screen direction."""
    x, y = screen_x+2*screen_y, 2*screen_y-screen_x
    length = math.hypot(x, y)
    return x/length, y/length


class WeaponGame(lg.Game):
    """The live game with the attack section of update_player read from a Weapon.

    The two overrides mirror last_echo_game.py. The lockstep test in
    tests/test_weapon_prototype.py fails if the live rules move away from them.
    """

    def __init__(self, *args, weapon=weapons.DEFAULT_WEAPON, **kwargs):
        super().__init__(*args, **kwargs)
        weapons.equip(self.player, weapon)
        self.player.contacted = False

    def update_player(self, dt, move, attack, aim, dash=False):
        # Cut at the start of contact, like the live method, but with this weapon's own times.
        player = self.player
        opens = player.attack_time-player.attack_duration*(1-player.weapon.active_start)
        if player.swing == "DashAttack" and 0 < opens < dt-1e-9:
            self.step_weapon(opens+1e-9, move, attack, aim, dash)
            first = player.visual_motion
            self.step_weapon(dt-opens-1e-9, move, attack, aim)
            player.visual_motion = first[0]+player.visual_motion[0], first[1]+player.visual_motion[1]
        else:
            self.step_weapon(dt, move, attack, aim, dash)

    def step_weapon(self, dt, move, attack, aim, dash=False):
        # Movement, dash and timers run in the live method, with attacks held back.
        player = self.player
        spec = player.weapon
        held = player.attack_button_down, player.buffer
        swing = player.attack_time
        step = player.combo_step, player.combo_timer
        echoes, self.echoes = self.echoes, []
        player.attack_time = 0
        player.combo_timer = max(step[1], 1)    # Keeps combo_step until it is settled below.
        player.buffer = 0
        was_dashing = player.dash_cooldown
        looking = player.direction, player.left
        super().update_player(dt, move, False, aim, dash)
        player.direction, player.left = looking
        self.echoes = echoes
        player.attack_button_down, player.buffer = held
        player.attack_time = max(0.0, swing-dt)
        player.combo_step, player.combo_timer = step[0], max(0.0, step[1]-dt)
        if not player.combo_timer and not player.attack_time:
            player.combo_step = 0
        if player.dash_cooldown > was_dashing:
            player.attack_time = 0              # A new dash cancels any phase.
            swing = 0

        pressed = bool(attack)
        new_press = pressed and not player.attack_button_down
        player.attack_button_down = pressed
        player.buffer = .22 if new_press else max(0, player.buffer-dt)
        if (pressed or player.buffer) and player.attack_cooldown <= 1e-8 and not player.visual_hurt:
            self.start_swing(spec)
            swing = 0
            if player.dashing:                  # Like the live sword, count the update of the press.
                player.attack_time -= dt
                swing = player.attack_duration

        facing = player.attack_direction if player.attack_time else player.visual_motion
        if abs(facing[0])+abs(facing[1]) > 1e-6:
            player.direction = lg.screen_facing(*facing)
        if abs(facing[0]-facing[1]) > 1e-6:
            player.left = facing[0] < facing[1]
        if player.attack_time > 0 or swing > 0:
            duration = max(player.attack_duration, 1e-6)
            before = (player.attack_duration-swing)/duration if swing else 0
            now = (player.attack_duration-player.attack_time)/duration
            if player.attack_time > 0:
                player.attack_elapsed = player.attack_duration-player.attack_time
            hit = weapons.contact_step(spec, before, now, player.contacted)
            if not player.attack_lunged and (hit or player.attack_time > 0 and now >= spec.active_start):
                player.attack_lunged = True
                dx, dy = player.attack_direction
                player.x, player.y = slide_move(self.grid, player.x, player.y,
                                                dx*.12, dy*.12, player.radius)
            if hit:
                player.contacted = True
                self.apply_player_slash()

        for delay, ghost in self.echoes[:]:
            self.echoes.remove((delay, ghost))
            if delay > dt:
                self.echoes.append((delay-dt, ghost))
            else:
                self.effects.append(lg.Effect(ghost.x, ghost.y, lg.CYAN, ghost.reach))
                self.apply_player_slash(ghost)

    def start_swing(self, spec):
        player = self.player
        player.buffer = 0
        player.special = bool(player.combo_timer and player.dashing)
        player.swing = ("DashAttack" if player.dashing else
                        "Attack3" if player.combo_timer > 0 else "Attack1")
        player.attack_pose = {"Attack1": "attack", "Attack3": "alternate",
                              "DashAttack": "dash_attack"}[player.swing]
        player.attack_duration = spec.duration/(1+player.haste)
        player.attack_time = player.attack_duration
        player.attack_cooldown = spec.cooldown/(1+player.haste)
        player.attack_elapsed = 0.0
        player.attack_direction = (player.aim_x, player.aim_y)
        player.slash_hits.clear()
        player.attack_lunged = player.contacted = False
        player.swing_reach = player.reach*(spec.dash_reach if player.dashing else 1.0)
        repeats = player.echo if player.swing == "Attack3" else player.trail if player.dashing else 0
        for index in range(repeats):
            ghost = copy.copy(player)
            ghost.slash_hits = set()
            self.echoes.append((spec.echo_ms/1000+.14*index, ghost))
        player.combo_step = {"Attack1": 1, "Attack3": 2, "DashAttack": 0}[player.swing]
        player.combo_timer = player.window if player.combo_step == 1 else 0.0

    def apply_player_slash(self, ghost=None, contact=None):
        """Run the live hit code with this weapon's shape, damage and knockback."""
        player = ghost or self.player
        spec = player.weapon

        def lane(x, y, dx, dy, tx, ty, radius=0.0, reach=0.0, arc=0.0):
            return weapons.lane_contains(x, y, dx, dy, tx, ty, radius, reach,
                                         weapons.lane_half_width(player))

        def push(grid, x, y, dx, dy, radius):
            scale = spec.knockback/.16
            return slide_move(grid, x, y, dx*scale, dy*scale, radius)
        base = player.damage
        player.damage = base*spec.damage
        try:
            with patch.object(lg, "slash_contains", lane if spec.shape == "lane" else lg.slash_contains), \
                    patch.object(lg, "slide_move", push if spec.knockback != .16 else slide_move):
                super().apply_player_slash(ghost, contact)
        finally:
            player.damage = base


# What the lab offers. The baton stays data only until its stun is decided.
LAB_WEAPONS = ("capacitor", "stackbreaker", "rail_lance")
LAB_UPGRADES = (None, "Reach", "Sweep", "Tempo", "Rhythm", "Refrain", "Afterimage")
LAB_HELP = """1 2 3 weapon   R reset   TAB scene   U upgrade   E sector   G eight directions
B actor   K room   F1 debug   C clean   P pause   N one frame   V speed   F12 picture   ESC quit
T hold ready art at contact   L lance lift: off, timed, always"""


SECTORS = ("cold", "ash", "dusk")


def lab_map(game, sector="cold"):
    """The game's own drawing data, for the test room in any sector's colors."""
    with patch.object(lg, "biome_for_wave", lambda wave: sector):
        return lg.RenderMap(game.generator, 42)


def toward(name, distance):
    """World offset of a target that appears in this screen direction."""
    dx, dy = world_direction(*SCREEN_DIRECTIONS[name])
    return dx*distance, dy*distance


# Target offsets and wall cells, both relative to the player's start cell.
LAB_SCENES = {
    "ring": ([toward(name, 1.25) for name in SCREEN_DIRECTIONS], []),
    # Same distance on both sides, but only the first target has a wall in the way.
    "wall": ([(1.77, 0), (-1.77, 0)], [(1, 0)]),
    # The first target sits just round the corner. The second is its open mirror image.
    "corner": ([(1, .77), (-1, .77)], [(1, 0)]),
    "line": ([toward("right", d) for d in (.5, 1.1, 1.7)]+[(.8, .3), (-.3, -.8)], []),
    # Walls in front of the player and of one target hide part of both.
    "cover": ([(-.7, -.7), (1.0, -.6)], [(1, 1), (2, 0)]),
    "open": ([], []),
}


class LabGame(WeaponGame):
    """A fixed test room: sturdy targets that never act, no waves, coins or shop."""

    def __init__(self, scene="ring", weapon=weapons.DEFAULT_WEAPON, upgrade=None, seed=42):
        super().__init__(seed, 1, weapon=weapon)
        self.scene, self.upgrade = scene, upgrade
        room = max(self.rooms, key=lambda r: r.w*r.h)
        for cell in room.cells():
            if self.grid.flag_at(*cell):
                self.grid.set_flag(*cell, None)
        self.towers, self.traps = {}, []
        player = self.player
        player.x, player.y = map(float, room.center)
        targets, walls = LAB_SCENES[scene]
        for x, y in walls:
            self.grid.set_flag(round(player.x)+x, round(player.y)+y, CellFlags("wall", True, True, True))
        self.enemies = []
        for x, y in targets:
            enemy = self.make_enemy(player.x+x, player.y+y)
            enemy.health = enemy.max_health = 10**6
            enemy.home, enemy.hits, enemy.spawn_timer = (enemy.x, enemy.y), 0, 0
            self.enemies.append(enemy)
        if upgrade:
            self.apply_perk(upgrade)

    def update_spawns(self, dt):
        pass

    def update_floor(self, dt=1/60):
        pass

    def check_wave(self, dt):
        pass

    def update_enemies(self, dt):
        """Only fade the hit flash and walk back home between swings."""
        busy = self.player.attack_time or self.echoes
        for enemy in self.enemies:
            enemy.hit_flash = max(0, enemy.hit_flash-dt)
            dx, dy = enemy.home[0]-enemy.x, enemy.home[1]-enemy.y
            distance = math.hypot(dx, dy)
            if distance and not busy:
                step = min(1, dt/distance)
                enemy.x += dx*step
                enemy.y += dy*step

    def apply_player_slash(self, ghost=None, contact=None):
        before = [enemy.health for enemy in self.enemies]
        super().apply_player_slash(ghost, contact)
        for enemy, health in zip(self.enemies, before):
            enemy.hits += enemy.health < health


def lab_status(game):
    """What the debug view shows, read from the same clock that deals damage."""
    player, spec = game.player, game.player.weapon
    elapsed = player.attack_elapsed*1000 if player.attack_time else 0
    if player.attack_time:
        progress = player.attack_elapsed/player.attack_duration
        phase = ("anticipation" if progress < spec.active_start else
                 "active" if progress <= spec.active_end else "recovery")
    else:
        phase = "cooldown" if player.attack_cooldown > 1e-8 else "ready"
    dx, dy = player.attack_direction if player.attack_time else (player.aim_x, player.aim_y)
    return {"weapon": spec.id, "phase": phase, "elapsed_ms": elapsed,
            "total_ms": player.attack_duration*1000 if player.attack_time else spec.total_ms/(1+player.haste),
            "angle": math.degrees(math.atan2(dy, dx)) % 360, "swing": player.swing,
            "combo": player.combo_step, "cooldown_ms": player.attack_cooldown*1000,
            "hits": sum(enemy.hits for enemy in game.enemies)}


@contextmanager
def raised_weapon():
    """Hold the raised sheet instead of the ready one during the windup of a prepared action.

    Only a preview kit has raised_actions, see tools.art_preview. Everything else, and every
    other moment, is drawn exactly as before. The hand comes from the body sheet's sockets.
    """
    art = lg.steel
    actions, original = getattr(art, "raised_actions", ()), art.blit

    def blit(dst, key, pos, z=1, i=0, r=0, **kwargs):
        player = art.subject
        if key == "weapons/capacitor_blade" and player.attack_time:
            progress = player.attack_elapsed/player.attack_duration
            if progress < SLASH_DAMAGE_START and art.pose(player)[0] in actions:
                key = "weapons/raised"
                i, r = art.frame(key, progress=progress/SLASH_DAMAGE_START), art.angle(key, *player.attack_direction)
        return original(dst, key, pos, z, i, r, **kwargs)
    if not actions:
        yield
        return
    with patch.object(art, "blit", blit):
        yield


@contextmanager
def preview_drawing(outline=True):
    """Retime the sword's art and show the hit shape while a draft is equipped."""
    draw = lg.draw_player

    def draw_player(player, cam):
        spec = getattr(player, "weapon", weapons.weapon(None))
        if spec.approved:
            return draw(player, cam)
        points = []
        for x, y in weapons.outline(player):
            sx, sy = lg.render_world_to_screen(x, y, cam)
            points.append((sx, sy+round(cam.zoomed_half_height)))
        elapsed = player.attack_elapsed
        progress = elapsed/player.attack_duration
        live = player.attack_time and spec.active_start <= progress <= spec.active_end
        if outline:
            pygame.draw.polygon(lg.screen, lg.CYAN if live else (103, 137, 160), points, 2 if live else 1)
        player.attack_elapsed = weapons.art_progress(spec, progress)*player.attack_duration
        try:
            with raised_weapon():
                draw(player, cam)
        finally:
            player.attack_elapsed = elapsed
    with patch.object(lg, "draw_player", draw_player):
        yield


def board(key, folder, seed=42):
    """One contact frame per screen direction, 2 rows of 4."""
    lg.init_display(seed)
    spec = weapons.weapon(key)
    sheet = pygame.Surface((4*160, 2*130))
    with preview_drawing():
        for index, (name, screen) in enumerate(SCREEN_DIRECTIONS.items()):
            game = WeaponGame(seed, 1, weapon=key)
            game.enemies = []
            player = game.player
            room = max(game.rooms, key=lambda r: r.w*r.h)
            player.x, player.y = map(float, room.center)
            dx, dy = world_direction(*screen)
            aim = player.x+4*dx, player.y+4*dy
            while player.attack_elapsed/player.attack_duration < (spec.active_start+spec.active_end)/2:
                game.update_player(1/120, (0, 0), True, aim)
            cam = lg.play_camera()
            cam.center_on(player.x, player.y)
            cam.x, cam.y = round(cam.x), round(cam.y)
            render = lg.RenderMap(game.generator, seed)
            lg.draw_playfield(game, render, cam, 1/60, "preview", False, False, False, 1)
            x, y = 160*(index % 4), 130*(index//4)
            sheet.blit(lg.screen, (x, y), (240, 125, 160, 130))
            lg.screen.fill(lg.INK, (0, 0, 160, 12))
            lg.label(name.replace("_", " "), 80, 6)
            sheet.blit(lg.screen, (x, y), (0, 0, 160, 12))
    path = Path(folder)/f"{key}_directions.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    pygame.image.save(pygame.transform.scale_by(sheet, 2), str(path))
    print("Saved", path)


# What the hand carries: the live names of the arm, the ready blade and the energized one.
HELD_SHEETS = ("weapons/forearm", "weapons/capacitor_blade", "weapons/energized", "weapons/raised")
LANCE_LIFT = 6, -5          # Codex One's proposal for the thrust up the screen.


def straight_up_lance(player):
    """Only a lance whose drawn bearing points straight up the screen."""
    if getattr(player, "weapon", None) is not weapons.WEAPONS["rail_lance"]:
        return False
    dx, dy = player.attack_direction if player.attack_time else (player.aim_x, player.aim_y)
    entry = lg.steel.entries["weapons/capacitor_blade"]
    row = entry["rows"][lg.steel.angle("weapons/capacitor_blade", dx, dy)]
    return row == 225


LIFT_MODES = ("off", "timed", "always")
LIFT_RAMP_MS = 50           # Time to reach the full lift, and to give it back.


def timed_lift(player):
    """Share of the lift, 0 to 1: up and down again before contact, and once more after it.

    preview_drawing has already put the player on the sword's art clock, so the
    contact marks here are the sword's. Contact itself always returns exactly 0.
    """
    if not straight_up_lance(player) or not player.attack_time:
        return 0
    spec, progress = player.weapon, player.attack_elapsed/player.attack_duration
    if progress < SLASH_DAMAGE_START:
        length, share = spec.anticipation_ms, progress/SLASH_DAMAGE_START
    elif progress > SLASH_DAMAGE_END:
        length, share = spec.recovery_ms, (progress-SLASH_DAMAGE_END)/(1-SLASH_DAMAGE_END)
    else:
        return 0
    return max(0, min(1, share*length/LIFT_RAMP_MS, (1-share)*length/LIFT_RAMP_MS))


@contextmanager
def lance_lift(mode="always"):
    """Raise the upward lance: "off", "timed" (never during contact) or "always"."""
    only = {"off": lambda player: 0, "timed": timed_lift, "always": straight_up_lance}[mode]
    with weapon_offset(*LANCE_LIFT, only=only):
        yield


@contextmanager
def weapon_offset(dx, dy, only=None):
    """Move the drawn arm and weapon by native pixels. Hits and effects never follow.

    dx points away from the body, so it is mirrored when the player faces left.
    only can limit the move to some moments. It receives the player and returns
    True, False or a share between 0 and 1.
    """
    art = lg.steel
    original = art.blit

    def blit(dst, key, pos, z=1, *args, **kwargs):
        player = art.subject
        share = (1 if only is None else only(player)) if key in HELD_SHEETS else 0
        if share:
            ax, ay = player.attack_direction if player.attack_time else (player.aim_x, player.aim_y)
            side = -1 if ax-ay < -1e-7 else 1
            pos = pos[0]+side*round(dx*share)*z, pos[1]+round(dy*share)*z
        return original(dst, key, pos, z, *args, **kwargs)
    with patch.object(art, "blit", blit):
        yield


def lab_camera(game, zoom=1):
    cam = lg.play_camera()
    cam.set_zoom(zoom)
    cam.center_on(game.player.x, game.player.y)
    cam.x, cam.y = round(cam.x), round(cam.y)
    return cam


def mouse_for(cam, player, direction, distance=4):
    """Screen pixel whose inverse projection aims along this world direction."""
    x, y = cam.world_to_screen(player.x+direction[0]*distance, player.y+direction[1]*distance)
    return round(x), round(y+cam.zoomed_half_height-14*cam.zoom)


def aim_from(cam, mouse):
    """The same inverse projection as main(): from the arm pivot, not the feet."""
    return cam.screen_to_map(mouse[0], mouse[1]-cam.zoomed_half_height+14*cam.zoom)


def ground(cam, points):
    offset = round(cam.zoomed_half_height)
    return [(x, y+offset) for x, y in (lg.render_world_to_screen(*p, cam) for p in points)]


def draw_shapes(game, cam):
    """The real hit shape and target circles, on top so that walls cannot hide them."""
    status = lab_status(game)
    live = status["phase"] == "active"
    pygame.draw.polygon(lg.screen, (244, 255, 255) if live else lg.CYAN,
                        ground(cam, weapons.outline(game.player)), 2 if live else 1)
    for enemy in game.enemies:
        circle = [(enemy.x+math.cos(a*math.tau/16)*enemy.radius,
                   enemy.y+math.sin(a*math.tau/16)*enemy.radius) for a in range(16)]
        color = (255, 213, 121) if enemy in game.player.slash_hits else (204, 228, 232)
        pygame.draw.polygon(lg.screen, color, ground(cam, circle), 1)


def write(text, x, y, color=(204, 228, 232)):
    lg.screen.blit(lg.steel.fonts[1].render(text, False, color), (x, y))


def draw_panel(game, note=""):
    s = lab_status(game)
    lg.steel.panel(lg.screen, pygame.Rect(8, 8, 214, 100))
    for i, line in enumerate((
            f"{s['weapon'].upper()}   {'APPROVED' if game.player.weapon.approved else 'DRAFT NUMBERS'}",
            f"PHASE {s['phase'].upper()}",
            f"TIME {s['elapsed_ms']:5.0f} / {s['total_ms']:.0f} MS",
            f"ANGLE {s['angle']:5.1f}   {s['swing'].upper()}",
            f"COMBO {s['combo']}   COOLDOWN {s['cooldown_ms']:4.0f} MS",
            f"HITS {s['hits']}",
            f"SCENE {game.scene.upper()}   UPGRADE {(game.upgrade or 'none').upper()}")):
        write(line, 16, 15+12*i, (72, 222, 228) if i == 0 else (204, 228, 232))
    write("WEAPON LAB - NOT THE GAME"+(f"   {note}" if note else ""), 232, 14, (255, 213, 121))


def draw_lab(game, render, cam, dt, *, debug=True, clean=False, still=False, note=""):
    """One lab frame. A clean frame has no text, cursor or shapes."""
    with preview_drawing(outline=False), patch.object(lg, "draw_hud", lambda *a: None):
        lg.draw_playfield(game, render, cam, dt, "preview" if still or clean else None,
                          False, False, False, game.player.clock)
    if clean:
        return
    if debug:
        draw_shapes(game, cam)
        draw_panel(game, note)
    else:
        write(f"WEAPON LAB   {game.player.weapon.id.upper()}   F1 DEBUG", 8, 8, (255, 213, 121))


def lab_frame(scene, key, direction, *, until=None, dash=False, upgrade=None, zoom=1,
              sector="cold", **options):
    """Swing once and draw the moment asked for.

    direction is a screen direction name or a world angle in degrees.
    until is a swing progress from 0 to 1. The default is the middle of contact.
    The aim goes through a mouse position, exactly as in play.
    """
    game = LabGame(scene, key, upgrade)
    spec, player = game.player.weapon, game.player
    until = (spec.active_start+spec.active_end)/2 if until is None else until
    if isinstance(direction, str):
        bearing = world_direction(*SCREEN_DIRECTIONS[direction])
    else:
        bearing = math.cos(math.radians(direction)), math.sin(math.radians(direction))
    mouse = mouse_for(lab_camera(game, zoom), player, bearing)
    first = True
    while first or player.attack_elapsed/player.attack_duration < until:
        game.update_player(1/240, (0, 0), first, aim_from(lab_camera(game, zoom), mouse), dash and first)
        first = False
    draw_lab(game, lab_map(game, sector), lab_camera(game, zoom), 1/60, still=True, **options)
    return game, mouse


def save_picture(path):
    """Native, exact 2x and gray copies of the current frame."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pygame.image.save(lg.screen, str(path))
    pygame.image.save(pygame.transform.grayscale(lg.screen), str(path.with_name(path.stem+"_gray.png")))


def scene_shots(folder, offset=(8, -10)):
    """Every test scene, plus the vertical thrust with and without a moved weapon."""
    folder = Path(folder)
    for key in LAB_WEAPONS:
        for name, scene, direction in (
                ("ring", "ring", "right"), ("line", "line", "right"), ("cover", "cover", "up"),
                ("wall_blocked", "wall", 0), ("wall_open", "wall", 180),
                ("corner_blocked", "corner", 37.6), ("corner_open", "corner", 142.4)):
            lab_frame(scene, key, direction)
            save_picture(folder/f"lab_{key}_{name}.png")
        lab_frame("ring", key, "right", clean=True)
        save_picture(folder/f"clean_{key}.png")
    for name, move in (("control", (0, 0)), ("placeholder_offset", offset)):
        with weapon_offset(*move):
            for suffix, clean in (("", False), ("_clean", True)):
                _, mouse = lab_frame("open", "rail_lance", "up", clean=clean)
                save_picture(folder/f"thrust_up_{name}{suffix}.png")
        print("Vertical thrust", name, "weapon offset", move, "mouse", mouse)
    print("Saved scenes in", folder)


def run_lab(args):
    """Open the interactive test room, with the live kit put back afterwards."""
    from tools.art_preview import Wardrobe
    lg.init_display(42)
    live = lg.steel
    with tempfile.TemporaryDirectory() as scratch:
        wardrobe = Wardrobe(args.package, scratch)
        for error in wardrobe.review.errors:
            print("ERROR", error)
        for item in wardrobe.review.items.values():
            print("preview" if item.key in wardrobe.accepted else "BLOCKED", item.key, *item.problems)
        try:
            return lab_loop(args, wardrobe)
        finally:
            lg.steel = live


def lab_loop(args, wardrobe):
    """One simulated clock drives both damage and drawing."""
    pygame.display.set_caption("Last Echo - weapon lab (not the game)")
    weapon, scene, upgrade = args.weapon or LAB_WEAPONS[0], args.scene, None
    sector = args.sector
    debug, clean, paused, auto, speed = True, args.clean, False, False, 1.0
    actor = room = bool(args.package)
    study, lift = args.study, args.lift
    zoom, frame, running = 1, 0, True

    def reset():
        lg.steel, warnings = wardrobe.wear(weapon, actor, room, sector, study)
        game = LabGame(scene, weapon, upgrade)
        return game, lab_map(game, sector), warnings
    game, render, warnings = reset()
    while running and (args.frames is None or frame < args.frames):
        frame += 1
        dt = min(.05, lg.clock.tick(60)/1000)*speed
        clicked = dash = step = capture = False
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
                elif key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    weapon = LAB_WEAPONS[key-pygame.K_1]
                    game, render, warnings = reset()
                elif key == pygame.K_r:
                    game, render, warnings = reset()
                elif key == pygame.K_TAB:
                    names = list(LAB_SCENES)
                    scene = names[(names.index(scene)+1) % len(names)]
                    game, render, warnings = reset()
                elif key == pygame.K_u:
                    upgrade = LAB_UPGRADES[(LAB_UPGRADES.index(upgrade)+1) % len(LAB_UPGRADES)]
                    game, render, warnings = reset()
                elif key == pygame.K_e:
                    sector = SECTORS[(SECTORS.index(sector)+1) % len(SECTORS)]
                    game, render, warnings = reset()
                elif key in (pygame.K_b, pygame.K_k):
                    actor, room = actor ^ (key == pygame.K_b), room ^ (key == pygame.K_k)
                    game, render, warnings = reset()
                elif key == pygame.K_t:
                    study = not study
                    game, render, warnings = reset()
                elif key == pygame.K_l:
                    lift = LIFT_MODES[(LIFT_MODES.index(lift)+1) % len(LIFT_MODES)]
                elif key == pygame.K_v:
                    speed = {1.0: .25, .25: .1, .1: 1.0}[speed]
                elif key == pygame.K_SPACE:
                    dash = True
                elif key == pygame.K_F1:
                    debug = not debug
                elif key == pygame.K_c:
                    clean = not clean
                elif key == pygame.K_g:
                    auto = not auto
                elif key == pygame.K_p:
                    paused = not paused
                elif key == pygame.K_n:
                    paused = step = True
                elif key == pygame.K_F12:
                    capture = True
        player = game.player
        cam = lab_camera(game, zoom)
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d])-int(keys[pygame.K_a])
        dy = int(keys[pygame.K_s])-int(keys[pygame.K_w])
        length = math.hypot(dx, dy) or 1
        move = (dx/length+2*dy/length)/2, (2*dy/length-dx/length)/2
        player.visual_running = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        aim, press = aim_from(cam, lg.pointer()), clicked or pygame.mouse.get_pressed()[0]
        if auto:
            # Each direction gets one second of simulated time.
            name = list(SCREEN_DIRECTIONS)[int(player.clock) % 8]
            aim, press = aim_from(cam, mouse_for(cam, player, world_direction(*SCREEN_DIRECTIONS[name]))), True
        if not paused or step:
            game.update(1/60 if step else dt, move, press, aim, dash)
        cam = lab_camera(game, zoom)
        note = ("PAUSED" if paused else "")+(f"  SPEED {speed:g}" if speed != 1 else "")
        note += "" if sector == "cold" else f"  SECTOR {sector.upper()}"
        if lg.steel is not wardrobe.live:
            note += "  PREVIEW ART, NOT LIVE"
        note += f"  LIFT {lift.upper()}" if lift != "off" and weapon == "rail_lance" else ""
        with lance_lift(lift):
            if capture:
                draw_lab(game, render, cam, 0, clean=True)
                save_picture(Path(args.captures)/f"{weapon}_{scene}_{time.strftime('%H%M%S')}_{frame}.png")
            draw_lab(game, render, cam, 0 if paused and not step else dt, debug=debug, clean=clean, note=note)
        # A held or missing character stays visible as a warning, even in a clean view.
        for i, line in enumerate(textwrap.wrap("  ".join(warnings), 100)):
            write(line, 8, lg.SCREEN_HEIGHT-71+11*i, (231, 66, 74))
        if debug and not clean:
            for i, line in enumerate(LAB_HELP.splitlines()):
                write(line, 8, lg.SCREEN_HEIGHT-35+11*i, (135, 167, 184))
        lg.present()
    pygame.quit()
    return game


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                     epilog="Lab keys: "+" ".join(LAB_HELP.split()))
    parser.add_argument("--weapon", choices=weapons.WEAPONS,
                        help=f"default {weapons.DEFAULT_WEAPON}; with --shots, default all lab weapons")
    parser.add_argument("--shots", help="write the eight-direction board here and exit")
    parser.add_argument("--lab", action="store_true", help="open the weapon test room")
    parser.add_argument("--scene", choices=LAB_SCENES, default="ring", help="first lab scene")
    parser.add_argument("--sector", choices=SECTORS, default="cold",
                        help="first lab sector; preview rooms show only in their own")
    parser.add_argument("--study", action="store_true",
                        help="hold a draft's ready art through contact when it has no energized sheet")
    parser.add_argument("--lift", nargs="?", choices=LIFT_MODES, const="timed", default="off",
                        help="raised grip for the upward lance; timed leaves contact alone")
    parser.add_argument("--clean", action="store_true", help="start the lab without text or shapes")
    parser.add_argument("--captures", default="build/lab_captures", help="folder for F12 pictures")
    parser.add_argument("--package", action="append", default=[],
                        help="a local art package for the lab; repeat for more than one")
    parser.add_argument("--frames", type=int, help="close the lab after this many frames")
    args, rest = parser.parse_known_args()
    os.environ["LAST_ECHO_ART"] = "steel"
    if args.package and not args.lab:
        parser.error("--package needs --lab")
    if args.shots:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        for key in [args.weapon] if args.weapon else LAB_WEAPONS:
            board(key, args.shots)
        if not args.weapon:
            scene_shots(args.shots)
        return
    if args.lab:
        if args.weapon and args.weapon not in LAB_WEAPONS:
            parser.error(f"{args.weapon} is data only in the lab")
        run_lab(args)
        return
    weapon = args.weapon or weapons.DEFAULT_WEAPON

    def game(*a, **k):
        return WeaponGame(*a, weapon=weapon, **k)
    sys.argv = ["last_echo_game.py", *rest]
    with preview_drawing(), patch.object(lg, "Game", game), \
            patch.object(lg, "save", lambda data: None):
        asyncio.run(lg.main())


if __name__ == "__main__":
    main()
