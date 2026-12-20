"""Cached terrain and critter artwork for the isometric renderer."""
from functools import lru_cache
from pathlib import Path
import pygame
from last_echo.sprite_colors import palette_sprite

from last_echo.assets_config import ASSETS, ATLAS, PROPS, REGIONS, STRAIGHTS, PAVING


@lru_cache(maxsize=40)
def load_image(path):
    try:
        return pygame.image.load(str(path))
    except (pygame.error, FileNotFoundError):
        return None


@lru_cache(maxsize=1)
def new_sheet():
    return load_image(ATLAS)


@lru_cache(maxsize=16)
def terrain_source(tile_id):
    sheet = new_sheet()
    if sheet is None:
        return None
    cell = sheet.subsurface(((tile_id % 7) * 32, 0, 32, 32)).copy()
    mask = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.polygon(mask, (255, 255, 255, 255), [(16, 0), (31, 8), (16, 16), (0, 8)])
    cell.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return cell.subsurface((0, 0, 32, 16)).copy()


@lru_cache(maxsize=768)
def terrain_tile(tile_id, width, shade=0, palette="cold"):
    source = terrain_source(tile_id)
    if source is None:
        return None
    tile = pygame.transform.scale(palette_sprite(source, palette), (width, max(1, width // 2)))
    if shade:
        amount = abs(shade) * 3
        mode = pygame.BLEND_RGB_ADD if shade > 0 else pygame.BLEND_RGB_SUB
        tile.fill((amount, amount, amount), special_flags=mode)
    return tile


def draw_terrain(surface, x, y, cam, variant, shade=0, palette="cold"):
    width = max(1, round(48 * cam.zoom))
    tile = terrain_tile(variant, width, shade, palette)
    if tile is None:
        return False
    # Fill along the mathematical diamond before snapping the textured top.
    hw, hh = cam.zoomed_half_width, cam.zoomed_half_height
    pygame.draw.polygon(surface,tile.get_at((width//2,tile.get_height()//2)),
                        [(x,y-1),(x+hw+1,y+hh),(x,y+2*hh+1),(x-hw-1,y+hh)])
    surface.blit(tile, (round(x - width / 2), round(y)))
    return True


@lru_cache(maxsize=32)
def wall_source(index):
    sheet = new_sheet()
    return sheet.subsurface((index%10 * 32, index//10 * 32, 32, 32)).copy() if sheet else None


@lru_cache(maxsize=512)
def wall_tile(variant, width, shade=0, cracked=False, palette="cold"):
    cell = wall_source(variant)
    if cell is None:
        return None
    tile = pygame.transform.scale(palette_sprite(cell, palette), (width, width))
    if shade:
        amount = abs(shade) * 3
        mode = pygame.BLEND_RGB_ADD if shade > 0 else pygame.BLEND_RGB_SUB
        tile.fill((amount, amount, amount), special_flags=mode)
    if cracked:
        points = [(0.48, 0.12), (0.53, 0.22), (0.48, 0.30), (0.57, 0.40)]
        pygame.draw.lines(tile, (28, 43, 59), False,
                          [(round(a * width), round(b * width)) for a, b in points],
                          max(1, width // 45))
    # Wall art has a hard transparent edge. A cached color-key surface
    # avoids blending every pixel on every frame.
    if pygame.display.get_surface() is None:
        return tile
    keyed = pygame.Surface(tile.get_size()).convert()
    keyed.fill((1, 2, 3))
    keyed.blit(tile, (0, 0))
    keyed.set_colorkey((1, 2, 3), pygame.RLEACCEL)
    return keyed


def draw_wall_tile(surface, x, y, cam, shade=0, cracked=False, palette="cold", variant=35, tree=None):
    width = max(1, round(48 * cam.zoom))
    tile = wall_tile(variant, width, shade, cracked, palette)
    if tile is None:
        return False
    # Narrow masonry occupies half a cell. Bed it on the same 2:1 stone as the floor.
    base = terrain_tile(2,width,-9,palette)
    surface.blit(base,(round(x-width/2),round(y)))
    surface.blit(tile, (round(x - width / 2), round(y - width / 2)))
    if tree is not None:
        foliage = prop_sprite(tree,max(2,round(width*.78)),palette)
        surface.blit(foliage,foliage.get_rect(midbottom=(x,y)))
    return True


@lru_cache(maxsize=16)
def prop_source(index):
    sheet = new_sheet()
    if sheet is None:
        return None
    cell = sheet.subsurface(((index % 10) * 32, (index // 10) * 32, 32, 96 if index>=40 else 32))
    bounds = cell.get_bounding_rect()
    if not bounds:
        return None
    return cell.subsurface(bounds).copy()


@lru_cache(maxsize=144)
def prop_sprite(index, width, palette="cold"):
    cell = prop_source(index)
    if cell is None:
        return None
    cell = palette_sprite(cell, palette)
    return pygame.transform.scale(cell, (width, max(1, round(width * cell.get_height() / cell.get_width()))))


def draw_moon_prop(surface, kind, x, foot_y, zoom, palette="cold"):
    index = PROPS[kind]
    width = max(1, round((20 if index == 33 else 40) * zoom))
    image = prop_sprite(index, width, palette)
    if image is None:
        return False
    rect = image.get_rect(midbottom=(x,foot_y+round(5*zoom)))
    surface.blit(image,rect)
    # Brass braces distinguish both destructibles from ordinary cover.
    if kind.startswith("destructible"):
        inset = rect.inflate(-rect.w//4,-rect.h//3)
        pen = max(1,round(zoom))
        if kind.endswith("crate"):
            pygame.draw.line(surface,(239,172,87),inset.topleft,inset.bottomright,pen)
            pygame.draw.line(surface,(239,172,87),inset.topright,inset.bottomleft,pen)
        else:
            for y in (inset.top,inset.bottom):
                pygame.draw.line(surface,(242,117,65),(inset.left,y),(inset.right,y),pen)
    return True

@lru_cache(maxsize=64)
def floor_mark(width, style):
    height = max(1, width // 2)
    mark = pygame.Surface((width, height), pygame.SRCALPHA)
    patterns = [
        [(0.36, 0.43), (0.44, 0.47), (0.47, 0.59), (0.55, 0.65)],
        [(0.42, 0.40), (0.48, 0.50), (0.57, 0.51)],
        [(0.36, 0.54), (0.44, 0.56), (0.49, 0.61)],
    ]
    pts = [(round(x * width), round(y * height)) for x, y in patterns[style]]
    pygame.draw.lines(mark, (25, 42, 58, 190), False, pts, max(1, width // 65))
    pygame.draw.line(mark, (96, 123, 140, 110), pts[-2], pts[-1], 1)
    return mark

@lru_cache(maxsize=32)
def player_glow(size):
    glow = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
    for i in range(12, 0, -1):
        radius = size * i / 12
        alpha = round(65 * (1 - i / 13) ** 2)
        pygame.draw.ellipse(glow, (71, 221, 242, alpha),
                            (size - radius, size - radius * 0.4,
                             max(1, radius * 2), max(1, radius * 0.8)))
    return glow

@lru_cache(maxsize=32)
def player_rim(size):
    glow = pygame.Surface((size * 2, size * 3), pygame.SRCALPHA)
    for i in range(10, 0, -1):
        inset = size * (10 - i) / 24
        alpha = round(8 + (10 - i) * 2)
        pygame.draw.ellipse(glow, (71, 221, 242, alpha),
                            (inset, inset, size * 2 - inset * 2,
                             size * 2.6 - inset * 2), max(1, size // 12))
    return glow


def draw_player_glow(surface, x, y, zoom):
    size = max(2, round(18 * zoom))
    surface.blit(player_glow(size), (x - size, y - size))
    surface.blit(player_rim(size), (x - size, round(y - size * 2.6)))

@lru_cache(maxsize=32)
def hood_sprite(zoom_size, flash):
    # Draw once at a small size and cache the scaled silhouette.
    art = pygame.Surface((48, 64), pygame.SRCALPHA)
    for i in range(12, 0, -1):
        pygame.draw.ellipse(art, (190, 60, 60, 4 + (12 - i) * 2),
                            (24 - i * 1.6, 51 - i * 0.5, i * 3.2, i))
    edge = (255, 90, 90) if flash else (91, 47, 61)
    body = (111, 49, 62) if flash else (26, 28, 43)
    pygame.draw.polygon(art, edge, [(24, 4), (34, 12), (37, 26), (32, 32),
                                   (41, 54), (29, 58), (9, 54), (16, 32),
                                   (11, 25), (15, 12)])
    pygame.draw.polygon(art, body, [(24, 6), (32, 13), (35, 25), (29, 31),
                                   (38, 53), (28, 56), (12, 53), (18, 30),
                                   (13, 24), (17, 13)])
    pygame.draw.polygon(art, (13, 15, 26), [(24, 13), (31, 21), (28, 28),
                                          (19, 28), (17, 21)])
    pygame.draw.line(art, edge, (20, 23), (23, 24), 1)
    pygame.draw.line(art, edge, (26, 24), (29, 23), 1)
    pygame.draw.line(art, (65, 53, 69), (22, 33), (17, 51), 1)
    pygame.draw.line(art, (65, 53, 69), (28, 34), (32, 52), 1)
    return pygame.transform.scale(art, (zoom_size, max(1, round(zoom_size * 64 / 48))))

def draw_hood(surface, x, y, zoom, flash):
    image = hood_sprite(max(2, round(48 * zoom * 0.75)), flash)
    surface.blit(image, (round(x - image.get_width() / 2),
                         round(y - image.get_height() * 0.88)))


def border_style(grid,x,y,biome,rng):
    # Only exterior cells receive ornaments. Inside corners touch two floor sides.
    _,high,corners,edges,trees,_,_ = REGIONS[biome]
    east,west,south,north = [grid.is_walkable(x+a,y+b) for a,b in
                             ((1,0),(-1,0),(0,1),(0,-1))]
    horizontal,vertical = east or west,south or north
    tree = None
    if horizontal and vertical:
        piece = corners[int(east != south)]
    elif horizontal or vertical:
        piece = STRAIGHTS[int(horizontal)][int(rng.random()<high)]
        if rng.random()<.14:
            piece = rng.choice(edges)
    else:
        piece = rng.choice(corners)
    if (east or south) and rng.random()<.18:
        tree = rng.choice(trees)
        piece = PROPS["destructible_crate"]
    return rng.randint(-2,2),rng.random()<.22,biome,piece,tree


def draw_traps(surface,game,view,biome):
    from last_echo.iso_projection import render_world_to_screen
    phase = game.trap_time()%1
    for x,y in game.traps:
        u,v = render_world_to_screen(x,y,view)
        hw,hh = round(view.zoomed_half_width),round(view.zoomed_half_height)
        color = (255,65,58) if phase>.86 else (255,204,91) if phase>.56 else REGIONS[biome][5]
        for scale in (1,.48):
            w,h = hw*scale,hh*scale
            pygame.draw.polygon(surface,color,[(u,v+hh-h),(u+w,v+hh),(u,v+hh+h),(u-w,v+hh)],
                                0 if phase>.86 else max(1,round(view.zoom)))
