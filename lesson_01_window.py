import math
import random

import pygame

pygame.init()

# Window and isometric tile size
CAMERA_ZOOM = 3.2
CAMERA_FOLLOW_SPEED = 8.0
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 800
TILE_WIDTH = 48
TILE_HEIGHT = 24
HALF_WIDTH = TILE_WIDTH // 2
HALF_HEIGHT = TILE_HEIGHT // 2

ROOM_COUNT = 3
ROOM_SIZE = 5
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
        if (room_row + room_column) % 2 == 0:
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

# Center the diamond map in the window.
offset_x = SCREEN_WIDTH // 2
offset_y = 145

# The orbital archive uses cool metal, cyan lights and a warm player beacon.
floor_colors = [(24, 48, 65), (28, 55, 73), (30, 51, 72)]
wall_top = (71, 96, 116)
wall_left = (34, 52, 70)
wall_right = (48, 72, 90)
line_color = (46, 79, 98)
cyan = (71, 221, 242)
gold = (255, 204, 91)
wall_height = 18

title_font = pygame.font.Font(None, 44)
font = pygame.font.Font(None, 28)
small_font = pygame.font.Font(None, 20)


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
    glow = pygame.Surface((72, 72), pygame.SRCALPHA)
    for radius, alpha in [(34, 8), (26, 13), (19, 22), (13, 35)]:
        pygame.draw.circle(glow, (255, 190, 75, alpha), (36, 36), radius)
    return glow


player_glow = make_player_glow()


def tile_points(column, row):
    """Return the four screen points for one diamond tile."""
    x = (column - row) * HALF_WIDTH + offset_x
    y = (column + row) * HALF_HEIGHT + offset_y
    return x, y, [
        (x, y),
        (x + HALF_WIDTH, y + HALF_HEIGHT),
        (x, y + TILE_HEIGHT),
        (x - HALF_WIDTH, y + HALF_HEIGHT),
    ]


def inset_points(points, center_x, center_y, amount):
    """Shrink a diamond toward its center for panel details."""
    return [(round(center_x + (x - center_x) * amount),
             round(center_y + (y - center_y) * amount)) for x, y in points]


def draw_platform():
    """Draw the metal edge underneath the arena."""
    right = tile_points(MAP_SIZE - 1, 0)[2][1]
    bottom = tile_points(MAP_SIZE - 1, MAP_SIZE - 1)[2][2]
    left = tile_points(0, MAP_SIZE - 1)[2][3]
    drop = 16
    pygame.draw.polygon(screen, (24, 39, 55),
                        [left, bottom, (bottom[0], bottom[1] + drop),
                         (left[0], left[1] + drop)])
    pygame.draw.polygon(screen, (34, 53, 69),
                        [bottom, right, (right[0], right[1] + drop),
                         (bottom[0], bottom[1] + drop)])
    pygame.draw.lines(screen, (68, 139, 158), False,
                      [(left[0], left[1] + 8), (bottom[0], bottom[1] + 8),
                       (right[0], right[1] + 8)], 1)


def draw_floor(column, row, tile, pulse):
    """Draw floor panels and the illuminated door tiles."""
    x, y, points = tile_points(column, row)
    room_column = min(ROOM_COUNT - 1, max(0, (column - 1) // ROOM_STEP))
    room_row = min(ROOM_COUNT - 1, max(0, (row - 1) // ROOM_STEP))
    color = floor_colors[(room_column + room_row) % len(floor_colors)]
    pygame.draw.polygon(screen, color, points)
    pygame.draw.polygon(screen, line_color, points, 1)
    center_y = y + HALF_HEIGHT

    if tile == "door":
        light = (45, 154 + pulse, 183 + pulse)
        pygame.draw.polygon(screen, (19, 91, 117), inset_points(points, x, center_y, 0.8))
        pygame.draw.polygon(screen, light, inset_points(points, x, center_y, 0.7), 2)
    else:
        # A small inset line gives each metal panel a machined edge.
        inner = inset_points(points, x, center_y, 0.82)
        pygame.draw.line(screen, (40, 72, 90), inner[0], inner[1], 1)
        local_column = (column - 1) % ROOM_STEP
        local_row = (row - 1) % ROOM_STEP
        # Thin guide lines lead toward each room's doors.
        guide = (43, 88, 105)
        if local_row == ROOM_SIZE // 2:
            pygame.draw.line(screen, guide,
                             (x - HALF_WIDTH // 2, center_y - HALF_HEIGHT // 2),
                             (x + HALF_WIDTH // 2, center_y + HALF_HEIGHT // 2), 1)
        if local_column == ROOM_SIZE // 2:
            pygame.draw.line(screen, guide,
                             (x + HALF_WIDTH // 2, center_y - HALF_HEIGHT // 2),
                             (x - HALF_WIDTH // 2, center_y + HALF_HEIGHT // 2), 1)
        if (column + row) % 4 == 0:
            pygame.draw.circle(screen, (73, 113, 132), (x, center_y), 1)


def draw_hologram(x, y, color):
    """Draw a floating archive symbol above a wall block."""
    pygame.draw.ellipse(screen, color, (x - 11, y - 4, 22, 8), 1)
    pygame.draw.line(screen, color, (x - 5, y - 3), (x - 3, y - 17), 1)
    pygame.draw.line(screen, color, (x + 5, y - 3), (x + 3, y - 17), 1)
    symbol = [(x, y - 34), (x + 8, y - 23), (x, y - 14), (x - 8, y - 23)]
    pygame.draw.polygon(screen, (24, 64, 83), symbol)
    pygame.draw.polygon(screen, color, symbol, 2)
    pygame.draw.line(screen, color, (x, y - 32), (x, y - 16), 1)


def draw_wall(column, row):
    """Raise a block above the floor and add a metal cap."""
    x, y, base = tile_points(column, row)
    top = [(px, py - wall_height) for px, py in base]
    left_side = [top[3], top[2], base[2], base[3]]
    right_side = [top[1], top[2], base[2], base[1]]

    pygame.draw.polygon(screen, wall_left, left_side)
    pygame.draw.polygon(screen, wall_right, right_side)
    pygame.draw.polygon(screen, wall_top, top)
    pygame.draw.polygon(screen, (94, 125, 143), top, 1)
    cap = inset_points(top, x, y + HALF_HEIGHT - wall_height, 0.72)
    pygame.draw.line(screen, (87, 115, 134), cap[0], cap[1], 1)

    # Occasional light strips on the visible side of a wall.
    if (column + row) % 3 == 0:
        a = (x + 4, y + TILE_HEIGHT - wall_height // 2)
        b = (x + 14, y + TILE_HEIGHT - wall_height // 2 - 5)
        pygame.draw.line(screen, (53, 150, 171), a, b, 2)

    # Two archive beacons mark opposite ends of the arena.
    if (column, row) in [(2, 2), (14, 14)]:
        draw_hologram(x, y + HALF_HEIGHT - wall_height, cyan)


def draw_player(column, row):
    """Draw the player as a glowing beacon on the floor."""
    x = round((column - row) * HALF_WIDTH + offset_x)
    y = round((column + row) * HALF_HEIGHT + offset_y + HALF_HEIGHT)
    screen.blit(player_glow, (x - 36, y - 45))
    pygame.draw.ellipse(screen, (12, 27, 39), (x - 13, y - 5, 26, 10))
    pygame.draw.ellipse(screen, gold, (x - 12, y - 4, 24, 8), 2)
    body = [(x, y - 23), (x + 8, y - 13), (x, y - 5), (x - 8, y - 13)]
    pygame.draw.polygon(screen, (185, 112, 47), body)
    pygame.draw.polygon(screen, gold, body, 2)
    pygame.draw.circle(screen, (255, 242, 178), (x, y - 14), 3)


def draw_interface():
    """Draw the title and a small control legend."""
    pygame.draw.line(screen, (42, 87, 109), (28, 102), (SCREEN_WIDTH - 28, 102), 1)
    pygame.draw.line(screen, cyan, (28, 102), (170, 102), 3)
    title = title_font.render("LAST ECHO", True, (213, 242, 248))
    subtitle = small_font.render("ORBITAL ARCHIVE  /  ARENA STUDY", True, cyan)
    screen.blit(title, (28, 18))
    screen.blit(subtitle, (30, 65))
    status = small_font.render("SECTOR 09   /   DESIGN PREVIEW", True, (133, 170, 188))
    screen.blit(status, (SCREEN_WIDTH - status.get_width() - 28, 44))

    pygame.draw.rect(screen, (13, 30, 46), (28, 704, 1224, 66), border_radius=8)
    pygame.draw.rect(screen, (39, 75, 94), (28, 704, 1224, 66), 1, border_radius=8)
    controls = font.render("WASD  /  MOVE", True, (193, 218, 228))
    screen.blit(controls, (48, 724))
    pygame.draw.circle(screen, cyan, (385, 737), 6)
    doors = small_font.render("DOORWAY", True, (151, 190, 203))
    screen.blit(doors, (400, 729))
    pygame.draw.circle(screen, gold, (560, 737), 6)
    player = small_font.render("PLAYER", True, (151, 190, 203))
    screen.blit(player, (575, 729))
    rooms = small_font.render("09 CONNECTED AREAS", True, (151, 190, 203))
    screen.blit(rooms, (SCREEN_WIDTH - rooms.get_width() - 48, 729))


def walkable(column, row):
    """Check whether a grid position is floor or a doorway."""
    column = round(column)
    row = round(row)

    if column < 0 or row < 0 or column >= MAP_SIZE or row >= MAP_SIZE:
        return False

    return tiles[row][column] != "wall"


# Draw walls from the back of the arena toward the front.
wall_positions = sorted(
    [(column, row) for row in range(MAP_SIZE) for column in range(MAP_SIZE)
     if tiles[row][column] == "wall"],
    key=lambda position: position[0] + position[1],
)


running = True
while running:
    delta_time = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Move one grid direction at a time and stop at walls.
    keys = pygame.key.get_pressed()
    move_column = 0
    move_row = 0

    if keys[pygame.K_a]:
        move_column -= 1
    if keys[pygame.K_d]:
        move_column += 1
    if keys[pygame.K_w]:
        move_row -= 1
    if keys[pygame.K_s]:
        move_row += 1

    next_column = player_column + move_column * player_speed * delta_time
    if walkable(next_column, player_row):
        player_column = next_column

    next_row = player_row + move_row * player_speed * delta_time
    if walkable(player_column, next_row):
        player_row = next_row

    screen.blit(background, (0, 0))
    draw_platform()

    # The doorway lights slowly brighten and dim.
    pulse = round((math.sin(pygame.time.get_ticks() / 550) + 1) * 14)

    # Draw the floor and its panel details first.
    for row in range(MAP_SIZE):
        for column in range(MAP_SIZE):
            tile = tiles[row][column]
            if tile != "wall":
                draw_floor(column, row, tile, pulse)

    # Room numbers sit on the floor, behind the walls and player.
    for room_row in range(ROOM_COUNT):
        for room_column in range(ROOM_COUNT):
            center_column = 1 + room_column * ROOM_STEP + ROOM_SIZE // 2
            center_row = 1 + room_row * ROOM_STEP + ROOM_SIZE // 2
            x, y, points = tile_points(center_column, center_row)
            label = small_font.render(f"A{room_row * ROOM_COUNT + room_column + 1:02d}",
                                      True, (77, 117, 135))
            screen.blit(label, (x - label.get_width() // 2, y + HALF_HEIGHT - 8))

    # Draw the player between the walls behind and in front of them.
    player_depth = player_column + player_row
    for column, row in wall_positions:
        if column + row < player_depth:
            draw_wall(column, row)
    draw_player(player_column, player_row)
    for column, row in wall_positions:
        if column + row >= player_depth:
            draw_wall(column, row)

    draw_interface()

    pygame.display.flip()

pygame.quit()
