"""Shared panels and cached text for the game UI."""
from functools import lru_cache
import pygame

PANEL = (13, 30, 46)
BORDER = (39, 75, 94)
CYAN = (71, 221, 242)
TEXT = (213, 242, 248)
from last_echo.assets_config import COIN as GOLD


@lru_cache(maxsize=256)
def text_image(font, text, color):
    return font.render(text, True, color)


def panel(surface, rect):
    pygame.draw.rect(surface, PANEL, rect, border_radius=8)
    pygame.draw.rect(surface, BORDER, rect, 1, border_radius=8)


def button(surface, rect, label, font, selected=False):
    panel(surface, rect)
    if selected or rect.collidepoint(pygame.mouse.get_pos()):
        pygame.draw.rect(surface, CYAN, rect, 2, border_radius=8)
    image = text_image(font, label, TEXT)
    surface.blit(image, image.get_rect(center=rect.center))
