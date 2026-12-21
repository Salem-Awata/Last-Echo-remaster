"""Run from the project root using the pygame-ce + Pillow environment."""
import os
os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", LAST_ECHO_ART="steel")
import math
import sys
from unittest.mock import patch
from PIL import Image, ImageChops
from generate import P, ROOT
sys.path.insert(0,str(ROOT))
import pygame as pg
import last_echo_game as game
from last_echo.steel_art import BLADE, SLASH

OUT = ROOT/"docs/engine_test"
PALETTE = {p[:3] for p in P}


def pixels(surface):
    return Image.frombytes("RGB",surface.get_size(),pg.image.tobytes(surface,"RGB"))


def audit(name,native,shown,clean,legacy,gray=False):
    # Compare every presented pixel to its corresponding logical framebuffer sample.
    if shown.size != tuple(n*2 for n in native.size):
        raise ValueError(name+" presentation size")
    reference = native.resize(shown.size,Image.Resampling.NEAREST)
    if ImageChops.difference(reference,shown).getbbox():
        raise ValueError(name+" broken 2x block")
    # Same frame without atmosphere, then without the replacement draws. Only
    # differences caused by old layers can excuse an off-palette output sample.
    extra = overlay = old = 0
    def colors(im):
        return im.get_flattened_data() if hasattr(im,"get_flattened_data") else im.getdata()
    for px,raw,base in zip(colors(native),colors(clean),colors(legacy)):
        if raw not in PALETTE and raw!=base:
            extra += 1
        if px not in PALETTE:
            if px!=raw:
                overlay += 1
            elif raw==base:
                old += 1
    if extra:
        raise ValueError(f"{name}: {extra} unexpected art pixels")
    shown = shown.convert("L") if gray else shown
    shown.save(OUT/(name+".png"))
    with Image.open(OUT/(name+".png")) as saved:
        if saved.tobytes()!=reference.convert(saved.mode).tobytes():
            raise ValueError(name+" file differs")
    return f"{name}: 2x OK, unexpected 0, legacy {old}, legacy overlays {overlay}"


def capture(name,angle=0,z=None,attack=False,shop=False):
    g = game.Game(42,1)
    p = g.player
    cam = game.play_camera()
    if z:
        cam.set_zoom(z)
    dx,dy = math.cos(math.radians(angle)),math.sin(math.radians(angle))
    aim = p.x+dx*4,p.y+dy*4
    for i in range(10):
        g.update(1/60,(0,0),attack and i==0,aim)
    if attack:
        assert game.SLASH_DAMAGE_START <= p.attack_elapsed/p.attack_duration <= game.SLASH_DAMAGE_END
    if name=='coin':
        g.rewards.drop(p.x+2,p.y)
    if shop:
        g.state = "shop"
        g.shop_options = game.shop_choices(g.seed,g.wave)
    cam.center_on(p.x,p.y)
    cam.x,cam.y = round(cam.x),round(cam.y)
    x,y = cam.world_to_screen(*aim)
    cursor = round(x),round(y+cam.zoomed_half_height-14*cam.zoom)
    art = game.steel
    seen = set()
    def render(quality):
        rm = game.RenderMap(g.generator,42)
        if not quality:
            rm.floor_marks.clear()  # Legacy translucent crack overlays.
        with patch.object(game,"pointer",return_value=cursor):
            game.draw_playfield(g,rm,cam,1/60,None,False,quality,False,1.0)
        return pixels(game.screen)

    checked = set()
    def trace(dst,key,pos,z=1,i=0,r=0,**options):
        seen.add((key,r))
        if key.startswith(("world/","weapons/","player/","enemies/","loot/")):
            assert z==cam.zoom
            if (key,i,r) not in checked:
                src = pixels(art.cells[key,1,r,i])
                expected = src.resize((src.width*z,src.height*z),Image.Resampling.NEAREST)
                if pixels(art.cells[key,z,r,i]).tobytes()!=expected.tobytes():
                    raise ValueError(f"{name}: bad world cell {key}")
                checked.add((key,i,r))
        return original(dst,key,pos,z,i,r,**options)
    original = art.blit
    with patch.object(art,"blit",trace):
        native = render(True)
    game.present()
    shown = pixels(game.window)
    assert ("weapons/energized" if attack else BLADE,angle//45) in seen
    if name=="coin":
        assert ("loot/salvage_coin",0) in seen
    if attack:
        assert (SLASH,angle//22.5) in seen
    clean = render(False)
    def blank(text,aa,color,bg=None):
        return pg.Surface((1,1),pg.SRCALPHA)
    game.text_image.cache_clear()
    with patch.object(art,"blit"), patch.object(art,"panel"), patch.object(art,"button"), \
            patch.object(art.fonts[1],"render",blank), patch.object(art.fonts[2],"render",blank):
        legacy = render(False)
    game.text_image.cache_clear()
    result = [audit(name,native,shown,clean,legacy)]
    if name=="default":
        result.append(audit("grayscale",native,shown,clean,legacy,True))
    return result


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    game.init_display(42)
    try:
        lines = capture("default")+capture("zoom_1",z=1)+capture("zoom_2",z=2)
        lines.extend(capture("coin"))
        for angle in range(0,360,45):
            lines.extend(capture(f"swing_{angle:03}",angle,attack=True))
        lines.extend(capture("shop",shop=True))
        lines.append(f"PASS {len(lines)} PNGs, 640x400 to 1280x800. Counts in native pixels. Grayscale checked against converted reference.")
        report = "\n".join(lines)+"\n"
        print(report)
        (OUT/"audit.txt").write_text(report)
    finally:
        pg.quit()


if __name__=="__main__":
    main()
