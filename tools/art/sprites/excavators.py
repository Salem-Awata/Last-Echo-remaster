"""Rail plow and Core drill. Exposures are layered indexed cels, in native pixels."""
from .interceptors import layer

PLOW = {
    "idle":[220,180,210,190], "move":[85,90,85,90,85,95],
    "windup":[125,145,165,185,260], "attack":[95,105,110,120],
    "hurt":[65,85], "death":[40,40,45,50,60,65,100],
}
DRILL = {
    "idle":[180,170,180,170], "move":[80,85,90,80,85,90],
    # Motion begins at 780 ms. Only displaced tiles remain above ground then.
    "windup":[180,190,200,210,235,235], "attack":[40,50,65,70,95],
    "hurt":[60,90], "death":[45,55,60,65,75,100],
}

# Three bolted sections share a long, bright cutting edge. The blade extends
# past both bogies. Its reverse exposes the truss and hydraulic mounts.
BLADE = """
.hhllllllllllllllllllllllllllllllllllllllllllkk.
hmmaaaaaoooooooaaaaaaooooooooaaaaaaoooooooouumsk
kmsouuukkkooooouuukkkooooooouuukkkooooooouuutssk
kmmkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkssk
kmmssslmsssssssklmmmmmmmmmmmmmsskllmsssssssmssbk
kmsssslmsssssssklmmmmmmmmmmmmmsskllmsssssssmssbk
kmsssslmsssssssklssssssssssssssskllmsssssssmssbk
kssssslmssbbsssklssssbbbbbbssssskllmssbbsssmssbk
kbbbbbssbbbbbbbksssssssssssssssskbbsbbbbbbbsbbbk
klllllllllllllllhhhhhhhhhhhhhhhhlllllllllllllllk
khhhhhhhhhhhhhhhffffffffffffffffhhhhhhhhhhhhhhhk
.kbbbbbbbbbbbbbbmmmmmmmmmmmmmmmmbbbbbbbbbbbbbbk.
..kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk..
"""
BRACE = """
.hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhkk.
hmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmsk
kmklllkkkkkkkkkllllkkkkkkkkkkllllkkkkkkkkklllkbk
kmkbmmlbbbbbbblmmsbbbbbbbbbbbbsmmlbbbbbbblmmbkbk
kmkbbmmlbbbbblmmsbbkkkkkkkkkkbbsmmlbbbbblmmbbkbk
kmkbbbmmlbbblmmsbbkmmmmmmmmmmbbbsmmlbbblmmbbbkbk
kmkbbbbmmlblmmsbbbkssssssssssbbbbsmmlblmmbbbbkbk
kmkbbbbbmmlmmsbbbbkbbbbbbbbbbbbbbbsmmlmmbbbbbkbk
kmkbbbbbblmmsbbbbbbbbbbbbbbbbbbbbbbsmmlbbbbbbkbk
kmkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkbk
kmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmsk
.kbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbk.
..kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk..
"""
CAB = """
.....hhlllllllllllllkk....
....hlmmsssssssssssmmsk...
...hlmskkkkkkkkkkkkkkmsk..
..hlmskkddrrrrrrrwwrdkssk.
.hmsskbbdddddddddddddkbbsk
kmssskoooouuuuuuuuuuuuubsk
kmssukkkkkkkkkkkkkkkkkubbk
ksuuukllmssssssssssmmkutbk
kbbbtksbbbbbbbbbbbbbbktbbk
.kbbtkkkkkkkkkkkkkkkkktbk.
..kkkbbbbbbbbbbbbbbbbbkk..
"""
EXHAUST = """
....hhllllllllllllllkk....
...hlmmmmsssssssssssmskk..
..hlsssskkkkkkkkkkkkkssbk.
.hlsssskmmmmmmmmmmmmmkbbsk
kmssuuukbbbbbbbbbbbbbkussk
kmsuuuukssssssssssssskubsk
kssuouukbbbbbbbbbbbbbkubsk
ksbuuuukmmmmmmmmmmmmmkubbk
kbbttttkbbbbbbbbbbbbbkttbk
kssssssssssrrrddrrrssssbbk
kbbkkkkkkkkkkkkkkkkkkkkbbk
.kkksssmssssmmmmssssmmkkk.
..kkbbbbbbbbbbbbbbbbbbkk..
"""
BOGIE = """
..hllllllllllkk.
.hlmmssssssmmsbk
kmssbbbbbbbbssbk
ksskmmskmmsskbbk
kbbklbsklbssksbk
ksskbsskbssskbsk
.kbbbbbbbbbbbbk.
..kkkkkkkkkkkk..
"""
CLAMP = """
..hlllkk.
.hmmsmsbk
kmoooousk
kuukkkuuk
.klmmmbk.
.klmsbbk.
.klmsbbk.
.kssbbbk.
.kuoouuk.
kmlmmmmsk
kllhhlssk
.kkkkkkk.
"""
AXLE = """
.hllllllmmmmmsssk.
kmssssssssssssssbk
kmssbbbbbbbbbbbbbk
ksbkllmskkllmskbbk
ksbkmmsskkmmsskbbk
ksbkbbsskkbbsskbbk
.kkkkkkkkkkkkkkkk.
"""
PISTON = """
.hllsk.
kmsssbk
kllmbbk
kllmbbk
kllmbbk
kllmbbk
kllmbbk
klmmssk
kmsssbk
.kkkkk.
"""
WEIGHTS = ("hhssmmssmmss","shhssmmssmms","sshhssmmssmm",
           "msshhssmmssm","mmsshhssmmss","ssmmsshhssmm")
SHARD = """
..hmmkk...mmkk..
.koubbk..kuubsk.
kssbbkkkkttbbbbk
.kkkkkkkkkkkkkk.
"""
EDGE = """
.hlllllkk..hllllllllllkk...mmkk....lk...
kmsukssbkkksssbbkuouukkbbkksbbkk..kmmsk
kbbbklllllmmmmmmkkbkkkkkkkkbbbbkkkkbbbk.
.kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk..
"""

# Cab left/top, blade left/top (near, far), brake top, wheel exposure.
DRIVE = {
    "idle":[(14,17,6,25,15,20,0),(14,16,6,24,14,19,0),
            (14,17,6,24,14,20,0),(14,18,6,26,16,21,0)],
    "move":[(15,17,7,25,15,20,0),(15,16,7,24,14,19,1),(14,17,6,24,14,19,2),
            (14,18,6,26,16,21,3),(15,17,7,25,15,20,4),(14,16,6,24,14,19,5)],
    "windup":[(14,17,6,24,14,19,0),(13,18,5,23,13,22,0),(12,19,4,22,12,25,0),
              (12,20,4,21,11,28,0),(11,20,4,20,10,29,0)],
    "attack":[(16,18,7,27,17,18,1),(17,17,7,26,16,17,3),
              (16,18,7,27,17,18,5),(15,17,7,25,15,20,0)],
    "hurt":[(10,14,3,21,11,17,0),(13,19,5,26,16,22,0)],
    "death":[(11,14,4,22,12,18,0),(13,19,6,25,16,21,0),
             (14,21,7,27,19,24,0),(12,23,5,28,22,27,0),
             (11,25,4,29,24,28,0),(9,29,5,34,28,28,0),(8,31,6,36,32,28,0)],
}


def plow(state,palette):
    def draw(c,f,r):
        rear,left = r%2,r>=2
        put = layer(c,palette,left)
        x,y,u,near,far,lock,wheel = DRIVE[state][f]
        broken = state=="death" and f>=3
        brake = state=="windup"
        tint = {"a":"m","h":"m","w":"s","f":"m","r":"b","o":"u"} if broken else {}
        if rear:
            put(BRACE if not broken else EDGE,u,far,tint)
        if not broken:
            put(AXLE,9,27)
            put(AXLE,28,27)
            for mount in (7,40):
                put(PISTON,mount,21)
        for side in (8,31):
            put(BOGIE,side,32)
            put(WEIGHTS[wheel],side+2,38)
        if state=="death" and f>=5:
            put(SHARD,x,y)
            put(SHARD,x+17,y+2)
        else:
            put(EXHAUST if rear else CAB,x,y,tint)
        if not rear:
            put(BLADE if not broken else EDGE,u,near,tint)
        if brake:
            put("rr"*(f+1),x+8,y-1)
            if f>=3:
                put("fff..fff\n.rr..rr.\n..rrrr..",24,near+5 if not rear else far+4)
        if state=="attack":
            put(("ff...hh","hh..mm","mm...ll","mm..ss")[f],1,36)
        if state=="death" and 1<=f<=4:
            put("hhmmk\nksbbk",x+5,y-6)
        for foot in (3,43):
            if broken:
                put(SHARD,foot if foot==3 else 37,lock+6,tint)
            else:
                put(CLAMP,foot,lock,{"o":"r","h":"w"} if brake and f>=2 else {})
                if brake and f>=3:
                    put("fffff\nrrrrr",foot+2,lock+7)
        return {"brake":(49 if left else 7,lock+10)}
    return draw

# Three helical flute positions. The bit points straight up through the deck.
AUGER = ("""
........fhk........
........hlk........
.......hlmsk.......
.......hmssk.......
......hllmsbk......
......lmmhhhk......
.....hhhhhssbk.....
.....lmssbbbsk.....
....hmmssbbllhk....
....lssllhhhmsk....
...hhhhhmssbbssk...
...lmsssbbbbbbsk...
..hmmssbbbblllhhk..
..lssllhhhhhmmssk..
.hhhhhmmsssbbbbbbk.
.lmssbbbbbbbblllhk.
hmmsbbbblllllhhmssk
lllllhhhmmmmssssbbk
.kmmmmssbbbbbbbbbk.
""","""
........fhk........
........hlk........
.......hlmsk.......
.......hhhhk.......
......hlmssbk......
......lssbblk......
.....lmllhhhhk.....
.....hhhhmmssk.....
....hmmssbbbssk....
....lssbbblllhk....
...lmmllhhhmmssk...
...hhhmmssbbbbsk...
..hmmssbbbbbbbssk..
..lssbbbbllllhhhk..
.lmmllhhhhmmmsssbk.
.hhhmmsssbbbbbbbbk.
hmmssbbbbbbbblllhlk
lssbbblllhhhhhmssbk
.khhhhmmssssbbbbbk.
""","""
........fhk........
........hlk........
.......hhhhk.......
.......lmssk.......
......hlmsblk......
......hhhhhsk......
.....hlmssbbsk.....
.....lssbbllhk.....
....hmmllhhmssk....
....lhhhmssbbbk....
...hmsssbbbbblhk...
...lssbblllhhhsk...
..hmmllhhhmmsbbsk..
..lhhhmssbbbbbbsk..
.hmmssbbbbbblllhhk.
.lssbblllhhhmmssbk.
hmmllhhhmmsbbbbbbsk
lhhhmssbbbbbbblllhk
.kmmsssslllhhhmmmk.
""")
HEAD = """
..hllllllllllllllkk..
.hmmsssssmmmmssssmbk.
klmaoouuuuuuuuuttssbk
kmsukkkkkkkkkkkkkutbk
kmukdddddrrrrrrddkubk
ksukddrrrrrwwwrrdkubk
ksukdddddddddddddkubk
kbbukkkkkkkkkkkkkuttk
.ktttuuuuuuuuuuutttk.
..kkkkkkkkkkkkkkkkk..
"""
GEAR = """
..hllllllllllllllkk..
.hmmmmsmmmmmmsssmsbk.
klmoouutttttttuuussbk
kmsukkllllllllkkouubk
kmukssbbbbbbbbsskuubk
ksukssmmmmmmmmsskuubk
ksukssbbbbbbbbsskuubk
kbbukkssrrrssskkuttbk
.ktttttttttttttttttk.
..kkkkkkkkkkkkkkkkk..
"""
FOOT = """
..hlmmk.
.kmsssbk
.kmsbbbk
.kssssbk
klmmssbk
koouuutk
klmmmmmk
.kbbbbk.
"""
# Custom partly buried collar and tapered breakthrough cels.
COLLAR = """
.hllllllmmmmmmllkk.
hmsskkkkkkkkkkkssbk
kssukddrrrwwrdkusbk
kbbukkkkkkkkkkkutbk
.kkkkkkkkkkkkkkkkk.
"""
SHAFT = """
.hlmmmsllmmsllmsk.
kmssbbbbbbbbbsssbk
kmssllmmmmmmmsssbk
kbbbbbbbbbbbbbbbbk
kmssllmmmmmmmsssbk
kbbbbbbbbbbbbbbbbk
"""
CONE = """
......ffk......
.....hhmsk.....
.....hlssk.....
....hmlhhhk....
....hhhmsbk....
...hlmssbbsk...
...lssllhhhk...
..hhhhhmmsssk..
..lmssssbbbbk..
.hmmssbbblllhk.
.lssllhhhhmmmk.
hhhhhmmsbbbbbbk
"""
TIP = """
....wwk....
...hhmsk...
...hllhk...
..hhlmsbk..
..lssblhk..
.hllhhhmsk.
.hhmssbbbk.
hmmssbbllhk
"""
PIT = """
......llmmmmmmmmmkk......
...lllssbbbbbbbbbsskkk...
.hmmsskkkkkkkkkkkkkssmk..
kmsskkkkkkkkkkkkkkkkkbsk.
.kbssskkkkkkkkkkkkkssbbk.
..kbbssmmssssssmmsbbbk...
.....kkkkkkkkkkkkkk......
"""
RIM = """
llkk..............llkk
kmsmkk..........kmmssk
.kbbssllllllmmmssbbkk.
...kkkbbbbbbbbbbkk....
"""
SEAM = """
....mmkk.....mmkk...
..kmssbkkkrrkkbbmk..
.kbbuukkrrddrrkkttk.
..kkkkkkkkkkkkkkkk..
"""
# Flute exposure, tip height, drive head height and step offsets.
SPIN = {
    "idle":[(0,6,24,0,0),(1,5,23,0,0),(2,6,24,0,0),(1,7,25,0,0)],
    "move":[(0,6,24,0,2),(1,5,23,0,3),(2,4,22,0,1),
            (0,7,25,2,0),(1,6,24,3,0),(2,5,23,1,0)],
    "hurt":[(2,2,20,0,2),(1,9,27,0,0)],
    "death":[(1,3,21,0,2),(2,8,26,0,0),(0,14,30,0,0),
             (1,19,32,0,0),(2,26,33,0,0),(0,31,34,0,0)],
}
SINK = (6,12,20,28,34,36)
RISE = (25,15,1,3,6)


def drill(state,palette):
    def draw(c,f,r):
        rear,left = r%2,r>=2
        put = layer(c,palette,left)
        face = GEAR if rear else HEAD
        if state=="windup":
            y = SINK[f]
            put(PIT,12,34)
            if f<2:
                put(AUGER[f],15,y)
                put(SHAFT,15,30)
                put(face if not f else COLLAR,14 if not f else 15,24 if not f else 30)
            elif f==2:
                put(CONE,17,y)
                put(COLLAR,15,32)
            elif f==3:
                put(TIP,19,y)
            else:
                put(SEAM,14,y-1,{"r":"w"} if f==5 else {})
            put(RIM,13,36)
            put("rr" if not rear else "ll",27 if not rear else 18,36)
            if f<4:
                put("llk\nksk",10+f,31-f)
                put("mmk\nksk",34-f,33-f)
        elif state=="attack":
            y = RISE[f]
            if f<4:
                put(PIT,12,34)
            if f==0:
                put(TIP,19,y,{"h":"w"})
                put("hhlllllkk",20,33)
            elif f==1:
                put(AUGER[2],15,y)
                put(COLLAR,15,32)
            else:
                put(FOOT,14,32)
                put(FOOT,27,32)
                put(SHAFT,15,28)
                put(AUGER[(f+1)%3],15,y)
                put(face,14,y+18)
            if f<4:
                put(RIM,13,36)
                put("ffl\nlmk",9-f*2,29-f*3)
                put("hlm\nmsk",36+f*2,28-f*4)
                put("rr" if not rear else "hh",27 if not rear else 18,35)
        else:
            blade,y,h,a,b = SPIN[state][f]
            broken = state=="death" and f>=2
            tint = {"h":"m","w":"s","r":"b","f":"l"} if broken else {}
            put(FOOT,14-a,32-a,tint)
            put(FOOT,27+b,32-b,tint)
            if not broken:
                put(SHAFT,15,28,tint)
            if broken:
                if f<4:
                    put(CONE,17,y,tint)
                elif f==4:
                    put(TIP,19,y,tint)
                else:
                    put("mmllkk\nksbbbk",17,32)
                put(SHARD,16,h-1)
                put("mmss" if rear else "uutt",18,h+1)
                put(EDGE,5,36,tint)
            else:
                put(AUGER[blade],15,y)
                put(face,14,h,tint)
        return {"tip":(24,y)}
    return draw
