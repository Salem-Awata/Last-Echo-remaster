"""Opt-in weapon preview. Nothing here is reachable from the game itself.

    python -m tools.weapon_lab --weapon stackbreaker            # play it (Steel)
    python -m tools.weapon_lab --weapon rail_lance --shots DIR  # eight-direction board

Draft weapons use the sword's art, with the real hit shape drawn on the floor.
The local profile and scores are never written.
"""
import argparse
import asyncio
from contextlib import contextmanager
import copy
import math
import os
from pathlib import Path
import sys
from unittest.mock import patch

import pygame

import last_echo_game as lg
from last_echo import weapons
from last_echo.collision import slide_move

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
        player.special = bool(player.combo_timer and player.dash_time)
        player.swing = ("DashAttack" if player.dash_time > 0 else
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
        player.swing_reach = player.reach*(spec.dash_reach if player.dash_time else 1.0)
        repeats = player.echo if player.swing == "Attack3" else player.trail if player.dash_time else 0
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


@contextmanager
def preview_drawing():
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
        pygame.draw.polygon(lg.screen, lg.CYAN if live else (103, 137, 160), points, 2 if live else 1)
        player.attack_elapsed = weapons.art_progress(spec, progress)*player.attack_duration
        try:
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


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--weapon", choices=weapons.WEAPONS, default=weapons.DEFAULT_WEAPON)
    parser.add_argument("--shots", help="write the eight-direction board here and exit")
    args, rest = parser.parse_known_args()
    os.environ["LAST_ECHO_ART"] = "steel"
    if args.shots:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        board(args.weapon, args.shots)
        return

    def game(*a, **k):
        return WeaponGame(*a, weapon=args.weapon, **k)
    sys.argv = ["last_echo_game.py", *rest]
    with preview_drawing(), patch.object(lg, "Game", game), \
            patch.object(lg, "save", lambda data: None):
        asyncio.run(lg.main())


if __name__ == "__main__":
    main()
