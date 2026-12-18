import math
import random

import pygame

pygame.init()

# Window and isometric tile size
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 800
TILE_WIDTH = 48
TILE_HEIGHT = 24
HALF_WIDTH = TILE_WIDTH // 2
HALF_HEIGHT = TILE_HEIGHT // 2
CAMERA_ZOOM = 3.2
CAMERA_FOLLOW_SPEED = 8.0

ROOM_COUNT = 4
ROOM_SIZE = 6
ROOM_STEP = ROOM_SIZE + 1  # Room plus one wall tile
MAP_SIZE = ROOM_COUNT * ROOM_SIZE + (ROOM_COUNT - 1) + 2  # Outer wall included

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Last Echo - Arena Design Preview")
clock = pygame.time.Clock()

# Start with walls everywhere, then carve out rooms and doorways.
tiles = [["wall" for column in range(MAP_SIZE)] for row in range(MAP_SIZE)]

for room_row in range(ROOM_COUNT):
    for room_column in range(ROOM_COUNT):
        start_x = 1 + room_column * ROOM_STEP
        start_y = 1 + room_row * ROOM_STEP

        # Make the room floor.
        for row in range(start_y, start_y + ROOM_SIZE):
            for column in range(start_x, start_x + ROOM_SIZE):
                tiles[row][column] = "floor"

        # Add a couple of wall blocks near the room's corners.
        tiles[start_y + 1][start_x + 1] = "wall"
        if room_row == 1 and room_column == 1:
            # Keep the starting area's foreground clear of the player.
            tiles[start_y + 1][start_x + 3] = "wall"
        elif (room_row + room_column) % 2 == 0:
            tiles[start_y + 3][start_x + 3] = "wall"
        else:
            tiles[start_y + 1][start_x + 3] = "wall"

# Open doors between neighboring rooms.
for room_row in range(ROOM_COUNT):
    for room_column in range(ROOM_COUNT - 1):
        door_column = 1 + room_column * ROOM_STEP + ROOM_SIZE
        door_row = 1 + room_row * ROOM_STEP + ROOM_SIZE // 2
        tiles[door_row][door_column] = "door"

for room_row in range(ROOM_COUNT - 1):
    for room_column in range(ROOM_COUNT):
        door_row = 1 + room_row * ROOM_STEP + ROOM_SIZE
        door_column = 1 + room_column * ROOM_STEP + ROOM_SIZE // 2
        tiles[door_row][door_column] = "door"

# Player starts in the middle room.
player_column = 1 + ROOM_STEP + ROOM_SIZE // 2
player_row = 1 + ROOM_STEP + ROOM_SIZE // 2
player_speed = 3.0
PLAYER_RADIUS = 0.24

# The orbital archive uses cool metal, cyan lights and a warm player beacon.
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

title_font = pygame.font.Font(None, 44)
font = pygame.font.Font(None, 28)
small_font = pygame.font.Font(None, 20)
floor_label_font = pygame.font.Font(None, round(20 * CAMERA_ZOOM * 0.7))

# Pre-render static HUD and floor labels once instead of every frame.
title_surf = title_font.render("LAST ECHO", True, (213, 242, 248))
subtitle_surf = small_font.render("ORBITAL ARCHIVE", True, cyan)
minimap_surf = small_font.render("MINIMAP", True, cyan)
controls_surf = font.render("WASD  /  MOVE", True, (193, 218, 228))
area_hud_surfs = [
    small_font.render(f"AREA {i + 1:02d}", True, (175, 207, 220))
    for i in range(ROOM_COUNT * ROOM_COUNT)
]
room_floor_surfs = [
    floor_label_font.render(f"A{i + 1:02d}", True, (77, 117, 135))
    for i in range(ROOM_COUNT * ROOM_COUNT)
]


def add_soft_light(surface, center, color, radius):
    """Blend a faint glow into the space backdrop."""
    glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for size in range(radius, 0, -4):
        alpha = (radius - size) * 22 // radius
        pygame.draw.circle(glow, (*color, alpha), (radius, radius), size)
    surface.blit(glow, (center[0] - radius, center[1] - radius))


def make_background():
    """Draw the space backdrop once so the stars stay in place."""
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

    # Faint orbital rings behind the platform.
    pygame.draw.ellipse(surface, (24, 44, 63), (110, 166, 1060, 456), 1)
    pygame.draw.ellipse(surface, (19, 36, 54), (74, 148, 1132, 492), 1)
    return surface


background = make_background()


def make_player_glow():
    """Make a soft light that can be drawn around the player."""
    size = round(72 * CAMERA_ZOOM)
    half = size // 2
    glow = pygame.Surface((size, size), pygame.SRCALPHA)
    for radius, alpha in [(34, 8), (26, 13), (19, 22), (13, 35)]:
        pygame.draw.circle(glow, (255, 190, 75, alpha), (half, half), round(radius * CAMERA_ZOOM))
    return glow


player_glow = make_player_glow()
player_glow_half = player_glow.get_width() // 2


def world_to_screen(column, row, cam_x, cam_y):
    """Project fractional grid coordinates to zoomed screen coordinates."""
    wx = (column - row) * ZOOMED_HALF_WIDTH
    wy = (column + row) * ZOOMED_HALF_HEIGHT
    return wx - cam_x + SCREEN_WIDTH * 0.5, wy - cam_y + SCREEN_HEIGHT * 0.5


def tile_points(column, row, cam_x, cam_y):
    """Return the top-center and four screen points for one zoomed diamond tile."""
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
    """Shrink a diamond toward its center for panel details."""
    return [(round(center_x + (x - center_x) * amount),
             round(center_y + (y - center_y) * amount)) for x, y in points]


def tile_visible(x, y, margin=160):
    """Skip drawing tiles completely outside the window."""
    return -margin <= x <= SCREEN_WIDTH + margin and -margin <= y <= SCREEN_HEIGHT + margin


def draw_platform(cam_x, cam_y):
    """Draw the metal edge underneath the arena."""
    right = tile_points(MAP_SIZE - 1, 0, cam_x, cam_y)[2][1]
    bottom = tile_points(MAP_SIZE - 1, MAP_SIZE - 1, cam_x, cam_y)[2][2]
    left = tile_points(0, MAP_SIZE - 1, cam_x, cam_y)[2][3]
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


def draw_floor(column, row, tile, pulse, cam_x, cam_y):
    """Draw floor panels and the illuminated door tiles."""
    x, y, points = tile_points(column, row, cam_x, cam_y)
    if not tile_visible(x, y):
        return
    room_column = min(ROOM_COUNT - 1, max(0, (column - 1) // ROOM_STEP))
    room_row = min(ROOM_COUNT - 1, max(0, (row - 1) // ROOM_STEP))
    color = floor_colors[(room_column + room_row) % len(floor_colors)]
    pygame.draw.polygon(screen, color, points)
    pygame.draw.polygon(screen, line_color, points, 1)
    center_y = y + round(ZOOMED_HALF_HEIGHT)

    if tile == "door":
        light = (45, 154 + pulse, 183 + pulse)
        pygame.draw.polygon(screen, (19, 91, 117), inset_points(points, x, center_y, 0.8))
        pygame.draw.polygon(screen, light, inset_points(points, x, center_y, 0.7), 3)
    else:
        # A small inset line gives each metal panel a machined edge.
        inner = inset_points(points, x, center_y, 0.82)
        pygame.draw.line(screen, (40, 72, 90), inner[0], inner[1], 1)
        local_column = (column - 1) % ROOM_STEP
        local_row = (row - 1) % ROOM_STEP
        # Thin guide lines lead toward each room's doors.
        guide = (43, 88, 105)
        ghw = round(ZOOMED_HALF_WIDTH * 0.5)
        ghh = round(ZOOMED_HALF_HEIGHT * 0.5)
        if local_row == ROOM_SIZE // 2:
            pygame.draw.line(screen, guide, (x - ghw, center_y - ghh), (x + ghw, center_y + ghh), 1)
        if local_column == ROOM_SIZE // 2:
            pygame.draw.line(screen, guide, (x + ghw, center_y - ghh), (x - ghw, center_y + ghh), 1)
        if (column + row) % 4 == 0:
            pygame.draw.circle(screen, (73, 113, 132), (x, center_y), 2)


def draw_hologram(x, y, color):
    """Draw a floating archive symbol above a wall block."""
    s = CAMERA_ZOOM
    pygame.draw.ellipse(screen, color,
                        (x - round(11 * s), y - round(4 * s), round(22 * s), round(8 * s)), 2)
    pygame.draw.line(screen, color, (x - round(5 * s), y - round(3 * s)), (x - round(3 * s), y - round(17 * s)), 2)
    pygame.draw.line(screen, color, (x + round(5 * s), y - round(3 * s)), (x + round(3 * s), y - round(17 * s)), 2)
    symbol = [
        (x, y - round(34 * s)),
        (x + round(8 * s), y - round(23 * s)),
        (x, y - round(14 * s)),
        (x - round(8 * s), y - round(23 * s)),
    ]
    pygame.draw.polygon(screen, (24, 64, 83), symbol)
    pygame.draw.polygon(screen, color, symbol, 3)
    pygame.draw.line(screen, color, (x, y - round(32 * s)), (x, y - round(16 * s)), 2)


def draw_wall(column, row, cam_x, cam_y):
    """Raise a block above the floor and add a metal cap."""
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

    # Occasional light strips on the visible side of a wall.
    if (column + row) % 3 == 0:
        s = CAMERA_ZOOM
        a = (x + round(4 * s), y + round(ZOOMED_TILE_HEIGHT) - wall_height // 2)
        b = (x + round(14 * s), y + round(ZOOMED_TILE_HEIGHT) - wall_height // 2 - round(5 * s))
        pygame.draw.line(screen, (53, 150, 171), a, b, 3)

    # Two archive beacons mark opposite ends of the arena.
    beacon_positions = [(2, 2), (MAP_SIZE - 5, MAP_SIZE - 5)]
    if (column, row) in beacon_positions:
        draw_hologram(x, y + round(ZOOMED_HALF_HEIGHT) - wall_height, cyan)


def draw_player(column, row, cam_x, cam_y):
    """Draw a small explorer with a helmet and a lit visor."""
    s = CAMERA_ZOOM
    sx, sy = world_to_screen(column, row, cam_x, cam_y)
    x = round(sx)
    y = round(sy + ZOOMED_HALF_HEIGHT)
    screen.blit(player_glow, (x - player_glow_half, y - round(48 * s)))
    pygame.draw.ellipse(screen, (12, 27, 39), (x - round(13 * s), y - round(5 * s), round(26 * s), round(10 * s)))
    pygame.draw.ellipse(screen, gold, (x - round(12 * s), y - round(4 * s), round(24 * s), round(8 * s)), 3)

    # Boots and legs
    pygame.draw.line(screen, (85, 67, 55), (x - round(2 * s), y - round(13 * s)), (x - round(6 * s), y - round(4 * s)), round(4 * s))
    pygame.draw.line(screen, (160, 107, 53), (x + round(2 * s), y - round(13 * s)), (x + round(5 * s), y - round(3 * s)), round(4 * s))
    pygame.draw.ellipse(screen, gold, (x - round(9 * s), y - round(5 * s), round(7 * s), round(4 * s)))
    pygame.draw.ellipse(screen, gold, (x + round(2 * s), y - round(4 * s), round(7 * s), round(4 * s)))

    # Suit and arms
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

    # Helmet and visor
    pygame.draw.ellipse(screen, gold, (x - round(6 * s), y - round(33 * s), round(12 * s), round(12 * s)))
    pygame.draw.ellipse(screen, (24, 75, 96), (x - round(4 * s), y - round(30 * s), round(10 * s), round(5 * s)))
    pygame.draw.line(screen, cyan, (x - round(2 * s), y - round(29 * s)), (x + round(4 * s), y - round(29 * s)), 2)


def draw_interface(column, row):
    """Draw the HUD after the camera view so it stays on the screen."""
    pygame.draw.rect(screen, (13, 30, 46), (22, 20, 244, 72), border_radius=8)
    pygame.draw.rect(screen, (39, 75, 94), (22, 20, 244, 72), 1, border_radius=8)
    screen.blit(title_surf, (34, 24))
    screen.blit(subtitle_surf, (36, 67))

    # Highlight the player's current room on the minimap.
    room_column = min(ROOM_COUNT - 1, max(0, int((column - 1) // ROOM_STEP)))
    room_row = min(ROOM_COUNT - 1, max(0, int((row - 1) // ROOM_STEP)))
    panel_x = SCREEN_WIDTH - 170
    pygame.draw.rect(screen, (13, 30, 46), (panel_x, 20, 148, 142), border_radius=8)
    pygame.draw.rect(screen, (39, 75, 94), (panel_x, 20, 148, 142), 1, border_radius=8)
    screen.blit(minimap_surf, (panel_x + 12, 28))
    for map_row in range(ROOM_COUNT):
        for map_column in range(ROOM_COUNT):
            cell = pygame.Rect(panel_x + 28 + map_column * 31, 51 + map_row * 25, 28, 22)
            color = (41, 104, 119) if (map_column, map_row) == (room_column, room_row) else (35, 57, 73)
            pygame.draw.rect(screen, color, cell, border_radius=3)
            pygame.draw.rect(screen, (64, 112, 130), cell, 1, border_radius=3)
    area_idx = room_row * ROOM_COUNT + room_column
    screen.blit(area_hud_surfs[area_idx], (panel_x + 12, 132))

    pygame.draw.rect(screen, (13, 30, 46), (22, SCREEN_HEIGHT - 58, 174, 36), border_radius=6)
    screen.blit(controls_surf, (34, SCREEN_HEIGHT - 54))


def walkable(column, row):
    """Check whether the player circle at (column, row) clears all wall tiles."""
    for dc in (-PLAYER_RADIUS, PLAYER_RADIUS):
        for dr in (-PLAYER_RADIUS, PLAYER_RADIUS):
            tc = round(column + dc)
            tr = round(row + dr)
            if tc < 0 or tr < 0 or tc >= MAP_SIZE or tr >= MAP_SIZE:
                return False
            if tiles[tr][tc] == "wall":
                return False
    return True


# Draw walls from the back of the arena toward the front.
wall_positions = sorted(
    [(column, row) for row in range(MAP_SIZE) for column in range(MAP_SIZE)
     if tiles[row][column] == "wall"],
    key=lambda position: position[0] + position[1],
)

camera_x = (player_column - player_row) * ZOOMED_HALF_WIDTH
camera_y = (player_column + player_row) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT


running = True
while running:
    delta_time = min(0.05, clock.tick(60) / 1000)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    # Move one grid direction at a time (normalized) and stop cleanly at walls.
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
    if walkable(next_column, player_row):
        player_column = next_column

    next_row = player_row + move_row * player_speed * delta_time
    if walkable(player_column, next_row):
        player_row = next_row

    # Follow the player's zoomed world position smoothly without integer-snap jitter.
    player_wx = (player_column - player_row) * ZOOMED_HALF_WIDTH
    player_wy = (player_column + player_row) * ZOOMED_HALF_HEIGHT + ZOOMED_HALF_HEIGHT
    follow = min(1.0, CAMERA_FOLLOW_SPEED * delta_time)
    camera_x += (player_wx - camera_x) * follow
    camera_y += (player_wy - camera_y) * follow

    screen.blit(background, (0, 0))
    draw_platform(camera_x, camera_y)

    # The doorway lights slowly brighten and dim.
    pulse = round((math.sin(pygame.time.get_ticks() / 550) + 1) * 14)

    # Draw the floor and its panel details first.
    for row in range(MAP_SIZE):
        for column in range(MAP_SIZE):
            tile = tiles[row][column]
            if tile != "wall":
                draw_floor(column, row, tile, pulse, camera_x, camera_y)

    # Room numbers sit on the floor, behind the walls and player.
    for room_row in range(ROOM_COUNT):
        for room_column in range(ROOM_COUNT):
            center_column = 1 + room_column * ROOM_STEP + ROOM_SIZE // 2
            center_row = 1 + room_row * ROOM_STEP + ROOM_SIZE // 2
            x, y, _ = tile_points(center_column, center_row, camera_x, camera_y)
            if tile_visible(x, y):
                label = room_floor_surfs[room_row * ROOM_COUNT + room_column]
                screen.blit(label, (x - label.get_width() // 2,
                                    y + round(ZOOMED_HALF_HEIGHT) - label.get_height() // 2))

    # Draw the player between the walls behind and in front of them.
    player_depth = player_column + player_row
    for column, row in wall_positions:
        if column + row < player_depth:
            draw_wall(column, row, camera_x, camera_y)
    draw_player(player_column, player_row, camera_x, camera_y)
    for column, row in wall_positions:
        if column + row >= player_depth:
            draw_wall(column, row, camera_x, camera_y)

    draw_interface(player_column, player_row)

    pygame.display.flip()

pygame.quit()