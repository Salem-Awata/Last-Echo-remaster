import math
import random

import pygame
from legacy.worldgeneration import generate_world

# --- Constants ---
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
BACKGROUND_COLOR = (0, 0, 20)      # Dark blue
HIGHLIGHT_COLOR = (255, 255, 0)    # Yellow
GRID_LINE_COLOR = (50, 50, 50)     # Dark grey

TILE_COLOR_A = (0, 150, 0)         # Green
TILE_COLOR_B = (0, 100, 150)       # Bluish

# Isometric tile size (2:1 ratio).
# 64 instead of 128: a 10x10 map is (10 + 10) * TILE_WIDTH / 2 = 10 * TILE_WIDTH
# pixels wide, so 128 -> 1280 px would NOT fit into an 800 px window.
TILE_WIDTH = 64
TILE_HEIGHT = TILE_WIDTH // 2
TILE_WIDTH_HALF = TILE_WIDTH // 2
TILE_HEIGHT_HALF = TILE_HEIGHT // 2

MAP_WIDTH = 10
MAP_HEIGHT = 10

# Size of the whole map on screen
MAP_PIXEL_WIDTH = (MAP_WIDTH + MAP_HEIGHT) * TILE_WIDTH_HALF
MAP_PIXEL_HEIGHT = (MAP_WIDTH + MAP_HEIGHT) * TILE_HEIGHT_HALF

# Offset = screen position of the top corner of tile (0, 0); centers the map
SCREEN_OFFSET = pygame.math.Vector2(
    SCREEN_WIDTH / 2 - (MAP_WIDTH - MAP_HEIGHT) * TILE_WIDTH_HALF / 2,
    (SCREEN_HEIGHT - MAP_PIXEL_HEIGHT) / 2,
)

# Diamond corners relative to a tile's top corner (built once, reused every frame)
TILE_POINTS = [
    pygame.math.Vector2(0, 0),
    pygame.math.Vector2(TILE_WIDTH_HALF, TILE_HEIGHT_HALF),
    pygame.math.Vector2(0, TILE_HEIGHT),
    pygame.math.Vector2(-TILE_WIDTH_HALF, TILE_HEIGHT_HALF),
]


# --- Coordinate conversion ---
def map_to_screen(map_pos):
    """Map (grid) coordinates -> screen pixels (top corner of the tile)."""
    screen_x = (map_pos.x - map_pos.y) * TILE_WIDTH_HALF
    screen_y = (map_pos.x + map_pos.y) * TILE_HEIGHT_HALF
    return pygame.math.Vector2(screen_x, screen_y) + SCREEN_OFFSET


def screen_to_map(screen_pos):
    """Screen pixels -> map coordinates (float)."""
    p = screen_pos - SCREEN_OFFSET
    map_x = (p.x / TILE_WIDTH_HALF + p.y / TILE_HEIGHT_HALF) / 2
    map_y = (p.y / TILE_HEIGHT_HALF - p.x / TILE_WIDTH_HALF) / 2
    return pygame.math.Vector2(map_x, map_y)


def tile_at(screen_pos):
    """Returns the (x, y) tile under screen_pos, or None if outside the map."""
    m = screen_to_map(screen_pos)
    tile = (math.floor(m.x), math.floor(m.y))
    if 0 <= tile[0] < MAP_WIDTH and 0 <= tile[1] < MAP_HEIGHT:
        return tile
    return None


# --- Procedural map data ---
WORLD_SEED = 12345
world = generate_world(
    width=MAP_WIDTH,
    height=MAP_HEIGHT,
    seed=WORLD_SEED,
    wall_chance=0.35,
    spawn_clear_radius=2,
    remove_unreachable=True,
)
map_data = world["tiles"]
map_coords_list = sorted(map_data.keys(), key=lambda c: (c[0] + c[1], c[0]))


# --- Drawing helpers ---
def tile_points(screen_pos):
    return [screen_pos + p for p in TILE_POINTS]


def draw_iso_tile_filled(surface, screen_pos, color):
    pygame.draw.polygon(surface, color, tile_points(screen_pos))


def draw_iso_tile_outline(surface, screen_pos, color, line_width=1):
    pygame.draw.lines(surface, color, True, tile_points(screen_pos), line_width)


# --- Setup ---
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Isometric Demo - Random Colors")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 24)

mouse_screen_pos = pygame.math.Vector2(0, 0)
selected_map_tile = None

# --- Game loop ---
running = True
while running:
    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                WORLD_SEED = random.randrange(0, 2**31)
                world = generate_world(
                    width=MAP_WIDTH,
                    height=MAP_HEIGHT,
                    seed=WORLD_SEED,
                    wall_chance=0.35,
                    spawn_clear_radius=2,
                    remove_unreachable=True,
                )
                map_data = world["tiles"]
                map_coords_list = sorted(map_data.keys(), key=lambda c: (c[0] + c[1], c[0]))
                print(f"Regenerated world with seed: {WORLD_SEED}")
        elif event.type == pygame.MOUSEMOTION:
            mouse_screen_pos = pygame.math.Vector2(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            clicked = tile_at(pygame.math.Vector2(event.pos))
            if clicked:
                print(f"Clicked Tile: {clicked}, Stored Color: {map_data[clicked]['color']}")
            else:
                print("Clicked outside map area.")

    # Update
    hover_map_float = screen_to_map(mouse_screen_pos)
    selected_map_tile = tile_at(mouse_screen_pos)

    # Draw
    screen.fill(BACKGROUND_COLOR)

    for map_x, map_y in map_coords_list:
        screen_pos = map_to_screen(pygame.math.Vector2(map_x, map_y))
        draw_iso_tile_filled(screen, screen_pos, map_data[(map_x, map_y)]["color"])
        draw_iso_tile_outline(screen, screen_pos, GRID_LINE_COLOR, 1)

    if selected_map_tile:
        sel_pos = map_to_screen(pygame.math.Vector2(selected_map_tile))
        draw_iso_tile_outline(screen, sel_pos, HIGHLIGHT_COLOR, 3)

    # Debug text
    hovered_text = selected_map_tile if selected_map_tile else "(Outside Map)"
    lines = [
        f"Mouse Screen: ({int(mouse_screen_pos.x)}, {int(mouse_screen_pos.y)})",
        f"Calculated Map (Float): ({hover_map_float.x:.2f}, {hover_map_float.y:.2f})",
        f"Hovered Map Tile: {hovered_text}",
        f"World Seed: {WORLD_SEED}",
    ]
    for i, text in enumerate(lines):
        screen.blit(font.render(text, True, (255, 255, 255)), (10, 10 + i * 20))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
