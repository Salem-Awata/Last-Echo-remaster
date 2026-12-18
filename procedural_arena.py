"""
LAST ECHO - Modular Procedural Arena Generator
================================================
Generates interconnected arena maps from modular room blocks with sockets.
Rendered in isometric view with WASD player movement.

Usage:
    python procedural_arena.py           # random seed
    python procedural_arena.py 12345     # fixed seed
"""

import math
import random
import sys
from collections import deque

import pygame

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else random.randrange(0, 2**31)

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 800
TILE_WIDTH = 48
TILE_HEIGHT = 24
HALF_WIDTH = TILE_WIDTH // 2
HALF_HEIGHT = TILE_HEIGHT // 2
CAMERA_ZOOM = 3.0
CAMERA_FOLLOW_SPEED = 8.0

# Room block layout: GRID_COLS x GRID_ROWS slots, each BLOCK_SIZE x BLOCK_SIZE tiles
GRID_COLS = 4
GRID_ROWS = 4
BLOCK_SIZE = 7          # tiles per block edge (5x5 interior + walls)
WALL_BORDER = 1         # wall thickness around each block interior

# Derived map dimensions
BLOCK_STEP = BLOCK_SIZE  # blocks are adjacent, sharing wall tiles
MAP_WIDTH = GRID_COLS * BLOCK_STEP + 1
MAP_HEIGHT = GRID_ROWS * BLOCK_STEP + 1

# ---------------------------------------------------------------------------
# Room templates
# ---------------------------------------------------------------------------
# Each template defines: interior style, default sockets (N/E/S/W booleans),
# and special features. Sockets are openings in the block's outer wall.

ROOM_TYPES = {
    "start":   {"weight": 0,  "min_sockets": 1, "max_sockets": 2, "color": (60, 90, 40)},
    "arena":   {"weight": 5,  "min_sockets": 2, "max_sockets": 4, "color": (24, 48, 65)},
    "corridor":{"weight": 3,  "min_sockets": 2, "max_sockets": 2, "color": (40, 40, 55)},
    "treasure":{"weight": 3,  "min_sockets": 1, "max_sockets": 2, "color": (70, 60, 30)},
    "boss":    {"weight": 0,  "min_sockets": 1, "max_sockets": 1, "color": (80, 30, 30)},
}

# Direction offsets: (dcol, drow, opposite_direction)
DIRECTIONS = {
    "N": (0, -1, "S"),
    "E": (1, 0, "W"),
    "S": (0, 1, "N"),
    "W": (-1, 0, "E"),
}


# ---------------------------------------------------------------------------
# Room graph generation
# ---------------------------------------------------------------------------

class RoomNode:
    """A room in the connection graph."""

    def __init__(self, col, row, room_type):
        self.col = col
        self.row = row
        self.room_type = room_type
        self.sockets = {"N": False, "E": False, "S": False, "W": False}
        self.connections = []  # list of (other_node, direction)

    def __repr__(self):
        return f"Room({self.col},{self.row},{self.room_type})"


def generate_room_graph(rng):
    """Generate a grid of rooms with random types and connections.

    Returns a 2D list of RoomNode (or None for empty slots).
    """
    # Create all room slots
    rooms = [[None for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]

    # Assign room types (start/boss have weight 0 — placed explicitly below)
    type_names = [t for t in ROOM_TYPES if ROOM_TYPES[t]["weight"] > 0]
    type_weights = [ROOM_TYPES[t]["weight"] for t in type_names]

    for row in range(GRID_ROWS):
        for col in range(GRID_COLS):
            room_type = rng.choices(type_names, weights=type_weights)[0]
            rooms[row][col] = RoomNode(col, row, room_type)

    # Force exactly one start room (top-left) and one boss room (bottom-right)
    rooms[0][0].room_type = "start"
    rooms[GRID_ROWS - 1][GRID_COLS - 1].room_type = "boss"

    # Generate connections: random spanning tree + extra loops
    all_rooms = [rooms[r][c] for r in range(GRID_ROWS) for c in range(GRID_COLS)]

    # Build adjacency: which rooms are grid-neighbors
    def neighbors(room):
        result = []
        for direction, (dc, dr, _) in DIRECTIONS.items():
            nc, nr = room.col + dc, room.row + dr
            if 0 <= nc < GRID_COLS and 0 <= nr < GRID_ROWS:
                result.append((direction, rooms[nr][nc]))
        return result

    # Randomized Prim's algorithm for spanning tree
    start_room = rooms[0][0]
    in_tree = {start_room}
    frontier = []
    for direction, neighbor in neighbors(start_room):
        frontier.append((start_room, direction, neighbor))

    while frontier:
        idx = rng.randrange(len(frontier))
        from_room, direction, to_room = frontier.pop(idx)
        if to_room in in_tree:
            continue
        # Connect
        opposite = DIRECTIONS[direction][2]
        from_room.sockets[direction] = True
        to_room.sockets[opposite] = True
        from_room.connections.append((to_room, direction))
        to_room.connections.append((from_room, opposite))
        in_tree.add(to_room)
        for d, n in neighbors(to_room):
            if n not in in_tree:
                frontier.append((to_room, d, n))

    # Add extra loop connections (not in tree) for alternative paths
    extra_chance = 0.25
    for room in all_rooms:
        for direction, neighbor in neighbors(room):
            opposite = DIRECTIONS[direction][2]
            if room.sockets[direction] or neighbor.sockets[opposite]:
                continue  # already connected
            if rng.random() < extra_chance:
                room.sockets[direction] = True
                neighbor.sockets[opposite] = True
                room.connections.append((neighbor, direction))
                neighbor.connections.append((room, opposite))

    return rooms


# ---------------------------------------------------------------------------
# Tile map generation
# ---------------------------------------------------------------------------

def generate_tile_map(rooms):
    """Carve the full tile grid from placed rooms.

    Returns (tiles, room_types):
    - tiles: "wall", "floor", "door"
    - room_types: room type name per tile (for coloring), or None for walls
    """
    tiles = [["wall" for _ in range(MAP_WIDTH)] for _ in range(MAP_HEIGHT)]
    room_types = [[None for _ in range(MAP_WIDTH)] for _ in range(MAP_HEIGHT)]

    for row in range(GRID_ROWS):
        for col in range(GRID_COLS):
            room = rooms[row][col]
            if room is None:
                continue

            base_col = col * BLOCK_STEP
            base_row = row * BLOCK_STEP

            # Carve interior floor (leaving wall border)
            for r in range(WALL_BORDER, BLOCK_SIZE - WALL_BORDER):
                for c in range(WALL_BORDER, BLOCK_SIZE - WALL_BORDER):
                    tiles[base_row + r][base_col + c] = "floor"
                    room_types[base_row + r][base_col + c] = room.room_type

            # Open sockets as doors
            for direction, is_open in room.sockets.items():
                if not is_open:
                    continue
                if direction == "N":
                    door_c = base_col + BLOCK_SIZE // 2
                    door_r = base_row
                elif direction == "S":
                    door_c = base_col + BLOCK_SIZE // 2
                    door_r = base_row + BLOCK_SIZE - 1
                elif direction == "W":
                    door_c = base_col
                    door_r = base_row + BLOCK_SIZE // 2
                else:  # E
                    door_c = base_col + BLOCK_SIZE - 1
                    door_r = base_row + BLOCK_SIZE // 2
                tiles[door_r][door_c] = "door"
                room_types[door_r][door_c] = room.room_type

    return tiles, room_types


def find_spawn(tiles, rooms):
    """Find the player spawn in the start room."""
    for row in range(GRID_ROWS):
        for col in range(GRID_COLS):
            room = rooms[row][col]
            if room and room.room_type == "start":
                base_col = col * BLOCK_STEP
                base_row = row * BLOCK_STEP
                return (base_col + BLOCK_SIZE // 2, base_row + BLOCK_SIZE // 2)
    # Fallback: center of map
    return (MAP_WIDTH // 2, MAP_HEIGHT // 2)


# ---------------------------------------------------------------------------
# Isometric rendering (adapted from arena_design_preview.py)
# ---------------------------------------------------------------------------

pygame.init()

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(f"Last Echo - Procedural Arena (seed: {SEED})")
clock = pygame.time.Clock()

# Colors - orbital archive theme
floor_colors = [(24, 48, 65), (28, 55, 73), (30, 51, 72)]
wall_top = (71, 96, 116)
wall_left = (34, 52, 70)
wall_right = (48, 72, 90)
line_color = (46, 79, 98)
cyan = (71, 221, 242)
gold = (255, 204, 91)

wall_height = round(18 * CAMERA_ZOOM)
ZOOMED_HALF_WIDTH = HALF_WIDTH * CAMERA_ZOOM
ZOOMED_HALF_HEIGHT = HALF_HEIGHT * CAMERA_ZOOM
ZOOMED_TILE_HEIGHT = TILE_HEIGHT * CAMERA_ZOOM

# Fonts
title_font = pygame.font.Font(None, 44)
font = pygame.font.Font(None, 28)
small_font = pygame.font.Font(None, 20)

title_surf = title_font.render("LAST ECHO", True, (213, 242, 248))
subtitle_surf = small_font.render(f"SEED {SEED}", True, cyan)
controls_surf = font.render("WASD / MOVE    R / REGENERATE    ESC / QUIT", True, (193, 218, 228))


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
    pygame.draw.ellipse(surface, (24, 44, 63), (110, 166, 1060, 456), 1)
    pygame.draw.ellipse(surface, (19, 36, 54), (74, 148, 1132, 492), 1)
    return surface


background = make_background()


def make_player_glow():
    size = round(72 * CAMERA_ZOOM)
    half = size // 2
    glow = pygame.Surface((size, size), pygame.SRCALPHA)
    for radius, alpha in [(34, 8), (26, 13), (19, 22), (13, 35)]:
        pygame.draw.circle(glow, (255, 190, 75, alpha), (half, half), round(radius * CAMERA_ZOOM))
    return glow


player_glow = make_player_glow()
player_glow_half = player_glow.get_width() // 2


def world_to_screen(column, row, cam_x, cam_y):
    wx = (column - row) * ZOOMED_HALF_WIDTH
    wy = (column + row) * ZOOMED_HALF_HEIGHT
    return wx - cam_x + SCREEN_WIDTH * 0.5, wy - cam_y + SCREEN_HEIGHT * 0.5


def tile_points(column, row, cam_x, cam_y):
    sx, sy = world_to_screen(column, row, cam_x, cam_y)
    x = round(sx)
    y = round(sy)
    hw = round(ZOOMED_HALF_WIDTH)
    hh = round(ZOOMED_HALF_HEIGHT)
    th = round(ZOOMED_TILE_HEIGHT)
    return x, y, [
        (x, y),
        (x + hw, y + hh),
        (x, y + th),
        (x - hw, y + hh),
    ]


def inset_points(points, center_x, center_y, amount):
    return [(round(center_x + (x - center_x) * amount),
             round(center_y + (y - center_y) * amount)) for x, y in points]


def tile_visible(x, y, margin=160):
    return -margin <= x <= SCREEN_WIDTH + margin and -margin <= y <= SCREEN_HEIGHT + margin


def draw_platform(cam_x, cam_y):
    right = tile_points(MAP_WIDTH - 1, 0, cam_x, cam_y)[2][1]
    bottom = tile_points(MAP_WIDTH - 1, MAP_HEIGHT - 1, cam_x, cam_y)[2][2]
    left = tile_points(0, MAP_HEIGHT - 1, cam_x, cam_y)[2][3]
    drop = round(16 * CAMERA_ZOOM)
    seam = round(8 * CAMERA_ZOOM)
    pygame.draw.polygon(screen, (24, 39, 55),
                        [left, bottom, (bottom[0], bottom[1] + drop),
                         (left[0], left[1] + drop)])
    pygame.draw.polygon(screen, (34, 53, 69),
                        [bottom, right, (right[0], right[1] + drop),
                         (bottom[0], bottom[1] + drop)])
    pygame.draw.lines(screen, (68, 139, 158), False,
                      [(left[0], left[1] + seam), (bottom[0], bottom[1] + seam),
                       (right[0], right[1] + seam)], 2)


def draw_floor(column, row, tile, color, pulse, cam_x, cam_y):
    x, y, points = tile_points(column, row, cam_x, cam_y)
    if not tile_visible(x, y):
        return
    pygame.draw.polygon(screen, color, points)
    pygame.draw.polygon(screen, line_color, points, 1)
    center_y = y + round(ZOOMED_HALF_HEIGHT)

    if tile == "door":
        light = (45, 154 + pulse, 183 + pulse)
        pygame.draw.polygon(screen, (19, 91, 117), inset_points(points, x, center_y, 0.8))
        pygame.draw.polygon(screen, light, inset_points(points, x, center_y, 0.7), 3)
    else:
        inner = inset_points(points, x, center_y, 0.82)
        pygame.draw.line(screen, (40, 72, 90), inner[0], inner[1], 1)
        if (column + row) % 4 == 0:
            pygame.draw.circle(screen, (73, 113, 132), (x, center_y), 2)


def draw_wall(column, row, cam_x, cam_y):
    x, y, base = tile_points(column, row, cam_x, cam_y)
    if not tile_visible(x, y, margin=220):
        return
    top = [(px, py - wall_height) for px, py in base]
    left_side = [top[3], top[2], base[2], base[3]]
    right_side = [top[1], top[2], base[2], base[1]]

    pygame.draw.polygon(screen, wall_left, left_side)
    pygame.draw.polygon(screen, wall_right, right_side)
    pygame.draw.polygon(screen, wall_top, top)
    pygame.draw.polygon(screen, (94, 125, 143), top, 1)
    cap = inset_points(top, x, y + round(ZOOMED_HALF_HEIGHT) - wall_height, 0.72)
    pygame.draw.line(screen, (87, 115, 134), cap[0], cap[1], 1)

    if (column + row) % 3 == 0:
        s = CAMERA_ZOOM
        a = (x + round(4 * s), y + round(ZOOMED_TILE_HEIGHT) - wall_height // 2)
        b = (x + round(14 * s), y + round(ZOOMED_TILE_HEIGHT) - wall_height // 2 - round(5 * s))
        pygame.draw.line(screen, (53, 150, 171), a, b, 3)


def draw_player(column, row, cam_x, cam_y):
    s = CAMERA_ZOOM
    sx, sy = world_to_screen(column, row, cam_x, cam_y)
    x = round(sx)
    y = round(sy + ZOOMED_HALF_HEIGHT)
    screen.blit(player_glow, (x - player_glow_half, y - round(48 * s)))
    pygame.draw.ellipse(screen, (12, 27, 39), (x - round(13 * s), y - round(5 * s), round(26 * s), round(10 * s)))
    pygame.draw.ellipse(screen, gold, (x - round(12 * s), y - round(4 * s), round(24 * s), round(8 * s)), 3)

    pygame.draw.line(screen, (85, 67, 55), (x - round(2 * s), y - round(13 * s)), (x - round(6 * s), y - round(4 * s)), round(4 * s))
    pygame.draw.line(screen, (160, 107, 53), (x + round(2 * s), y - round(13 * s)), (x + round(5 * s), y - round(3 * s)), round(4 * s))
    pygame.draw.ellipse(screen, gold, (x - round(9 * s), y - round(5 * s), round(7 * s), round(4 * s)))
    pygame.draw.ellipse(screen, gold, (x + round(2 * s), y - round(4 * s), round(7 * s), round(4 * s)))

    pygame.draw.line(screen, (205, 143, 59), (x - round(4 * s), y - round(20 * s)), (x - round(9 * s), y - round(13 * s)), round(4 * s))
    pygame.draw.line(screen, gold, (x + round(4 * s), y - round(20 * s)), (x + round(9 * s), y - round(14 * s)), round(4 * s))
    suit = [
        (x - round(5 * s), y - round(22 * s)),
        (x + round(4 * s), y - round(23 * s)),
        (x + round(7 * s), y - round(15 * s)),
        (x + round(2 * s), y - round(10 * s)),
        (x - round(5 * s), y - round(13 * s)),
    ]
    pygame.draw.polygon(screen, (173, 108, 48), suit)
    pygame.draw.polygon(screen, gold, suit, 3)
    pygame.draw.circle(screen, (255, 237, 170), (x + round(1 * s), y - round(17 * s)), round(2 * s))

    pygame.draw.ellipse(screen, gold, (x - round(6 * s), y - round(33 * s), round(12 * s), round(12 * s)))
    pygame.draw.ellipse(screen, (24, 75, 96), (x - round(4 * s), y - round(30 * s), round(10 * s), round(5 * s)))
    pygame.draw.line(screen, cyan, (x - round(2 * s), y - round(29 * s)), (x + round(4 * s), y - round(29 * s)), 2)


def draw_interface():
    pygame.draw.rect(screen, (13, 30, 46), (22, 20, 300, 72), border_radius=8)
    pygame.draw.rect(screen, (39, 75, 94), (22, 20, 300, 72), 1, border_radius=8)
    screen.blit(title_surf, (34, 24))
    screen.blit(subtitle_surf, (36, 67))

    pygame.draw.rect(screen, (13, 30, 46), (22, SCREEN_HEIGHT - 58, 420, 36), border_radius=6)
    screen.blit(controls_surf, (34, SCREEN_HEIGHT - 54))


def walkable(tiles, column, row, radius=0.24):
    for dc in (-radius, radius):
        for dr in (-radius, radius):
            tc = round(column + dc)
            tr = round(row + dr)
            if tc < 0 or tr < 0 or tc >= MAP_WIDTH or tr >= MAP_HEIGHT:
                return False
            if tiles[tr][tc] == "wall":
                return False
    return True


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    rng = random.Random(SEED)
    rooms = generate_room_graph(rng)
    tiles, room_types = generate_tile_map(rooms)
    spawn_col, spawn_row = find_spawn(tiles, rooms)

    player_column = float(spawn_col)
    player_row = float(spawn_row)
    player_speed = 3.0

    # Precompute wall positions for depth sorting
    wall_positions = sorted(
        [(c, r) for r in range(MAP_HEIGHT) for c in range(MAP_WIDTH)
         if tiles[r][c] == "wall"],
        key=lambda pos: pos[0] + pos[1],
    )

    camera_x = (player_column - player_row) * ZOOMED_HALF_WIDTH
    camera_y = (player_column + player_row) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT

    current_seed = SEED

    running = True
    while running:
        delta_time = min(0.05, clock.tick(60) / 1000)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    current_seed = random.randrange(0, 2**31)
                    rng = random.Random(current_seed)
                    rooms = generate_room_graph(rng)
                    tiles, room_types = generate_tile_map(rooms)
                    spawn_col, spawn_row = find_spawn(tiles, rooms)
                    player_column = float(spawn_col)
                    player_row = float(spawn_row)
                    wall_positions = sorted(
                        [(c, r) for r in range(MAP_HEIGHT) for c in range(MAP_WIDTH)
                         if tiles[r][c] == "wall"],
                        key=lambda pos: pos[0] + pos[1],
                    )
                    camera_x = (player_column - player_row) * ZOOMED_HALF_WIDTH
                    camera_y = (player_column + player_row) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT
                    subtitle_surf = small_font.render(f"SEED {current_seed}", True, cyan)
                    pygame.display.set_caption(f"Last Echo - Procedural Arena (seed: {current_seed})")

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

        next_column = player_column + move_column * player_speed * delta_time
        if walkable(tiles, next_column, player_row):
            player_column = next_column

        next_row = player_row + move_row * player_speed * delta_time
        if walkable(tiles, player_column, next_row):
            player_row = next_row

        player_wx = (player_column - player_row) * ZOOMED_HALF_WIDTH
        player_wy = (player_column + player_row) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT
        follow = min(1.0, CAMERA_FOLLOW_SPEED * delta_time)
        camera_x += (player_wx - camera_x) * follow
        camera_y += (player_wy - camera_y) * follow

        screen.blit(background, (0, 0))
        draw_platform(camera_x, camera_y)

        pulse = round((math.sin(pygame.time.get_ticks() / 550) + 1) * 14)

        for row in range(MAP_HEIGHT):
            for column in range(MAP_WIDTH):
                tile = tiles[row][column]
                if tile != "wall":
                    rtype = room_types[row][column]
                    color = ROOM_TYPES[rtype]["color"] if rtype else floor_colors[0]
                    draw_floor(column, row, tile, color, pulse, camera_x, camera_y)

        player_depth = player_column + player_row
        for column, row in wall_positions:
            if column + row < player_depth:
                draw_wall(column, row, camera_x, camera_y)
        draw_player(player_column, player_row, camera_x, camera_y)
        for column, row in wall_positions:
            if column + row >= player_depth:
                draw_wall(column, row, camera_x, camera_y)

        draw_interface()

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
