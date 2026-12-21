"""Run with pygame-ce and Pillow after generate.py. No save files or real display."""
from engine_shots import game, pg, pixels, ROOT, PALETTE, patch, Image, P, math
import preview
from last_echo.machines import DESIGNS, sprite

OUT = ROOT/"docs/batch_1"
DT = 1/60
LOG = []


def check(pic,shown):
    assert shown.tobytes()==preview.scale(pic,2).tobytes()
    return sum(count for count,color in pic.getcolors(pic.width*pic.height) if color not in PALETTE)


def capture(name,g,rm,dt=DT):
    p = g.player
    cam = game.play_camera()
    cam.set_zoom(1)
    cam.center_on(p.x,p.y)
    with patch.object(game,"pointer",return_value=(414,213)):
        game.draw_playfield(g,rm,cam,dt,None,False,True,False,p.clock)
    game.present()
    pic = pixels(game.screen)
    bad = check(pic,pixels(game.window))
    # Replay just this pass's player and sword on a flat floor. Preserve
    # every legacy pixel in the unmodified full-scene captures above.
    isolated = pg.Surface((640,400))
    isolated.fill(P[9])
    game.screen,original = isolated,game.screen
    try:
        game.draw_player(p,cam)
        for fx in g.effects:
            if fx.color==game.GUARD or (fx.color==game.DANGER and fx.max_life==.2):
                game.steel.impact(isolated,game.render_world_to_screen(fx.x,fx.y,cam),1,
                                  fx.color==game.GUARD,fx.max_life-fx.life,fx.x-p.x,fx.y-p.y)
        game.present()
        assert check(pixels(isolated),pixels(game.window))==0,name
    finally:
        game.screen = original
    LOG.append(f"{name} 2x exact | batch outside palette 0 | full scene outside palette {bad}")
    pic.save(OUT/(name+".png"))
    pic.convert("L").save(OUT/(name+"_gray.png"))


def wave():
    g = game.Game(42,1)
    rm = game.RenderMap(g.generator,42)
    last = -1
    for tick in range(3600):
        if last!=len(g.enemies) or g.state=="shop":
            last = len(g.enemies)
            capture(f"wave_{tick:04}",g,rm)
        if g.state=="shop":
            LOG.append(f"Wave 1 cleared at tick {tick}, HP {g.player.health}")
            return
        p = g.player
        move,aim = (0,0),(p.x+1,p.y)
        if g.enemies:
            e = min(g.enemies,key=lambda e:math.hypot(e.x-p.x,e.y-p.y))
            aim = e.x,e.y
            d = math.dist(aim,(p.x,p.y))
            if d>1:
                move = (e.x-p.x)/d,(e.y-p.y)/d
        g.update(DT,move,bool(g.enemies),aim)
    raise RuntimeError(g.state)


def states():
    art = game.steel
    board = pg.Surface((576,288))
    board.fill(P[9])
    names = "idle run dash cut_1 cut_2 dash_strike hurt death spawn revive halo guard".split()
    for idx,name in enumerate(names):
        g = game.Game(42,1)
        p = g.player
        p.clock = 1
        dt = DT
        if name=="run":
            p.visual_motion = (1,0)
        elif name=="dash":
            p.dash_time = .09
        elif name in ("cut_1","cut_2","dash_strike"):
            p.swing = dict(cut_1="Attack1",cut_2="Attack3",dash_strike="DashAttack")[name]
            p.attack_time = p.attack_elapsed = .15
            g.effects.append(game.Effect(p.x+1,p.y,game.DANGER,.2,.2))
        elif name=="hurt":
            p.visual_hurt = .1
        elif name=="death":
            p.health = 0
            dt = .84
        elif name=="spawn":
            p.clock = .14
        elif name=="revive":
            p.revive = 1
            art.observe(g,0)
            p.revive = 0
            art.observe(g,0)
            p.clock += .13
        elif name=="halo":
            p.halo = True
        elif name=="guard":
            g.effects.append(game.Effect(p.x+1,p.y,game.GUARD,.4))
        capture(name,g,game.RenderMap(g.generator,42),dt)
        assert art.pose(p)[0]==("idle" if name in ("guard","halo") else name)
        for row in range(2):
            x,y = 40+idx%6*96,48+idx//6*144
            # One pair of views per row in the review image.
            p.aim_x,p.aim_y = ((1,0),(0,-1))[row]
            p.attack_direction = p.aim_x,p.aim_y
            at = x,y+row*58
            art.player(board,p,at,1,.57 if p.attack_time else None)
            if name=="guard":
                art.impact(board,(x+24,at[1]-14),1,True,.08,1,0)
        label = art.fonts[1].render(name.upper(),False,P[4][:3])
        board.blit(label,(x-label.get_width()//2,y+75))
    review = pixels(board)
    doubled = pg.transform.scale(board,(1152,576))
    assert check(review,pixels(doubled))==0
    LOG.append("Isolated player and sword lineup 2x exact | outside palette 0")
    review.save(OUT/"lineup.png")
    preview.scale(review,4).save(OUT/"lineup_4x.png")
    review.convert("L").save(OUT/"lineup_gray.png")


def silhouettes():
    tall = "boss/architect_idle" in preview.INFO
    dst = Image.new("RGBA",(480,178 if tall else 160),P[10])
    for i,name in enumerate(DESIGNS):
        if name=="unit":
            pic = preview.cell(preview.UNIT)
        elif name=="stalker":
            pic = preview.cell("enemies/fork_scout_idle")
        elif name=="brute" and "enemies/stack_press_idle" in preview.INFO:
            pic = preview.cell("enemies/stack_press_idle")
        elif name=="ranger" and "enemies/optic_sentry_idle" in preview.INFO:
            pic = preview.cell("enemies/optic_sentry_idle")
        elif name=="sentinel" and "enemies/gate_guard_idle" in preview.INFO:
            pic = preview.cell("enemies/gate_guard_idle")
        elif name=="drone" and "enemies/indexer_idle" in preview.INFO:
            pic = preview.cell("enemies/indexer_idle")
        elif name=="phantom" and "enemies/phase_skid_idle" in preview.INFO:
            pic = preview.cell("enemies/phase_skid_idle")
        elif name=="ravager" and "enemies/relay_idle" in preview.INFO:
            pic = preview.cell("enemies/relay_idle")
        elif name=="courier" and "enemies/dispatch_unit_idle" in preview.INFO:
            pic = preview.cell("enemies/dispatch_unit_idle")
        elif name=="ram" and "enemies/rail_plow_idle" in preview.INFO:
            pic = preview.cell("enemies/rail_plow_idle")
        elif name=="borer" and "enemies/core_drill_idle" in preview.INFO:
            pic = preview.cell("enemies/core_drill_idle")
        elif name=="architect" and tall:
            pic = preview.cell("boss/architect_idle")
        else:
            src,_ = sprite(name,"idle",0,False,game.ACTORS[name][1])
            pic = Image.frombytes("RGBA",src.get_size(),pg.image.tobytes(src,"RGBA"))
        pic = pic.crop(pic.getbbox())
        x,y = 40+i%6*80,(76 if tall else 58)+i//6*80
        dst.paste((0,0,0,255),(x-pic.width//2,y-pic.height,x-pic.width//2+pic.width,y),pic.getchannel("A"))
        preview.text(dst,x-3*len(name),y+5,name.upper())
    preview.scale(dst,2).save(OUT/"silhouettes.png")


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    preview.DOC = OUT/"contacts"
    preview.DOC.mkdir(exist_ok=True)
    for key in preview.INFO:
        if key.startswith(("player/","weapons/")):
            preview.contacts(key)
    # Native-size cropped strips keep all four sweeps easy to compare.
    strip = Image.new("RGBA",(4*5*100,16*58),P[9])
    for n,key in enumerate(("cut_1","cut_2","dash","finish")):
        for j in range(16):
            for i in range(preview.INFO["weapons/"+key]["frames"]):
                cell = preview.cell("weapons/"+key,i,j)
                strip.alpha_composite(cell,((n*5+i)*100+50-cell.width//2,58*j+29-cell.height//2))
    strip.save(OUT/"sweeps.png")
    game.init_display(42)
    try:
        silhouettes()
        states()
        wave()
        report = "\n".join(LOG)+"\n"
        print(report)
        (OUT/"audit.txt").write_text(report)
    finally:
        pg.quit()


if __name__=="__main__":
    main()
