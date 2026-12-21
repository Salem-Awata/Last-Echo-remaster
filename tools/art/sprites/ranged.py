"""Indexed steel cels for the optical sight and the deck mortar."""
INK = dict(k=0,b=1,s=2,m=3,f=4,o=6,r=7,l=12,h=13,w=15,t=16,u=17,a=18,d=20)

SENTRY = {
    "idle": [210,180,200,170], "move": [90,75,95,85,80,95],
    "windup": [145,160,160,165,220], "attack": [45,60,75],
    "hurt": [65,85], "death": [45,45,55,65,75,115],
}
MORTAR = {
    "idle": [160]*8, "lock": [200]*5, "fire": [45,65,90],
    "hurt": [60,90], "break": [45,50,60,65,80,100], "ruin": [0],
}


def painter(c,palette,left=False):
    def put(grid,x,y,swap=None):
        for j,line in enumerate(grid.strip().splitlines()):
            for i,index in enumerate(line):
                if index!=".":
                    color = swap.get(index,index) if swap else index
                    c.im.putpixel((48-x-i if left else x+i,y+j),palette[INK[color]])
    return put


# Offset camera saddle, ribbed rear battery, graduated drawtube and optical lock.
HOOD = """
....hhllllllllkkk..
..hhmmmmmmmmmmmssk.
.hmaaaaaaaoooooussk
kmmoouuuuuuttttubbk
ksmoukbbbbbbbbbkbbk
ksmoukssssssssskbbk
ksmoukbbbbbbbbbkbbk
ksmouksssooussskbbk
kssuukbbbbbbbbbkbbk
.kbttttttttttttbbk.
..kkkkkkkkkkkkkkk..
"""
PACK = """
....hhllllllllkkk..
..hhmmssssssmmmssk.
.hmmmmmmmmmmmmsouuk
klskkkkkkkkkkksouuk
klsklmmsssmmsksoubk
klskbbbbbbbbbksoubk
klsklmmsssmmsksoubk
klskbbbbbbbbbksoubk
ksskkkrrrkkkkksuubk
.kbbbbbbbbbbbbbbbk.
..kkkkkkkkkkkkkkk..
"""
TUBE = """
.hhhllllhlllhlllhlk
lmmmsmmmsmmmsmmmsmk
ksssssssbsssbsssbsk
ksbbsbbbsbbbsbbbssk
kbbbbbbbbbbbbbbbbbk
.kkkkkkkkkkkkkkkkk.
"""
LENS = """
..hhlllkk.
.hlmmmssbk
klmkdddkbk
klkdrrrdkk
kskdrwadkk
kskdrardkk
kbkddddkkk
.kbkkkkbk.
..kkkkkk..
"""
FAR = """
..hhlllk..
.hlmmsmsk.
klmssksrrk
klskkkkrrk
ksmsbksrdk
ksmsbksrdk
kbsbbksdk.
.kbbbbkk..
..kkkkk...
"""
HIP = """
..hlllllllk..
.hmssssssmsk.
klskuuuuuksbk
kmskootttksbk
.kbbbbbbbbbk.
..kkkkkkkkk..
"""
STRUT = """
.lmmk.
klsbbk
kssbbk
.kmsk.
.kmsk.
.kmsk.
.kmsk.
.kmsk.
.kmsk.
.kmsk.
.kmsk.
.kmsk.
.kmsk.
.kmsk.
.kmsk.
.kmsk.
"""
SHOE = """
..hlmmk..
.hlsssbk.
klmsssbk.
kmsbbbkk.
.kmmsk...
.kmsbk...
.hllmmmk.
hmssssoak
kbbbbbbbk
.kkkkkkk.
"""
CLAMP = """
ff.....ff
f.......f
"""
FRACTURE = """
....llmkk............
..haouuukk..mmmkk....
.kouubbbkkkksbbbk....
kssbbkktttkkbbkkkmmkk
.kkkkkkkkkkkkkkkkkkk.
"""
# hood x/y, lens x, pair of shoe anchors, hip height
STANCES = {
    "idle": [(12,8,27,10,30,26,30,22),(12,7,28,10,30,26,30,21),
             (13,8,28,10,30,26,30,22),(12,9,27,10,30,26,30,23)],
    "move": [(13,8,28,7,30,28,29,22),(14,7,29,11,30,24,26,21),
             (14,6,29,15,30,20,27,20),(14,9,28,19,29,14,30,23),
             (13,7,29,14,26,19,30,21),(13,6,28,10,28,24,30,20)],
    "windup": [(12,10,26,9,30,27,30,23),(11,11,29,8,30,28,30,24),
               (11,11,32,8,30,28,30,24),(10,12,35,7,30,29,30,25),
               (10,12,37,7,30,29,30,25)],
    "attack": [(9,11,35,7,30,29,30,24),(7,8,28,7,30,29,30,21),
               (11,10,27,9,30,27,30,23)],
    "hurt": [(6,5,21,9,30,26,28,19),(10,11,25,9,30,26,30,24)],
    "death": [(8,6,23,9,30,26,29,19),(9,12,26,7,30,28,30,24),
              (11,17,28,6,30,30,30,27),(10,23,30,5,30,32,30,30),
              (9,27,32,5,30,33,30,32),(8,31,34,4,30,34,30,33)],
}


def sentry(state,palette):
    def draw(c,f,row):
        rear,left = row%2,row>=2
        put = painter(c,palette,left)
        x,y,u,a,b,d,e,h = STANCES[state][f]
        broken = state=="death" and f>=3
        if not broken:
            put("\n".join(STRUT.strip().splitlines()[:h-y-6]),20,y+8)
            for foot,ground in ((a,b),(d,e)):
                put("\n".join(STRUT.strip().splitlines()[:ground-h+4]),foot+2,h+1)
            put("hllllllmmmmmmmmmmmmmmmmsskk\nkmsssssssssssssssssssssbbbk\n.kkkkkkkkkkkkkkkkkkkkkkkkk.",10,h+1)
        put(SHOE,a,b)
        put(SHOE,d,e)
        put(HIP,16,h)
        v = (y-2 if rear else y+4) if not broken else min(31,y+5)
        def scope():
            if not broken:
                start = x+10
                length = u-start+4
                put("\n".join(line[:length] for line in TUBE.strip().splitlines()),start,v+2)
                if not rear:
                    put("lllmmk\nmsbbbk\nkbbbbk",u-2,v+2)
            colors = {}
            if state=="windup" and f>=2:
                colors = {"d":"r","r":"w" if f==4 else "f","a":"w"}
            elif state=="attack" and f==0:
                colors = {"r":"w","d":"f","a":"w"}
            elif broken:
                colors = {"r":"s","w":"b","a":"b","d":"k"}
            put(FAR if rear else LENS,u,v,colors)
            if state=="windup" and f>=3:
                gap = 4 if f==3 else 2
                put(CLAMP,u,v-gap)
                put("f.......f\nff.....ff",u,v+7+gap)
            if state=="attack" and f==0:
                put("..ww..\nffwwff\n..ww..",u+6,v+3)
        if rear:
            scope()
        if broken and f>=4:
            put(FRACTURE,x,34)
            put("hmmsk\nksbbk",x+7,y+2)
        else:
            put(PACK if rear else HOOD,x,y,{"r":"b","a":"m"} if broken else {})
            put("hfk\nkmk\nkmk\nkmk\nkbk",x+3,y-4)
        if not rear:
            scope()
        return {"lens":(48-u-7 if left else u+7,v+4)}
    return draw

# Bolted octagonal plinth. The sleeve retreats into it after the second hit.
PLINTH = """
.........hhhhhhhhhhhhhhhhkk.........
......hhhllllllllllllllllllkkk......
...hhhmmmmmmmmmmmmmmmmmmmmmmmskkk...
.hhlmmsssssbbbbbbbbbbbbbbbssssmmskk.
klmmsbbkkkkkkkkkkkkkkkkkkkkkkbbsssbk
kmsbbsssssssssssssssssssssssssssbbbk
klmmmmmsssssssssssssssssssssssssssbk
kmshhssmmssssssssssssssssssssmssllbk
.kbmmskmmmaaaaaaaaaaaaaauuuuusksbbk.
..kkbbbbssoouuuuuuuuuuuuuuttssbbkk..
....kkkbbbuutttttttttttttttbbbkk....
.......kkkkkkkkkkkkkkkkkkkkkk.......
"""
COLUMN = """
.hhhllllllllllllllllllkk.
hmmskmmsbbbbbbbbskmmsmsbk
kmsskmmsbbbbbbbbskmmsbsbk
kmsskmmskllllllkskmmsbsbk
kmsskmmsksssssskskmmsbsbk
kmbbkmbskbbbbbbkskmbsbbbk
kmsskmmsksssssskskmmsbsbk
kmsskmmskbbbbbbkskmmsbsbk
kmsskmmsksssssskskmmsbsbk
kmbbkmbskbbbbbbkskmbsbbbk
kmsskmmsksssssskskmmsbsbk
kmsskmmskbbbbbbkskmmsbsbk
kmsskmmsksssssskskmmsbsbk
kmbbkmbskbbbbbbkskmbsbbbk
kmsskmmsksssssskskmmsbsbk
kmsskmmskbbbbbbkskmmsbsbk
kmsskmmsksssssskskmmsbsbk
kmbbkmbskbbbbbbkskmbsbbbk
kmsskmmsksssssskskmmsbsbk
kmsskmmskbbbbbbkskmmsbsbk
kmsskmmsksssssskskmmsbsbk
kmbbkmbskbbbbbbkskmbsbbbk
kmsskmmsksssssskskmmsbsbk
kmsskmmskbbbbbbkskmmsbsbk
kmsskmmsksssssskskmmsbsbk
kmbbkmbskbbbbbbkskmbsbbbk
kmsskmmsksssssskskmmsbsbk
kmsskmmskbbbbbbkskmmsbsbk
kmsskmmsksssssskskmmsbsbk
kmsukmmssbbbbbbsskmmsuubk
kmmukmmsssbbbbssskmmsuubk
.kbbkbbbbbbbbbbbbkbbbbbk.
"""
CROWN = """
.....hhllllllllllllllkk.....
...hhmmmssssssssssssmmmk....
.hhmmssskkkkkkkkkkkksssmkk..
hlmsskkklllmmmmmmmmmkkksssk.
kmskkmsbbbbbbbbbbbbbbbmkkssk
kmkmmsssssssssssssssssssmkbk
kmmmaaaaaaaaaaaaaaaaaauuusbk
klmmoouuukkkkkkkkkkuuuttssbk
kmssouuukddrrrrrrddkuuttssbk
kmssouuukddrrrrrrddkuuttssbk
ksssuuuuukkkkkkkkkkuuuttbbbk
.kbbtttttttttttttttttttbbbk.
..kkkkkkkkkkkkkkkkkkkkkkkk..
"""
BORE = """
.....hhllllllllkk.....
...hhmmssssssssmmkk...
..hmsskkkkkkkkkkssmk..
.hmskkddddddddddkkssk.
klskdddkkkkkkkkdddkssk
klskddkkkkkkkkkkddkssk
kmskkddddddddddddkkbbk
kmssskkkkkkkkkkkkssbbk
klmmmmmmmmmmmmmmmmsbbk
kshhaaaaaaaaaaaoooouuk
kssouuuuuuuuuuuuuuttbk
.kbtttttttttttttttbbk.
..kkkkkkkkkkkkkkkkkk..
"""
SLEEVE = """
.hhlmmk
klmmssk
kmssbbk
kssbbbk
kooouuk
kuuutkk
kmssbbk
kmsbbbk
kmsbbbk
kmsbbbk
kmmssbk
.kbbbk.
"""
BLAST = """
.......ff.......
...ff..ww..ff...
...fwf.www.fw...
.rf.wwfwwwfww.fr
..rfwwwwwwwwffr.
...fwwwwwwwwfr..
....fwwwwwwfr...
....rfwwwwfr....
.....rffffr.....
"""
RUBBLE = """
.....lllkk.....mmkk........
...hmmssskk...ksbbk..mmmk..
..kssbbkkkkoouukkkk.ksbbbk.
.kbbkttttkkuuttkkssskbbkkk.
kssskkbkkkttttkkkbbbbkkk...
.kkkkkkkkkkkkkkkkkkkkkk....
"""
# Bore top, collar height, horizontal displacement, sight scan and outer damper.
CYCLES = {
    "idle": [(16,25,0,20,0),(15,25,0,22,0),(14,24,0,24,0),(13,24,0,26,0),
             (14,24,0,27,0),(15,25,0,25,0),(16,25,0,23,0),(17,26,0,21,0)],
    "lock": [(15,25,0,21,0),(13,24,0,22,1),(10,22,0,23,2),
             (7,20,0,23,3),(4,18,0,23,4)],
    "fire": [(11,22,0,23,4),(18,27,0,23,2),(15,25,0,23,0)],
    "hurt": [(13,23,-3,20,2),(17,26,1,24,0)],
    "break": [(12,22,-2,21,2),(19,27,2,24,1),(26,33,-3,0,2),
              (33,40,4,0,3),(40,45,6,0,4),(47,49,8,0,5)],
    "ruin": [(0,0,0,0,0)],
}


def mortar(state,palette):
    def draw(c,f,row):
        put = painter(c,palette)
        y,h,dx,eye,spread = CYCLES[state][f]
        put(PLINTH,6,51)
        if state=="ruin":
            put(RUBBLE,10,49)
            put("..llmmkk\n.hmsbbkk\nkbbbbkk.",13,47)
            put("msskk\nkbbbk",31,54)
            return {}
        cracked = state=="break" and f>=2
        if not cracked:
            put(COLUMN,12,23)
        else:
            put("\n".join(COLUMN.strip().splitlines()[:54-h]),12,h)
        for x in (8-spread,33+spread):
            put("llllllmmmsk\nkssbbbbbbbk\nkkkkkkkkkkk",x if x<20 else x-5,min(46,h+7+spread))
            put(SLEEVE,x,min(45,h+6+spread))
        put(CROWN,10+dx,h,{"a":"m","r":"b","d":"k"} if cracked else {})
        if eye:
            put("www" if state=="lock" else "aaa",eye,h+8)
        colors = {"d":"r"} if state=="lock" else {}
        if cracked:
            colors = {"d":"b","a":"s","o":"m"}
        put("lmmmmmmmmmmmmmmssk\nksbbbsbbbsbbbsbbbk\nksbbbsbbbsbbbsbbbk\nkkkkkkkkkkkkkkkkkk",15+dx,y+11)
        put(BORE,13+dx,y,colors)
        if state=="lock":
            put(("rr","rrrr","rrrrrr","ffffffff","wwwwwwwwww")[f],23-f,y+5)
            if f>=3:
                put("fff\nf..\nf..",9,y+1)
                put("fff\n..f\n..f",36,y+1)
        if state=="fire":
            if f==0:
                put(BLAST,16,6)
            elif f==1:
                put("ff...ll......ff\n..ll..ll...ll..\n..mm.......mm..",16,8)
            else:
                put("mm.......mm",18,5)
        if cracked:
            put(RUBBLE,6,46+f)
            put("hhmmk\nksbbk",5+f,28+f*3)
        return {"bore":(24+dx,y+5)}
    return draw
