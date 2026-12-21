"""Native, binary-alpha environmental effects. All motion is frame indexed."""
import math


def arc(c, i, row):
    paths = [
        (1,15, 6,9, 10,12, 14,5, 16,10, 22,7),
        (1,14, 7,14, 11,5, 12,13, 18,9, 22,8),
        (1,15, 6,17, 8,10, 14,14, 17,6, 22,8),
        (1,15, 7,11, 12,16, 15,10, 19,11, 22,8),
    ]
    path = paths[i]
    c.line(20, *(v + j%2 for j,v in enumerate(path)))
    c.line(15, *path)
    c.line(4, *path[4:6], 9+i, 18, 6+i, 20)
    c.box(1,14,3,2,4)
    c.box(20,7,3,2,4)


def dust(c, i, row):
    for x,y,dx in ((6,11,-1),(8,9,1),(10,13,1),(5,8,-1)):
        size = (3,4,3,2,2)[i]
        c.box(x+dx*i,y-i,size,size,(1,2,10,11,3)[i])
        if i<3:
            c.box(x+dx*i,y-i,size-1,1,12)


def sparks(c, i, row):
    for x,y in ((5-i,7-i),(5+i,6-i),(6+i,8)):
        c.line((15,18,6,17)[i],x,y,x+1,y-1)
    if i<2:
        c.box(4,8,4,2,4)


def steam(c, i, row):
    # Broken rims and a narrowing stem keep the floor warning visible.
    for j in range(3):
        x = 16 + (-1,1,-1)[j]*(2+i)
        y = 40-5*i-5*j
        r = (3,4,5,6,5,3)[i]
        shade = (13,4,13,12,3,11)[i]
        c.line(shade,x-r,y+2,x-r,y-1,x-r+2,y-3,x+r-2,y-3,x+r,y-1,x+r,y+1)
        c.box(x-r+1,y-2,3,2,4 if i<3 else 12)
        c.box(x+1,y+1,3,1,3)
    if i<4:
        c.box(14,39-i*4,2,5+i*4,12)
        c.box(18,40-i*3,2,4+i*3,4)


def glint(c, i, row):
    r = (2,4,7,5,2)[i]
    tone = (18,19,15,19,6)[i]
    c.box(8-r,8,1+2*r,1,tone)
    c.box(8,8-r,1,1+2*r,tone)
    c.box(7,7,3,3,15 if i in (1,2) else 19)
    if i in (2,3):
        c.box(2,2+i,2,2,19)
        c.box(12,9+i,2,2,18)


def repair(c, i, row):
    y = 17-3*i
    r = (3,5,6,5,4)[i]
    for width,tone in ((3,0),(2,21)):
        c.box(12-width,y-r,2*width,2*r,tone)
        c.box(12-r,y-width,2*r,2*width,tone)
    c.box(10,y-r,4,1,15 if i<3 else 4)
    if i>0:
        c.box(4,19-i*2,2,2,21)
        c.box(18,15-i*2,2,2,21)


def mote(c, i, row):
    if i==0:
        c.box(3,3,2,1,12)
    elif i==1:
        c.box(3,3,2,2,6)
        c.box(4,2,1,2,18)
    else:
        c.box(3,2,1,4,23)
        c.box(3,5,2,1,12)


def shock(c, i, row):
    radius = 11+7*i
    for j in range(12):
        start = j*math.pi/6
        for offset,tone in ((0,(15,4,7,7,7,7,20,3)[i]),(-3,4 if i<6 else 12)):
            points = []
            for n in range(6):
                a = start+n*(.094-.006*i)
                points.extend((64+round((radius+offset)*math.cos(a)),
                               32+round((radius+offset)*.5*math.sin(a))))
            c.line(tone,*points)
        x = 64+round(radius*math.cos(start))
        y = 32+round(radius*.5*math.sin(start))
        c.box(x-1,y-1,3,2,4 if i<6 else 12)


def arrival(c, i, row):
    span = (9,14,17,19,21,22)[i]
    tone = (7,15,4,12,3,11)[i]
    top = (32,24,14,6,4,2)[i]
    for sign in (-1,1):
        x = 24+sign*span
        c.box(x-1,top,2,7,tone)
        c.line(tone,x,top,x-sign*5,top)
        if i<5:
            c.line(7,x,36,x-sign*6,39,x-sign*10,39)
            c.box(x-1,31,2,5,12)
    if i<4:
        c.box(24-span,top+3,2*span,1,4)


def export(emit):
    for name,size,pivot,times,paint in (
        ("electrical_arc",(24,24),(12,12),[45]*4,arc),
        ("oil_dust",(16,16),(8,8),[50]*5,dust),
        ("hot_sparks",(12,12),(6,6),[60]*4,sparks),
        ("steam",(32,48),(16,44),[70]*6,steam),
        ("pickup_glint",(16,16),(8,8),[45]*5,glint),
        ("repair_cross",(24,24),(12,12),[50]*5,repair),
        ("ambient_motes",(8,8),(4,4),[0]*3,mote),
        ("phase_shock",(128,64),(64,32),[75]*8,shock),
        ("arrival",(48,48),(24,36),[70]*6,arrival),
    ):
        static = name=="ambient_motes"
        extra = {"states":["dust","cinder","droplet"]} if static else {}
        emit("fx/"+name,size,pivot,times,paint,state="static" if static else "effect",
             loop=False,wired=True,priority="P1",**extra)
