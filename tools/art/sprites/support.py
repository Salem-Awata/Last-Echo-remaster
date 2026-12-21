"""Relay and Dispatch unit. Indexed front and reverse cels, right-facing."""
from .interceptors import layer

RELAY = dict(idle=[180,180,210,190],move=[95,100,95,110],windup=[140,125,120,105,110],
             attack=[45,45,50,60],hurt=[65,85],death=[45,55,60,65,75,100],heal=[50]*5)
DISPATCH = dict(idle=[185,195,210,180],move=[70,65,70,75,70,65,70,75],
                windup=[130,110,140],attack=[55,65,70,90],hurt=[65,85],
                death=[45,55,60,65,75,100],escape=[70,80,85,85,80])

MAST = """
.......hhhk.......
.......hmsk.......
.......kssk.......
.......hlsk.......
hlk....hlsk....hlk
hmsk...hlsk...hlsk
.lmskkkhmskkklmsk.
..lmmmmhmsmmmmmk..
...kssshmsssssk...
....kkkhmskkkk....
.......lmkk.......
.......lmkk.......
"""
BEACON = """
..hhhhhhhhhhhhkk..
.hlllmmmmmmmmmssk.
hmmoookkkkkkkkkssk
kmssukddrrrrrrrdbk
kmssukddrwwrrrrdbk
kmbbbkkkkkkkkkkkbk
.ksmmmlllllllllsk.
..kssbbbbbbbbbkk..
...kkkkkkkkkkk....
"""
PANEL = """
..hhhhhhhhhhhhkk..
.hllllllllllllmsk.
hmskkkkkkkkkkuuusk
kmkllkkllkllksoobk
kskmmkkmmkmmksuubk
ksksskksskskksssbk
.kskkkkkkkkkkkkbk.
..kmmooooommmmkk..
...kkkkkkkkkkk....
"""
JET = """
hlmmmmmmmk
ksskkkkssk
.kmlhhmmk.
..ksssskk.
...kkkk...
"""
VANE = """
..hlk
.hlmk
hlmsk
lmssk
kssbk
koobk
.kuk.
"""
CROSS = """
..kggk..
..kggk..
kkkggkkk
gggwwggg
gggwwggg
kkkggkkk
..kggk..
..kggk..
"""
SCRAP = """
...hhkk........
lhhmmskk..llkk.
kmssooukkkksssk
.kkbbbbbbbbkkk.
"""
# Body origin, antenna extension and outrigger spread.
FLOAT = {
    "idle":[(15,18,0,0),(15,16,1,1),(15,15,0,2),(15,17,0,1)],
    "move":[(16,17,0,1),(18,16,0,0),(19,17,1,0),(17,18,0,1)],
    "windup":[(15,19,0,1),(14,18,1,2),(13,17,2,3),(13,16,3,4),(12,15,4,5)],
    "attack":[(20,18,1,4),(18,17,1,3),(16,16,0,2),(15,17,0,0)],
    "hurt":[(10,21,0,0),(13,19,1,1)],
    "heal":[(15,18,1,2),(15,16,2,4),(16,14,3,5),(17,15,2,4),(16,17,1,3)],
    "death":[(12,21,0,2),(14,25,0,3),(15,30,0,4),(14,31,0,5),(13,33,0,6),(12,35,0,7)],
}


def relay(state,palette):
    def paint(c,i,r):
        rear,left = r%2,r>=2
        put = layer(c,palette,left)
        x,y,h,d = FLOAT[state][i]
        wreck = state=="death" and i>=2
        if wreck:
            put(SCRAP,x-2,y)
            put(SCRAP,x+8,36)
            put("hhllk\nksbbk",x+19,30+i)
            if i<4:
                put(MAST,x,y-11)
        else:
            put(MAST,x,y-10-h)
            put("hlsk\nhmsk\nhmsk\nhmsk",x+7,y-3)
            put("hllllllllllllllllllllllk\nkssssssssssssssssssssssk",x-3,y+4)
            if d>=3:
                put("hllllk\nkssssk",x-6,y+4)
                put("hllllk\nkssssk",x+17,y+4)
            put(VANE,x-3-d,y+1)
            put(VANE,x+16+d,y+1)
            put(JET,x+4,y+8)
            put(PANEL if rear else BEACON,x,y)
            if state=="windup":
                put(("rr","rrrr","rrwwrr","rrwwwwrr","rrwwwwwwrr")[i],x+8-i,y-6-h)
            if state=="heal":
                put(CROSS,x+5,y-11-h)
                put("ggg\nggg",x+16+d,y+3)
        return {"antenna":(48-x-9 if left else x+9,y-7-h)}
    return paint


CASE = """
....hhhhlkk....
....ls..ksk....
.hyaaaaaaaaakk.
yaooooooooooouk
aoouuuuuuuuuutk
aooyykhhkoyyotk
kuuookllkoouutk
kooooukkuooootk
kouuuuuuuuuuutk
kuutttoooottttk
.kkkkkkkkkkkkk.
"""
FACE = """
..hhhhhhhhhk..
.hllllllmmmkk.
lmmmmmsssssssk
kmsskkkkkkkkkk
ksbkdrrrwwrrdk
ksbkdrrrrrrrdk
.kskkkkkkkkkk.
..kllmmmsskk..
...kkkkkkk....
"""
HELM = """
..hhhhhhhhhk..
.hlllllllmmkk.
lmmmmmsssssssk
kmskkkkkkkkssk
klskllmlmlkssk
kmsksskskskbbk
.kskkkkkkkkbk.
..kuoooouukk..
...kkkkkkk....
"""
COAT = """
..hllmmmmmmkk..
.hmmmskkkkssk..
hllskloooomskk.
kmmskmuuuumkssk
kssbksssssskhmk
.kkbkllllllkmkk
..kskmmmmmskk..
..kkbbbbbbkk...
...kkkkkkkk....
"""
LEG = """
.hlmk..
.kssk..
hlmsk..
kmssk..
.kmbk..
.kssk..
.klllhk
.kssssk
..kkkkk
"""
STRUT = """
....hlmk
...hlmsk
..lmssk.
.kmssk..
klmmk...
ksbbk...
.kkk....
"""
BOOT = """
.hlmmkk.
kssssssk
.kkkkkk.
"""
# Head x, torso y, case swing, rear foot x/lift, leading foot x/lift.
STRIDE = {
    "idle":[(21,23,0,17,0,26,0),(21,22,-1,17,0,26,0),(20,21,0,17,0,26,0),(20,22,1,17,0,26,0)],
    "move":[(23,22,-2,12,1,29,0),(22,24,0,15,4,26,0),(22,23,1,19,5,23,0),(23,21,2,24,3,18,0),
            (24,22,2,29,0,12,1),(23,24,1,26,0,15,4),(23,23,-1,23,0,19,5),(24,21,-2,18,0,24,3)],
    "windup":[(21,24,0,16,0,27,0),(22,25,1,15,0,28,0),(24,26,2,14,0,29,0)],
    "attack":[(26,22,-2,10,3,26,0),(28,19,-3,11,6,24,3),(26,21,-1,14,5,29,1),(23,24,1,16,0,27,0)],
    "hurt":[(16,25,-2,15,0,29,0),(19,24,-1,16,0,27,0)],
    "death":[(17,24,-1,16,0,26,0),(15,26,-3,14,0,29,0),(14,29,-4,12,0,31,0),
             (12,31,-5,11,0,33,0),(11,34,-6,10,0,34,0),(10,36,-7,9,0,35,0)],
    "escape":[(23,24,0,16,0,27,0),(24,19,1,17,3,25,4),(24,13,1,17,9,25,10),
              (24,9,1,18,14,24,14),(24,8,1,18,18,24,18)],
}


def dispatch(state,palette):
    def paint(c,i,r):
        rear,left = r%2,r>=2
        put = layer(c,palette,left)
        x,y,s,a,b,d,e = STRIDE[state][i]
        case = 9+s
        if state=="death" and i>=2:
            put(BOOT,a,37)
            put(BOOT,d,37)
            put(SCRAP,x+7,y)
            put(SCRAP,19,36)
            if i<4:
                put(HELM if rear else FACE,x,y-7,{"r":"b","w":"s"})
            put(CASE,case,28,{"y":"a"})
        elif state=="escape" and i>=3:
            # Extraction shutter closes from the boots up, leaving only lift marks.
            if i==3:
                put(HELM if rear else FACE,x,2)
                put(CASE,case,5)
                put("hhllllllllllllllllllllllllllhh",8,15)
            put("hhk\nlmk\nssk",14,24-i*3)
            put("hhk\nlmk\nssk",31,26-i*3)
            put("fflkk.....fflkk",17,22-i*3)
        else:
            for foot,lift in ((a,b),(d,e)):
                put(LEG,foot,31-lift)
                put(STRUT if foot<19 else "hlmk....\nklmsk...\n.kmmsk..\n..kmmsk.\n...klmmk\n...ksbbk\n....kkk.",min(foot+3,18) if foot<19 else max(21,foot-4),y+5)
            if not rear:
                put(CASE,case,y-3)
            put(COAT,18,y)
            put(HELM if rear else FACE,x,y-8)
            if rear:
                put(CASE,case+2,y-2)
            if state=="attack":
                put(("hhlllll..ll","lllll...mm","lll..mm","mm...ss")[i],2,y+8)
            if state=="escape":
                put("hhk\nlmk\nssk",12,34-i*4)
                put("hhk\nlmk\nssk",33,34-i*4)
                put("ffllllllllllllllllllllllllllff",8,39-i*7)
        if state=="escape" and i==4:
            return {}
        cx,cy = case+7,y+2
        if state=="death" and i>=2:
            cy = 33
        elif state=="escape" and i==3:
            cy = 10
        elif rear:
            cx,cy = cx+2,cy+1
        return {"case":(48-cx if left else cx,cy)}
    return paint
