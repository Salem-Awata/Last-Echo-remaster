"""Native pixel sprites. All units share stamped steel shells and a luminous sensor."""
import math
from functools import lru_cache
import pygame as pg
from last_echo.assets_config import INK,GUN,SLATE,STEEL,FROST,SERVICE,RUST,ALARM

# Shell width, chassis, upper assembly
DESIGNS = {
    "stalker":(12,"legs","fork"), "brute":(19,"tracks","stack"),
    "ranger":(12,"legs","scope"), "phantom":(10,"hover","fin"),
    "ravager":(14,"hover","relay"), "architect":(22,"tracks","crown"),
    "drone":(10,"hover","rotor"), "ram":(18,"tracks","plow"),
    "borer":(15,"tracks","drill"), "courier":(10,"legs","case"),
    "sentinel":(16,"legs","shield"), "unit":(12,"legs","repair"),
}


@lru_cache(1200)
def sprite(kind,state,step,left,height):
    w,base,head=DESIGNS[kind]
    unit=kind=="unit"
    lamp=SERVICE if unit or state=="heal" else ALARM
    paint=FROST if unit or state=="hurt" else RUST if head in ("plow","stack","case") else STEEL
    s=pg.Surface((36,32),pg.SRCALPHA)
    def box(x,y,a,b,c):
        s.fill(c,(x,y,a,b))
    def plate(x,y,a,b,c):
        box(x,y,a,b,INK)
        box(x+1,y+1,a-2,b-2,c)
        box(x+1,y+b-3,a-2,2,GUN)
        box(x+2,y+1,a-4,1,FROST if c!=FROST else SERVICE)
    walk=state=="walk"
    dash=state=="dash"
    bob=(step%2 if walk else int(step==2))
    y=12+bob+(4 if dash else 0)+(2 if state=="windup" else 0)
    if base=="hover":
        y-=2
        for x in (13,20):
            box(x,y+9,3,3+step%3,SLATE)
            box(x+1,y+10,1,3, lamp)
    elif base=="tracks":
        plate(6,21,24,9,GUN)
        for x in range(8,28,5):
            box(x+step%2,24,3,3,STEEL)
    else:
        for i in (-1,1):
            stride=(0,3,0,-3)[step%4] if walk else 0
            x=16+i*3+i*stride-(3 if dash else 0)
            foot=30-(3 if walk and i*stride<0 else 0)
            box(x,20,4,foot-20,INK)
            box(x+1,22,2,4,STEEL)
            box(x-1,foot-3,7,3,INK)
            box(x,foot-3,4,1,paint)
    l=18-w//2
    plate(l,y,w,12,paint)
    box(l+3,y+5,w-6,4,GUN)
    box(17,y+6,3,2,lamp)
    if head in ("rotor","fin"):
        for x in (3,25):
            plate(x,y-2,8,11,SLATE)
            box(x+2,y,4,2,lamp)
            if head=="rotor":
                box(x-1,y-4,10,1,STEEL)
    if head in ("stack","crown","relay","fork","repair"):
        for x in (l-2,l+w-2):
            box(x,y-7,4,12,INK)
            box(x+1,y-6,2,7,RUST if unit else STEEL)
            box(x+1,y-7,2,2,lamp)
    if head=="case":
        plate(5,y-4,11,17,RUST)
        box(7,y,7,1,FROST)
    if head=="repair":
        plate(9,y+1,6,10,RUST)
        box(11,y+4,2,3,SERVICE)
    if head=="crown":
        plate(4,y-8,28,8,SLATE)
        for x in (7,14,21,28):
            box(x,1,2,7,ALARM)
    h=14 if head in ("repair","shield","crown") else 11
    plate(20-h//2,y-9,h,11,paint)
    box(21-h//2,y-6,h-2,4,INK)
    box(20 if unit else 19,y-5,h//2-1,2,lamp)
    if head=="scope":
        plate(20,y-4,14,6,SLATE)
        box(31,y-3,2,3,lamp)
    if head=="relay":
        box(16,0,2,5,STEEL)
        box(15,0,4,3,SERVICE)
    if head=="shield":
        plate(21,y-2,11,18,SLATE)
        box(25,y,2,11,FROST)
    if head in ("plow","drill"):
        for j in range(4):
            box(23+j*2,y+1+j,3,10-j*2,STEEL if j%2 else FROST)
    if kind=="architect":
        for i in range(step+1):
            box(9+5*i,y+4,3,2,ALARM)
    if state=="windup":
        box(13,y-1,12,2,ALARM)
    if state=="attack":
        box(24,y+2,5+step,3,ALARM)
        box(26,y+3,4,1,FROST)
    if kind=="borer" and state=="windup":
        s.scroll(dy=step*4)
        s.fill((0,0,0,0),(0,0,36,step*4))
    if dash:
        for j in (0,4,8):
            box(1,y+j,7+step,1,SERVICE)
    if left:
        s=pg.transform.flip(s,True,False)
    scale=height/28
    if scale>=1 and abs(scale-round(scale))<.14:
        scale=round(scale)
    out=pg.transform.scale_by(s,scale)
    if state=="die":
        out=pg.transform.scale(out,(out.get_width(),max(1,out.get_height()*(4-step)//4)))
        out.set_alpha(255-60*step)
    return out,round(2*scale)


@lru_cache(360)
def arm(angle,size):
    source=pg.Surface((36,8),pg.SRCALPHA)
    source.fill(INK,(15,0,20,8))
    source.fill(SLATE,(16,1,18,6))
    source.fill(STEEL,(18,1,14,2))
    source.fill(RUST,(22,1,3,6))
    source.fill(SERVICE,(30,3,6,2))
    source.fill(FROST,(16,2,5,4))
    return pg.transform.rotate(pg.transform.scale_by(source,size/20),-angle)


def draw_unit(surface,p,x,y,zoom,steel=None,active=None):
    if steel:
        return steel.player(surface,p,(x,y),int(zoom),active)
    angle=math.atan2((p.aim_x+p.aim_y)*.5,p.aim_x-p.aim_y)
    state=("die" if p.health<=0 else "dash" if p.dash_time else "hurt" if p.visual_hurt
           else "walk" if any(p.visual_motion) else "idle")
    step=int(p.clock*(13 if state=="walk" else 5))%4 if state!="die" else 3
    body,offset=sprite("unit",state,step,math.cos(angle)<0,round(32*zoom))
    pg.draw.ellipse(surface,INK,(x-10*zoom,y-4*zoom,20*zoom,8*zoom))
    surface.blit(body,body.get_rect(midbottom=(x,y+offset)))
    if state!="die":
        gun=arm(round(math.degrees(angle)),round(20*zoom))
        surface.blit(gun,gun.get_rect(center=(x,y-14*zoom)))
