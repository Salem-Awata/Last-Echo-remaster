"""Architect action poses. The AI owns all three phase clocks."""
from .architect import chassis
from .interceptors import layer

WIND = [150,130,120,110,110,110,130,190]
STRIKE = [45,45,50,50,60]
RING = [40,40,40,40,40,50]
SETTLE = [125,145,185,235,310]
# Top claw y, jaw spread, carriage x, chassis pose. The two teeth
# trace the same sweep on opposing sides of the bearing.
CLAMP = {
    "wind": [(39,3,69,0),(35,5,70,1),(29,7,71,2),(24,9,73,3),
             (19,10,75,3),(15,12,76,2),(12,13,77,2),(10,15,77,3)],
    "active":[(16,14,78,2),(25,12,79,1),(36,9,80,0),(46,6,78,4),(51,3,76,5)],
    "recover":[(51,3,75,5),(48,4,73,0),(45,5,71,1),(42,4,69,2),(40,2,68,0)],
}
# Cylinder extension, height, compression ridges, chassis pose.
PISTON = {
    "wind":[(5,44,1,0),(8,42,1,1),(11,40,2,2),(15,38,2,3),
            (18,37,3,4),(17,36,3,5),(16,35,4,0),(15,34,5,0)],
    "active":[(15,35,5,1),(19,37,4,2),(20,38,3,3),(18,39,2,4),(17,40,2,5)],
    "recover":[(17,41,2,5),(13,42,2,4),(9,43,1,3),(5,44,1,2),(2,45,1,0)],
}
# Twin capacitor height, spacing, vent charge, chassis pose.
RING_POSE = {
    "wind":[(33,24,1,0),(29,26,1,1),(24,29,2,2),(19,31,2,3),
            (15,33,3,4),(11,34,3,5),(8,36,4,0),(5,37,5,1)],
    "active":[(6,38,5,1),(9,39,5,2),(14,39,4,3),(18,38,4,4),(24,36,3,5),(27,35,2,0)],
    "recover":[(28,35,2,0),(30,33,2,1),(31,31,1,2),(33,29,1,3),(35,26,0,0)],
}
POSES = {"clamp":CLAMP,"piston":PISTON,"overload":RING_POSE}

# High and low carbide teeth with a recessed red strip between their edges.
UPPER = """
..hhhhhhhhhhkk.
.hllllmmmmmmssk
hlmmssssssslhlk
kmskuuouukkslmk
kmskkkkkkkkhlmk
.kssbbbbbk.krsk
..kkkkkkk..krsk
...........klmk
............khk
.............k.
"""
LOWER = """
.............h.
............hlk
...........hlmk
...........lrsk
..hhhhhhh..lrsk
.hlllmmmmk.kmsk
hmsskkkkkkkmsbk
kmskkuuuukssbbk
.kssssssssssbk.
..kkkkkkkkkkk..
"""
JOINT = """
..hhhlkk..
.hlllmmkk.
hlmkkkkmsk
lmkooooumk
kmkouuoumk
kskouuoumk
kskuuuutsk
.kskkkkbk.
..kssbbk..
...kkkk...
"""
RAIL = """
hlmmssk
hlmssbk
kmssssk
kuuuutk
"""
BAR = """
hhhl
lmmm
ssss
kkkk
mmmm
sssb
bbbk
kkkk
"""
RAM = """
..hhhhhk..
.hllllmsk.
hlmsssklhk
kmkkksklmk
kmorksklmk
kmuuksklmk
kmskkskhhk
klmmmmklmk
kmssssklmk
kmkkkkklmk
kmoouuklmk
kmuuuuklmk
kmkkkkklmk
klmmmmklmk
kmskksshhk
kmorksklmk
kmuuksklmk
kmkkksklmk
.kssssksk.
..kkkkkk..
"""
COIL = """
....hhhkk....
...hlllmsk...
..hlmssbssk..
.hlskkkkksmk.
hmskrrrddksmk
lmskrffrdksmk
kmskrffrdksbk
ksbkrrrddksbk
.kskkkkkkkbk.
..klmmmmmkk..
.hlllllllllk.
.ksssssssssk.
..kkbbbbkkk..
"""
FIN = """
...hhkk...
..hllmsk..
.hlmssssk.
hmsssssssk
kmkkkkkkbk
kmrrrrddbk
kmkkkkkkbk
klmmmmmmmk
.kssbbbkk.
..kkkkkk..
"""


def action(weapon,stage,palette):
    base = chassis("idle",palette)

    def paint(c,i,row):
        rear,left = row%2,row>=2
        a,b,d,body = POSES[weapon][stage][i]
        sockets = base(c,body,row)
        put = layer(c,palette,left)
        # Reverse view exposes oxide return piping. Bright tips are impact only.
        trim = {"o":"u","l":"m","m":"s"} if rear else {}
        if stage=="active":
            trim.update(r="w",d="f")
        if weapon=="clamp":
            y = a-(4 if rear else 0)
            tx,ty = d+12,y+9+b//2
            for h in range(min(y+4,42),max(y+12+b,46),4):
                put(RAIL,d,h,trim)
            for x in range(65,d,4):
                put(BAR,x,41,trim)
            put(JOINT,d-2,40,trim)
            put(UPPER,d,y,trim)
            put(LOWER,d,y+9+b,trim)
            if rear:
                put("ooouuk\nkktttk",d+1,y+3)
        elif weapon=="piston":
            x,y = 65+a,b-(6 if rear else 0)
            tx,ty = x+8,y+10
            for u in range(64,x,4):
                put(BAR,u,y+6,trim)
            put(JOINT,62,y+5,trim)
            if d>=2:
                put("hhhhhhhhhhhk\nkmkkkkkkkksk\nkmoooooouusk\nkmmmmmmmmmsk",x-1,y-4,trim)
                put("kmmmmmmmmmsk\nkmoooooouusk\nkssssssssssk\n.kkkkkkkkkk.",x-1,y+19,trim)
                for u in range(66,x,4):
                    put(BAR,u,y,trim)
                    put(BAR,u,y+12,trim)
            put(RAM,x,y,trim)
            for j in range(d):
                put("hrk\nkrk\nksk",66+j*4,y+1,trim)
            if rear:
                put("oouuk\nttttk",x+1,y+9)
        else:
            tx,ty = 48+b,a+5
            for x in (48-b,48+b):
                for h in range(a+7,49,4):
                    put(RAIL,x-3,h,trim)
                for u in range(min(x,69 if x>48 else 23),max(x,69 if x>48 else 23),4):
                    put(BAR,u,42,trim)
                put(JOINT,x-5,40,trim)
                for j in range(d):
                    put("lllrrrrrllk\nkkkddddkkbk",x-5,a+13+j*4,trim)
                put(COIL,x-6,a,trim)
                if rear:
                    put("lllmm\nksusk",x-2,a+5)
            if a<9:
                put(RAIL,45,a+5,trim)
            put(FIN,43,max(1,a-4),trim)
        sockets["emitter"] = (96-tx if left else tx,ty)
        return sockets
    return paint
