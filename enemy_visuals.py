"""Small cached pixel figures for enemy rendering."""
from functools import lru_cache
import pygame

ENEMY_COLORS = {
    "stalker": (193, 65, 87),
    "brute": (194, 111, 58),
    "phantom": (145, 105, 223),
    "ravager": (215, 65, 65),
    "ranger": (72, 174, 193),
    "architect": (205, 48, 79),
}


def enemy_kind(wave, index):
    if wave % 5 == 0 and index == 0:
        return "architect"
    kinds = ("stalker", "brute", "ranger", "phantom", "ravager")
    unlocked = min(len(kinds), 1 + (wave - 1) // 3)
    return kinds[index % unlocked]


@lru_cache(maxsize=256)
def enemy_frame(kind, direction, step, hurt, size):
    """Draw at pixel resolution and scale once for each cached frame."""
    surf = pygame.Surface((24, 32), pygame.SRCALPHA)
    dark = (19, 23, 36)
    metal = (61, 69, 89)
    light = (100, 111, 131)
    glow = (255, 170, 170) if hurt else ENEMY_COLORS[kind]
    wide = kind in ("brute", "architect")
    left, right = (3, 21) if wide else (6, 18)
    stride = (0, 1, 0, -1)[step % 4]
    if kind == "phantom":
        pygame.draw.polygon(surf, dark, [(7, 11), (17, 11), (21, 26),
                                        (15, 24), (12, 29), (5, 25), (3, 27)])
    else:
        pygame.draw.rect(surf, dark, (left + 2, 20, 5, 10 + stride))
        pygame.draw.rect(surf, dark, (right - 6, 20, 5, 10 - stride))
        pygame.draw.polygon(surf, dark, [(left, 11), (right, 11), (right+1, 21),
                                       (right-2, 25), (left, 24), (left-1, 18)])
    pygame.draw.polygon(surf, metal, [(left+2, 13), (right-2, 13),
                                      (right-3, 21), (left+2, 22)])
    if wide:
        pygame.draw.rect(surf, light, (1, 12, 6, 5))
        pygame.draw.rect(surf, light, (17, 12, 6, 5))
    if kind == "ravager":
        for x in (4, 8, 16, 20):
            pygame.draw.polygon(surf, light, [(x-2, 13), (x, 7), (x+2, 13)])
    pygame.draw.polygon(surf, dark, [(6, 11), (8, 4), (13, 2), (18, 5), (19, 12), (13, 15)])
    pygame.draw.polygon(surf, metal, [(8, 9), (10, 5), (14, 4), (17, 7), (16, 11), (10, 12)])
    if direction in (0, 1):
        pygame.draw.rect(surf, glow, (10, 9, 6, 2))
    else:
        pygame.draw.line(surf, glow, (9, 10), (15, 10), 1)
    pygame.draw.line(surf, glow, (10, 16), (14, 18), 2)
    if kind == "architect":
        pygame.draw.polygon(surf, glow, [(8, 4), (7, 0), (11, 3), (15, 0), (17, 4)])
    if direction in (1, 3):
        surf = pygame.transform.flip(surf, True, False)
    return pygame.transform.scale(surf, (max(1, round(size * 24 / 32)), size))


def draw_enemy_sprite(surface, enemy, x, foot_y, zoom):
    dx, dy = getattr(enemy, "visual_direction", (0, 0))
    direction = getattr(enemy, "sprite_direction", 0)
    moving = abs(dx) + abs(dy) > 0.00001
    step = int(pygame.time.get_ticks() / 120) % 4 if moving else 0
    kind = enemy.kind
    size = max(8, round((55 if kind == "architect" else 32) * zoom))
    image = enemy_frame(kind, direction, step, enemy.hit_flash > 0, size)
    surface.blit(image, (round(x - image.get_width() / 2), round(foot_y - size)))
