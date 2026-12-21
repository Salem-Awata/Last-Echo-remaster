"""Steel floor inserts. The opaque ground plane is centered at (24,36)."""
from .interceptors import layer

# Reference milliseconds at the initial three-second period. The engine
# samples these proportions using the existing wave-dependent trap clock.
TIMES = {"inactive":420, "warning":225, "active":105}


def diamond(c,r,color,y=36):
    for j in range(r):
        half = 2*(r-j)
        c.box(24-half,y-1-j,2*half,1,color)
        c.box(24-half,y+j,2*half,1,color)


def chassis(c,state,i):
    diamond(c,11,0)
    if state=="warning":
        # A continuous two-row frost perimeter survives even the dim beats.
        diamond(c,10,4)
        diamond(c,8,0)
        for j in range(7):
            for x in range(10+2*j,38-2*j):
                for y in (35-j,36+j):
                    if (x+y+2*i)%7 < 2+i:
                        c.box(x,y,1,1,7)
                    else:
                        c.box(x,y,1,1,20 if i>1 else 0)
        for x in (4,38):
            c.box(x,35,6,2,7 if i%2 else 4)
    else:
        diamond(c,10,7 if state=="active" else 3)
        diamond(c,9,20 if state=="active" else 1)
        diamond(c,7,0)
        if state=="inactive":
            # Traveling maintenance lamps are recessed and never red.
            for j,(x,y) in enumerate(((6,35),(22,27),(38,35),(22,43))):
                c.box(x,y,4,2,13 if i==j else 2)


TOOTH = """
...f...
..whk..
..whk..
..whk..
.fhlsk.
.fhlsk.
.hhlsk.
hlmmssk
hlmmssk
kssbbbk
"""


def spikes(c,put,state,i):
    for n,(x,y) in enumerate(((24,32),(16,36),(32,36),(24,40))):
        c.box(x-3,y-1,7,3,0)
        c.box(x-2,y+1,5,1,3)
        if state=="active":
            height = ((11,10,10,10),(15,12,12,11),(13,15,15,13),(10,11,11,10))[i][n]
            c.box(x-2,y-height+6,5,max(1,height-6),2)
            c.box(x-2,y-height+6,2,max(1,height-6),12)
            put(TOOTH,x-3,y-height)
        else:
            put(".hhk.\nlmmms",x-2,y-1,{"h":"f","l":"r"} if state=="warning" and n<=i else {})


PUFF = """
...fff....
..fwwhh...
.ffwwwhhl.
ffwwwwhhl.
fwwwhhhhhm
.hhhllhhmm
..hlmllmm.
...hlmm...
...hlm....
"""
WISP = """
.hh..
hlmk.
klmk.
.klmk
..kk.
"""


def steam(c,put,state,i):
    if state=="active":
        diamond(c,6,0)
    for j in range(4):
        x,y = 12+3*j,36+2*j
        c.line(0,x,y,x+12,y-6)
        c.line(12 if state!="active" else 6,x,y-1,x+12,y-7)
        if state=="inactive" and i==j:
            c.line(13,x+3,y-2,x+7,y-4)
    if state=="active":
        # Open jets, expanding caps and pieces of escaping vapor.
        for x,y in ((17,35),(23,37),(29,38)):
            c.box(x-1,y-7,4,8,3)
            c.box(x,y-8,2,7,4)
        for x,y in (((13,24),(20,20),(26,25)),((12,19),(20,14),(26,22)),
                    ((10,15),(18,9),(26,17)),((12,18),(21,11),(28,21)))[i]:
            for h in range(28,y+5,-4):
                put(WISP,x+2+(h//4)%2,h)
            put(PUFF,x,y)
        if i==3:
            put(WISP,10,10)
            put(WISP,20,4)


def pressure(c,put,state,i):
    if state=="warning":
        # Draw the cue above the cap, including frame zero.
        diamond(c,5,0)
        diamond(c,4,20)
        put("ffff..ffff\n.fff..fff.\n..ff..ff..\n...ffff...",19,32+i%2)
        put("...ffff...\n..ff..ff..\n.fff..fff.\nffff..ffff",19,36+i%2)
        return
    active = state=="active"
    y = (36,38,38,37)[i] if active else 34
    diamond(c,6,0,37)
    diamond(c,6,7 if active else 3,y+1)
    diamond(c,6,13 if not active else 18,y)
    diamond(c,5,2 if not active else 20,y)
    diamond(c,3,11 if not active else 7,y)
    if active:
        for x in (8,32):
            height = (4,8,10,6)[i]
            c.box(x+1,36-height,6,height,0)
            c.box(x+2,36-height,4,height,3)
            c.box(x+2,36-height,1,height,13)
            put("hffffffk\nlooooouk\nkttttttk",x,35-height)
        put("ff....ff\n.ff..ff.\n..ffff..",20,y-2)
    else:
        c.box(21,y-1,6,2,3)
        c.box(21+i,y-1,3,2,13)


CONTACT = """
.hhhhl.
hlmmmsk
ksssssk
koolluk
.kkkkk.
"""
BOLT = """
.....hhhk
....hhhk.
...hhhk..
..hhhk...
.hhhhhhhk
.kkkhhhk.
...hhhk..
..hhhk...
.hhhk....
.hhk.....
"""


def electric(c,put,state,i):
    # Insulated terminals and a chunky upright bolt, never a floor-length crack.
    for x in (10,31):
        put(CONTACT,x,33)
    if state!="active":
        put(BOLT,19,30,{"h":"f"} if state=="warning" else {})
        return
    paths = (
        (14,34,18,24,24,28,30,20,34,34),
        (14,34,13,22,22,23,26,12,30,25,36,23,34,34),
        (14,34,20,19,23,22,30,10,29,25,37,29,34,34),
        (14,34,18,27,24,16,24,26,31,23,34,34),
    )
    line = paths[i]
    for dx,color in ((-2,20),(2,20),(-1,4),(1,4),(0,15)):
        c.line(color,*(v+(dx if j%2==0 else 0) for j,v in enumerate(line)))
    put(BOLT,19,30,{"h":"w"})


POST = """
.hhhhhk.
hllmmmsk
kmkkkksk
kmlhhmsk
kmlhhmsk
kmkkkksk
kmsssbsk
kmsuubsk
kmsuubsk
kmbbbblk
klmmmmsk
.kkkkkk.
"""


def laser(c,put,state,i):
    for x in (7,33):
        put(POST,x,26,{"h":"r"} if state=="active" else {})
    if state=="active":
        width = (3,5,4,3)[i]
        c.box(12,30-width//2,24,width,7)
        c.box(12,29+i%2,24,1,15)
        c.box(13+6*i,29,4,3,4)
    elif state=="inactive":
        for j in range(4):
            c.box(16+j*5,35,2,2,12 if i==j else 2)


MACHINES = {"spike_cassette":spikes,"steam_vent":steam,"pressure_plate":pressure,
            "electric_panel":electric,"laser_pair":laser}


def paint(machine,state,palette):
    def frame(c,i,row):
        put = layer(c,palette,False)
        chassis(c,state,i)
        machine(c,put,state,i)
        if state=="warning":
            # Inward warning brackets blink independently of the frost border.
            for x,marks in ((5+i,">"),(38-i,"<")):
                grid = "ff...\n.fff.\n..fff\n.fff.\nff..." if marks==">" else "...ff\n.fff.\nfff..\n.fff.\n...ff"
                put(grid,x,33,{"f":"r"} if i%2 else {})
    return frame
