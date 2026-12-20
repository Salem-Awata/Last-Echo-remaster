"""Run python -m tools.asset_preview from the project root."""
import os
from pathlib import Path
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import pygame as pg
import last_echo_game as game
from last_echo.assets_config import ACTORS, DEATH_TIME
from last_echo.enemy_visuals import EnemyPose, draw_enemy_pose
from last_echo.npc_states import ATTACK_PROFILES

OUT = Path("docs/asset_audit/after")
ROLES = {"drone":"Security drone","ram":"Impact ram","courier":"Salvage courier",
          "borer":"Tunnel borer"}


def roster():
    states = ("idle","walk","windup","attack","recover","hurt","die")
    rows = [(skin,1) for skin in ACTORS if skin!="architect"]+[("architect",n) for n in (1,2,3)]
    board = pg.Surface((2240,70+150*len(rows)))
    board.fill("#0e1927")
    for j,name in enumerate(("ACTOR","IDLE","MOVE","TELEGRAPH","ATTACK","RECOVER","HIT","DEATH")):
        board.blit(game.font.render(name,True,"#89e9cd"),(22+j*290,22))
    for i,(skin,phase) in enumerate(rows):
        role = skin
        times = (.22,.12,*ATTACK_PROFILES[role][:3],.15,DEATH_TIME.get(skin,.4))
        y = 60+i*150
        pg.draw.rect(board,"#405164" if i%2 else "#354559",(12,y,2216,146),border_radius=7)
        board.blit(game.font.render(skin.title(),True,"white"),(22,y+35))
        board.blit(game.small_font.render(ROLES.get(role,role) if role!="architect" else f"Phase {phase}",True,"#acc8d6"),(22,y+65))
        for j,state in enumerate(states):
            elapsed = times[j]*(.78 if state=="windup" else .45)
            pose = EnemyPose(0,0,role,int(role in ("sentinel","ravager")),state,elapsed,phase,0,skin)
            x = 292+j*290
            pg.draw.ellipse(board,"#1b2431",(x-21,y+105,42,15))
            draw_enemy_pose(board,pose,x,y+113,1.25 if role=="architect" else 2.0)
    return board


def room(g,render,cam,verify=False):
    game.background.draw(game.screen,cam,g.player.clock)
    render.draw_cached_floor(cam,False)
    game.draw_traps(game.screen,g,cam,render.biome)
    game.draw_scene(render,g,cam,verify=verify)
    game.atmosphere(g,cam,render.biome)


def compare(name,images):
    before = pg.image.load(OUT.parent/(name+"_comparison.png"))
    canvas = pg.Surface((1550,1150))
    canvas.fill("#0e1927")
    for i,title in enumerate(["BEFORE   /   AUDIT","AFTER   /   CURRENT RENDERER"]):
        canvas.blit(game.font.render(title,True,"#89e9cd"),(24+i*750,25))
    for i in range(5):
        canvas.blit(before,(14,65+i*210),(24,129+i*191,720,178))
    for j,img in enumerate(images):
        scale=min(760/img.get_width(),1050/len(images)/img.get_height())
        pic=pg.transform.smoothscale_by(img,scale)
        canvas.blit(pic,(760,65+round((j+.5)*1050/len(images)-pic.get_height()/2)))
    pg.image.save(canvas,OUT/(name+"_before_after.png"))


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    game.init_display(42)
    actors=roster()
    pg.image.save(actors,OUT/"states.png")
    compare("monsters",[actors])
    rooms=[]
    for wave in (3,8,13):
        g=game.Game(42,wave)
        render=game.RenderMap(g.generator,42)
        cam=game.Camera(zoom=1.5)
        arena=max(g.rooms,key=lambda r:sum(r.contains(e.x,e.y) for e in g.enemies))
        g.player.x,g.player.y = arena.center
        cam.center_on(*arena.center)
        render.enemy_animations.update(g.enemies,0)
        room(g,render,cam,True)
        game.screen.blit(game.font.render(game.BIOMES[render.biome]["name"].upper(),True,"white"),(25,24))
        pg.image.save(game.screen,OUT/(render.biome+".png"))
        rooms.append(game.screen.copy())
    compare("map",rooms)
    pg.quit()


if __name__=="__main__":
    main()
