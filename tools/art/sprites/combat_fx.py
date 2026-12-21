"""Palette-indexed combat animation patterns."""
import math

def warning(c,i,r):
    c.box(0,0,8,8,20)
    for y in range(8):
        for x in range(8):
            if (x+y+i*2)%8<2:
                c.box(x,y,1,1,4)
            elif (x+y+i*2)%8<4:
                c.box(x,y,1,1,7)

def beam(c,i,r):
    c.box(0,0,16,8,20)
    for x in range(16):
        for y in range(8):
            phase = (x+y+i*2)%8
            c.box(x,y,1,1,15 if phase<2 else 4 if phase<4 else 7)

def burst(size,core=False):
    def paint(c,i,r):
        n=10 if core else 6
        center=size//2
        radius=4+round((center-6)*i/(n-1))
        for j in range(8 if core else 6):
            a=math.tau*j/(8 if core else 6)+.25
            x=center+round(math.cos(a)*radius)
            y=center+round(math.sin(a)*radius*.65)
            shade=(15,4,18,6,3)[min(4,i*5//n)]
            width=max(2,(7 if core else 6)-i//2)
            c.box(x-width//2,y-width//2,width,width,shade)
            if i<3:
                c.box(x-1,y-1,2,2,15)
            elif i<n-1:
                c.box(x+round(math.cos(a)*3)-1,y+round(math.sin(a)*3),2,2,3)
        if i<n//2:
            q=max(2,7-i)
            c.poly(4,center-q,center,center,center-q,center+q,center,center,center+q)
            c.box(center-2,center-2,4,4,15)
    return paint

def wake(c,i,r):
    for j in range(3):
        x=6+j*10+i*2
        y=9+j%2*4
        c.poly((14,5,12,3)[i],x,y,x+12,y-2,x+7,y+2,x+2,y+3)
        if i<2:
            c.box(x+3,y,4,1,15)

def export(emit):
    for key,size,pivot,n,paint in (
        ("warning_patterns",(8,8),(0,0),4,warning),
        ("sentry_beam",(16,8),(0,4),4,beam),
        ("mortar_impact",(48,48),(24,24),6,burst(48)),
        ("shutdown_small",(64,64),(32,32),6,burst(64)),
        ("shutdown_core",(64,64),(32,32),10,burst(64,True)),
        ("dash_wake",(48,24),(24,12),4,wake)):
        duration = {"warning_patterns":400,"sentry_beam":200,"mortar_impact":250,
                    "shutdown_small":400,"shutdown_core":3300,"dash_wake":150}[key]
        times = [round((i+1)*duration/n)-round(i*duration/n) for i in range(n)]
        emit("fx/"+key,size,pivot,times,paint,state="effect",loop=False,wired=True,priority="P0")
