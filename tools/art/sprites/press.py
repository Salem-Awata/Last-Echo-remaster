"""Tracked archive compactor. All offsets are native pixels in the right views."""
TIMES = {
    "idle": [240, 150, 210, 220],
    "move": [105, 95, 100, 105, 95, 100],
    "windup": [100, 115, 130, 120, 115, 220],
    "attack": [55, 35, 30, 35, 45],
    "hurt": [65, 85],
    "death": [40, 35, 40, 45, 50, 45, 55, 90],
}
INK = dict(k=0,b=1,s=2,m=3,f=4,o=6,r=7,l=12,h=13,w=15,t=16,u=17,a=18,d=20)

TRACK = """
...llllllllllllllllkk..
..hmmsmmmsmmmsmmmsmsbk.
.kssbbbbbbbbbbbbbbbbsbk
kmskmmmkmmmkmmmkmmmkbsk
kmsklbsklbsklbsklbskbsk
kmskssskssskssskssskbsk
.kbbbbbbbbbbbbbbbbbbbk.
..kssbsssbsssbsssbssk..
...kkkkkkkkkkkkkkkkk...
"""
BELTS = ("hhbbllbbllbbllbbllbb","bhhbbllbbllbbllbbllb","bbhhbbllbbllbbllbbll",
         "lbbhhbbllbbllbbllbbl","llbbhhbbllbbllbbllbb","bllbbhhbbllbbllbbllb")
SWEEP = (
    """
...........ff
..........frw
.........frrw
.......ffrrw.
.....ffrrrw..
..fffrrrww...
ffrrrrww.....
..wwww.......
""",
    """
.......................ff
....................ffrrf
................ffrrrrff.
............fffrrrrfff...
.......ffffrrrrrfff......
..fffffrrrrrffff.........
ffrrrrrfffff.............
..fffff..................
""",
    """
..........................ll
......................llll..
...............lllllll......
.........ffffff.............
...ffffff...................
fff.........................
""",
)
# Each cabinet projects out over the rail, with a different back panel.
DRAWER = """
.lllllllhhhhhhhhhhhhhhhhhhhhhhllk.
lmmmmmmbmmmmmmmmmmmmmmmmmmmmmmmssk
msbbbbsblssssssskkkkkkkkkkssssssbk
msbbbbsblsssssskhhlllllllmkssoosbk
mssssssblssssssskkkkkkkkkksssuusbk
kbbbbbbkbbbbbbbbbbbbbbbbbbbbbbbbbk
.kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk.
"""
BACK = """
.llllllllllllllllllllllllllllllkk.
lsssssssssssssssssssssssssbmmmmmsk
mskbbbbbbbbbbbbbbbbbbbbbbkbsbbbsbk
msksssksssksssksssksssksskbsbbbsbk
msksssksssksssksssksssksskbsbbbsbk
kbbbbbbbbbbbbbbbbbbbbbbbbbkbsssbk.
.kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk..
"""
LID = """
....hhlllllllllllllllllllllllllk..
..hhmmmmmmmmmmmmmmmmmmmmmmmmmmmsk.
.hmmsssssssssssssssssssssssssssssk
laaaaaaaoooooooooooooooooooooooouk
kuuuttuutttttttttttttttttttttttttk
"""
BASE = """
..hllllllllllllllllllllllllllllllllk..
.hmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmsk
kmssssssoouuukkkkkkkkkkkkkkkkkkkkuussk
kmsbbbbsouuukdddddddddddddddddddkuussk
kmsbbbbsouuukddrrrrrrrrrrrrrrrrdkuussk
kmssssssoouukdddddddddddddddddddkuussk
kbbbbbbbuutttkkkkkkkkkkkkkkkkkkktttbbk
.kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk.
"""
EXHAUST = """
.hlllllllllllllllllllllllllllllllllk..
hmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmsk
kmsksssssskssssssksssssskssskbsssbbsbk
kmskbbbbbbkbbbbbbkbbbbbbkbbbkbsssbbsbk
kmsksssssskssssssksssssskssskbsssbbsbk
kmskbbbbbbkbbrrrrkbbbbbbkbbbkbsssbbsbk
kbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbk
.kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk.
"""
PRESS = """
..hhllllllkk.
.hmmmmmsssbbk
laaaaaaaaauuk
kooooooooouuk
kuukkkkkuuubk
kttklllktttbk
.kbkkkkkbbbk.
.hlllllllllk.
hmmsmmmsmmsbk
kssbsssbsssbk
.kkkkkkkkkkk.
"""
RAIL = """
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
.hlsk
"""
# Roof, middle and bottom drawer top edges, horizontal travel, tool x/y, optic x.
# For the strike the press head travels down, across the front, then retracts.
POSES = {
    "idle": [(12,19,26,0,41,26,26),(11,18,25,0,41,25,28),
             (12,19,26,0,41,26,30),(13,20,27,0,41,27,28)],
    "move": [(12,19,26,1,42,26,31),(11,18,25,1,41,25,32),
             (13,20,27,0,40,27,31),(12,19,26,0,41,27,30),
             (11,18,25,0,42,25,31),(13,20,27,1,42,26,32)],
    "windup": [(14,21,28,0,40,28,30),(12,19,27,-1,40,24,31),
               (9,16,25,-1,41,19,32),(6,13,23,-2,40,13,33),
               (4,11,21,-2,40,9,34),(2,9,19,-2,39,5,34)],
    "attack": [(16,23,30,3,42,35,34),(18,25,32,3,35,38,33),
               (17,24,31,2,24,39,31),(15,22,29,1,30,35,29),
               (13,20,27,0,40,29,28)],
    "hurt": [(8,16,24,-4,37,20,22),(14,21,28,-1,40,29,25)],
    "death": [(9,16,24,-3,38,22,21),(13,20,27,0,41,28,25),
              (17,24,30,2,42,33,24),(21,26,31,-2,41,35,23),
              (25,29,33,1,42,36,0),(29,32,35,-2,42,37,0),
              (32,35,37,-3,42,38,0),(35,37,39,-4,42,38,0)],
}


def paint(state,palette):
    def draw(c,f,row):
        rear,left = row%2,row>=2
        y,mid,low,dx,tool,v,eye = POSES[state][f]
        broken = state=="death" and f>=4
        def put(grid,x,y,swap=None):
            for j,line in enumerate(grid.strip().splitlines()):
                for i,pixel in enumerate(line):
                    if pixel!=".":
                        color = (swap or {}).get(pixel,pixel)
                        c.im.putpixel((56-x-i if left else x+i,y+j),palette[INK[color]])
        tread = f if state=="move" else 0
        for x in (4,29):
            put(TRACK,x,39)
            put(BELTS[tread],x+1,46)
        if not broken:
            for x in (13,34):
                put(RAIL,x,18)
                if state=="windup":
                    put("krrrk\nkdddk",x,28-f)
        put(EXHAUST if rear else BASE,9,33,{"r":"b","d":"k"} if broken else {})
        if eye:
            if rear:
                put("rrrr",eye-7,38)
            else:
                put("wwww" if state in ("windup","attack") else "aaar",eye,37)
        def hammer():
            put(PRESS,tool,v,{"o":"r","a":"f"} if state=="windup" and f>=4 else {})
        if rear:
            hammer()
        put(PRESS,2, min(38,v+2) if state!="attack" else 27+dx)
        pull = (0,0,1,3,5,7,8,9)[f] if state=="death" else 0
        panel = BACK if rear else DRAWER
        put(panel,11+pull,low)
        put(panel,11+dx-pull//2,mid)
        put(panel,11+dx,y)
        put(LID,11+dx,y-2,{"a":"m","o":"s"} if broken else {})
        if state=="windup":
            put(("rr"* (f+1)),23+dx,y+1)
        if not rear:
            hammer()
        if state=="attack" and f<3:
            arc = SWEEP[f]
            if rear:
                # The far sweep clears the right shoulder and recedes up-screen.
                put(("...fff\n..frrf\n..frf\n.ffrf\n.frf\n.ff.\n.f..",
                     "....fff\n..ffrrf\n.ffrrf.\nfrrff..\nfff....",
                     "..lll\nll...")[f],48,19-f*2)
            else:
                put(arc,(43,30,19)[f],(42,46,48)[f])
        if broken:
            put("llmmmkk\nkssbbbk",6,32+f)
            put("ooouuk\nkttttk",36,31+f)
        return {"press":(56-tool-6 if left else tool+6,v+10)}
    return draw
