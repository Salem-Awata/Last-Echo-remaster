"""Opt-in desktop art sampler. No imports from simulation or generator."""
import json
import math
from functools import lru_cache
from pathlib import Path
import pygame as pg

ROOT = Path(__file__).resolve().parents[1]/"assets/steel_archive"
BLADE = "weapons/capacitor_blade"
SLASH = "weapons/cut_1"
SCOUT = "enemies/fork_scout_"


def wall_mask(cells, col, row):
    # Same direction order as border_style, but bits mean adjoining WALLS.
    return sum(1 << i for i,(dc,dr) in enumerate(((1,0),(0,1),(-1,0),(0,-1)))
               if (col+dc,row+dr) in cells)


def origin(anchor,pivot,z):
    return tuple(round(a)-z*p for a,p in zip(anchor,pivot))


def validate(a,size,z):
    w,h = a["cell"]
    n,m = a["frames"],len(a["rows"])
    x,y = a["pivot"]
    if min(w,h,n,m)<=0 or size!=(w*n*z,h*m*z):
        raise ValueError(f"Bad sheet dimensions: {a['path']}")
    if not (0<=x<w and 0<=y<h):
        raise ValueError("Invalid pivot")
    if len(a["durations_ms"])!=n or any(t<0 for t in a["durations_ms"]):
        raise ValueError("Invalid timing")
    if len(a["sockets"])!=m or any(len(row)!=n for row in a["sockets"]):
        raise ValueError("Invalid socket layout")
    for row in a["sockets"]:
        for frame in row:
            if any(not (0<=u<w and 0<=v<h) for u,v in frame.values()):
                raise ValueError("Invalid socket")


class SteelArt:
    def __init__(self,root=ROOT):
        data = json.loads((root/"manifest.json").read_bytes())
        self.entries = data["assets"]
        self.cells = {}
        self.fonts = {z:Bitmap(self,z) for z in (1,2)}
        for key,a in self.entries.items():
            for z,field in ((1,"path"),(2,"double")):
                if field not in a:
                    continue
                sheet = pg.image.load(str(root/a[field])).convert_alpha()
                validate(a,sheet.get_size(),z)
                w,h = (v*z for v in a["cell"])
                for r in range(len(a["rows"])):
                    for i in range(a["frames"]):
                        self.cells[key,z,r,i] = sheet.subsurface(i*w,r*h,w,h)

    def frame(self,key,seconds=0,progress=None):
        a = self.entries[key]
        total = sum(a["durations_ms"])
        if not total:
            return 0
        t = seconds*1000 if progress is None else progress*total
        if progress is None and a.get("loop"):
            t %= total
        for i,d in enumerate(a["durations_ms"]):
            t -= d
            if t<0:
                return i
        return a["frames"]-1

    def blit(self,dst,key,pos,z=1,i=0,r=0):
        at = origin(pos,self.entries[key]["pivot"],z)
        dst.blit(self.cells[key,z,r,i],at)
        return at

    def angle(self,key,dx,dy):
        bearing = math.degrees(math.atan2(dy,dx))
        rows = self.entries[key]["rows"]
        return min(range(len(rows)),key=lambda i:abs((bearing-rows[i]+180)%360-180))

    def player(self,dst,p,pos,z,active):
        dx,dy = p.attack_direction if p.attack_time else (p.aim_x,p.aim_y)
        key = "player/service_unit_"+("run" if math.hypot(*p.visual_motion)>1e-5 else "idle")
        a = self.entries[key]
        name = ("rear" if dx+dy < -1e-7 else "front")+("_left" if dx-dy < -1e-7 else "_right")
        row = a["rows"].index(name)
        i = self.frame(key,p.clock)
        x,y = origin(pos,a["pivot"],z)
        hx,hy = a["sockets"][row][i]["hand"]
        grip = x+z*hx,y+z*hy
        behind = a["blade_layer"][row]=="behind"
        self.blit(dst,"world/contact_shadow",pos,z,1)
        if not behind:
            self.blit(dst,key,pos,z,i,row)
        if p.health>0:
            self.blit(dst,BLADE,grip,z,r=self.angle(BLADE,dx,dy))
            if active is not None:
                self.blit(dst,SLASH,(pos[0],grip[1]),z,self.frame(SLASH,progress=active),
                          self.angle(SLASH,dx,dy))
        if behind:
            self.blit(dst,key,pos,z,i,row)

    def scout(self,enemy,pose,z):
        wind = getattr(enemy,"attack_phase","")=="windup"
        key = SCOUT+("windup" if wind else "idle")
        direction = getattr(enemy,"sprite_direction",0)
        row = self.entries[key]["rows"].index(("front_right","front_left","rear_right","rear_left")[direction])
        t = enemy.phase_time if wind else (pose.elapsed if pose else 0)
        return key,self.frame(key,t),row

    @lru_cache(64)
    def nine(self,key,size,state):
        src = self.cells[key,1,0,state]
        b = self.entries[key]["inset"]
        dst = pg.Surface(size,pg.SRCALPHA)
        def strips(n,w):
            yield 0,0,b
            for x in range(b,n-b,w-2*b):
                yield x,b,min(n-b-x,w-2*b)
            yield n-b,w-b,b
        for x,u,w in strips(size[0],src.get_width()):
            for y,v,h in strips(size[1],src.get_height()):
                dst.blit(src,(x,y),(u,v,w,h))
        return dst

    def panel(self,dst,rect):
        dst.blit(self.nine("ui/panel",rect.size,0),rect)

    def button(self,dst,rect,label,font,selected=False):
        hot = selected or rect.collidepoint(tuple(v//2 for v in pg.mouse.get_pos()))
        state = 2 if hot and pg.mouse.get_pressed()[0] else int(hot)
        dst.blit(self.nine("ui/button",rect.size,state),rect)
        pic = font.render(label,False,(204,228,232))
        dst.blit(pic,pic.get_rect(center=rect.center))


class Bitmap:
    def __init__(self,art,z):
        self.art,self.z = art,z

    @lru_cache(384)
    def render(self,text,aa,color,bg=None):
        a = self.art.entries["ui/font"]
        w,h = (n*self.z for n in a["cell"])
        out = pg.Surface((max(1,len(text)*w),h),pg.SRCALPHA)
        for i,ch in enumerate(text):
            idx = ord(ch)-a["ascii_start"]
            if not 0<=idx<a["fallback_index"]:
                idx = a["fallback_index"]
            row,col = divmod(idx,a["frames"])
            out.blit(self.art.cells["ui/font",self.z,row,col],(i*w,0))
        out.fill(color,special_flags=pg.BLEND_RGB_MAX)
        out.fill(color,special_flags=pg.BLEND_RGB_MIN)
        return out
