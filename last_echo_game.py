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
    F1          - debug overlay
    R           - retry (on game over)
    ESC         - quit

Usage:
    python last_echo_game.py              # random seed
    python last_echo_game.py 12345        # fixed seed
    python last_echo_game.py --wave 5     # start at wave 5
"""

import math
import random
import sys

import pygame

from mapgen import (
    CORRIDOR, EMPTY, ROOM, SPECIAL, WALKABLE,
    GeneratorConfig, MapGenerator, astar_path, rooms_for_wave,
)

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 800
TILE_WIDTH = 48
TILE_HEIGHT = 24
HALF_WIDTH = TILE_WIDTH // 2
HALF_HEIGHT = TILE_HEIGHT // 2
CAMERA_FOLLOW_SPEED = 8.0

WALL_HEIGHT_TILES = 18
PLAYER_RADIUS = 0.18

DEFAULT_ZOOM = 2.6
MIN_ZOOM = 0.15
MAX_ZOOM = 5.0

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

# Zoom-dependent values, updated by set_zoom().
zoom = DEFAULT_ZOOM
wall_height = round(WALL_HEIGHT_TILES * zoom)
ZOOMED_HALF_WIDTH = HALF_WIDTH * zoom
ZOOMED_HALF_HEIGHT = HALF_HEIGHT * zoom
ZOOMED_TILE_HEIGHT = TILE_HEIGHT * zoom


def set_zoom(value):
    global zoom, wall_height
    global ZOOMED_HALF_WIDTH, ZOOMED_HALF_HEIGHT, ZOOMED_TILE_HEIGHT
    zoom = max(MIN_ZOOM, min(MAX_ZOOM, value))
    wall_height = round(WALL_HEIGHT_TILES * zoom)
    ZOOMED_HALF_WIDTH = HALF_WIDTH * zoom
    ZOOMED_HALF_HEIGHT = HALF_HEIGHT * zoom
    ZOOMED_TILE_HEIGHT = TILE_HEIGHT * zoom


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


class Game:
    def __init__(self, seed, wave=None):
        if wave is not None:
            config = GeneratorConfig(room_count=rooms_for_wave(wave))
        else:
            config = GeneratorConfig()
        self.generator = MapGenerator(config)
        self.generator.generate(seed)
        self.grid = self.generator.grid
        self.rooms = self.generator.rooms
        self.rng = random.Random(seed)

        spawn_x, spawn_y = self.generator.spawn
        self.player = Player(spawn_x, spawn_y)
        self.enemies = []
        self.projectiles = []
        self.effects = []
        self.score = 0
        self.wave = 0
        self.wave_break = 0.0
        self.state = "playing"
        self.spawn_wave(max(1, wave or 1))

    # ------------------------------------------------------------- spawning

    def spawn_wave(self, number):
        self.wave = number
        self.wave_break = 0.0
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
        if self.state != "playing":
            return
        self.update_player(dt, move, shoot, aim)
        self.update_enemies(dt)
        self.update_projectiles(dt)
        self.update_effects(dt)
        self.check_wave(dt)

    def update_player(self, dt, move, shoot, aim):
        player = self.player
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
        else:
            self.wave_break -= dt
            if self.wave_break <= 0:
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
        elif argv[i].lstrip("-").isdigit():
            seed = int(argv[i])
            i += 1
        else:
            i += 1
    if seed is None:
        seed = random.randrange(0, 2**31)
    return seed, wave


pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

title_font = pygame.font.Font(None, 44)
font = pygame.font.Font(None, 28)
small_font = pygame.font.Font(None, 20)
big_font = pygame.font.Font(None, 64)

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


background = make_background()


def world_to_screen(column, row, cam_x, cam_y):
    wx = (column - row) * ZOOMED_HALF_WIDTH
    wy = (column + row) * ZOOMED_HALF_HEIGHT
    return wx - cam_x + SCREEN_WIDTH * 0.5, wy - cam_y + SCREEN_HEIGHT * 0.5


def screen_to_map(sx, sy, cam_x, cam_y):
    a = (sx - SCREEN_WIDTH * 0.5 + cam_x) / ZOOMED_HALF_WIDTH
    b = (sy - SCREEN_HEIGHT * 0.5 + cam_y) / ZOOMED_HALF_HEIGHT
    return (a + b) / 2, (b - a) / 2


def on_screen(sx, sy, margin=180):
    return -margin <= sx <= SCREEN_WIDTH + margin and -margin <= sy <= SCREEN_HEIGHT + margin


def diamond_points(x, y):
    hw = round(ZOOMED_HALF_WIDTH)
    hh = round(ZOOMED_HALF_HEIGHT)
    th = round(ZOOMED_TILE_HEIGHT)
    return [(x, y), (x + hw, y + hh), (x, y + th), (x - hw, y + hh)]


def inset_points(points, center_x, center_y, amount):
    return [(round(center_x + (x - center_x) * amount),
             round(center_y + (y - center_y) * amount)) for x, y in points]


def draw_floor(sx, sy, color, is_door, pulse):
    x, y = round(sx), round(sy)
    points = diamond_points(x, y)
    pygame.draw.polygon(screen, color, points)
    pygame.draw.polygon(screen, line_color, points, 1)
    center_y = y + round(ZOOMED_HALF_HEIGHT)
    if is_door:
        light = (45, 154 + pulse, 183 + pulse)
        pygame.draw.polygon(screen, (19, 91, 117), inset_points(points, x, center_y, 0.8))
        pygame.draw.polygon(screen, light, inset_points(points, x, center_y, 0.7), 3)
    else:
        inner = inset_points(points, x, center_y, 0.82)
        pygame.draw.line(screen, (40, 72, 90), inner[0], inner[1], 1)


def draw_wall(sx, sy):
    x, y = round(sx), round(sy)
    base = diamond_points(x, y)
    top = [(px, py - wall_height) for px, py in base]
    left_side = [top[3], top[2], base[2], base[3]]
    right_side = [top[1], top[2], base[2], base[1]]
    pygame.draw.polygon(screen, wall_left, left_side)
    pygame.draw.polygon(screen, wall_right, right_side)
    pygame.draw.polygon(screen, wall_top, top)
    pygame.draw.polygon(screen, (94, 125, 143), top, 1)


def draw_player(player, cam_x, cam_y):
    s = zoom
    sx, sy = world_to_screen(player.x, player.y, cam_x, cam_y)
    x = round(sx)
    y = round(sy + ZOOMED_HALF_HEIGHT)
    # Aim indicator: gun barrel toward the mouse.
    gx = x + round(player.aim_x * 26 * s)
    gy = y - round(17 * s) + round(player.aim_y * 13 * s)
    pygame.draw.line(screen, (200, 220, 230), (x, y - round(17 * s)), (gx, gy),
                     max(1, round(3 * s)))
    pygame.draw.ellipse(screen, (12, 27, 39),
                        (x - round(13 * s), y - round(5 * s), round(26 * s), round(10 * s)))
    pygame.draw.ellipse(screen, gold,
                        (x - round(12 * s), y - round(4 * s), round(24 * s), round(8 * s)), 3)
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


def draw_enemy(enemy, cam_x, cam_y):
    s = zoom
    sx, sy = world_to_screen(enemy.x, enemy.y, cam_x, cam_y)
    x = round(sx)
    y = round(sy + ZOOMED_HALF_HEIGHT)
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


def draw_projectile(proj, cam_x, cam_y):
    sx, sy = world_to_screen(proj.x, proj.y, cam_x, cam_y)
    x, y = round(sx), round(sy)
    r = max(2, round(4 * zoom))
    pygame.draw.circle(screen, (120, 230, 255), (x, y), r)
    pygame.draw.circle(screen, (230, 250, 255), (x, y), max(1, r // 2))


def draw_effect(effect, cam_x, cam_y):
    sx, sy = world_to_screen(effect.x, effect.y, cam_x, cam_y)
    ratio = max(0.0, effect.life / effect.max_life)
    color = tuple(round(c * ratio) for c in effect.color)
    r = max(1, round(effect.radius * ZOOMED_HALF_WIDTH))
    pygame.draw.circle(screen, color, (round(sx), round(sy)), r, 2)


class RenderMap:
    """Precomputed unscaled world-space render data for the generated map."""

    def __init__(self, generator):
        grid = generator.grid
        room_map = {}
        for room in generator.rooms:
            for cell in room.cells():
                room_map[cell] = room
        self.floors = []
        self.walls = []
        for y in range(grid.height):
            for x in range(grid.width):
                cell = grid.get(x, y)
                wx = (x - y) * HALF_WIDTH
                wy = (x + y) * HALF_HEIGHT
                if cell in WALKABLE:
                    room = room_map.get((x, y))
                    self.floors.append((wx, wy, cell, room, (x, y) in generator.doors))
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
    pygame.draw.rect(screen, (13, 30, 46), (22, 20, 300, 128), border_radius=8)
    pygame.draw.rect(screen, (39, 75, 94), (22, 20, 300, 128), 1, border_radius=8)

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

    wave_surf = big_font.render(f"WAVE {game.wave}", True, (213, 242, 248))
    screen.blit(wave_surf, (SCREEN_WIDTH // 2 - wave_surf.get_width() // 2, 24))

    if game.wave_break > 0 and game.state == "playing":
        text = small_font.render(
            f"WAVE CLEARED!  +250   Next wave in {game.wave_break:.1f}s",
            True, gold)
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

def main():
    seed, wave = parse_args(sys.argv[1:])
    game = Game(seed, wave)
    render_map = RenderMap(game.generator)

    player = game.player
    camera_x = (player.x - player.y) * ZOOMED_HALF_WIDTH
    camera_y = (player.x + player.y) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT
    overview = False
    debug = False
    saved_zoom = DEFAULT_ZOOM

    def enter_overview():
        nonlocal camera_x, camera_y, saved_zoom
        saved_zoom = zoom
        grid = game.grid
        hw, hh, th = HALF_WIDTH, HALF_HEIGHT, TILE_HEIGHT
        min_wx, max_wx = -grid.height * hw, grid.width * hw
        min_wy = -WALL_HEIGHT_TILES
        max_wy = (grid.width + grid.height - 2) * hh + th + 16
        z = min(SCREEN_WIDTH * 0.95 / (max_wx - min_wx),
                SCREEN_HEIGHT * 0.82 / (max_wy - min_wy))
        set_zoom(z)
        camera_x = (min_wx + max_wx) / 2 * zoom
        camera_y = (min_wy + max_wy) / 2 * zoom

    def exit_overview():
        nonlocal camera_x, camera_y
        set_zoom(saved_zoom)
        camera_x = (player.x - player.y) * ZOOMED_HALF_WIDTH
        camera_y = (player.x + player.y) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT

    pygame.display.set_caption(f"Last Echo - Wave {game.wave} (seed: {seed})")

    running = True
    while running:
        dt = min(0.05, clock.tick(60) / 1000)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEWHEEL:
                set_zoom(zoom * 1.12 if event.y > 0 else zoom / 1.12)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_F1:
                    debug = not debug
                elif event.key == pygame.K_m:
                    overview = not overview
                    if overview:
                        enter_overview()
                    else:
                        exit_overview()
                elif event.key == pygame.K_r and game.state == "gameover":
                    game = Game(random.randrange(0, 2**31), wave)
                    render_map = RenderMap(game.generator)
                    player = game.player
                    exit_overview()

        keys = pygame.key.get_pressed()
        mc = (1.0 if keys[pygame.K_d] else 0.0) - (1.0 if keys[pygame.K_a] else 0.0)
        mr = (1.0 if keys[pygame.K_s] else 0.0) - (1.0 if keys[pygame.K_w] else 0.0)
        mouse_x, mouse_y = pygame.mouse.get_pos()
        aim = screen_to_map(mouse_x, mouse_y, camera_x, camera_y)
        shoot = pygame.mouse.get_pressed()[0] or keys[pygame.K_SPACE]

        game.update(dt, (mc, mr), shoot, aim)

        if not overview and game.state == "playing":
            player = game.player
            pwx = (player.x - player.y) * ZOOMED_HALF_WIDTH
            pwy = (player.x + player.y) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT
            follow = min(1.0, CAMERA_FOLLOW_SPEED * dt)
            camera_x += (pwx - camera_x) * follow
            camera_y += (pwy - camera_y) * follow

        screen.blit(background, (0, 0))
        pulse = round((math.sin(pygame.time.get_ticks() / 550) + 1) * 14)
        half_w, half_h = SCREEN_WIDTH * 0.5, SCREEN_HEIGHT * 0.5

        for (wx, wy, cell, room, is_door) in render_map.floors:
            sx = wx * zoom - camera_x + half_w
            sy = wy * zoom - camera_y + half_h
            if not on_screen(sx, sy):
                continue
            draw_floor(sx, sy, render_map.floor_color(cell, room, debug), is_door, pulse)

        player_depth = game.player.x + game.player.y

        # Walls behind the player.
        for (wx, wy, depth) in render_map.walls:
            if depth >= player_depth:
                continue
            sx = wx * zoom - camera_x + half_w
            sy = wy * zoom - camera_y + half_h
            if on_screen(sx, sy, margin=240):
                draw_wall(sx, sy)

        # Actors (enemies + player) sorted by depth for correct overlap.
        actors = [(e.x + e.y, "enemy", e) for e in game.enemies]
        actors.append((game.player.x + game.player.y, "player", game.player))
        actors.sort(key=lambda item: item[0])
        for (_d, kind, obj) in actors:
            if kind == "player":
                draw_player(obj, camera_x, camera_y)
            else:
                draw_enemy(obj, camera_x, camera_y)

        for proj in game.projectiles:
            draw_projectile(proj, camera_x, camera_y)
        for effect in game.effects:
            draw_effect(effect, camera_x, camera_y)

        # Walls in front of the player.
        for (wx, wy, depth) in render_map.walls:
            if depth < player_depth:
                continue
            sx = wx * zoom - camera_x + half_w
            sy = wy * zoom - camera_y + half_h
            if on_screen(sx, sy, margin=240):
                draw_wall(sx, sy)

        draw_hud(game)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
