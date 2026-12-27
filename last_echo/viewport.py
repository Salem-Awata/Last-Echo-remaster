"""The window: one 16:9 picture that fits any window size.

The game always draws on a small canvas. This module enlarges it as far as the window
allows, centers it and translates mouse positions back to canvas pixels.
"""
import os
import sys

import pygame

SCALE = 2                       # Window pixels per canvas pixel at the smallest size.
WEB = sys.platform == "emscripten"
_view = None


def prepare():
    """Call before pygame.init(). Windows then reports real pixels and shows our icon."""
    if sys.platform == "win32":
        os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
        import ctypes
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("LastEcho.Game")
        except (AttributeError, OSError):
            pass


def fit(canvas, area):
    """The largest centered rectangle with the canvas shape inside the area."""
    scale = min(area[0]/canvas[0], area[1]/canvas[1])
    w, h = max(1, round(canvas[0]*scale)), max(1, round(canvas[1]*scale))
    return pygame.Rect((area[0]-w)//2, (area[1]-h)//2, w, h)


def first_size(canvas, desktop):
    """A window that leaves room for the title bar and the taskbar."""
    step = canvas[0]//4, canvas[1]//4
    n = min(int(desktop[0]*.94)//step[0], int(desktop[1]*.87)//step[1])
    return step[0]*max(4, n), step[1]*max(4, n)


class View:
    """Draw with the graphics card. Sharp at every size, without work for the game loop."""

    def __init__(self, canvas):
        from pygame._sdl2 import video
        self.video = video
        self.canvas = canvas
        self.window = video.Window.from_display_module()
        self.renderer = video.Renderer.from_window(self.window)
        self.full = False
        self.area = None
        desktop = pygame.display.get_desktop_sizes()[0]
        self.window.minimum_size = canvas
        self.window.size = first_size(canvas, desktop)
        self.window.position = video.WINDOWPOS_CENTERED
        self.build()

    def build(self):
        self.area = tuple(self.window.size)
        self.rect = fit(self.canvas, self.area)
        # Whole steps first, then one smooth step down to the exact size.
        whole = min(6, -(-self.rect.w//self.canvas[0]))
        self.small = self.video.Texture(self.renderer, self.canvas, streaming=True, scale_quality=0)
        self.large = self.video.Texture(self.renderer, (self.canvas[0]*whole, self.canvas[1]*whole),
                                        target=True, scale_quality=1)

    def show(self, screen):
        r = self.renderer
        r.logical_size = 0, 0       # SDL sets this again after every resize.
        if self.area != tuple(self.window.size):
            self.build()
        self.small.update(screen)
        r.target = self.large
        self.small.draw()
        r.target = None
        r.draw_color = 6, 10, 17, 255
        r.clear()
        self.large.draw(dstrect=self.rect)
        r.present()

    def locate(self, pos):
        rect = self.rect
        return tuple(min(n-1, max(0, int((v-a)*n/size))) for v, a, size, n in
                     zip(pos, rect.topleft, rect.size, self.canvas))

    def toggle(self):
        self.full = not self.full
        if self.full:
            self.window.set_fullscreen(True)
        else:
            self.window.set_windowed()


def open_window(canvas):
    """Create the window. Returns its display surface."""
    global _view
    _view = None
    size = canvas[0]*SCALE, canvas[1]*SCALE
    if WEB:
        return pygame.display.set_mode(size)
    surface = pygame.display.set_mode(size, pygame.SCALED | pygame.RESIZABLE)
    if pygame.display.get_driver() not in ("dummy", "offscreen"):
        try:
            _view = View(canvas)
        except (ImportError, AttributeError, TypeError, pygame.error) as error:
            print("Simple window used:", error)
            _view = None
    return surface


def show(screen, window):
    global _view
    if _view:
        try:
            _view.show(screen)
            return
        except pygame.error:
            # A lost graphics device needs new textures. A second failure ends this path.
            try:
                _view.build()
                return
            except pygame.error as error:
                print("Simple window used:", error)
                _view = None
    pygame.transform.scale(screen, window.get_size(), window)
    pygame.display.flip()


def locate(pos):
    """Window position to canvas position."""
    return _view.locate(pos) if _view else tuple(v//SCALE for v in pos)


def pointer():
    return locate(pygame.mouse.get_pos())


def toggle_fullscreen():
    if WEB:
        from platform import window as web
        if web.document.fullscreenElement:
            web.document.exitFullscreen()
        else:
            web.document.documentElement.requestFullscreen()
    elif _view:
        _view.toggle()
    else:
        pygame.display.toggle_fullscreen()
