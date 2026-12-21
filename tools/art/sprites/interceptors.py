"""Indexed cels for the Indexer rotor and Phase skid runners."""
INDEXER = {
    "idle":[105,110,105,110], "move":[70,65,70,65],
    "windup":[180,150,130,190], "attack":[80,85,105],
    "hurt":[65,85], "death":[75,90,110,130,195], "split":[55,75,80,60],
}
SKID = {
    "idle":[220,180,205,185], "move":[80,70,80,70],
    "windup":[115,100,105,160], "attack":[35,30,30,30,35],
    "hurt":[70,80], "death":[45,55,60,65,70,105],
}
INK = dict(k=0,b=1,s=2,m=3,f=4,o=6,r=7,l=12,h=13,w=15,t=16,u=17,a=18,d=20,
           v=22,p=23,g=21,y=19)


def layer(cell,palette,left):
    width = cell.im.width
    def put(grid,x,y,swap=None):
        for j,line in enumerate(grid.strip().splitlines()):
            for i,index in enumerate(line):
                if index==".":
                    continue
                u = width-x-i if left else x+i
                color = swap.get(index,index) if swap else index
                cell.im.putpixel((u,y+j),palette[INK[color]])
    return put


# Gaps between vanes show through to the floor. The mast connects both masses.
DISC = """
..........hhhhhhhhhhhhhhhkk..........
......hhhhmmmmmmmmmmmmmmmsskkkk......
...hhhmmsskkkkkkkkkkkkkkkkkssmskkk...
.hhmsskkk..................kkkssmskk.
hlsskk........................kkssssk
kmskk...........................kssbk
kmmmlkk.......................kksssbk
.koooolllkkkkkkkkkkkkkkkkkkkkkssuuuk.
...kkuummmmmmmmmmmmmmmmmmmmmmssukk...
......kkkbbbbbbbbbbbbbbbbbbbkkk......
.........kkkkkkkkkkkkkkkkkkk.........
"""
VANES = (
    """
.......ll...........
.......kmm..........
........kmm..lllllmm
.........hhmmsssbbbk
mmmmmmmmmsssk.......
kbbbbbbkkksmm.......
...........kmm......
""",
    """
..............mmml..
............mmlkk...
.........hhmlkk.....
....llllmssbmm......
..mmmskkkksbbmm.....
mmkkk.........mm....
...............mm...
""",
    """
...........ml.......
...........ml.......
......lllhhml.......
mmmmmmlmmssbmmmmmmml
kkkkkkkkksbbbbbbbbbk
.........ml.........
.........ml.........
""",
    """
..ml................
...mm...............
....mm...hhlllllmmmm
.....kmmmssbkkkkkkkk
........ksbbmm......
......mm.....mmm....
....mm.........mmm..
""",
)
MAST = """
.llhhk.
kmsmmbk
.khhlk.
.kllmk.
.kllmk.
.kllmk.
.kllmk.
.kuouk.
.ktttk.
"""
EYE = """
....hhlllllkk....
..hhmmmmmsssukk..
.hmooooooooouuukk
kmouukkkkkkkkkkbk
kmotkddrrrrrrddkk
ksutkddrrrwwwrdkk
ksutkdddrrrrrddkk
.kutukkkkkkkkkbk.
..kssmmmsssssbbk.
...kkbbbrrbbkk...
.....kklmmkk.....
......kkkk.......
"""
VENT = """
....hhlllllkk....
..hhmmmmmmmmukk..
.hmooooooooouuukk
kmukkkkkkkkkkoubk
klukmmmmmmmmskubk
kmutkkkkkkkkkuubk
ksukmmmmmmmmskuuk
.kuukkkkkkkkutkk.
..kssmmrrmsssbbk.
...kkbbbbbbbkk...
.....kklmmkk.....
......kkkk.......
"""
RING = """
....hhhhhhhhhhhhhhhhkk....
.hhhmskkkkkkkkkkkkksmskk..
klskk...............kksmk.
kmmlllkkkkkkkkkkkkkkmmsbk.
.kkkuuooooooooooooouukk...
....kkkkkkkkkkkkkkkk......
"""
CHIP = """
...hllllllkk..
.hhmmssssoouk.
ksuukrrrddkuk.
.kuukkkkkkkk..
..kkkkkkkk....
"""
CRASH = """
...mmkk.....hllkk....mmk...
.kmssskk..kkmssbk..kmsbk...
klsskbbuukouubbbkkkbbuukk..
.kkkkkkkkkkkkkkkkkkkkkkkkk.
"""
# rotor top, body top, hub x, chassis x and vane exposure
FLIGHT = {
    "idle":[(6,19,20,20,0),(5,18,20,20,1),(4,17,20,20,2),(5,18,20,20,3)],
    "move":[(5,18,19,22,0),(4,17,20,23,1),(6,19,21,23,2),(6,18,20,22,3)],
    "windup":[(6,19,20,20,3),(4,18,20,19,2),(3,17,19,18,1),(1,15,19,18,0)],
    "attack":[(10,24,21,25,2),(8,21,21,24,3),(6,19,20,21,1)],
    "hurt":[(2,15,19,16,1),(8,20,20,19,3)],
    "death":[(6,19,19,17,2),(10,22,20,19,1),(16,25,21,21,0),
             (23,29,20,22,3),(29,32,20,21,2)],
    "split":[(6,18,20,20,0),(3,21,19,19,1),(1,23,20,20,2),(4,20,21,21,3)],
}


def indexer(state,palette):
    def draw(c,f,r):
        rear,left = r%2,r>=2
        put = layer(c,palette,left)
        y,b,x,u,v = FLIGHT[state][f]
        dying = state=="death"
        if dying and f>=3:
            put(CRASH,7,32)
            put(CHIP,u-7,b-1,{"r":"u","d":"b","h":"m"} if f==4 else {})
            put("hhllllkk\nkkkssbbk",6,y+3)
            put("mmsskk\n.kkkkk",25,y+2)
            put("rr" if not rear else "ss",u,b+1,{"r":"t"} if f==4 else {})
            return {}
        put(MAST,x-3,y+8)
        put(VANES[v],x-10,y+2)
        put(DISC,x-18,y,{"o":"r","u":"d"} if state=="windup" else {})
        put("hlllk\nkoouk\n.kkk.",x-2,y+3)
        if state=="split":
            # A second print ring slides down the mast, exposing the copy core.
            put("hllk\nkhlk\nkllk\nkrdk\nkhmk\nkhmk\nkllk\nkllk\nkllk\nkllk",x-2,y+13)
            put(RING,(7,5,9,10)[f],(12,14,16,12)[f],{"o":"w","u":"r"})
            if f in (1,2):
                put("ff...ff\n.ff.ff.\n..fff..",x-3,20)
                put("..ff....ff..\n.ff......ff.\nff........ff",x-6,y+9)
        if dying:
            put("ff...rr" if f==0 else "oo...uu",x-4,y-2)
        color = {}
        if state=="windup":
            color = {"o":"r","r":"w"} if f>=2 else {"o":"r"}
        if dying and f>=1:
            color = {"w":"u","r":"t","d":"b"}
        if state=="attack" and f==0:
            color = {"r":"w","o":"f"}
        put(VENT if rear else EYE,u-8,b,color)
        if state=="windup":
            put(("rr","rrrr","ffffff","wwwwwwww")[f],u-1-f,b+9)
        if state=="split":
            put("hffk..hffk\nf..f..f..f\nffff..ffff",u-5,b+7)
        if state=="attack" and f<2:
            put("fff..ff\n..ff..f" if f==0 else "ll..ll",u+6,b+(0 if rear else 7))
        return {"hub":(40-x if left else x,y+4)}
    return draw

# Two long ground rails, swept fins, a continuous spine and tapered nose.
NOSE = """
.........hhlllllllkk....................
......hhhmsssssssmmskkk.................
...hhhmssssskkkkkkkkkmmkkk..............
.hhmmskmmmmmkddrrrrddkssmmlllkk.........
klmmskkssssskddrrwwrdkssssssmmlllkk.....
kmsoouuuuuukkkkkkkkkksssssmmmssmmllkk...
kssuuttbbbbbbkkkkkkllllmmmmsssbbbbsmmlkk
kbbbksssssssssssssssmmmmsssssssssssssbkk
.kbbkbbvvvvppppppvvvvvvbbbbbbbbbbkkkk...
..kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk.......
"""
EXHAUST = """
....................hhhhhhhhhhkkk.......
................hhhhlmmmmmssssmmmlkkk...
...........hhhhhmmsssssskkkddrrrddksslk.
......hhhhhmssssssssssssksskkddrdkssbbbk
...hhhmssssssssmmmmmmmmmsssskkkkkkbbkkk.
.hmoooouuuukkkkkkkkkkkkkkkkkkkkkkkk.....
kloukkkuuuukssssssssppppppvvbbbbbk......
kmukrrrkuutkbbbbbbbbbbbbbbkkkkkkk.......
ksukdddkuutkssmmsssbbbkkkk..............
.kbkkkkkbbbkkkkkkkkkkk..................
..kkkkkkkkk.............................
"""
FIN = """
.hlkk........
.khmlk.......
..kllmk......
..kmmmlk.....
..kmssmlk....
...kmsvpmk...
...kmsvppmk..
...kmsvvvpmk.
...kssvvvvsmk
....kbbbbbbbk
"""
FOLDED = """
.hhllkk.........
..kmmmlkk.......
...kmmssmlkk....
....kssvvvpmlkk.
.....kbbvvvvbbbk
......kkkkkkkkk.
"""
RAIL = """
..hlllmmkk.....................hhlk.
.klmssssskk.................hhmmssk.
kmmmmmmmmmmmmmmmmmmmmmmmmmmmmsbbbk..
.kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk...
"""
LOCK = """
..hllk.
.klmmk.
.kssbk.
.kssbk.
..kkk..
"""
ROOT = """
llmmssk
kmsssbk
kmsbbbk
kmsbbbk
kssbbbk
kssbbbk
kssbbbk
kssbbbk
"""
WRECK = """
...llmmkk.................
..kmssbbk....mmmk.........
.hmmkkbbkkuukssbbkk.mmkk..
ksbbkkktttttkkkssbbkbbbk..
.kkkkkkkkkkkkkkkkkkkkkkk..
"""
# nose x/y, wing root x, forward fin top, far fin top, runner spread.
DRIVE = {
    "idle":[(4,26,4,19,17,0),(4,25,4,18,16,0),(5,26,4,18,17,0),(4,27,4,20,18,0)],
    "move":[(5,26,3,21,19,0),(6,25,4,20,18,1),(5,27,4,22,20,0),(6,26,3,20,19,1)],
    "windup":[(4,27,4,20,18,0),(3,26,4,18,16,1),(2,25,3,16,14,2),(2,24,2,15,12,2)],
    "attack":[(7,26,5,21,19,1),(7,25,4,20,18,0),(6,27,4,22,20,1),
              (5,26,3,21,19,0),(4,27,4,20,18,0)],
    "hurt":[(1,23,2,16,14,1),(3,28,2,20,19,0)],
    "death":[(2,24,2,16,15,0),(5,27,5,21,18,0),(4,29,4,24,23,1),
             (3,31,3,27,26,1),(3,32,2,30,31,2),(3,34,2,32,32,2)],
}


def skid(state,palette):
    def draw(c,f,r):
        rear,left = r%2,r>=2
        put = layer(c,palette,left)
        x,y,a,v,w,s = DRIVE[state][f]
        crash = state=="death"
        fast = state in ("move","attack")
        put(RAIL,6+s,32)
        put(LOCK,11,32)
        put(LOCK,29,32)
        put(RAIL,5-s,36)
        if crash and f>=4:
            put(WRECK,x+6,y)
            put("llmmmkkkk\nkbbvvvvbk",a,v+1)
            put("mmsskk\n.kkkkk",34,w)
            put("uttt" if rear else "llss",17,y+2)
            return
        colors = {}
        if crash:
            colors = {"w":"t","r":"u","p":"s"}
        if state=="windup":
            colors = {"r":"w","p":"r","v":"d"}
        if state=="attack":
            colors = {"p":"f","v":"p","r":"w"}
        fin = FOLDED if fast else FIN
        put(ROOT,a+14,min(30,w+(4 if fast else 8)))
        put(ROOT,a+5,min(30,v+(4 if fast else 8)))
        put(fin,a+9,w,colors)
        put(fin,a,v,colors)
        if state=="windup":
            put("rr"*(f+1),a+5,v+6)
        put(EXHAUST if rear else NOSE,x,y,colors)
        if rear:
            put(fin,a+1,v+2,colors)
        if fast:
            streak = ("ffppp","llpp","ppp","vv","mm")[f]
            put(streak,1,y+6)
            put(streak,2,y+9)
        if crash and f<3:
            put(("ww..rr","ff..oo","mm..uu")[f],x+13,y-5)
        return {"nose":(48-x-37 if left else x+37,y+(3 if rear else 6))}
    return draw
