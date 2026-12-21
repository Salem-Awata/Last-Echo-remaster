"""Architect: stamped track shoes, crown, recessed core and launch ports."""
from .interceptors import layer

TIMES = {
    "idle":[180,160,180,210,170,190],
    "move":[85,90,85,90,85,90,85,90],
    "hurt":[45,50,55],
    "death":[100,120,110,140,130,160,150,180,180,200,210,220,240,260,300,600],
}
SHUTTERS = {"plates":[0,0,0], "open_2":[65,65,75,80,85,80,75,75],
            "open_3":[65,65,75,80,85,80,75,75]}

TRACK = """
....hhhhhhhhhhhhhhhhhhhhkk....
..hllllmmmmmmmmmmmmmmmmmsskk..
.hmmssssssssssssssssssssssskk.
hmsskkkkkkkkkkkkkkkkkkkkkkssk.
lmkkkkkkkkkkkkkkkkkkkkkkkkbbkk
kmkklllllllmmmmmmmmmmmmsssbbbk
ksklmssssssbbbbbbbbbbbbbbbskbk
kskmssbbbbbbbbbbbbbbbbbbbbskbk
kbkssbbbbbbbbbbbbbbbbbbbbbskbk
kbkssbbbbbbbbbbbbbbbbbbbbbskbk
kbkssbbbbbbbbbbbbbbbbbbbbbskbk
kbkssbbbbbbbbbbbbbbbbbbbbbskbk
kbkssbbbbbbbbbbbbbbbbbbbbbskbk
kskkssbbbbbbbbbbbbbbbbbbbkkbkk
.kskkkkkkkkkkkkkkkkkkkkkkkbkk.
.kmmmmmmmmmmmmmmmmmmmmmmmmssk.
..kssbbbbbbbbbbbbbbbbbbbbbbk..
...kkkkkkkkkkkkkkkkkkkkkkkk...
"""
WHEEL = """
..llkk..
.lmsbkk.
lmkkksbk
lskoukbk
mskuukbk
kskkksbk
.ksssbk.
..kkkk..
"""
SHOES = (
    "lllkmmmmkkmmmmkkmmmmkklm\nssskbbbbkkbbbbkkbbbbkksb",
    "kllllkkmmmmkkmmmmkkmmmkk\nksssbkkbbbbkkbbbbkkbbbkk",
    "mmkllllkkmmmmkkmmmmkkmmm\nbbksssbkkbbbbkkbbbbkkbbb",
    "mmmmkllllkkmmmmkkmmmmkkm\nbbbbksssbkkbbbbkkbbbbkkb",
)
GIRDER = """
.hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhkk.
llmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmssk
kmssssssssssssssssssssssssssssssssssssssssssssssssssbk
ksklllkkmmmkklllkkmmmmmmmmmmmmmmkklllkkmmmkklllkkssbbk
kbkssskkbbbkkssskksssssssssssssskkssskkbbbkkssskkbbkbk
.kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk.
"""
SPINE = """
...hhhhhkk...
..hlmmmmssk..
.hlmsssssssk.
hlmskkkkkkssk
klmsklllskbsk
klmskmmmskbsk
kmsbksssbkbsk
kmsbksssbkbsk
kmsbkkkkkkbsk
klmmmmmmmmmsk
kmooooooooouk
ksuuuuuuuuubk
kskkkkkkkkkbk
klmmmmmmmmmsk
kmssssssssssk
ksbbbbbbbbbbk
kkkkkkkkkkkkk
"""
TURRET = """
..hhhhhhhhhhkk..
.hllllllllllmsk.
hlmmmmmsssssssbk
klmsskkkkkkkkssk
kmssklmmmmmmkssk
kmsbkmsssssskbbk
kmsbkkkkkkkkkbbk
kmsklmmmmmmmmsbk
kmsksssssssssbbk
kmskkkkkkkkkkkbk
klmmmmmmmmmmmmsk
kmoouuuuuuuuoosk
kssssbbbbbbbbbsk
klmmmmmmmmmmmmsk
kmskkkkkkkkkkssk
kmskllllllllkssk
kmsksssssssskbsk
kmskkkkkkkkkkbsk
kmsklmmmmmmmkbsk
kmsksssssssskbsk
ksbkkkkkkkkkkbbk
ksmmmmmmmmmmmmkk
.kssbbbbbbbbbkk.
..kkkkkkkkkkkk..
"""
HEAD = """
.....hhhhhhhhhhhhhhhhhhhhhhhhhhhhkk.....
...hhllllllllllllllllllllllllllllmskk...
..hlllmmmmmmmoooooooooooommmmmmmmmsskk..
.hlmmmmmmmmmuuuuuuuuuuuuummmmmmmmmsssbk.
hlmsssssssssssssssssssssssssssssssssbbbk
kmsskkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkksbk
kmsklmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmsksbk
ksbkmssssssssssssssssssssssssssssssbksbk
ksbkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkbbk
ksbbkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkbbbk
.kssbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbk.
..kkmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmssk..
...kksssssssssssssssssssssssssssssbbk...
....kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk....
"""
OPTIC = """
..kkkkkkkkkkkkkkkkkkkkkkkkk.
.kddrrrrrrrrrrrrrrrrrrrrrddk
kddrrrrrrrrrrrrrrrrrrrrrddkk
.kkdddddddddddddddddddddkkk.
...kkkkkkkkkkkkkkkkkkkkk....
"""
BACK = """
hlmmkkkkllmmkkkkllmmkkkkllmm
kmsskbbkmssskbbkmssskbbkmssk
kssskbbksssskbbksssskbbksssk
kkkkkkkkkkkkkkkkkkkkkkkkkkkk
"""
HOUSING = """
..hhllllllllllllllllllllllllllllllkk..
.hmmssssssssssssssssssssssssssssssssk.
hmsskkkkkkkkkkkkkkkkkkkkkkkkkkkkkksssk
kmsskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
kmsskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
klmskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
kmsskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
kmsskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
kmsskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
kmsskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
kmsskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
kmsskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
kmsskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
kmsskbbbbbbbbbbbbbbbbbbbbbbbbbbbbkssbk
kmsskkkkkkkkkkkkkkkkkkkkkkkkkkkkkkssbk
.kmllllllllllllllllllllllllllllllmssk.
..ksssssssssssssssssssssssssssssssskk.
...kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk...
"""
SHARD = """
...hhllllkk..
.hlmmssssskk.
lmsskkouuusk.
ksbbkkuttbbkk
.kkkkkkkkkkk.
"""
BURST = """
....ff.....
....ff..hh.
hh..ww.hh..
.hhfwwff...
..fwwwwwff.
..ffwwwf...
.hh.ff.hh..
....ff..hh.
"""
RUIN = """
.kkllllkk..kkkkk..kkkkkmmkkk.
kssmmkkbk..ksssk..kbbkksmssk.
kmskkbbsk..kbbkk..kkbkbbkssk.
ksskuukk...kbbk....kbbkuuksk.
kbkksuk....kkbk....kkbkkksbk.
kk.kkskk....kk......ksk..kbk.
...kbbsk..kk........ksk..kkk.
...kksbk..ksskk.....kmmk.....
....kssk..kkmsk..kk..kkk.....
....kkk....kkk..kskk.........
"""

# Center of the head, top of visor housing, crown extension, optical scanner, track.
POSES = {
    "idle":[(50,27,0,9,0),(50,26,0,12,0),(50,25,1,16,0),
            (50,25,2,20,0),(50,26,1,17,0),(50,27,1,13,0)],
    "move":[(51,26,0,17,0),(52,27,1,19,1),(53,28,2,21,2),(52,26,2,19,3),
            (51,25,1,16,0),(50,26,0,14,1),(50,28,1,16,2),(51,27,2,18,3)],
    "hurt":[(44,30,0,5,1),(46,28,1,8,2),(49,26,1,11,0)],
    "death":[(46,27,1,8,1),(47,29,0,12,2),(49,26,2,15,3),(50,28,0,17,0),
             (49,30,0,10,1),(47,32,1,8,2),(45,34,0,6,3),(44,36,0,4,0),
             (45,39,0,3,0),(48,42,0,2,0),(49,46,0,1,0),(47,50,0,0,0),
             (45,54,0,0,0),(44,57,0,0,0),(45,60,0,0,0),(46,63,0,0,0)],
}


def chassis(state,palette):
    def paint(c,i,row):
        rear,left = row%2,row>=2
        put = layer(c,palette,left)
        x,y,h,scan,step = POSES[state][i]
        age = i if state=="death" else -1
        dead = {"h":"m","l":"s","o":"u","r":"b","d":"k","f":"m"} if age>=6 else {}
        spread = max(0,age-7)
        put(GIRDER,21,58,dead)
        put(GIRDER,21,64,dead)
        for u in (14-spread,52+spread):
            put(TRACK,u,62,dead)
            for dx in (3,11,19):
                put(WHEEL,u+dx,68,dead)
            put(SHOES[step],u+3,77,dead)
            put(SHOES[3-step],u+3,64,dead)
        put(GIRDER,21,54,dead)
        # Rear vents replace the recessed eye. The upper silhouette is shared.
        for j,u in enumerate((x-29,x+13)):
            drop = min(55,y+10+max(0,age-(6 if j else 3))*3)
            put(TURRET,u+(-spread if not j else spread),drop,dead)
            if age<9:
                put(TURRET,u,y+1,dead)
                put("llllll\nssssss" if rear else "oooooo\nuuuuuu",u+5,y+5,dead)
        if age<10:
            for j,u in enumerate((x-20,x-6,x+8)):
                top = y-(9,15+h,9)[j]+max(0,age-(3,6,5)[j])*3
                put(SPINE,u,top,dead)
                if rear:
                    put("kkkkkk\nmoooom\nssssss",u+3,top+5,dead)
        if age<11:
            put(HOUSING,x-19,y+12,dead)
        put(HEAD,x-20,y,dead)
        put(BACK if rear else OPTIC,x-14 if rear else x-11,y+5,dead)
        if not rear and age<6:
            put("fffff\nhhhhl",x-10+scan,y+6)
        if age>=0:
            if age<11:
                put(RUIN,x-14,y+15,dead)
            if age<6:
                put("..rrrrrrrrrr..\n.rrffffffffffr\nrrffwwwwwwwwfr\n.rrffffffffffr\n..rrrrrrrrrr..",
                    x-7,y+16,dead)
            if age<9:
                a,b = ((10,27),(57,14),(33,38),(65,47),(22,18),(43,28),
                       (62,34),(14,46),(35,50))[age]
                put(BURST,a,b)
            if age>=4:
                put(SHARD,17-spread,min(74,25+5*age))
            if age>=7:
                put(SHARD,68+spread,min(75,5+5*age))
            if age>=10:
                put(SHARD,32,53+(age-10)*4)
                put(SHARD,49,49+(age-10)*5)
            if age>=11:
                put("lllmkk..mmkk...kkk\nksbbkkkksbbkkkkssk\n.kkkkbbbkkkkssskk.",38,67+age-11)
        return {"core":(96-x if left else x,min(y+20,79))}
    return paint


LAMP = """
kkkkkkkk
krffrrrk
kdrrrrdk
kkkkkkkk
"""
DOOR = """
hhlllllllk
lmsssssssk
kmkkkkkksk
kmlmmmmksk
kmsssssssk
kmkkkkkksk
kmooooousk
klmmmmmmsk
kssssssssk
kkkkkkkkkk
"""
IRIS = """
....dddddddd....
..ddrrrrrrrrdd..
.drrrffffffrrrd.
drrffwwwwwwffrrd
drrfwwwwwwwwfrrd
drrfwwwwwwwwfrrd
drrffwwwwwwffrrd
.drrrffffffrrrd.
..ddrrrrrrrrdd..
....dddddddd....
"""
PORT = """
.hhhhhhk.
hmskkkkmk
kskrrrdsk
kskdddksk
kskkkkksk
.klllllk.
"""
# Aperture, rising port covers and spring return during the 600 ms summon.
OPEN = {2:((1,2),(2,4),(3,6),(4,7),(6,5),(5,3),(4,2),(4,1)),
        3:((5,2),(6,4),(7,6),(8,7),(9,5),(9,3),(8,2),(8,1))}


def shutters(state,palette):
    def paint(c,i,row):
        rear,left = row%2,row>=2
        put = layer(c,palette,left)
        phase = i+1 if state=="plates" else int(state[-1])
        gap,lift = ((0,4,8)[i],0) if state=="plates" else OPEN[phase][i]
        put(IRIS,40,44,{"w":"o","f":"r"} if rear else {})
        put(DOOR,38-gap,44)
        put(DOOR,48+gap,44)
        for j in range(3):
            put(LAMP,35+j*9,39,{} if j<phase else {"r":"s","d":"b","f":"m"})
        for side in (23,65):
            put(PORT,side,41,{"r":"u","d":"t"} if rear else {})
            put("hllllllk\nkmsssssk\nksuuuusk\nkkkkkkkk",side,42-lift)
            if 0<lift and i<5:
                # The magazine racks extend clear of the shoulder armor.
                u = side-5 if side<48 else side+5
                put("hhllllllhk\nkmkkkkkkmk\nkskrrrrksk\n.kssssssk.\n..kkkkkk..",u,37-lift)
                put("hhk..lhk\nlmk..lmk\nlmk..lmk\nssk..ssk",side,39-lift)
        return {"core":(48,48),"port_a":(69 if left else 27,43),"port_b":(27 if left else 69,43)}
    return paint
