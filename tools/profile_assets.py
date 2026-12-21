"""Visible desktop benchmark. Run with python -m tools.profile_assets."""
import os
from time import perf_counter
import sys

os.environ["SDL_VIDEODRIVER"] = "windows" if sys.platform=="win32" else os.environ.get("SDL_VIDEODRIVER","x11")
from tools.asset_preview import game, pg, room


def measure(crowd):
    g = game.Game(42,15)
    render = game.RenderMap(g.generator,42)
    cam = game.Camera()
    arena = max(g.rooms, key=lambda r:r.w*r.h)
    cells = sorted((c for c in arena.cells() if g.walkable_at(*c,.34)),
                   key=lambda c:sum((a-b)**2 for a,b in zip(c,arena.center)))
    player = g.player
    player.x, player.y = cells.pop(0)
    if not crowd:
        g.enemies = g.enemies[:3]
    boss = g.enemies[0]
    assert boss.kind=="architect"
    for e in g.enemies:
        e.x,e.y = cells.pop(0)
        e.start_x,e.start_y = e.x,e.y
    pg.display.set_caption(f"Last Echo - wave 15 benchmark ({len(g.enemies)} enemies)")
    render.prepare(g.enemies,cam.zoom)
    samples = []
    phases = set()
    clock = pg.time.Clock()
    peak = len(g.enemies)
    for i in range(740):
        start = perf_counter()
        if pg.event.get(pg.QUIT):
            raise SystemExit
        pg.event.clear()
        player.health = player.max_health
        for e in g.enemies:
            e.health = e.max_health
        boss.health = int(boss.max_health * (1,.55,.2)[min(i//240,2)])
        g.update(1/60,(0,0),i%20==0,(boss.x,boss.y))
        peak = max(peak,len(g.enemies))
        cam.center_on(player.x,player.y)
        render.enemy_animations.update(g.enemies,1/60)
        if boss.attack_phase=="attack":
            phases.add(boss.pattern)
        room(g,render,cam)
        for effect in g.effects:
            game.draw_effect(effect,cam)
        game.draw_hud(g,render,cam)
        pg.display.flip()
        clock.tick(60)
        if i>=20:
            samples.append(perf_counter()-start)
    print(len(g.enemies), "enemies, peak",peak, phases, "attacks",
          round(len(samples)/sum(samples),2),"fps",
          round(sorted(samples)[683]*1000,2),"ms p95", round(max(samples)*1000,2),"ms worst")


if __name__=="__main__":
    game.init_display(42)
    print(pg.display.get_driver(),game.screen.get_size())
    try:
        measure(False)
        measure(True)
    finally:
        pg.quit()
