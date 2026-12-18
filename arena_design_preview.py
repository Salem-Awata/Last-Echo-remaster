import pygame

pygame.init()

# Window and isometric tile size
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

background = (9, 17, 34)
floor_colors = [(24, 48, 69), (27, 55, 76), (30, 50, 72)]
wall_top = (79, 104, 124)
wall_left = (43, 62, 80)
wall_right = (57, 78, 96)
door_color = (20, 128, 157)
line_color = (55, 91, 112)
player_color = (255, 215, 72)

font = pygame.font.Font(None, 30)
small_font = pygame.font.Font(None, 22)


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


def draw_wall(column, row):
    """Draw one simple block with two visible sides and a top."""
    x, y, top = tile_points(column, row)
    depth = 18

    right_side = [
        top[1], top[2],
        (top[2][0], top[2][1] + depth),
        (top[1][0], top[1][1] + depth),
    ]
    left_side = [
        top[2], top[3],
        (top[3][0], top[3][1] + depth),
        (top[2][0], top[2][1] + depth),
    ]

    pygame.draw.polygon(screen, wall_left, left_side)
    pygame.draw.polygon(screen, wall_right, right_side)
    pygame.draw.polygon(screen, wall_top, top)
    pygame.draw.polygon(screen, line_color, top, 1)


def walkable(column, row):
    """Check whether a grid position is floor or a doorway."""
    column = round(column)
    row = round(row)

    if column < 0 or row < 0 or column >= MAP_SIZE or row >= MAP_SIZE:
        return False

    return tiles[row][column] != "wall"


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

    screen.fill(background)

    # Draw all floor tiles first.
    for row in range(MAP_SIZE):
        for column in range(MAP_SIZE):
            tile = tiles[row][column]
            if tile == "wall":
                continue

            x, y, points = tile_points(column, row)
            room_column = min(ROOM_COUNT - 1, max(0, (column - 1) // ROOM_STEP))
            room_row = min(ROOM_COUNT - 1, max(0, (row - 1) // ROOM_STEP))
            floor_color = floor_colors[(room_column + room_row) % len(floor_colors)]

            if tile == "door":
                floor_color = door_color

            pygame.draw.polygon(screen, floor_color, points)
            pygame.draw.polygon(screen, line_color, points, 1)

    # Draw walls over the floor so they look like blocks.
    for row in range(MAP_SIZE):
        for column in range(MAP_SIZE):
            if tiles[row][column] == "wall":
                draw_wall(column, row)

    # Mark the center of each room with a small label.
    for room_row in range(ROOM_COUNT):
        for room_column in range(ROOM_COUNT):
            center_column = 1 + room_column * ROOM_STEP + ROOM_SIZE // 2
            center_row = 1 + room_row * ROOM_STEP + ROOM_SIZE // 2
            x, y, points = tile_points(center_column, center_row)
            label = small_font.render(f"AREA {room_row * ROOM_COUNT + room_column + 1}", True, (135, 186, 205))
            screen.blit(label, (x - label.get_width() // 2, y - 18))

    # Draw the player on top of the arena.
    player_x = (player_column - player_row) * HALF_WIDTH + offset_x
    player_y = (player_column + player_row) * HALF_HEIGHT + offset_y + HALF_HEIGHT
    pygame.draw.circle(screen, player_color, (round(player_x), round(player_y)), 9)
    pygame.draw.circle(screen, (255, 246, 184), (round(player_x), round(player_y)), 13, 2)

    title = font.render("LAST ECHO  |  ARENA DESIGN PREVIEW", True, (120, 225, 255))
    hint = small_font.render("3x3 connected rooms   |   WASD to move   |   Cyan tiles are doors", True, (192, 210, 224))
    screen.blit(title, (28, 24))
    screen.blit(hint, (30, 58))

    pygame.display.flip()

pygame.quit()
