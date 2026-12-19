from functools import lru_cache

import pygame


@lru_cache(maxsize=24)
def gate_sprite(zoom, opened):
    """A small arch anchored at the center of a doorway tile."""
    w, h = max(12, round(30 * zoom)), max(16, round(38 * zoom))
    image = pygame.Surface((w, h), pygame.SRCALPHA)
    # The arch faces the viewer. Keep its opening transparent when open.
    outer = [(0, h-1), (0, h//3), (w//4, h//10), (w//2, 0),
             (3*w//4, h//10), (w-1, h//3), (w-1, h-1)]
    inner = [(w//5, h-1), (w//5, h//3), (w//2, h//6),
             (4*w//5, h//3), (4*w//5, h-1)]
    pygame.draw.polygon(image, (50, 72, 90), outer)
    pygame.draw.polygon(image, (12, 24, 37, 0) if opened else (15, 28, 42), inner)
    if opened:
        pygame.draw.lines(image, (71, 221, 242), False, inner, max(1, round(zoom)))
    else:
        pygame.draw.line(image, (39, 58, 72), (w//2, h//5), (w//2, h-1))
    return image


def draw_gate(surface, x, foot_y, zoom, opened):
    image = gate_sprite(round(zoom * 4) / 4, opened)
    surface.blit(image, (round(x - image.get_width() / 2),
                         round(foot_y - image.get_height())))
