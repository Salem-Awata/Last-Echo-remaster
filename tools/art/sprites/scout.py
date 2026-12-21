"""Fork scout. Each exposure assembles indexed cels around the planted foot."""
TIMES = {
    "move": [70, 65, 85, 70, 65, 85],
    "attack": [36, 24, 27, 33],
    "hurt": [65, 85],
    "death": [45, 50, 55, 60, 75, 115],
}
INK = dict(k=0, b=1, s=2, m=3, f=4, o=6, r=7, l=12, h=13, w=15, t=16, u=17, a=18, d=20)

# Upper lip leads the feet. Rear doors have a recessed horizontal exhaust.
FRONT = """
.....hhllllllllkkk....
...kkmmmsrrrmmmsskkk..
..haaaaaaaaaaaaaaauuk.
.kaooooooooooooooouuk.
.kaooookkkkkkkkkkkkkkk
.kaoookkdddddddddddddk
.kaoookkdddrrrrrrrrrdk
.kuoookkdddrrrraaaardk
.kuoookkdddddddddddddk
.kuooookkkkkkkkkkkkkkk
.kuuuuuuuuuuuuuuuuttk.
..kuuuuuuutttttttttk..
...kkkkkkkkkkkkkkkk...
"""
REAR = """
....hhllllllllkkk.....
..kkmmmmmmmmmssskkk...
.haaaaaaaaaaaaaaauuk..
kaooommmmmmmmmmmouuuk.
kaoolkkkkkkkkkkksouuk.
kaoolksssssssssksoouk.
kaoolkkkkkkkkkkksouuk.
kuoolksssssssssksoouk.
kuoolkkkkkkkkkkksouuk.
kuoolsssrrrrssssbsuuk.
.kuuussssssssssbuutk..
..kuuuuuuuutttttttk...
...kkkkkkkkkkkkkkk....
"""
PISTON = """
.llmmkk
lmsssbk
kmsbbbk
.kmmkk.
.kmbk..
.kmbk..
.kmbk..
.kmbk..
.kmbk..
.kmbk..
.kmbk..
"""
BOOT = """
..lmmsk..
..msbbk..
..msbbk..
..lsbbk..
.hhhlllk.
hlssssssk
kmsssssbk
.kkkkkkk.
"""
JOINT = """
.llmmk.
lmsssbk
lmsssbk
kssbbbk
.kbbbk.
..kkk..
"""
UP = """
..wwk
..whk
..hhk
..hhk
.khhk
.khhk
.kllk
.kllk
koook
kuukk
.kssk
.kssk
.kssk
"""
RAKE = """
........ww
.......whk
......hhk.
.....hhk..
....hlk...
...hlk....
..hlk.....
.oolk.....
kouk......
ksbk......
ksbk......
"""
# Extended tines, near tip lower than the far tip in the front view.
THRUST = """
.llkk..hhhhwww.
lmsskaallmmmkk.
kssbkoookkkkk..
.kbbkuulllllkk.
..kkkkkmmmlhhww
.......kkkkkkhw
"""
DROP = """
.hlk........
kssbk.......
.kbbuuk.....
..kooouk....
...kklllk...
.....klllk..
......kkhhk.
........khww
"""
BROKEN = """
...llmmkkk..........
.haaoouuutkk.lllkk..
kootttkkkkkkkkssbuk.
kuukssbbkkbbkkkbuutk
ktukbbbbkkbbkkkttttk
.kkkkkkkkkkkkkkkkkk.
"""
# Hood, left boot, right boot, tine and lift.
POSES = {
    "move": [(10,14, 6,28,24,26, UP,0), (11,13,9,28,21,24, RAKE,0),
             (11,12,13,28,19,25, UP,2), (10,15,17,26,14,28, UP,-1),
             (10,14,13,24,18,28, RAKE,2), (10,12,9,26,22,28, UP,1)],
    "attack": [(12,17,8,28,23,28, THRUST,0), (13,18,9,28,24,28, THRUST,2),
               (12,17,9,28,23,28, DROP,0), (10,15,8,28,22,28, RAKE,1)],
    "hurt": [(5,10,7,28,22,26, RAKE,3), (8,16,8,28,22,28, UP,2)],
    "death": [(6,11,7,28,22,26, RAKE,1), (6,16,6,28,23,28, UP,4),
              (7,20,5,28,24,28, DROP,0), (8,22,4,28,25,28, DROP,1),
              (8,27,3,28,26,28, DROP,2), (9,29,2,28,27,28, DROP,3)],
}


def stamp(c, palette, grid, x, y, left=False, swap=None):
    for j, line in enumerate(grid.strip().splitlines()):
        for i, index in enumerate(line):
            if index == ".":
                continue
            color = (swap or {}).get(index, index)
            u = 40-x-i if left else x+i
            c.im.putpixel((u, y+j), palette[INK[color]])


def paint(state, palette):
    def draw(c, f, row):
        rear, left = row % 2, row >= 2
        x,y,a,b,d,e,tine,rise = POSES[state][f]
        dying = state == "death"
        def put(grid, u, v, swap=None):
            stamp(c, palette, grid, u, v, left, swap)
        if y < 16:
            for foot, ground in ((a,b),(d,e)):
                shaft = PISTON.strip().splitlines()[:ground-y-8]
                put("\n".join(shaft),foot+1,y+9)
        put(BOOT, a,b)
        put(BOOT, d,e)

        def claw(near):
            if dying and f >= 2:
                u,v = ((27,25+rise) if near else (2,25+rise))
                put(DROP,u,v,{"w":"m","h":"s"} if f>=4 else None)
                return u+11,v+7
            hinge = x+16 if near else x-4
            height = y+9 + (1 if near else -1)
            if tine is THRUST or tine is DROP:
                u = 24 if near else 8
                v = height-2+rise
                if rear:
                    v -= 10
                    put(PISTON,u,v+3)
                    put("\n".join(reversed(tine.strip().splitlines())),u,v)
                    return u+len(tine.strip().splitlines()[0])-1,v
                put(tine,u,v)
                return (u+14,v+4) if tine is THRUST else (u+11,v+7)
            u = min(33,hinge+4) if near and tine is UP else min(29,hinge)
            v = height-(12 if tine is UP else 10)+rise
            put(tine,u,v,{"o":"r"} if state=="attack" else None)
            return u+(3 if tine is UP else 9),v

        if y<25:
            put(JOINT,max(1,x-4),y+8)
        if rear:
            tip = claw(True)
            claw(False)
        shell = REAR if rear else FRONT
        if dying and f>=4:
            put(BROKEN,x,y)
            put("llmmmk\nkssbbk" if rear else "aaouuk\nkuttkk", x+2,y-2)
        else:
            swap = {"r":"t","a":"u","d":"b"} if dying and f>=2 else {}
            put(shell,x,y,swap)
            if state=="attack" and f<2:
                put("www" if rear else "wwwww", x+(8 if rear else 14),y+(9 if rear else 7))
        if not rear:
            claw(False)
            tip = claw(True)
        if y<25:
            put(JOINT,x+17,y+8)
            if tine is THRUST:
                put("llllhhwww\nmmmmkkkhw",30,y+9+rise)
        if dying and f in (2,3,4):
            put("ff.\n.rr" if f==2 else "oo.\n.uu",x+5, y-4-f)
        return {"fork": (40-tip[0] if left else tip[0],tip[1])}
    return draw


CHEVRON = """
.....kkkk.....
...kkffffkk...
.kkffffffffkk.
kffffkkkkffffk
kffkk....kkffk
.kk........kk.
"""


def badge(palette):
    def draw(c, f, row):
        top, bottom = (("h","m"),("w","h"),("f","w"),("l","f"))[f]
        stamp(c,palette,CHEVRON,1,2-int(f==1),swap={"f":top})
        stamp(c,palette,CHEVRON,1,8-int(f==2),swap={"f":bottom})
    return draw
