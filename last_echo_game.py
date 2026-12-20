"""
LAST ECHO - Isometric Wave Combat Prototype
=============================================

Playable prototype built on the procedural map generator (mapgen.py).
Concept reference: isometric wave shooter - mouse-aimed energy shots,
enemies that path toward the player, HP bars, wave counter, score.

Controls:
    WASD        - move
    Mouse       - aim
    Left click  - hold to shoot (or SPACE)
    M           - toggle map overview
    Mouse wheel - zoom
    F1          - debug overlay (logical obstacle blocks)
    F9          - dev reload of the current seed/wave
    T           - dev cycle through the five inspection templates
    R           - retry (on game over)
    ESC         - quit

Usage:
    python last_echo_game.py              # random seed
    python last_echo_game.py 12345        # fixed seed
    python last_echo_game.py --seed 12345 --wave 5
    python last_echo_game.py --seed 12345 --wave 7 --template reactor
"""

import asyncio
import math
import os
import random
import sys

import pygame

from camera import Camera
from iso_projection import (
    HALF_HEIGHT, HALF_WIDTH, SCREEN_HEIGHT, SCREEN_WIDTH, TILE_HEIGHT,
)
from mapgen import (
    CORRIDOR, EMPTY, ROOM, SPECIAL, WALKABLE,
    GeneratorConfig, MapGenerator, astar_path, rooms_for_wave,
)
from templates import TEMPLATES

PLAYER_RADIUS = 0.18
PLAYER_SPRITE_PATH = "assets/player/blind_huntress_sheet.png"
PLAYER_SPRITE_CELL_SIZE = 96
PLAYER_SPRITE_ZOOM_BUCKETS = (
    0.15, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.6, 3.0, 4.0, 5.0,
)
PLAYER_SPRITE_SOURCE_HEIGHT = 39
PLAYER_SPRITE_HEIGHT_TILES = 1.5
PLAYER_SPRITE_ANIMATIONS = {
    "idle": (0, 12),
    "walk": (1, 8),
    "death": (2, 10),
}
PLAYER_SPRITE_FRAME_SECONDS = {
    "idle": 0.12,
    "walk": 0.08,
    "death": 0.12,
}

PROJECTILE_SPEED = 14.0
PROJECTILE_LIFE = 1.2

ROOM_TYPE_COLORS = {
    "start": (56, 88, 44),
    "boss": (92, 36, 36),
    "treasure": (84, 68, 32),
    "arena": (26, 50, 68),
    "hub": (30, 58, 74),
    "lab": (44, 42, 66),
}
CORRIDOR_COLOR = (52, 78, 100)
DEBUG_CORRIDOR_COLOR = (40, 90, 140)
DEBUG_ROOM_PALETTE = [
    (50, 90, 60), (70, 70, 100), (90, 70, 50), (50, 80, 90),
    (80, 50, 70), (60, 85, 85), (85, 85, 50), (55, 60, 95),
]

# F1 debug mode paints the logical obstacle flags as colored isometric
# blocks, so the stamped templates are visible without real sprites.
DEBUG_BLOCK_COLORS = {
    "wall": (120, 130, 150),
    "pillar": (160, 120, 200),
    "cover": (80, 150, 170),
    "destructible_crate": (180, 130, 70),
    "destructible_barrel": (210, 80, 60),
}
DEBUG_BLOCK_HEIGHT = {  # fraction of the normal wall height
    "wall": 1.0, "pillar": 1.0, "cover": 0.35,
    "destructible_crate": 0.7, "destructible_barrel": 0.7,
}
DEBUG_HAZARD_COLOR = (170, 100, 40)


# ===========================================================================
# Game logic (no Pygame calls - headless testable)
# ===========================================================================

class Player:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.max_health = 100
        self.health = 100
        self.speed = 4.0
        self.radius = PLAYER_RADIUS
        self.fire_rate = 0.22
        self.shoot_timer = 0.0
        self.damage = 12
        self.aim_x, self.aim_y = 1.0, 0.0
        self.moving = False
        self.animation_time = 0.0
        self.death_time = 0.0


class Enemy:
    def __init__(self, x, y, wave):
        self.x, self.y = float(x), float(y)
        self.max_health = 30 + wave * 15
        self.health = self.max_health
        self.speed = min(3.0, 1.5 + wave * 0.08)
        self.damage = 8
        self.radius = 0.26
        self.attack_timer = 0.0
        self.path = []
        self.repath_timer = 0.0
        self.hit_flash = 0.0


class Projectile:
    def __init__(self, x, y, dx, dy, damage):
        self.x, self.y = x, y
        self.dx, self.dy = dx, dy
        self.damage = damage
        self.life = PROJECTILE_LIFE


class Effect:
    """Short-lived visual effect (muzzle flash, hit spark, explosion)."""

    def __init__(self, x, y, color, radius=0.3, life=0.25, growth=1.5):
        self.x, self.y = x, y
        self.color = color
        self.radius = radius
        self.life = life
        self.max_life = life
        self.growth = growth


def make_generator_config(wave=None, template_override=None):
    if wave is not None:
        config = GeneratorConfig(room_count=rooms_for_wave(wave), wave=wave)
    else:
        # Default game: random room count, wave-1 templates.
        config = GeneratorConfig(wave=1)
    if template_override:
        config.template_override = template_override
    return config


class Game:
    def __init__(self, seed, wave=None, template_override=None, generator=None):
        if generator is None:
            config = make_generator_config(wave, template_override)
            generator = MapGenerator(config)
            generator.generate(seed)
        self.generator = generator
        self.grid = self.generator.grid
        self.rooms = self.generator.rooms
        self.seed = seed
        self.rng = random.Random(seed)
        self.next_wave_generator = None
        self.next_wave_pending = False
        self.next_wave_error = ""

        spawn_x, spawn_y = self.generator.spawn
        self.player = Player(spawn_x, spawn_y)
        self.enemies = []
        self.projectiles = []
        self.effects = []
        self.score = 0
        self.wave = 0
        self.wave_break = 0.0
        self.state = "playing"
        self.spawn_wave(max(1, wave or self.generator.config.wave or 1))

    def adopt_generator(self, generator):
        """Use a prepared map for the next wave, preserving player progress."""
        self.generator = generator
        self.grid = generator.grid
        self.rooms = generator.rooms
        self.player.x, self.player.y = map(float, generator.spawn)
        self.enemies = []
        self.projectiles = []
        self.effects = []

    # ------------------------------------------------------------- spawning

    def spawn_wave(self, number):
        self.wave = number
        self.wave_break = 0.0
        self.next_wave_error = ""
        count = 2 + number
        for _ in range(count):
            pos = self.find_spawn_point()
            if pos is not None:
                self.enemies.append(Enemy(pos[0], pos[1], number))

    def find_spawn_point(self):
        """Random room cell far from the player."""
        px, py = self.player.x, self.player.y
        candidates = [r for r in self.rooms if r.room_type != "start"]
        if not candidates:
            candidates = self.rooms
        for _ in range(200):
            room = self.rng.choice(candidates)
            x = self.rng.randint(room.x, room.x + room.w - 1)
            y = self.rng.randint(room.y, room.y + room.h - 1)
            if not self.grid.is_walkable(x, y):
                continue
            if abs(x - px) + abs(y - py) < 8:
                continue
            return (x, y)
        return None

    # -------------------------------------------------------------- updating

    def walkable_at(self, x, y, radius=PLAYER_RADIUS):
        for dc in (-radius, radius):
            for dr in (-radius, radius):
                if not self.grid.is_walkable(round(x + dc), round(y + dr)):
                    return False
        return True

    def update(self, dt, move, shoot, aim):
        self.player.animation_time += dt
        if self.state != "playing":
            self.player.death_time += dt
            return
        self.update_player(dt, move, shoot, aim)
        self.update_enemies(dt)
        self.update_projectiles(dt)
        self.update_effects(dt)
        self.check_wave(dt)

    def update_player(self, dt, move, shoot, aim):
        player = self.player
        old_x, old_y = player.x, player.y
        mc, mr = move
        if mc and mr:
            inv = 0.70710678
            mc *= inv
            mr *= inv
        nx = player.x + mc * player.speed * dt
        if self.walkable_at(nx, player.y):
            player.x = nx
        ny = player.y + mr * player.speed * dt
        if self.walkable_at(player.x, ny):
            player.y = ny
        player.moving = math.hypot(player.x - old_x, player.y - old_y) > 0.0001

        # Aim toward the mouse position in grid space.
        ax, ay = aim[0] - player.x, aim[1] - player.y
        length = math.hypot(ax, ay)
        if length > 0.01:
            player.aim_x, player.aim_y = ax / length, ay / length

        player.shoot_timer = max(0.0, player.shoot_timer - dt)
        if shoot and player.shoot_timer <= 0:
            player.shoot_timer = player.fire_rate
            sx = player.x + player.aim_x * 0.4
            sy = player.y + player.aim_y * 0.4
            self.projectiles.append(
                Projectile(sx, sy, player.aim_x, player.aim_y, player.damage))
            self.effects.append(Effect(sx, sy, (120, 230, 255), 0.18, 0.12))

    def update_enemies(self, dt):
        player = self.player
        pcell = (round(player.x), round(player.y))
        for enemy in self.enemies:
            enemy.attack_timer = max(0.0, enemy.attack_timer - dt)
            enemy.hit_flash = max(0.0, enemy.hit_flash - dt)
            dist = math.hypot(player.x - enemy.x, player.y - enemy.y)

            if dist < 0.55:
                if enemy.attack_timer <= 0:
                    enemy.attack_timer = 1.0
                    player.health -= enemy.damage
                    self.effects.append(
                        Effect(player.x, player.y, (255, 80, 80), 0.35, 0.3))
                    if player.health <= 0:
                        player.health = 0
                        self.state = "gameover"
                continue

            enemy.repath_timer -= dt
            ecell = (round(enemy.x), round(enemy.y))
            if enemy.repath_timer <= 0 or not enemy.path:
                enemy.repath_timer = 0.4 + self.rng.random() * 0.2
                if ecell != pcell and self.grid.is_walkable(*ecell):
                    enemy.path = astar_path(self.grid, ecell, pcell) or []

            if len(enemy.path) > 1:
                tx, ty = enemy.path[1]
                dx, dy = tx - enemy.x, ty - enemy.y
                d = math.hypot(dx, dy)
                if d < 0.15:
                    enemy.path.pop(0)
                elif d > 0.001:
                    enemy.x += dx / d * enemy.speed * dt
                    enemy.y += dy / d * enemy.speed * dt
            elif dist > 0.01:
                enemy.x += (player.x - enemy.x) / dist * enemy.speed * dt
                enemy.y += (player.y - enemy.y) / dist * enemy.speed * dt

    def update_projectiles(self, dt):
        remaining = []
        for proj in self.projectiles:
            proj.x += proj.dx * PROJECTILE_SPEED * dt
            proj.y += proj.dy * PROJECTILE_SPEED * dt
            proj.life -= dt
            if proj.life <= 0 or not self.grid.is_walkable(round(proj.x), round(proj.y)):
                self.effects.append(Effect(proj.x, proj.y, (90, 160, 200), 0.15, 0.15))
                continue
            hit = None
            for enemy in self.enemies:
                if math.hypot(proj.x - enemy.x, proj.y - enemy.y) < enemy.radius + 0.15:
                    hit = enemy
                    break
            if hit is not None:
                hit.health -= proj.damage
                hit.hit_flash = 0.15
                self.effects.append(Effect(proj.x, proj.y, (255, 200, 90), 0.2, 0.2))
                if hit.health <= 0:
                    self.enemies.remove(hit)
                    self.score += 100
                    self.effects.append(Effect(hit.x, hit.y, (255, 120, 60), 0.5, 0.4, 2.5))
                continue
            remaining.append(proj)
        self.projectiles = remaining

    def update_effects(self, dt):
        for effect in self.effects:
            effect.life -= dt
            effect.radius += effect.growth * dt
        self.effects = [e for e in self.effects if e.life > 0]

    def check_wave(self, dt):
        if self.enemies:
            return
        if self.wave_break <= 0:
            self.wave_break = 3.0
            self.score += 250
            return
        if self.next_wave_pending and self.next_wave_generator is None:
            # Keep the intro screen up until the prepared map is ready.
            self.wave_break = 0.05
            return
        self.wave_break -= dt
        if self.wave_break <= 0:
            if self.next_wave_generator is not None:
                self.adopt_generator(self.next_wave_generator)
                self.next_wave_generator = None
            self.next_wave_pending = False
            self.spawn_wave(self.wave + 1)


# ===========================================================================
# Isometric rendering
# ===========================================================================

def parse_args(argv):
    seed = None
    wave = None
    i = 0
    while i < len(argv):
        if argv[i] == "--wave" and i + 1 < len(argv):
            wave = int(argv[i + 1])
            i += 2
        elif argv[i] == "--seed" and i + 1 < len(argv):
            seed = int(argv[i + 1])
            i += 2
        elif argv[i].lstrip("-").isdigit():
            seed = int(argv[i])
            i += 1
        else:
            i += 1
    if seed is None:
        seed = random.randrange(0, 2**31)
    return seed, wave


def parse_template_override(argv):
    """Return a validated --template KEY for dev map inspection."""
    if "--template" in argv:
        index = argv.index("--template")
        if index + 1 < len(argv) and argv[index + 1] in TEMPLATES:
            return argv[index + 1]
    return None


# (template key, representative wave) used by the T inspection hotkey.
TEMPLATE_PRESETS = (
    ("foundry", 3),
    ("reactor", 7),
    ("depot", 13),
    ("killbox", 17),
    ("boss", 10),
)


def next_template_preset(current):
    """Cycle through the five templates, starting at foundry if unset."""
    keys = [key for key, _wave in TEMPLATE_PRESETS]
    if current not in keys:
        return TEMPLATE_PRESETS[0]
    return TEMPLATE_PRESETS[(keys.index(current) + 1) % len(keys)]


# Display-related globals. They stay None at import time and are created
# ONCE by init_display() (called from main). Importing this module must
# have NO side effects: no window, no fonts, no argument parsing.
screen = None
clock = None
title_font = None
font = None
small_font = None
big_font = None
background = None
player_sprite_sheet = None
player_sprite_frames = {}
player_sprite_cache = {}

cyan = (71, 221, 242)
gold = (255, 204, 91)
line_color = (46, 79, 98)
wall_top = (71, 96, 116)
wall_left = (34, 52, 70)
wall_right = (48, 72, 90)


def add_soft_light(surface, center, color, radius):
    glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for size in range(radius, 0, -4):
        alpha = (radius - size) * 22 // radius
        pygame.draw.circle(glow, (*color, alpha), (radius, radius), size)
    surface.blit(glow, (center[0] - radius, center[1] - radius))


def make_background():
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    for y in range(SCREEN_HEIGHT):
        shade = y * 12 // SCREEN_HEIGHT
        pygame.draw.line(surface, (8 + shade // 2, 15 + shade, 29 + shade),
                         (0, y), (SCREEN_WIDTH, y))
    add_soft_light(surface, (240, 280), (99, 73, 158), 260)
    add_soft_light(surface, (1040, 330), (33, 143, 166), 290)
    stars = random.Random(7)
    for _ in range(150):
        x = stars.randrange(SCREEN_WIDTH)
        y = stars.randrange(110, 690)
        brightness = stars.randrange(55, 125)
        pygame.draw.circle(surface, (brightness // 2, brightness, brightness + 20),
                           (x, y), 1)
    return surface


def load_player_sprite():
    global player_sprite_sheet, player_sprite_frames, player_sprite_cache
    player_sprite_sheet = None
    player_sprite_frames = {}
    player_sprite_cache = {}
    try:
        sheet = pygame.image.load(PLAYER_SPRITE_PATH).convert_alpha()
    except (OSError, pygame.error):
        return
    player_sprite_sheet = sheet
    for state, (row, count) in PLAYER_SPRITE_ANIMATIONS.items():
        frames = []
        for column in range(count):
            rect = pygame.Rect(
                column * PLAYER_SPRITE_CELL_SIZE,
                row * PLAYER_SPRITE_CELL_SIZE,
                PLAYER_SPRITE_CELL_SIZE,
                PLAYER_SPRITE_CELL_SIZE,
            )
            frames.append(sheet.subsurface(rect).copy())
        player_sprite_frames[state] = frames


def player_sprite_state(player):
    if player.health <= 0:
        return "death"
    if player.moving:
        return "walk"
    return "idle"


def player_sprite_frame_index(player, state):
    _, count = PLAYER_SPRITE_ANIMATIONS[state]
    duration = PLAYER_SPRITE_FRAME_SECONDS[state]
    if state == "death":
        return min(int(player.death_time / duration), count - 1)
    return int(player.animation_time / duration) % count


def get_player_sprite(player, zoom):
    state = player_sprite_state(player)
    frames = player_sprite_frames.get(state)
    if not frames:
        return None
    frame_index = player_sprite_frame_index(player, state)
    zoom_key = min(PLAYER_SPRITE_ZOOM_BUCKETS, key=lambda value: abs(value - zoom))
    key = (state, frame_index, zoom_key)
    if key not in player_sprite_cache:
        scale = (
            PLAYER_SPRITE_HEIGHT_TILES * TILE_HEIGHT * zoom_key
            / PLAYER_SPRITE_SOURCE_HEIGHT
        )
        width = max(1, round(PLAYER_SPRITE_CELL_SIZE * scale))
        height = max(1, round(PLAYER_SPRITE_CELL_SIZE * scale))
        scaled = pygame.transform.scale(frames[frame_index], (width, height))
        player_sprite_cache[key] = (scaled, width, height)
    return player_sprite_cache[key]


def init_display():
    """Create the window, clock, fonts and background exactly once.

    Called from main() (and from tests). Keeping this out of module level
    means importing last_echo_game has no side effects, which matters for
    tests and for web builds (Pygbag).
    """
    global screen, clock, title_font, font, small_font, big_font, background
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    title_font = pygame.font.Font(None, 44)
    font = pygame.font.Font(None, 28)
    small_font = pygame.font.Font(None, 20)
    big_font = pygame.font.Font(None, 64)
    background = make_background()
    load_player_sprite()


def on_screen(sx, sy, margin=180):
    return -margin <= sx <= SCREEN_WIDTH + margin and -margin <= sy <= SCREEN_HEIGHT + margin


def diamond_points(x, y, cam):
    hw = round(cam.zoomed_half_width)
    hh = round(cam.zoomed_half_height)
    th = round(cam.zoomed_tile_height)
    return [(x, y), (x + hw, y + hh), (x, y + th), (x - hw, y + hh)]


def inset_points(points, center_x, center_y, amount):
    return [(round(center_x + (x - center_x) * amount),
             round(center_y + (y - center_y) * amount)) for x, y in points]


def draw_floor(sx, sy, color, is_door, pulse, cam):
    x, y = round(sx), round(sy)
    points = diamond_points(x, y, cam)
    pygame.draw.polygon(screen, color, points)
    pygame.draw.polygon(screen, line_color, points, 1)
    center_y = y + round(cam.zoomed_half_height)
    if is_door:
        light = (45, 154 + pulse, 183 + pulse)
        pygame.draw.polygon(screen, (19, 91, 117), inset_points(points, x, center_y, 0.8))
        pygame.draw.polygon(screen, light, inset_points(points, x, center_y, 0.7), 3)
    else:
        inner = inset_points(points, x, center_y, 0.82)
        pygame.draw.line(screen, (40, 72, 90), inner[0], inner[1], 1)


def draw_wall(sx, sy, cam):
    x, y = round(sx), round(sy)
    base = diamond_points(x, y, cam)
    top = [(px, py - cam.wall_height) for px, py in base]
    left_side = [top[3], top[2], base[2], base[3]]
    right_side = [top[1], top[2], base[2], base[1]]
    pygame.draw.polygon(screen, wall_left, left_side)
    pygame.draw.polygon(screen, wall_right, right_side)
    pygame.draw.polygon(screen, wall_top, top)
    pygame.draw.polygon(screen, (94, 125, 143), top, 1)


def _shade(color, factor):
    return tuple(max(0, min(255, round(c * factor))) for c in color)


def draw_block(sx, sy, cam, color, height_factor=1.0):
    """Debug isometric cube for one logical obstacle cell (F1 mode).

    Same diamond footprint as a wall tile, but with a custom color and
    height so cover looks low and crates/barrels look in between.
    """
    x, y = round(sx), round(sy)
    base = diamond_points(x, y, cam)
    height = max(2, round(cam.wall_height * height_factor))
    top = [(px, py - height) for px, py in base]
    left_side = [top[3], top[2], base[2], base[3]]
    right_side = [top[1], top[2], base[2], base[1]]
    pygame.draw.polygon(screen, _shade(color, 0.55), left_side)
    pygame.draw.polygon(screen, _shade(color, 0.75), right_side)
    pygame.draw.polygon(screen, color, top)
    pygame.draw.polygon(screen, _shade(color, 1.25), top, 1)


def draw_player(player, cam):
    s = cam.zoom
    sx, sy = cam.world_to_screen(player.x, player.y)
    x = round(sx)
    y = round(sy + cam.zoomed_half_height)
    # Aim indicator: gun barrel toward the mouse.
    gx = x + round(player.aim_x * 26 * s)
    gy = y - round(17 * s) + round(player.aim_y * 13 * s)
    pygame.draw.line(screen, (200, 220, 230), (x, y - round(17 * s)), (gx, gy),
                     max(1, round(3 * s)))
    pygame.draw.ellipse(screen, (12, 27, 39),
                        (x - round(13 * s), y - round(5 * s), round(26 * s), round(10 * s)))
    pygame.draw.ellipse(screen, gold,
                        (x - round(12 * s), y - round(4 * s), round(24 * s), round(8 * s)), 3)
    sprite = get_player_sprite(player, s)
    if sprite is not None:
        image, width, height = sprite
        screen.blit(image, (x - width // 2, y - height))
        return
    pygame.draw.line(screen, (85, 67, 55), (x - round(2 * s), y - round(13 * s)),
                     (x - round(6 * s), y - round(4 * s)), max(1, round(4 * s)))
    pygame.draw.line(screen, (160, 107, 53), (x + round(2 * s), y - round(13 * s)),
                     (x + round(5 * s), y - round(3 * s)), max(1, round(4 * s)))
    suit = [
        (x - round(5 * s), y - round(22 * s)),
        (x + round(4 * s), y - round(23 * s)),
        (x + round(7 * s), y - round(15 * s)),
        (x + round(2 * s), y - round(10 * s)),
        (x - round(5 * s), y - round(13 * s)),
    ]
    pygame.draw.polygon(screen, (173, 108, 48), suit)
    pygame.draw.polygon(screen, gold, suit, max(1, round(3 * s)))
    pygame.draw.ellipse(screen, gold,
                        (x - round(6 * s), y - round(33 * s), round(12 * s), round(12 * s)))
    pygame.draw.ellipse(screen, (24, 75, 96),
                        (x - round(4 * s), y - round(30 * s), round(10 * s), round(5 * s)))
    pygame.draw.line(screen, cyan, (x - round(2 * s), y - round(29 * s)),
                     (x + round(4 * s), y - round(29 * s)), max(1, round(2 * s)))


def draw_enemy(enemy, cam):
    s = cam.zoom
    sx, sy = cam.world_to_screen(enemy.x, enemy.y)
    x = round(sx)
    y = round(sy + cam.zoomed_half_height)
    body = (255, 90, 90) if enemy.hit_flash > 0 else (190, 60, 60)
    pygame.draw.ellipse(screen, (40, 15, 20),
                        (x - round(11 * s), y - round(4 * s), round(22 * s), round(9 * s)))
    pygame.draw.rect(screen, body,
                     (x - round(7 * s), y - round(24 * s), round(14 * s), round(18 * s)),
                     border_radius=max(1, round(3 * s)))
    pygame.draw.circle(screen, (255, 210, 120), (x, y - round(18 * s)), max(1, round(3 * s)))
    pygame.draw.line(screen, (120, 40, 40), (x - round(7 * s), y - round(20 * s)),
                     (x - round(12 * s), y - round(12 * s)), max(1, round(3 * s)))
    pygame.draw.line(screen, (120, 40, 40), (x + round(7 * s), y - round(20 * s)),
                     (x + round(12 * s), y - round(12 * s)), max(1, round(3 * s)))
    if enemy.health < enemy.max_health:
        w = round(24 * s)
        ratio = max(0.0, enemy.health / enemy.max_health)
        pygame.draw.rect(screen, (60, 20, 20),
                         (x - w // 2, y - round(32 * s), w, max(2, round(3 * s))))
        pygame.draw.rect(screen, (255, 80, 80),
                         (x - w // 2, y - round(32 * s), round(w * ratio),
                          max(2, round(3 * s))))


def draw_projectile(proj, cam):
    sx, sy = cam.world_to_screen(proj.x, proj.y)
    x, y = round(sx), round(sy)
    r = max(2, round(4 * cam.zoom))
    pygame.draw.circle(screen, (120, 230, 255), (x, y), r)
    pygame.draw.circle(screen, (230, 250, 255), (x, y), max(1, r // 2))


def draw_effect(effect, cam):
    sx, sy = cam.world_to_screen(effect.x, effect.y)
    ratio = max(0.0, effect.life / effect.max_life)
    color = tuple(round(c * ratio) for c in effect.color)
    r = max(1, round(effect.radius * cam.zoomed_half_width))
    pygame.draw.circle(screen, color, (round(sx), round(sy)), r, 2)


class RenderMap:
    """Precomputed unscaled world-space render data for the generated map."""

    def __init__(self, generator):
        self.generator = generator
        grid = generator.grid
        room_map = {}
        for room in generator.rooms:
            for cell in room.cells():
                room_map[cell] = room
        self.floors = []
        self.walls = []
        self.blocks = []  # (wx, wy, depth, kind) for F1 debug obstacle blocks
        self.content_cells = []  # non-EMPTY cells used by content-aware overview
        for y in range(grid.height):
            for x in range(grid.width):
                cell = grid.get(x, y)
                wx = (x - y) * HALF_WIDTH
                wy = (x + y) * HALF_HEIGHT
                if cell != EMPTY:
                    self.content_cells.append((x, y))
                if cell in WALKABLE:
                    room = room_map.get((x, y))
                    flag = grid.flag_at(x, y)
                    kind = flag.kind if flag is not None else None
                    self.floors.append((wx, wy, cell, room,
                                        (x, y) in generator.doors, kind))
                    if kind in DEBUG_BLOCK_COLORS:
                        self.blocks.append((wx, wy, x + y, kind))
                elif cell == EMPTY and any(
                        grid.get(x + dx, y + dy) in WALKABLE
                        for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                        if (dx, dy) != (0, 0)):
                    self.walls.append((wx, wy, x + y))
        self.walls.sort(key=lambda w: w[2])

    def floor_color(self, cell, room, debug):
        if debug:
            if cell == CORRIDOR:
                return DEBUG_CORRIDOR_COLOR
            if cell == ROOM and room is not None:
                return DEBUG_ROOM_PALETTE[room.id % len(DEBUG_ROOM_PALETTE)]
            if cell == SPECIAL:
                return (120, 110, 40)
        if cell == CORRIDOR:
            return CORRIDOR_COLOR
        if cell == ROOM and room is not None:
            return ROOM_TYPE_COLORS.get(room.room_type, (26, 50, 68))
        return (26, 50, 68)


def draw_hud(game):
    pygame.draw.rect(screen, (13, 30, 46), (22, 20, 300, 156), border_radius=8)
    pygame.draw.rect(screen, (39, 75, 94), (22, 20, 300, 156), 1, border_radius=8)

    hp_ratio = max(0.0, game.player.health / game.player.max_health)
    hp_color = (80, 200, 120) if hp_ratio > 0.5 else (220, 170, 60) if hp_ratio > 0.25 else (220, 70, 70)
    pygame.draw.rect(screen, (40, 20, 25), (36, 30, 268, 18), border_radius=4)
    pygame.draw.rect(screen, hp_color, (36, 30, round(268 * hp_ratio), 18), border_radius=4)
    hp_text = small_font.render(f"HP {game.player.health}/{game.player.max_health}",
                                True, (230, 240, 245))
    screen.blit(hp_text, (40, 32))

    info = small_font.render(f"WAVE {game.wave}   SCORE {game.score}   "
                             f"ENEMIES {len(game.enemies)}", True, cyan)
    screen.blit(info, (36, 60))
    seed_text = small_font.render(f"SEED {game.generator.seed}", True, (150, 180, 195))
    screen.blit(seed_text, (36, 84))
    wave_text = small_font.render("SURVIVE. REPLAY. PREVAIL.", True, (150, 180, 195))
    screen.blit(wave_text, (36, 108))

    if game.generator.config.template_override:
        dev_text = small_font.render(
            f"DEV TEMPLATE {game.generator.config.template_override}  "
            "F9 RELOAD  T NEXT", True, gold)
        screen.blit(dev_text, (36, 132))

    wave_surf = big_font.render(f"WAVE {game.wave}", True, (213, 242, 248))
    screen.blit(wave_surf, (SCREEN_WIDTH // 2 - wave_surf.get_width() // 2, 24))

    if game.wave_break > 0 and game.state == "playing":
        if game.next_wave_pending and game.next_wave_generator is None:
            message = "PREPARING NEXT WAVE..."
        else:
            message = f"WAVE CLEARED!  +250   Next wave in {game.wave_break:.1f}s"
        text = small_font.render(message, True, gold)
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 100))

    pygame.draw.rect(screen, (13, 30, 46), (22, SCREEN_HEIGHT - 58, 640, 36),
                     border_radius=6)
    controls = small_font.render(
        "WASD MOVE   MOUSE AIM   CLICK/SPACE SHOOT   M MAP   F1 DEBUG   ESC QUIT",
        True, (193, 218, 228))
    screen.blit(controls, (34, SCREEN_HEIGHT - 52))

    if game.state == "gameover":
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 5, 10, 180))
        screen.blit(overlay, (0, 0))
        over = big_font.render("GAME OVER", True, (255, 90, 90))
        screen.blit(over, (SCREEN_WIDTH // 2 - over.get_width() // 2,
                           SCREEN_HEIGHT // 2 - 120))
        stats = font.render(f"WAVE REACHED: {game.wave}    SCORE: {game.score}",
                            True, (230, 230, 235))
        screen.blit(stats, (SCREEN_WIDTH // 2 - stats.get_width() // 2,
                            SCREEN_HEIGHT // 2 - 40))
        hint = font.render("R: RETRY    ESC: QUIT", True, cyan)
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2,
                           SCREEN_HEIGHT // 2 + 10))


# ===========================================================================
# Main loop
# ===========================================================================

def next_wave_seed(seed, wave):
    """Derive a stable, independent layout seed for the next wave."""
    return seed + wave * 7919


class MapGenerationJob:
    """One cooperative generation step per call; no threads are used."""

    def __init__(self, seed, wave, template_override=None):
        self.generator = MapGenerator(
            make_generator_config(wave, template_override))
        self.steps = self.generator.iter_generation(seed)
        self.done = False

    def advance(self):
        if self.done:
            return True
        try:
            next(self.steps)
        except StopIteration:
            self.done = True
            return True
        return False


async def load_game_with_intro(seed, wave, template_override=None):
    """Paint a loading screen and generate cooperatively between steps."""
    screen.blit(background, (0, 0))
    loading = big_font.render("LOADING LAST ECHO", True, cyan)
    screen.blit(loading, (SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT // 2 - 30))
    pygame.display.flip()
    await asyncio.sleep(0)
    generator = MapGenerator(make_generator_config(wave, template_override))
    for _step in generator.iter_generation(seed):
        await asyncio.sleep(0)
    game = Game(seed, wave, template_override, generator=generator)
    await asyncio.sleep(0)
    return game


async def main():
    init_display()  # create window/clock/fonts/background exactly once
    seed, wave = parse_args(sys.argv[1:])
    template_override = parse_template_override(sys.argv[1:])
    game = await load_game_with_intro(seed, wave, template_override)
    render_map = RenderMap(game.generator)

    cam = Camera()
    player = game.player
    cam.center_on(player.x, player.y)
    overview = False
    debug = False
    pending_load = None
    generation_job = None

    def update_caption():
        suffix = f" template={template_override}" if template_override else ""
        pygame.display.set_caption(
            f"Last Echo - Wave {game.wave} (seed: {seed}){suffix}")

    update_caption()

    running = True
    while running:
        dt = min(0.05, clock.tick(60) / 1000)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEWHEEL:
                if event.y > 0:
                    cam.set_zoom(cam.zoom * 1.12)
                elif event.y < 0:
                    cam.set_zoom(cam.zoom / 1.12)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_F1:
                    debug = not debug
                elif event.key == pygame.K_m:
                    overview = not overview
                    if overview:
                        cam.enter_overview(game.grid.width, game.grid.height,
                                           render_map.content_cells)
                    else:
                        cam.exit_overview(player.x, player.y)
                elif event.key == pygame.K_F9:
                    # Dev reload: regenerate the current seed/wave through
                    # the loading path instead of blocking an input frame.
                    pending_load = (seed, wave, template_override)
                elif event.key == pygame.K_t:
                    # Dev inspection: cycle all five templates. Each preset
                    # uses its representative wave so the map is comparable.
                    template_override, template_wave = next_template_preset(
                        template_override)
                    pending_load = (seed, template_wave, template_override)
                elif event.key == pygame.K_r and game.state == "gameover":
                    pending_load = (random.randrange(0, 2**31), wave,
                                    template_override)

        if pending_load is not None:
            seed, wave, template_override = pending_load
            pending_load = None
            generation_job = None
            game = await load_game_with_intro(seed, wave, template_override)
            render_map = RenderMap(game.generator)
            player = game.player
            overview = False
            cam.center_on(player.x, player.y)
            update_caption()

        keys = pygame.key.get_pressed()
        mc = (1.0 if keys[pygame.K_d] else 0.0) - (1.0 if keys[pygame.K_a] else 0.0)
        mr = (1.0 if keys[pygame.K_s] else 0.0) - (1.0 if keys[pygame.K_w] else 0.0)
        mouse_x, mouse_y = pygame.mouse.get_pos()
        aim = cam.screen_to_map(mouse_x, mouse_y)
        shoot = pygame.mouse.get_pressed()[0] or keys[pygame.K_SPACE]

        game.update(dt, (mc, mr), shoot, aim)

        if (game.state == "playing" and game.wave_break > 0
                and not game.next_wave_pending and not game.next_wave_error
                and generation_job is None):
            next_wave = game.wave + 1
            generation_job = MapGenerationJob(
                next_wave_seed(seed, next_wave), next_wave, template_override)
            game.next_wave_pending = True

        if generation_job is not None:
            try:
                if generation_job.advance():
                    game.next_wave_generator = generation_job.generator
                    generation_job = None
            except Exception as exc:
                # If preparation fails, keep the existing playable map rather
                # than blocking the wave transition or crashing the browser.
                generation_job = None
                game.next_wave_pending = False
                game.next_wave_error = str(exc)
            await asyncio.sleep(0)

        if render_map.generator is not game.generator:
            render_map = RenderMap(game.generator)
            player = game.player
            if overview:
                cam.enter_overview(game.grid.width, game.grid.height,
                                   render_map.content_cells)
            else:
                cam.center_on(player.x, player.y)

        if not overview and game.state == "playing":
            player = game.player
            cam.follow(player.x, player.y, dt)

        screen.blit(background, (0, 0))
        pulse = round((math.sin(pygame.time.get_ticks() / 550) + 1) * 14)
        half_w, half_h = SCREEN_WIDTH * 0.5, SCREEN_HEIGHT * 0.5

        for (wx, wy, cell, room, is_door, kind) in render_map.floors:
            sx = wx * cam.zoom - cam.x + half_w
            sy = wy * cam.zoom - cam.y + half_h
            if not on_screen(sx, sy):
                continue
            color = render_map.floor_color(cell, room, debug)
            if debug and kind == "hazard":
                color = DEBUG_HAZARD_COLOR  # flat tint: hazards are walkable
            draw_floor(sx, sy, color, is_door, pulse, cam)

        player_depth = game.player.x + game.player.y

        # Walls behind the player.
        for (wx, wy, depth) in render_map.walls:
            if depth >= player_depth:
                continue
            sx = wx * cam.zoom - cam.x + half_w
            sy = wy * cam.zoom - cam.y + half_h
            if on_screen(sx, sy, margin=240):
                draw_wall(sx, sy, cam)

        # F1 debug: obstacle blocks behind the player (depth-sorted like walls).
        if debug:
            for (wx, wy, depth, kind) in render_map.blocks:
                if depth >= player_depth:
                    continue
                sx = wx * cam.zoom - cam.x + half_w
                sy = wy * cam.zoom - cam.y + half_h
                if on_screen(sx, sy, margin=240):
                    draw_block(sx, sy, cam, DEBUG_BLOCK_COLORS[kind],
                               DEBUG_BLOCK_HEIGHT[kind])

        # Actors (enemies + player) sorted by depth for correct overlap.
        actors = [(e.x + e.y, "enemy", e) for e in game.enemies]
        actors.append((game.player.x + game.player.y, "player", game.player))
        actors.sort(key=lambda item: item[0])
        for (_d, kind, obj) in actors:
            if kind == "player":
                draw_player(obj, cam)
            else:
                draw_enemy(obj, cam)

        for proj in game.projectiles:
            draw_projectile(proj, cam)
        for effect in game.effects:
            draw_effect(effect, cam)

        # Walls in front of the player.
        for (wx, wy, depth) in render_map.walls:
            if depth < player_depth:
                continue
            sx = wx * cam.zoom - cam.x + half_w
            sy = wy * cam.zoom - cam.y + half_h
            if on_screen(sx, sy, margin=240):
                draw_wall(sx, sy, cam)

        # F1 debug: obstacle blocks in front of the player.
        if debug:
            for (wx, wy, depth, kind) in render_map.blocks:
                if depth < player_depth:
                    continue
                sx = wx * cam.zoom - cam.x + half_w
                sy = wy * cam.zoom - cam.y + half_h
                if on_screen(sx, sy, margin=240):
                    draw_block(sx, sy, cam, DEBUG_BLOCK_COLORS[kind],
                               DEBUG_BLOCK_HEIGHT[kind])

        draw_hud(game)
        pygame.display.flip()
        # Yield to the event loop every frame so the loop stays
        # async-compatible (needed for web builds such as Pygbag).
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
