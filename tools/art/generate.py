"""Generate the review kit with Pillow and integer pixel primitives."""
from pathlib import Path
from sprites.blade import ANGLES as BLADE_CELS
from sprites import architect, excavators, guard, hazards, interceptors, p2, press, ranged, scout, support
from sprites import architect_attacks as attacks
from sprites import shaft, shop_icons, instruments, cards, menus, combat_fx, environment_fx
from sprites.service import body, arm, TIMES
import math
import json
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/steel_archive"
HEX = """0C1421 1C2B3D 354C63 6789A0 CCE4E8 48DEE4 C76E42 E7424A
162335 25394E 40596E 506D83 87A7B8 AACAD2 A6F5F1 F4FFFF
603B36 925038 E59A59 FFD579 902D42 68D6A1 383650 897EB6""".split()
P = [tuple(bytes.fromhex(c))+(255,) for c in HEX]
EMPTY = P[0][:3]+(0,)
VIEWS = ["front_right","rear_right","front_left","rear_left"]
ANGLES = [i*22.5 for i in range(16)]
assets = {}


class Cell:
    def __init__(self,w,h):
        self.im = Image.new("RGBA",(w,h),EMPTY)
        self.d = ImageDraw.Draw(self.im)

    def box(self,x,y,w,h,c):
        self.d.rectangle((x,y,x+w-1,y+h-1),P[c])

    def line(self,c,*xy):
        self.d.line(xy,P[c])

    def poly(self,c,*xy):
        self.d.polygon(xy,P[c])

    def shell(self,x,y,w,h,mid,light,shade):
        self.box(x+1,y,w-2,h,0)
        self.box(x,y+1,w,h-2,0)
        self.box(x+1,y+1,w-2,h-2,mid)
        self.box(x+1,y+1,w-2,1,light)
        flip = getattr(self,"left",False)
        self.box(x+w-2 if flip else x+1,y+2,1,h-4,light)
        self.box(x+2,y+h-3,w-3,2,shade)
        self.box(x+1 if flip else x+w-3,y+2,2,h-4,shade)
        self.box(x+w-3 if flip else x+1,y,2,1,light)


def emit(key,size,pivot,times,paint,rows=("fixed",),**extras):
    w,h = size
    sheet = Image.new("RGBA",(w*len(times),h*len(rows)),EMPTY)
    sockets = []
    for r in range(len(rows)):
        track = []
        for f in range(len(times)):
            cell = Cell(w,h)
            joints = paint(cell,f,r) or {}
            sheet.paste(cell.im,(w*f,h*r))
            track.append(joints)
        sockets.append(track)
    path = OUT/(key+".png")
    path.parent.mkdir(parents=True,exist_ok=True)
    sheet.save(path)
    if key=="ui/font" or key.split("/")[0] in ("world","player","enemies","weapons","loot","traps","boss","fx") and not key.endswith("_master"):
        target = path.with_name(path.stem+"_2x.png")
        sheet.resize((sheet.width*2,sheet.height*2),Image.Resampling.NEAREST).save(target)
        extras["double"] = target.relative_to(OUT).as_posix()
    assets[key] = dict(path=key+".png",cell=size,pivot=pivot,rows=rows,
                       frames=len(times),durations_ms=times,sockets=sockets,
                       palette_version=1,mirror_allowed=rows==VIEWS or key=="weapons/forearm",
                       hit_markers=extras.pop("hit_markers",[]),**extras)


def actor(kind,action):
    def paint(c,f,r):
        c.left = r>=2
        rear = r%2
        run = action=="run"
        wind = action=="windup"
        bob = (0,-1,-2,-1,0,-1,-2,-1)[f] if run else (0,-1,0,1)[f]
        if wind:
            bob = f
        b,l,s = c.box,c.line,c.shell
        if kind=="unit":
            stride = (-5,-3,0,3,5,3,0,-3)[f] if run else 0
            for side in (1,-1):
                x = 21+side*(4+stride)
                lift = ((0,2,4,3,0,0,0,0)[(f+4*(side==1))%8] if run else 0)
                y = 35-lift-(2 if side==1 else 0)
                l(0,23+side*3,26+bob,x+3,y+2)
                b(x,y-5,6,7,0)
                b(x+1,y-4,4,4,3)
                s(x-1,y,9,5,2,13,1)
                b(x+4,y+1,3,1,4)
            x = 24+int(run)
            y = 20+bob
            s(x+5,y,7,10,3,4,2)
            s(x-8,y-2,15,14,13,15,3)
            b(x-6,y+7,12,2,1)
            b(x+1,y+7,3,1,5)
            if rear:
                s(x-7,y-1,12,11,2,12,1)
                for i in range(3):
                    b(x-4,y+2*i+1,6,1,0)
                b(x-5,y+7,4,1,5)
            else:
                b(x,y+1,5,4,1)
                b(x+2,y+2,2,2,5)
            # Orange shoulder shell and articulated glove.
            hand = ((x+10-stride//2,y+5) if rear else (x+7-stride,y+9-abs(stride)//2))
            b(x-9,y+3,6,7,0)
            s(x-12,y-1,9,9,6,18,17)
            b(x-10,y+2,5,1,4)
            s(x-8,y+6,10,5,3,13,2)
            if hand[0]>x+2:
                s(x,y+5,hand[0]-x+1,5,2,3,1)
            s(hand[0]-3,hand[1]-3,7,7,2,12,1)
            s(x-9,y-14,19,15,13,15,3)
            b(x-6,y-12,9,2,4)
            b(x-4,y-13,3,3,6)
            if rear:
                s(x-7,y-9,13,8,3,12,2)
                b(x-4,y-6,6,1,1)
                b(x-3,y-4,2,1,5)
            else:
                b(x-4,y-9,14,7,0)
                b(x-3,y-8,12,2,2)
                b(x+1,y-7,8,3,5)
                b(x+4,y-7,4,1,15)
            s(x-11,y-9,6,8,3,4,2)
            b(x-9,y-6,2,2,5)
            if not run:
                b(x-9,y-6,2,1,(14,15,5,12)[f])
            joints = {"hand":hand,"shoulder":(x+6,y+2) if rear else (x-7,y+3)}
        else:
            y = 16+bob
            for x in (9,23):
                s(x,26,6,9,2,12,1)
                s(x-1,31,9,5,3,13,1)
            s(8,y-4,23,16,6,18,17)
            b(12,y-6,14,3,0)
            b(13,y-6,11,2,12)
            if rear:
                s(12,y-2,15,11,2,3,1)
                for i in range(3):
                    b(15,y+1+i*2,9,1,0)
                b(18,y+6,3,1,7)
            else:
                b(14,y,17,8,0)
                b(16,y+1,13,5,20)
                b(19,y+2,10,3,7)
                b(23,y+2,5,2,15 if wind else 18)
            for x in (4,29):
                top = y-8-(f*2 if wind else 0)
                s(x,y+3,7,10,2,12,1)
                b(x+2,top,5,y+6-top,0)
                b(x+3,top,2,y+4-top,13)
                b(x+3,top,2,3,15)
                b(x+2,y-2,5,3,7 if wind else 6)
            if wind:
                for i in range(f+1):
                    b(14+3*i,y+9,2,2,15)
            else:
                b(13,y-5,2+f*2,1,7)
            joints = {"fork":(33,top)}
        if r>=2:
            flipped = c.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            c.im.paste(EMPTY,(0,0,*c.im.size))
            c.im.paste(flipped,(1,0))
            joints = {k:(c.im.width-x,y) for k,(x,y) in joints.items()}
        return joints
    return paint

def vec(deg):
    a = math.radians(deg)
    return ((math.cos(a)-math.sin(a))/math.sqrt(2),
            (math.cos(a)+math.sin(a))/(2*math.sqrt(2)))


def blade(c,f,r):
    b = c.box
    b(0,4,12,5,0)
    b(1,5,9,2,17)
    b(2,5,5,1,18)
    c.poly(0,8,2,25,2,31,5,25,9,8,9)
    c.poly(5,10,3,25,3,30,5,24,8,10,8)
    c.poly(15,10,3,24,3,29,5,10,5)
    b(11,6,12,1,3)
    c.shell(7,0,5,12,3,4,2)
    b(8,4,3,4,5)
    b(9,5,2,2,15)
    return {"grip":(5,6),"tip":(31,5)}


def angled(c,f,r):
    # Opposite bearings reflect the authored grid through the hand pivot.
    sign = -1 if r>=4 else 1
    x,y,tip,grid = BLADE_CELS[r%4]
    for j,line in enumerate(grid.strip().splitlines()):
        for i,ch in enumerate(line):
            if ch!=".":
                c.im.putpixel((28+sign*(x+i),28+sign*(y+j)),P[int(ch,16)])
    return {"grip":(28,28),"tip":[28+sign*v for v in tip]}


def cut(c,f,r,kind="cut_1"):
    # Rasterize in the ground plane. Unproject pixel centers to test radius and sweep.
    end = (-24,0,24,43,55)[f]
    span = (27,54,78,67,38)[f]
    center = c.im.width//2
    radius = {"cut_1":31,"cut_2":31,"finish":43,"dash":44}[kind]
    if kind=="finish":
        end += (f-2)*10
        span += 18
    if kind=="dash":
        end += 10
        span -= 12
    sign = -1 if kind=="cut_2" else 1
    for y in range(center-26,center+27):
        for x in range(center-50,center+51):
            dx,dy = x-center,2*(y-center)
            t = (end+sign*(ANGLES[r]+45-math.degrees(math.atan2(dy,dx))))%360/span
            if t>=1:
                continue
            d = radius+f-math.hypot(dx,dy)
            width = (4,7,9,6,3)[f]*(1-t**2)*min(1,12*t)
            if 0<=d<width:
                c.box(x,y,1,1,15 if d<width*(.72 if kind=="finish" else .3) else 14 if d<width*.8 else 5)
    for i in range(3):
        x,y = vec(ANGLES[r]+sign*(end-7-i*8))
        c.box(round(center+x*(radius+4+i)),round(center+y*(radius+4+i)),2,1,(4,15,14,5,3)[f])


def cube(c,h):
    # Each top scanline has even half-width, complementary at y+12.
    for x in range(48):
        start = 12+min(x,47-x)//2
        side = x>=24
        for j in range(h):
            color = (8 if side else 9)
            if j in (0,1,h-5):
                color = 2 if side else 10
            if j in (3,h-6,h-2,h-1) or x%24 in (0,23):
                color = 0 if side else 1
            if h>24 and 6<=j<29:
                if x%24 in (3,4,18,19):
                    color = 1 if side else 2
                if 7<=x%24<=16 and j in (9,12,15):
                    color = 0
                if 8<=x%24<=14 and j==23:
                    color = 6 if side else 18
                if 10<=x%24<=12 and j==5:
                    color = 5
            c.box(x,start+j,1,1,color)
    for y in range(24):
        a = 1+2*min(y,23-y)
        c.box(24-a,y,2*a,1,2)
        c.box(24-a,y,2,1,11 if y<12 else 9)
        c.box(22+a,y,2,1,10 if y<12 else 9)


def floor(c,f,r):
    cube(c,24)
    if f<3:
        for i in range(3):
            x = 11+(f*7+i*11)%23
            y = 8+(i*3+f*5)%8
            c.box(x,y,2+i%2,1,10 if i!=1 else 9)
    if f==3:
        for x,y in [(8,11),(22,4),(36,11),(22,18)]:
            c.box(x,y,3,2,1)
            c.box(x,y,2,1,12)
    if f==4:
        c.line(9,7,8,14,10,19,9,24,14,31,15,34,18)
        c.line(9,24,14,21,15,20,17)
        c.line(11,14,11,19,10,22,13)


def wall(c,f,r):
    # Constant face profiles along the two projected axes. No per-cell end caps.
    for x in range(48):
        start = 12+min(x,47-x)//2
        for j in range(40):
            color = 9 if x<24 else 8
            if j in (0,1,5,30,34):
                color = 11 if x<24 else 2
            elif j in (3,6,29,35,39):
                color = 0
            elif j==9:
                color = 17 if x<24 else 16
            c.box(x,start+j,1,1,color)
    for y in range(24):
        a = 1+2*min(y,23-y)
        c.box(24-a,y,2*a,1,10)
        # Only bevel edges without a connecting neighbor.
        if not f & (4 if y<12 else 2):
            c.box(24-a,y,2,1,12 if y<12 else 2)
        if not f & (8 if y<12 else 1):
            c.box(22+a,y,2,1,11 if y<12 else 2)
    for bit,dx,dy in [(1,12,6),(2,-12,6),(4,-12,-6),(8,12,-6)]:
        if f & bit:
            for j in range(12):
                x = 24+j if dx>0 else 23-j
                y = 12+j//2 if dy>0 else 11-j//2
                c.box(x,y-1,1,3,2)
                c.box(x,y,1,1,12)
    if f not in (5,10):
        c.poly(1,18,12,24,9,30,12,24,15)
        c.box(22,11,4,2,6)


def shadow(c,f,r):
    w = (10,14)[f]
    for y in range(-5,6):
        for x in range(-w,w+1):
            d = (x/w)**2+(y/(w*.4))**2
            if d<.94 and (d<.55 or (x+y)%2==0):
                c.box(25+x,13+y,1,1,0)


def coin(c,f,r):
    w = (6,4,2,1,3,5)[f]
    for y in range(-6,7):
        a = max(1,round(w*math.sqrt(1-(y/6.5)**2)))
        c.box(8-a,8+y,2*a+1,1,0)
        if abs(y)<6:
            c.box(9-a,8+y,2*a-1,1,19 if y<1 else 6)
        if a>=3:
            c.box(10-a,8+y,2*a-3,1,17)
    if w>=4:
        c.box(7,5,2,6,19)
        c.box(6,7,4,2,19)
        c.box(6,3,3,1,15)
    c.box(8,2,1,2,0)

def frame(c,f,r):
    n = c.im.width
    c.shell(0,0,n,n,(1,2,9,8)[f],(12,5,0,2)[f],(2,3,5,1)[f])
    c.box(3,3,n-6,n-6,(1,2,9,8)[f])
    c.box(1,1,2,1,(4,15,2,10)[f])


def reticle(c,f,r):
    if not f:
        c.poly(0,0,0,13,9,8,9,11,15,8,16,5,10,1,14)
        c.poly(4,1,2,10,8,6,8,2,11)
        return
    for i in (-1,1):
        for j in (-1,1):
            x,y = 8+5*i,8+5*j
            c.box(x-1,y-1,3,3,0)
            c.line(5 if f==1 else 6,x-2*i,y,x,y,x,y-2*j)
    c.box(8,8,1,1,15)
    if f==2:
        c.line(7,4,12,12,4)


def edge(c,f,r):
    c.poly(0,1,13,10,2,15,0,14,6,4,15)
    c.poly(5,4,10,11,3,14,2,12,6,6,12)
    c.line(15,4,10,12,3)
    c.line(18,2,8,7,13)
    c.line(4,1,13,4,10)


# Five column bitmaps in ASCII order, bit zero at the top. Last cell is fallback.
FONT = """
0000000000 00005f0000 0007000700 147f147f14 242a7f2a12 2313086462 3649552250 0005030000
001c224100 0041221c00 14083e0814 08083e0808 0050300000 0808080808 0060600000 2010080402
3e5149453e 00427f4000 4261514946 2141454b31 1814127f10 2745454539 3c4a494930 0171090503
3649494936 064949291e 0036360000 0056360000 0814224100 1414141414 0041221408 0201510906
324979413e 7e1111117e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901 3e4149497a
7f0808087f 00417f4100 2040413f01 7f08142241 7f40404040 7f020c027f 7f0408107f 3e4141413e
7f09090906 3e4151215e 7f09192946 4649494931 01017f0101 3f4040403f 1f2040201f 3f4038403f
6314081463 0708700807 6151494543 007f414100 0204081020 0041417f00 0402010204 4040404040
0001020400 2054545478 7f48444438 3844444420 384444487f 3854545418 087e090102 0c5252523e
7f08040478 00447d4000 2040443d00 7f10284400 00417f4000 7c04180478 7c08040478 3844444438
7c14141408 081414187c 7c08040408 4854545420 043f444020 3c4040207c 1c2040201c 3c4030403c
4428102844 0c5050503c 4464544c44 0008364100 00007f0000 0041360800 0804081008 7f4155417f
""".split()


def glyph(c,f,r):
    for x,bits in enumerate(bytes.fromhex(FONT[r*16+f])):
        for y in range(7):
            if bits & (1<<y):
                c.box(x,y,1,1,4)


def halo(c,f,r):
    for i in range(8):
        c.d.arc((1,2,30,13),i*45+5,i*45+36,P[14 if i%4==f else 5],2)


def burst(kind):
    def draw(c,f,r):
        for j in range(6):
            a = math.radians(ANGLES[r]+j*60+17)
            u,v = math.cos(a),math.sin(a)
            if kind=="guard" and j in (0,1,5):
                continue
            radius = 3+f*1.6+j%2
            start = max(0,radius-(5 if kind=="flash" else 3))
            color = (15,14,5,12,3)[f]
            c.d.line((round(12+u*start),round(12+v*start),
                      round(12+u*radius),round(12+v*radius)),P[color],2)
        if kind=="guard":
            c.d.arc((3-f,5-f,17+f,18+f),100,260,P[4],2)
    return draw


def charged(c,f,r):
    sockets = angled(c,f,r)
    for y in range(56):
        for x in range(56):
            pixel = c.im.getpixel((x,y))
            if pixel in (P[5],P[3]):
                c.im.putpixel((x,y),P[(14,15)[f] if pixel==P[5] else (5,14)[f]])
    return sockets


def main():
    for action,times in TIMES.items():
        emit("player/service_unit_"+action,(48,48),(24,40),times,body(action,P),VIEWS,
             blade_layer=["over","behind","over","behind"],loop=action in ("idle","run"),
             hit_markers=[2,3] if action in ("cut_1","cut_2","dash_strike") else
                         [4,5] if action=="finisher" else [],preview_only=action=="finisher")
    emit("player/halo",(32,16),(16,8),[120]*4,halo,loop=True)
    for action,times in [("idle",[220,170,210,180]),("windup",[100,90,70,60])]:
        emit("enemies/fork_scout_"+action,(40,40),(20,36),times,actor("scout",action),
             VIEWS,loop=action=="idle",state=action,priority="P0",wired=True)
    for action,times in scout.TIMES.items():
        emit("enemies/fork_scout_"+action,(40,40),(20,36),times,scout.paint(action,P),
             VIEWS,loop=action=="move",state=action,priority="P0",wired=True,
             hit_markers=[0] if action=="attack" else [])
    emit("enemies/elite_badge",(16,16),(8,8),[180,95,115,180],scout.badge(P),
         loop=True,state="pulse",priority="P0",wired=True)
    for action,times in press.TIMES.items():
        emit("enemies/stack_press_"+action,(56,56),(28,48),times,press.paint(action,P),
             VIEWS,loop=action in ("move","idle"),state=action,priority="P0",wired=True,
             hit_markers=[0] if action=="attack" else [])
    for name in shaft.BASES:
        emit("sky/"+name,(640,400),(0,0),[0],shaft.vault(name,P),state="static",loop=False,
             priority="P0" if name=="archive_shaft" else "P1",wired=True)
    for name,paint in (("gantry",shaft.gantry),("cables",shaft.cables)):
        emit("sky/"+name,(320,200),(0,0),[0],paint,state="static",loop=True,
             parallax_divisor=shaft.LOOPS[name],priority="P1",wired=True)
    emit("sky/vignette",(160,100),(0,0),[0],shaft.vignette,state="static",loop=False,corner=[80,50],
         priority="P1",wired=True)
    for phase,weapon in enumerate(attacks.POSES,1):
        strike = attacks.RING if phase==3 else attacks.STRIKE
        for stage,times in (("wind",attacks.WIND),("active",strike),("recover",attacks.SETTLE)):
            emit("boss/"+weapon+"_"+stage,(96,96),(48,80),times,attacks.action(weapon,stage,P),
                 VIEWS,loop=False,state=stage,phase=phase,priority="P0",wired=True,
                 hit_markers=[0] if stage=="active" else [])
    for action,times in architect.TIMES.items():
        emit("boss/architect_"+action,(96,96),(48,80),times,architect.chassis(action,P),
             VIEWS,loop=action in ("idle","move"),state=action,priority="P0",wired=True)
    for action,times in architect.SHUTTERS.items():
        emit("boss/core_"+action,(96,96),(48,80),times,architect.shutters(action,P),
             VIEWS,loop=False,state=action,priority="P0",wired=True)
    for label,machine in hazards.MACHINES.items():
        for state,duration in hazards.TIMES.items():
            emit("traps/"+label+"_"+state,(48,48),(24,36),[duration]*4,
                 hazards.paint(machine,state,P),loop=False,state=state,priority="P0",wired=True,
                 hit_markers=[0,1,2,3] if state=="active" else [])
    for unit,clips,paint in (("relay",support.RELAY,support.relay),
                             ("dispatch_unit",support.DISPATCH,support.dispatch)):
        for action,times in clips.items():
            emit("enemies/"+unit+"_"+action,(48,48),(24,40),times,paint(action,P),
                 VIEWS,loop=action in ("move","idle"),state=action,priority="P1",wired=True,
                 hit_markers=[0] if unit=="relay" and action=="attack" else [])
    for action,times in excavators.PLOW.items():
        emit("enemies/rail_plow_"+action,(56,48),(28,40),times,excavators.plow(action,P),
             VIEWS,loop=action in ("move","idle"),state=action,priority="P1",wired=True,
             hit_markers=list(range(4)) if action=="attack" else [])
    for action,times in excavators.DRILL.items():
        emit("enemies/core_drill_"+action,(48,48),(24,40),times,excavators.drill(action,P),
             VIEWS,loop=action in ("move","idle"),state=action,priority="P1",wired=True,
             hit_markers=[0] if action=="attack" else [])
    for action,times in interceptors.INDEXER.items():
        emit("enemies/indexer_"+action,(40,40),(20,36),times,interceptors.indexer(action,P),
             VIEWS,loop=action in ("move","idle"),state=action,priority="P0",wired=True,
             hit_markers=[0] if action in ("attack","split") else [])
    for action,times in interceptors.SKID.items():
        emit("enemies/phase_skid_"+action,(48,48),(24,40),times,interceptors.skid(action,P),
             VIEWS,loop=action in ("move","idle"),state=action,priority="P1",wired=True,
             hit_markers=[0] if action=="attack" else [])
    for action,times in guard.TIMES.items():
        emit("enemies/gate_guard_"+action,(56,56),(28,48),times,guard.paint(action,P),
             guard.VIEWS,loop=action in ("move","idle"),state=action,priority="P0",wired=True,
             hit_markers=[0] if action=="attack" else [])
    for action,times in ranged.SENTRY.items():
        emit("enemies/optic_sentry_"+action,(48,48),(24,40),times,ranged.sentry(action,P),
             VIEWS,loop=action in ("move","idle"),state=action,priority="P0",wired=True,
             hit_markers=[0] if action=="attack" else [])
    for action,times in ranged.MORTAR.items():
        emit("enemies/mortar_column_"+action,(48,72),(24,60),times,ranged.mortar(action,P),
             loop=action=="idle",state=action,priority="P0",wired=True,
             hit_markers=[0] if action=="fire" else [])
    emit("weapons/capacitor_blade_master",(32,12),(5,6),[0],blade)
    emit("weapons/capacitor_blade",(56,56),(28,28),[0],angled,ANGLES[::2])
    emit("weapons/energized",(56,56),(28,28),[42,42],charged,ANGLES[::2])
    emit("weapons/forearm",(16,12),(3,6),[102,198],arm(P),["right","left"])
    for kind in ("cut_1","cut_2","finish","dash"):
        n = 96 if kind.startswith("cut") else 128
        times = [21]*4 if kind=="dash" else [16,16,20,16,16]
        emit("weapons/"+kind,(n,n),(n//2,n//2),times,
             lambda c,f,r: cut(c,f,r,kind),ANGLES,hit_markers=list(range(len(times))),
             preview_only=kind=="finish")
    for kind,n in [("spark",5),("flash",3),("guard",4)]:
        emit("weapons/"+kind,(24,24),(12,12),[60,65,65,60] if kind=="guard" else [40]*n,burst(kind),ANGLES)
    emit("world/tread",(48,48),(24,12),[0]*5,floor,
         states=["plain_a","plain_b","plain_c","riveted","cracked"])
    emit("world/bulkhead",(48,64),(24,52),[0]*16,wall,masks=list(range(16)))
    emit("world/contact_shadow",(48,24),(24,12),[0,0],shadow,states=["small","medium"])
    emit("loot/salvage_coin",(16,16),(8,8),[130,90,70,70,90,110],coin,loop=True)
    emit("ui/panel",(12,12),(0,0),[0],frame,inset=4)
    emit("ui/button",(16,16),(0,0),[0]*4,frame,inset=4,
         states=["normal","hover","down","disabled"])
    emit("ui/reticle",(17,17),(8,8),[0]*3,reticle,
         states=["pointer","ready","busy"],hotspots=[[1,1],[8,8],[8,8]])
    emit("ui/font",(6,8),(0,0),[0]*16,glyph,list(range(6)),ascii_start=32,fallback_index=95)
    for name in ("edge", *shop_icons.GRIDS):
        emit("icons/"+name,(16,16),(8,8),[0],edge if name=="edge" else shop_icons.stamp(name),
             state="icon",loop=False,priority="P0",wired=True)
    instruments.export(emit)
    cards.export(emit)
    menus.export(emit)
    combat_fx.export(emit)
    environment_fx.export(emit)
    p2.export(emit,P)
    data = dict(palette=HEX,screen=[640,400],diamond=[48,24],
                layout="Columns per row. Zero ms holds a static cell. Sockets indexed [row][frame].",
                angles="World degrees from +column toward +row. Project (24*(dx-dy),12*(dx+dy)).",
                connections=dict(E=1,S=2,W=4,N=8),assets=assets)
    (OUT/"manifest.json").write_bytes((json.dumps(data,indent=2)+"\n").encode())


if __name__=="__main__":
    main()
