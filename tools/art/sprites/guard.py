"""Gate guard, four independent exposures per pose. No reflected parts."""
VIEWS = ["front_right","front_left","rear_right","rear_left"]
TIMES = {
    "idle":[220,165,200,195], "move":[120,95,115,120,95,115],
    "windup":[120,160,165,185,250], "attack":[65,50,45,65,95],
    "hurt":[55,45,50], "death":[40,40,45,50,60,65,100],
    "block":[60,75,115],
}
INK = dict(k=0,b=1,s=2,m=3,f=4,o=6,r=7,l=12,h=13,w=15,t=16,u=17,a=18,d=20)

# The door jamb is the near edge. The two lock bolts are on the hinge.
EAST = """
.....hhllllllllllllkk.
...hhmmmmmmmmmmmmmmsbk
.hhmmsssssssssssssssbk
klmskbbbbbbbbbbbbbbkbk
kmsskfffffffffffffbkbk
kmsskffhhhhhhhhhhfbkbk
kmsskffbbbbbbbbbbbbkbk
kmsskffbsssssssssbskbk
kouukffbsssssssssbbkbk
ktttkffbsssssssssbbkbk
kmsskffbsssssssssbbkbk
kmsskffbsssssmmssbbkbk
kmsskffbssssmmsssbbkbk
kmsskffbsssmmssssbbkbk
kmsskffbssmmsssssbbkbk
kmsskffbsssssssssbbkbk
kmsskffbsssssssssbbkbk
kmsskffbsssssssssbbkbk
kouukffbssssssssbbbkbk
ktttkffbbbbbbbbbbbbkbk
kmsskfflllllllllllkkbk
kmsskfffffffffffffkkbk
kmsskbbbbbbbbbbbbbbkbk
ksssksssssmmmmmssssktt
.kbbkuuuuuuuuuuuuuuttk
..kkkttttttttttttttkk.
.....kkkkkkkkkkkkkk...
"""
WEST = """
.hhhllllllllllkk......
hlmmmmmmmmmmmmmmkk....
kmsssssssssssssssmlkk.
kskbbbbbbbbbbbbbbkmssk
kskfffffffffffffbkmsbk
kskhhhhhhhhhhhffbkmsbk
kskbbbbbbbbbbbffbkmssk
kskbsssssssssbffbkmsbk
kskbsssssssssbffbkoouk
kskbsssssssssbffbkuutk
kskbsssssssssbffbkmsbk
kskbsssssmmssbffbkmsbk
kskbssssmmsssbffbkmsbk
kskbsssmmssssbffbkmsbk
kskbssmmsssssbffbkmsbk
kskbsssssssssbffbkmsbk
kskbsssssssssbffbkmsbk
kskbsssssssssbffbkmsbk
kskbsssssssssbffbkoouk
kskbbbbbbbbbbbffbkuutk
ksklllllllllllffbkmsbk
kskfffffffffffffbkmsbk
kskbbbbbbbbbbbbbbkmsbk
kssmsmmmmmssssssskssbk
kuuoooooooooooooukbkk.
.kkttttttttttttttkk...
...kkkkkkkkkkkkkk.....
"""

# Door backs have a braced spine, latch and grip, no protective face marker.
NORTH = """
.hhlllllllllllkk....
hmmmmmmmmmmmmmmmskk.
klssskkkkkkkkkkssmsk
klsbkmmsbbbsmmkbssbk
kmsbksmsbbbsmskbssbk
kmsbkbsmsbsmsbkbssbk
kmsbkbbsmsmsbbkbuouk
kmsbkbbbsssbbbkbuttk
kmsbkbbkssskbbkbssbk
kmsbkbbkssskbbkbssbk
kmsbkkklllllkkkbssbk
kmsbkkmhmmmmbkkbssbk
kmsbkkmbbbbmbkkbssbk
kmsbkkmbbbbmbkkbssbk
kmsbkkmbbbbmbkkbssbk
kmsbkkmssssmbkkbssbk
kmsbkkkkkkkkkkkbssbk
kmsbkbbbsssbbbkbuouk
kmsbkbbsmsmsbbkbuttk
kmsbkbsmsbsmsbkbssbk
kmsbksmsbbbsmskbssbk
kmsbkmmsbbbsmmkbssbk
kssskkkkkkkkkkkbssbk
kbbbuutttttttttttbbk
.kkkkkkkkkkkkkkkkkk.
"""
SOUTH = """
....hhlllllllllllkk.
..hhmmmmmmmmmmmmmssk
.hlmskkkkkkkkkkkssbk
klmsklmsbbbbsmmsbsbk
kmmukslmsbbsmmsbbsbk
kuookbslmsmmmsbbbsbk
kutukbbslmmmsbbbbsbk
kmmskbbbsmmsbbbbbsbk
kmmskbbbkmmkbbbbbsbk
kmmskbbbkmmkbbbbbsbk
kmmskkklllllkkkbbsbk
kmmskkmssssmbkkbbsbk
kmmskkmbbbbmbkkbbsbk
kmmskkmbbbbmbkkbbsbk
kmmskkmbbbbmbkkbbsbk
kmmskkmmmmmmbkkbbsbk
kmmskkkkkkkkkkkbbsbk
kuookbbbsmmsbbbbbsbk
kutukbbsmmsmsbbbbsbk
kmmskbsmmbbsmsbbbsbk
kmmsksmmbbbbsmsbbsbk
kmmskmmssbbbsmmsbsbk
kssskkkkkkkkkkkkkbbk
.kbbbttttttttttttbk.
..kkkkkkkkkkkkkkkk..
"""

# Painted helmet, chassis and exposed rear relay for each side.
F_RIGHT = """
......hhllllllllkkk.
.....hlmmssssssmmbbk
....hlmskkkkkkkkkkbk
....kmskddrrrrrrwdkk
....ksskddddddddddkk
....kbbkkkkkkkkkkkbk
..hhllllmmmssssssbk.
.hlmmssssbbbbbssskk.
kmsskbbaaaoooouuutkk
kmsskbkoouuuuutttkbk
kssskbkoobbbbbbutkbk
kssskbkooblmmmbutkbk
kssskbkoobssssbutkbk
ksbbkbkoobbbbbbutkbk
kbkkbbkuuuuttttttkbk
.kbmmmkkkkkkkkkkkkbk
..kmssmmmsssssssbbk.
..kkbbuukbbbkuttkk..
....kkkkkkkkkkkk....
"""
F_LEFT = """
.llllhhhhhhkk.......
hlmmmmmssssssk......
klkkkkkkkkkksmk.....
kdrwwrrrrrdksbk.....
kddddddddddksbk.....
kkkkkkkkkkkkbbk.....
.kmsssssssslllllkk..
.kssbbbbbbbbmmmmmkk.
khaaaaaoooooukbsssbk
klouuuuuuuuutkbsssbk
klookbbbbbbbukbsssbk
klooklllmmmbukbsssbk
klookssssssbukbssbbk
klookbbbbbbbukbssbbk
ksuuuuuttttttkbkkbbk
kbbkkkkkkkkkkkmmmkk.
.kssmmmmmsssssbbkk..
..kkuubbbbkuuttk....
....kkkkkkkkkkk.....
"""
R_RIGHT = """
.....hhlllllllkkk...
....hlmmmmmmsmsssk..
....kmsskkkkkbsrrk..
....kmsksssssksddk..
....ksskbbbbbkssbk..
....kbkkkkkkkkbbk...
..hhllllmmmmmmmmkk..
.hmsskkkkkkkkkssmbk.
kmsskaaaaooouukssbk.
kmsskoobbbbbbukbbbkk
kssskobkddrdkbkssssk
kssskobkdrrrkbkssssk
kssskobkdrwrkbkssssk
kssskobkdrrrkbkssbbk
kssskuukddrdkbkbbbbk
.kbbkttbbbbbutkkbkk.
..ksskkkkkkkkkssbk..
..kuuuuttttbbbutkk..
...kkkkkkkkkkkkk....
"""
R_LEFT = """
..hhllllllllkkk.....
.hlmmmssssssmmbk....
.krrskkkkkksssbk....
.kddsksssssbssbk....
.kssskbbbbbbssbk....
..kbbkkkkkkkkbk.....
..hllllmmmmmmmllkk..
.hmmssskkkkkkkksskk.
kmssskaaaaooouukmsbk
klssskobbbbbbbutkbbk
klssskobkdrddkbtkssk
kmssskobkrrrdkbtkssk
kmssskobkrwrdkbtkssk
kmssskobkrrrdkbtkssk
kbbbskoukdrddkbtkbbk
.kbbkkuubbbbbbutkbk.
..kssskkkkkkkkkkbk..
...kutttbbbuuutkk...
....kkkkkkkkkkk.....
"""

BOOT = """
..llmmssk..
.kmssssbbk.
.kssbbbkbk.
.kmsmmmssk.
.kssssssbk.
.kbbkkkbbk.
.hllmmmsbk.
klmmsssssbk
kmssoouubbk
.kkkkkkkkk.
"""
ARM = """
..hllllkk.
.hmaaaousk
kmlooooutk
kmsuuuutbk
kssbbbbbbk
.kmmssbbk.
.kbbkkbbk.
.hllmmssk.
klmssbbblk
kmsbbbbbbk
.kkkkkkkk.
"""
PIN = """
.hllsk
kmsbbk
kssbbk
klmssk
kmsbbk
koouuk
ksbbbk
klmssk
kmsbbk
koouuk
ksbbbk
klmssk
kmsbbk
koouuk
ksbbbk
klmssk
"""
# Hammer released from its sheath, overhead during windup.
MAUL = """
..hhllllllkk.
.hmmsssssssbk
khaaaaaaoouuk
kmoooooooouuk
kmukrrrddkutk
ksskkkkkkssbk
.kbbbbbbbbbk.
..kkkllkkk...
...klmssk....
...klmssk....
...klmssk....
...klmssk....
...klmssk....
...klmssk....
...klmssk....
...klmssk....
...klmssk....
....kbbk.....
"""
IMPACT = """
......ff......
..ff..ww..ff..
...fwwwwwwf...
...wwffffww...
ffwwff..ffwwff
...wwffffww...
...fwwwwwwf...
..ff..ww..ff..
......ff......
"""
DOWN = """
....hhllllllllllllllkk..
..hhmmmmmmmmmmmmmmmmmmkk
.hlsskffffffffffffkssssbk
kmssskffbbbbbbbbbbksssbk
ksssskffssssssssssksssbk
ksssskffffffffffffksssbk
kbbbktttttttttttttbbbbk.
.kkkkkkkkkkkkkkkkkkkkk..
"""
SCRAP = """
...lhllmmkk...mmkk...
..hmssskbbk..koouuk..
.klsskkutttkkuutttkk.
kssbbkbbbkkkbbkbbssbk
.kkkkkkkkkkkkkkkkkkk.
"""

# Torso x, shield x/y, arm x, hammer x, left and right foot anchors.
VIEWS_ART = (
    (F_RIGHT,EAST,14,28,17, 8, 4,13,29),
    (F_LEFT, WEST,22, 6,16,38,39,16,32),
    (R_RIGHT,NORTH,15,30,10, 9, 5,12,30),
    (R_LEFT,SOUTH,21, 5,11,37,38,15,32),
)
# Helmet y, shield lift, arm y, shield travel, body travel.
POSES = {
    "idle":[(14,0,26,0,0),(13,1,25,0,0),(14,1,26,1,0),(15,0,27,1,0)],
    "move":[(14,0,26,0,1),(13,1,24,1,1),(12,2,23,1,0),
            (15,-1,27,0,0),(14,1,25,1,0),(13,2,24,0,1)],
    "windup":[(16,-1,27,-1,0),(14,2,21,0,0),(12,5,16,1,0),
              (11,8,14,2,0),(10,10,12,3,0)],
    "attack":[(19,-4,34,2,2),(18,-3,32,1,1),(16,-1,30,1,1),
              (15,0,28,0,0),(15,0,26,-1,0)],
    "block":[(15,1,25,-4,-2),(14,2,24,-2,-1),(14,0,26,1,0)],
    "hurt":[(10,-2,20,3,-4),(18,-3,29,2,-2),(16,-1,28,0,-1)],
    "death":[(11,2,22,-1,-2),(15,-1,26,1,-1),(20,-3,31,2,0),
             (24,-4,34,3,1),(28,0,36,2,1),(34,0,37,1,1),(39,0,38,0,0)],
}
GAIT = (
    ((-3,0,2,1),(0,0,0,4),(3,0,-3,2),(5,1,-4,0),(2,4,0,0),(-1,2,2,0)),
    ((-2,1,3,0),(1,4,1,0),(3,2,-3,0),(4,0,-5,1),(0,0,-2,4),(-2,0,1,2)),
    ((2,0,-4,2),(-2,0,-1,4),(-4,0,2,1),(-1,2,4,0),(1,4,2,0),(4,1,-1,0)),
    ((3,2,-2,0),(1,4,0,0),(-3,1,3,0),(-4,0,1,2),(-1,0,-1,4),(2,0,-3,1)),
)


def paint(state,palette):
    def draw(c,f,r):
        def put(grid,x,y,swap=None):
            for j,line in enumerate(grid.strip().splitlines()):
                for i,pixel in enumerate(line):
                    if pixel!=".":
                        color = swap.get(pixel,pixel) if swap else pixel
                        c.im.putpixel((x+i,y+j),palette[INK[color]])
        body,door,x,sx,sy,arm,hammer,a,b = VIEWS_ART[r]
        y,lift,ay,travel,lean = POSES[state][f]
        side = (1,-1,1,-1)[r]
        x += side*lean
        sx += side*travel
        sy -= lift
        fallen = state=="death" and f>=4
        if fallen:
            sx,sy = (27,4,29,3)[r],(36,39,41)[f-4]
        def shield():
            if fallen:
                put(DOWN,sx,sy,{"f":"s" if r>=2 else "m"})
                return
            tint = {}
            if state=="block":
                tint = ({"f":"w","s":"h","m":"f"},{"f":"w","s":"m"}, {})[f]
            if state=="death" and f>=2:
                tint = {"f":"m","h":"s"}
            put(door,sx,sy,tint)
        if r>=2:
            shield()
        da,la,db,lb = GAIT[r][f] if state=="move" else (0,0,0,0)
        for foot,lift_y in ((a+da,la),(b+db,lb)):
            ground = 38-lift_y
            if y<24:
                put("\n".join(PIN.strip().splitlines()[:ground-y-12]),foot+2,y+15)
            put(BOOT,foot,ground)
        if not fallen:
            put("llmmmmmmmmmmmmmmsssssskk\nkssssssssssssssssssssbbk\nkbbbbbbbbbbbbbbbbbbbbbbk",15,y+15)
        if state=="death" and f>=5:
            put(SCRAP,x,41)
            put("llmmmk\nksbbbk",x+5,y+3)
        else:
            put(body,x,y,{"r":"b","w":"s","a":"u"} if fallen else {})
        if state=="windup":
            put(MAUL,hammer,(19,12,7,3,0)[f],{"o":"r","r":"w"} if f>=3 else {})
            put("rr"*(f+1),x+5,y+6)
        if state=="attack":
            put("\n".join(MAUL.strip().splitlines()[:8]),hammer,(41,40,37,32,28)[f],
                {"r":"w"} if f==0 else {})
            if f<3:
                put(("ff...ffff...ff","ll...ffff...ll","mm...llll...mm")[f],hammer,49+f)
        put(ARM,arm,ay)
        if state=="attack" and f<3:
            put("haaaaaaaauuk\nkoouuuuuttbk\nkuuukrrrkutk\n.kkkkkkkkkk.",hammer,(44,43,40)[f])
        if r<2:
            shield()
        impact_x = sx+(13,8,15,4)[r]
        impact_y = sy+(13,13,12,12)[r] if not fallen else sy+4
        if state=="block":
            spark = (IMPACT,"ff......ff\n.f......f.\n..........\n.f......f.\nff......ff","ll....ll")[f]
            put(spark,impact_x-(7,5,4)[f],impact_y-(4,2,0)[f])
        return {"shield":(impact_x,impact_y)}
    return draw
