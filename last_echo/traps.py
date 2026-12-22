"""Archive floor machinery. One diamond per cell, four frames per state."""
from functools import lru_cache
import pygame as pg
from last_echo.assets_config import INK,GUN,SLATE,STEEL,FROST,RUST,ALARM,SERVICE
from last_echo.iso_projection import render_world_to_screen
from last_echo.mapgen import CORRIDOR

KINDS=("spikes","steam","plate","electric","laser")


def layout(g,wave):
    result={}
    if wave<2:
        return result
    spawn=g.generator.spawn
    def add(c,kind):
        if (g.grid.is_traversable(*c) and c not in g.generator.doors and
                abs(c[0]-spawn[0])+abs(c[1]-spawn[1])>4 and
                all((e.x,e.y)!=c for e in g.enemies)):
            result.setdefault(c,kind)
    for i,room in enumerate(g.rooms):
        for cell in room.cells():
            flag=g.grid.flag_at(*cell)
            if flag and flag.kind=="hazard":
                add(cell,KINDS[(wave+i)%5])
        if room.room_type=="start":
            continue
        if room.room_type=="treasure":
            x,y=room.center
            for a,b in ((2,0),(-2,0),(0,2),(0,-2)):
                add((x+a,y+b),"plate")
        doors=sorted(c for c in g.generator.doors if room.contains(*c))
        if not doors:
            continue
        x,y=doors[(wave+i)%len(doors)]
        for a,b in ((1,0),(0,1),(-1,0),(0,-1)):
            if g.grid.get(x+a,y+b)!=CORRIDOR:
                continue
            for d in (-1,1):
                cell=x-a-d*b,y-b+d*a
                if room.contains(*cell):
                    add(cell,KINDS[(wave+i)%5])
            if i%2==wave%2:
                for d in (1,2,3):
                    cell=x+d*a,y+d*b
                    if g.grid.get(*cell)!=CORRIDOR:
                        break
                    add(cell,KINDS[(wave+i+2)%5])
            break
    return result


@lru_cache(480)
def tile(kind,state,frame,width):
    art=pg.Surface((48,44),pg.SRCALPHA)
    def diamond(r,color,stroke=0):
        pg.draw.polygon(art,color,[(24,32-r//2),(24+r,32),(24,32+r//2),(24-r,32)],stroke)
    diamond(23,INK)
    diamond(20,SLATE)
    diamond(17,GUN)
    active=state==2
    lamp=(FROST,(FROST,RUST)[frame%2],ALARM)[state]
    diamond(20,lamp if state else STEEL,2 if state else 1)
    if state:
        diamond(13 if active else 3+frame*3,ALARM,1)
    art.fill(lamp,(16+frame*4,37,3,2))
    if kind=="spikes":
        for x,y in ((16,32),(24,29),(32,32),(24,35)):
            h=10+frame if active else 3
            pg.draw.polygon(art,FROST if active else lamp,[(x-3,y),(x,y-h),(x+3,y)])
    elif kind=="steam":
        for i in range(3):
            pg.draw.line(art,lamp,(15+4*i,31+i*2),(24+4*i,27+i*2),2)
            if active:
                pg.draw.circle(art,FROST,(17+i*6,26-(frame*3+i*5)%14),2+i)
    elif kind=="plate":
        diamond(10,lamp)
        diamond(6,INK,1)
    elif kind=="electric":
        pg.draw.lines(art,lamp,False,[(14,33),(21,28),(22,34),(29,29),(34,31)],2)
        if active:
            pg.draw.lines(art,FROST,False,[(18,32),(26,21+frame),(23,29),(30,17+frame)],2)
    else:
        for x in (9,35):
            art.fill(INK,(x,25,5,10))
            art.fill(lamp,(x+1,26,3,5))
        if not active:
            for x in range(15,35,5):
                art.fill(lamp,(x,30,2,1))
        if active:
            art.fill(ALARM,(13,27,23,4))
            art.fill(FROST,(13,28+frame%2,23,1))
    return pg.transform.scale(art,(width,max(1,round(width*44/48))))


def draw(surface,g,cam,steel=None):
    phase=g.trap_time()%1
    if steel:
        for c in sorted(g.traps,key=sum):
            if not g.grid.is_traversable(*c):
                continue
            x,y=render_world_to_screen(*c,cam)
            key,i=steel.trap_frame(g.trap_types.get(c,"plate"),phase)
            pos = x,y+cam.zoomed_half_height
            steel.trap_tile(surface,pos,int(cam.zoom),key,i)
            if phase>.86:
                kind = g.trap_types.get(c)
                if kind in ("steam","electric"):
                    name = "steam" if kind=="steam" else "electrical_arc"
                    steel.effect(surface,"fx/"+name,pos,(phase-.86)/.14,int(cam.zoom))
        return
    state,t=((0,phase/.56) if phase<.56 else (1,(phase-.56)/.3)
             if phase<.86 else (2,(phase-.86)/.14))
    for c in g.traps:
        x,y=render_world_to_screen(*c,cam)
        pic=tile(g.trap_types.get(c,"plate"),state,min(3,int(t*4)),max(1,round(48*cam.zoom)))
        surface.blit(pic,pic.get_rect(midbottom=(x,y+cam.zoomed_tile_height)))
