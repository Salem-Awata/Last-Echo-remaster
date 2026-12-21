"""Batch 9 proof and regression captures. No changes to the game or shop."""
from itertools import combinations
from PIL import Image, ImageChops
import engine_shots as engine
import batch1_shots as wave
import preview
from preview import P, ROOT, cell, text, scale, INFO
from lint_assets import P2
from last_echo.ui_panels import ICONS, icon

OUT = ROOT/"docs/art_gallery"


def plate(im,x,y,w,h):
    im.paste(P[2],(x,y,x+w,y+h))
    im.paste(P[9],(x+1,y+1,x+w-1,y+h-1))


def gallery():
    pic = Image.new("RGBA",(640,400),P[0])
    text(pic,18,14,"STEEL ARCHIVE  /  09   OPTIONAL ART",4)
    text(pic,478,14,"11 UNWIRED   /   35 CELS",18)
    text(pic,8,39,"01 SHUTTER",5)
    for i,label in enumerate(["CLOSED"]+[f"LIFT {j}" for j in range(1,7)]+["OPEN"]):
        x = 70+i*69
        text(pic,x+14,39,label,13)
        for j in range(2):
            y = 52+j*80
            plate(pic,x,y,64,78)
            pic.alpha_composite(cell("world/shutter",i,j),(x+8,y+3))
            if i==0:
                text(pic,18,y+36,("+COL","+ROW")[j])
    text(pic,18,224,"02   PICKUPS    /    FOUR EXPOSURES",5)
    for j,key in enumerate(k for k in P2 if k.startswith("loot/")):
        x = 18+j*204
        plate(pic,x,239,196,57)
        text(pic,x+9,247,key[5:].replace("_"," ").upper())
        for i in range(4):
            pic.alpha_composite(cell(key,i),(x+22+44*i,266))
    text(pic,18,312,"03   PROPOSED UPGRADES",5)
    text(pic,365,312,"04   BACKEND SHOP",5)
    for j,key in enumerate(k for k in P2 if k.startswith("icons/")):
        x = 18+j*86+(4 if j>=4 else 0)
        plate(pic,x,327,81,56)
        pic.alpha_composite(cell(key),(x+32,336))
        text(pic,x+40-3*len(key[6:]),362,key[6:].upper())
    return pic.convert("RGB")


def grayscale():
    tiles = {k[6:]:cell(k) for k in P2 if k.startswith("icons/")}
    new = set(tiles)
    tiles["edge art"] = cell("icons/edge")
    for name in ICONS:
        surf = icon(name,P[4][:3])
        tiles[name] = Image.frombytes("RGBA",(16,16),engine.pg.image.tobytes(surf,"RGBA"))
    dst = Image.new("RGBA",(560,184),P[0])
    samples = {}
    for j,(key,pic) in enumerate(tiles.items()):
        x,y = j%7*80,j//7*46
        plate(dst,x,y,79,45)
        dst.alpha_composite(pic,(x+31,y+5))
        text(dst,x+39-3*len(key),y+28,key.upper())
        samples[key] = dst.crop((x+31,y+5,x+47,y+21)).convert("L")
    scores = []
    for a,b in combinations(samples,2):
        if a in new or b in new:
            diff = ImageChops.difference(samples[a],samples[b])
            scores.append((sum(diff.histogram()[40:]),a,b))
    n,a,b = min(scores)
    assert n>=32,(n,a,b)
    scale(dst.convert("L"),3).save(OUT/"icons_gray.png")
    return f"Closest grayscale pair {a} / {b}, {n} of 256 pixels differ by at least 40 levels"


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    preview.DOC = OUT/"contacts"
    preview.DOC.mkdir(exist_ok=True)
    wave.OUT = OUT/"engine"
    wave.OUT.mkdir(exist_ok=True)
    engine.game.init_display(42)
    try:
        art = engine.game.steel
        for key in P2:
            a = INFO[key]
            if a["frames"]>1:
                preview.contacts(key)
            for r in range(len(a["rows"])):
                for f in range(a["frames"]):
                    raw = engine.pg.image.tobytes(art.cells[key,1,r,f],"RGBA")
                    assert raw==cell(key,f,r).tobytes(),(key,r,f)
        pic = gallery()
        pic.save(OUT/"p2_native.png")
        scale(pic,2).save(OUT/"p2_unwired.png")
        scale(pic.convert("L"),2).save(OUT/"p2_gray.png")
        shown = Image.open(OUT/"p2_unwired.png")
        assert wave.check(pic,shown)==0
        wave.LOG[:] = ["35 loader cells identical to exports | gallery 2x exact | outside palette 0",grayscale()]
        wave.silhouettes()
        wave.wave()
        for shot in sorted(wave.OUT.glob("wave*.png")):
            with Image.open(shot) as current, Image.open(ROOT/"docs/batch_1"/shot.name) as baseline:
                assert not ImageChops.difference(current,baseline).getbbox(),shot.name
        wave.LOG.append("All wave frames match the Batch 1 captures pixel for pixel")
        wave.LOG[:] = [s.replace("batch outside", "isolated player outside") for s in wave.LOG]
        report = "\n".join(wave.LOG)+"\n"
        print(report)
        (OUT/"audit.txt").write_text(report)
    finally:
        engine.pg.quit()


if __name__=="__main__":
    main()
