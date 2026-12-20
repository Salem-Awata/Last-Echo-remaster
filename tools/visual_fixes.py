"""Run python -m tools.visual_fixes STAGE to capture a controlled room."""
from tools.asset_preview import game, pg, room, OUT
import sys

DEST = OUT/"fixes"


def game_path(n):
    return OUT.parents[2]/"build"/f"stage{n}.png"


def scene(wave):
    g=game.Game(42,3)
    g.generator.config.wave=wave
    arena=max(g.rooms,key=lambda r:r.w*r.h)
    x,y=arena.center
    g.player.x,g.player.y=x,y
    g.enemies=g.enemies[:3]
    for e,kind,(a,b) in zip(g.enemies,("brute","stalker","phantom"),((2,-1),(-3,1),(3,2))):
        e.kind=e.skin=kind
        e.x,e.y=x+a,y+b
        e.radius=game.ACTORS[kind][2]
    e=g.enemies[0]
    e.attack_phase,e.phase_time,e.attack_facing="windup",.56,(-1,0)
    g.traps=[(x-3,y-2)]
    g.towers={}
    render=game.RenderMap(g.generator,42)
    render.static_chunks["blocks"].clear()
    for a,b,kind in [(-3,2,"destructible_crate"),(0,3,"destructible_barrel"),(0,1,"pillar"),(3,3,"cover")]:
        u,v=x+a,y+b
        wx,wy=(u-v)*game.HALF_WIDTH,(u+v)*game.HALF_HEIGHT
        render.static_chunks["blocks"].setdefault((wx//256,wy//256),[]).append((wx,wy,u+v,kind))
    cam=game.Camera(zoom=1.75)
    cam.center_on(x,y)
    render.enemy_animations.update(g.enemies,0)
    room(g,render,cam,True)
    result=game.screen.copy()
    result.blit(game.font.render(game.BIOMES[render.biome]["name"],True,"white"),(24,22))
    return result


if __name__=="__main__":
    game.init_display(42)
    n=int(sys.argv[1])
    pics=[scene(w) for w in ((3,8,13) if n==5 else (3,))]
    DEST.mkdir(exist_ok=True,parents=True)
    (OUT.parents[2]/"build").mkdir(exist_ok=True)
    baseline = OUT/"cold.png" if n==1 else game_path(n-1)
    if baseline.exists():
        old=pg.image.load(baseline)
    else:
        old=pg.image.load(DEST/f"change{n}.png").subsurface((0,0,800,500))
    pg.image.save(pics[0],f"build/stage{n}.png")
    pair=pg.Surface((1600,500))
    for j,pic in enumerate((old,pics[0])):
        pair.blit(pg.transform.scale(pic,(800,500)),(800*j,0))
    pg.image.save(pair,DEST/f"change{n}.png")
    pg.image.save(pg.transform.scale_by(pair,.55),"build/pair.png")
    if n==5:
        strip=pg.Surface((1920,400))
        for i,name in enumerate(("cold","ash","dusk")):
            pg.image.save(pics[i],DEST/(name+".png"))
            strip.blit(pg.transform.scale_by(pics[i],.5),(640*i,0))
        pg.image.save(strip,DEST/"biomes.png")
        pg.image.save(pg.transform.grayscale(pics[0]),DEST/"gray.png")
    pg.quit()
