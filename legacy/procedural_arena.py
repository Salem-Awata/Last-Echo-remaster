"""
LAST ECHO - Procedural Network Isometric Renderer
==================================================

Renders maps produced by mapgen.py in isometric view.

Controls:
    WASD    - move the player (collision uses the generated collision grid)
    R       - regenerate with a new random seed
    M       - toggle map overview (fits the whole map on screen)
    Mouse wheel - zoom in / out
    F1      - toggle debug overlay (cell types, room IDs, spawn)
    ESC     - quit

Usage:
    python procedural_arena.py           # random seed, random room count
    python procedural_arena.py 12345     # fixed seed
    python procedural_arena.py --wave 10 # wave 10 map (~5 rooms)
    python procedural_arena.py --wave 15 12345
"""

import math
import random
import sys

import pygame

from last_echo.mapgen import (
    CORRIDOR, EMPTY, ROOM, SPECIAL, WALKABLE,
    GeneratorConfig, MapGenerator, rooms_for_wave,
)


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


SEED, WAVE = parse_args(sys.argv[1:])


def make_config():
    if WAVE is not None:
        return GeneratorConfig(room_count=rooms_for_wave(WAVE))
    return GeneratorConfig()

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 800
TILE_WIDTH = 48
TILE_HEIGHT = 24
HALF_WIDTH = TILE_WIDTH // 2
HALF_HEIGHT = TILE_HEIGHT // 2
CAMERA_FOLLOW_SPEED = 8.0

WALL_HEIGHT_TILES = 18
PLAYER_SPEED = 4.0
PLAYER_RADIUS = 0.18

DEFAULT_ZOOM = 2.6
MIN_ZOOM = 0.15
MAX_ZOOM = 5.0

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


pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

title_font = pygame.font.Font(None, 44)
font = pygame.font.Font(None, 26)
small_font = pygame.font.Font(None, 20)

title_surf = title_font.render("LAST ECHO", True, (213, 242, 248))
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


def make_player_glow():
    """Base glow at zoom 1.0; scaled per zoom level with caching."""
    size = 72
    half = size // 2
    glow = pygame.Surface((size, size), pygame.SRCALPHA)
    for radius, alpha in [(34, 8), (26, 13), (19, 22), (13, 35)]:
        pygame.draw.circle(glow, (255, 190, 75, alpha), (half, half), radius)
    return glow


BASE_PLAYER_GLOW = make_player_glow()
_glow_cache = {}


def player_glow_for(z):
    key = round(z, 2)
    if key not in _glow_cache:
        size = max(1, round(72 * z))
        _glow_cache[key] = pygame.transform.scale(BASE_PLAYER_GLOW, (size, size))
    return _glow_cache[key]


def world_to_screen(column, row, cam_x, cam_y):
    wx = (column - row) * ZOOMED_HALF_WIDTH
    wy = (column + row) * ZOOMED_HALF_HEIGHT
    return wx - cam_x + SCREEN_WIDTH * 0.5, wy - cam_y + SCREEN_HEIGHT * 0.5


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
        if (x + y) % 4 == 0:
            pygame.draw.circle(screen, (73, 113, 132), (x, center_y), 2)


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
    cap = inset_points(top, x, y + round(ZOOMED_HALF_HEIGHT) - wall_height, 0.72)
    pygame.draw.line(screen, (87, 115, 134), cap[0], cap[1], 1)
    if zoom >= 1.5 and (x + y) % 3 == 0:
        s = zoom
        a = (x + round(4 * s), y + round(ZOOMED_TILE_HEIGHT) - wall_height // 2)
        b = (x + round(14 * s), y + round(ZOOMED_TILE_HEIGHT) - wall_height // 2 - round(5 * s))
        pygame.draw.line(screen, (53, 150, 171), a, b, 3)


def draw_player(column, row, cam_x, cam_y):
    s = zoom
    sx, sy = world_to_screen(column, row, cam_x, cam_y)
    x = round(sx)
    y = round(sy + ZOOMED_HALF_HEIGHT)
    glow = player_glow_for(zoom)
    screen.blit(glow, (x - glow.get_width() // 2, y - round(48 * s)))
    pygame.draw.ellipse(screen, (12, 27, 39), (x - round(13 * s), y - round(5 * s), round(26 * s), round(10 * s)))
    pygame.draw.ellipse(screen, gold, (x - round(12 * s), y - round(4 * s), round(24 * s), round(8 * s)), 3)
    pygame.draw.line(screen, (85, 67, 55), (x - round(2 * s), y - round(13 * s)), (x - round(6 * s), y - round(4 * s)), max(1, round(4 * s)))
    pygame.draw.line(screen, (160, 107, 53), (x + round(2 * s), y - round(13 * s)), (x + round(5 * s), y - round(3 * s)), max(1, round(4 * s)))
    pygame.draw.ellipse(screen, gold, (x - round(9 * s), y - round(5 * s), max(1, round(7 * s)), max(1, round(4 * s))))
    pygame.draw.ellipse(screen, gold, (x + round(2 * s), y - round(4 * s), max(1, round(7 * s)), max(1, round(4 * s))))
    pygame.draw.line(screen, (205, 143, 59), (x - round(4 * s), y - round(20 * s)), (x - round(9 * s), y - round(13 * s)), max(1, round(4 * s)))
    pygame.draw.line(screen, gold, (x + round(4 * s), y - round(20 * s)), (x + round(9 * s), y - round(14 * s)), max(1, round(4 * s)))
    suit = [
        (x - round(5 * s), y - round(22 * s)),
        (x + round(4 * s), y - round(23 * s)),
        (x + round(7 * s), y - round(15 * s)),
        (x + round(2 * s), y - round(10 * s)),
        (x - round(5 * s), y - round(13 * s)),
    ]
    pygame.draw.polygon(screen, (173, 108, 48), suit)
    pygame.draw.polygon(screen, gold, suit, max(1, round(3 * s)))
    pygame.draw.circle(screen, (255, 237, 170), (x + round(1 * s), y - round(17 * s)), max(1, round(2 * s)))
    pygame.draw.ellipse(screen, gold, (x - round(6 * s), y - round(33 * s), max(1, round(12 * s)), max(1, round(12 * s))))
    pygame.draw.ellipse(screen, (24, 75, 96), (x - round(4 * s), y - round(30 * s), max(1, round(10 * s)), max(1, round(5 * s))))
    pygame.draw.line(screen, cyan, (x - round(2 * s), y - round(29 * s)), (x + round(4 * s), y - round(29 * s)), max(1, round(2 * s)))


def compute_overview(grid_w, grid_h):
    """Zoom + camera center that fits the whole map on screen."""
    hw, hh, th = HALF_WIDTH, HALF_HEIGHT, TILE_HEIGHT
    min_wx = -grid_h * hw
    max_wx = grid_w * hw
    min_wy = -WALL_HEIGHT_TILES
    max_wy = (grid_w + grid_h - 2) * hh + th + 16
    world_w = max_wx - min_wx
    world_h = max_wy - min_wy
    z_x = SCREEN_WIDTH * 0.95 / world_w
    z_y = SCREEN_HEIGHT * 0.82 / world_h
    z = max(MIN_ZOOM, min(MAX_ZOOM, min(z_x, z_y)))
    cam_x = (min_wx + max_wx) / 2 * z
    cam_y = (min_wy + max_wy) / 2 * z
    return z, cam_x, cam_y


class RenderMap:
    """Precomputed world-space render data for one generated map.

    Coordinates are stored unscaled (zoom 1.0) so zooming is just a
    multiplication at draw time.
    """

    def __init__(self, generator):
        self.generator = generator
        grid = generator.grid
        room_map = {}
        for room in generator.rooms:
            for cell in room.cells():
                room_map[cell] = room

        self.floors = []  # (wx, wy, cell, room, is_door) - unscaled
        self.walls = []   # (wx, wy, depth) - unscaled
        self.labels = []  # (wx, wy, text) - unscaled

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
                    # 8-neighborhood: fills diagonal corners so wall
                    # outlines stay solid instead of fragmenting.
                    self.walls.append((wx, wy, x + y))

        self.walls.sort(key=lambda w: w[2])
        for room in generator.rooms:
            cx, cy = room.center
            wx = (cx - cy) * HALF_WIDTH
            wy = (cx + cy) * HALF_HEIGHT + HALF_HEIGHT
            self.labels.append((wx, wy, f"{room.id}:{room.room_type}"))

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


def main():
    config = make_config()
    generator = MapGenerator(config)
    generator.generate(SEED)
    render_map = RenderMap(generator)

    spawn_x, spawn_y = generator.spawn
    player_column = float(spawn_x)
    player_row = float(spawn_y)

    camera_x = (player_column - player_row) * ZOOMED_HALF_WIDTH
    camera_y = (player_column + player_row) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT

    current_seed = SEED
    debug = False
    overview = False
    saved_zoom = DEFAULT_ZOOM

    def walkable_at(column, row):
        for dc in (-PLAYER_RADIUS, PLAYER_RADIUS):
            for dr in (-PLAYER_RADIUS, PLAYER_RADIUS):
                if not generator.grid.is_walkable(round(column + dc), round(row + dr)):
                    return False
        return True

    def center_camera_on_player():
        nonlocal camera_x, camera_y
        camera_x = (player_column - player_row) * ZOOMED_HALF_WIDTH
        camera_y = (player_column + player_row) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT

    def enter_overview():
        nonlocal camera_x, camera_y, saved_zoom
        saved_zoom = zoom
        z, cx, cy = compute_overview(generator.grid.width, generator.grid.height)
        set_zoom(z)
        camera_x, camera_y = cx, cy

    def exit_overview():
        nonlocal camera_x, camera_y
        set_zoom(saved_zoom)
        center_camera_on_player()

    def regenerate(new_seed):
        nonlocal generator, render_map, player_column, player_row
        nonlocal current_seed
        gen = MapGenerator(config)
        gen.generate(new_seed)
        generator = gen
        render_map = RenderMap(gen)
        spawn_x, spawn_y = gen.spawn
        player_column = float(spawn_x)
        player_row = float(spawn_y)
        current_seed = new_seed
        if overview:
            enter_overview()
        else:
            center_camera_on_player()
        pygame.display.set_caption(f"Last Echo - Procedural Network (seed: {new_seed})")

    pygame.display.set_caption(f"Last Echo - Procedural Network (seed: {SEED})")

    running = True
    while running:
        delta_time = min(0.05, clock.tick(60) / 1000)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEWHEEL:
                if event.y > 0:
                    set_zoom(zoom * 1.12)
                elif event.y < 0:
                    set_zoom(zoom / 1.12)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    regenerate(random.randrange(0, 2**31))
                elif event.key == pygame.K_F1:
                    debug = not debug
                elif event.key == pygame.K_m:
                    overview = not overview
                    if overview:
                        enter_overview()
                    else:
                        exit_overview()

        keys = pygame.key.get_pressed()
        move_column = 0.0
        move_row = 0.0
        if keys[pygame.K_a]:
            move_column -= 1.0
        if keys[pygame.K_d]:
            move_column += 1.0
        if keys[pygame.K_w]:
            move_row -= 1.0
        if keys[pygame.K_s]:
            move_row += 1.0
        if move_column and move_row:
            inv_sqrt2 = 0.70710678
            move_column *= inv_sqrt2
            move_row *= inv_sqrt2

        next_column = player_column + move_column * PLAYER_SPEED * delta_time
        if walkable_at(next_column, player_row):
            player_column = next_column
        next_row = player_row + move_row * PLAYER_SPEED * delta_time
        if walkable_at(player_column, next_row):
            player_row = next_row

        if not overview:
            player_wx = (player_column - player_row) * ZOOMED_HALF_WIDTH
            player_wy = (player_column + player_row) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT
            follow = min(1.0, CAMERA_FOLLOW_SPEED * delta_time)
            camera_x += (player_wx - camera_x) * follow
            camera_y += (player_wy - camera_y) * follow

        screen.blit(background, (0, 0))
        pulse = round((math.sin(pygame.time.get_ticks() / 550) + 1) * 14)

        half_w = SCREEN_WIDTH * 0.5
        half_h = SCREEN_HEIGHT * 0.5

        for (wx, wy, cell, room, is_door) in render_map.floors:
            sx = wx * zoom - camera_x + half_w
            sy = wy * zoom - camera_y + half_h
            if not on_screen(sx, sy):
                continue
            color = render_map.floor_color(cell, room, debug)
            draw_floor(sx, sy, color, is_door, pulse)

        if debug:
            for (wx, wy, text) in render_map.labels:
                sx = wx * zoom - camera_x + half_w
                sy = wy * zoom - camera_y + half_h
                if on_screen(sx, sy, margin=60):
                    label = small_font.render(text, True, (255, 255, 255))
                    screen.blit(label, (round(sx) - label.get_width() // 2,
                                        round(sy) - label.get_height() // 2))
            ssx, ssy = world_to_screen(generator.spawn[0], generator.spawn[1],
                                       camera_x, camera_y)
            pygame.draw.circle(screen, gold, (round(ssx), round(ssy)), 6, 2)

        player_depth = player_column + player_row
        for (wx, wy, depth) in render_map.walls:
            if depth >= player_depth:
                continue
            sx = wx * zoom - camera_x + half_w
            sy = wy * zoom - camera_y + half_h
            if not on_screen(sx, sy, margin=240):
                continue
            draw_wall(sx, sy)

        draw_player(player_column, player_row, camera_x, camera_y)

        for (wx, wy, depth) in render_map.walls:
            if depth < player_depth:
                continue
            sx = wx * zoom - camera_x + half_w
            sy = wy * zoom - camera_y + half_h
            if not on_screen(sx, sy, margin=240):
                continue
            draw_wall(sx, sy)

        # HUD
        pygame.draw.rect(screen, (13, 30, 46), (22, 20, 480, 92), border_radius=8)
        pygame.draw.rect(screen, (39, 75, 94), (22, 20, 480, 92), 1, border_radius=8)
        screen.blit(title_surf, (34, 24))
        info_parts = [f"SEED {current_seed}"]
        if WAVE is not None:
            info_parts.append(f"WAVE {WAVE}")
        info_parts.append(generator.personality)
        info_parts.append(f"{len(generator.rooms)} rooms")
        info_parts.append(f"zoom {zoom:.2f}")
        info = small_font.render("  |  ".join(info_parts), True, cyan)
        screen.blit(info, (36, 66))
        mode_text = "OVERVIEW (M to return)" if overview else "F1: debug overlay"
        if debug:
            mode_text += "  |  DEBUG ON"
        mode = small_font.render(mode_text, True, (193, 218, 228))
        screen.blit(mode, (36, 88))

        pygame.draw.rect(screen, (13, 30, 46), (22, SCREEN_HEIGHT - 58, 700, 36), border_radius=6)
        controls = small_font.render(
            "WASD MOVE   R REGENERATE   M OVERVIEW   WHEEL ZOOM   F1 DEBUG   ESC QUIT",
            True, (193, 218, 228))
        screen.blit(controls, (34, SCREEN_HEIGHT - 52))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
