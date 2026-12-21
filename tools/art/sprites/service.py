"""Hand-pixelled cel library. Dots leave the previous layer intact.
Each exposure below places individual indexed cels on the same foot grid.
"""
INK = dict(zip("kngsbpfwcauroh", (0,1,2,3,12,13,4,15,5,14,6,17,18,21)))
HELM = """
....wwwwwooooffkk
..wwfffffooooppppk
.wfffffffuuupppppsk
.wfpppppppppppppssk
kfppppggkkkkkkkkkkk
kpppggkkngggggggnnkk
kpsggkknnnncccccccnk
kssggkknnncccaawwwck
kggsgkknnnncccccccnk
.kgggskkkkkkkkkkkkk
..ksspppppppssssgk
...kkgsssssgggnkk
.....kkkkkkkkkk
"""
BACK = """
....wwwwwooooffkk
..wwfffffooooppppk
.wfffffffuuupppppsk
.wfpppppppppppppssk
kfppppssssssssssssk
kpppsgggggggggnnssk
kpsgkknnnnnnnnnkggk
kssgksggggggggnkggk
kgggknnccnnccnnkgnk
.kgggkkkkkkkkkkgnk
..ksspppppppssssk
...kkgsssssgggkk
.....kkkkkkkkkk
"""
EAR = """
..ffkk
.fpssgk
kpsnngk
ksnccnk
kgnccnk
.kgggk
..kkk
"""
CHEST = """
...kkkkkkkkk
.wwpfgggggpfkk
kfpspffffpppssk
kfppsskknnnnnsk
kppsssknaccknsk
.kssssknccckngk
.kggssskkkkggk
..knnngggggnk
..kooknnnppkk
..krrknnns sk
...kkkkkkkkk
""".replace(" ","")
PACK = """
..kkkkkkkkkkk
.ffpppppppppsk
kpsgggggggggssk
ksgkkkkkkkkkgsk
ksgksssgssskggk
ksgknnnnnnnkggk
kggksssgssskgnk
.kgnnnnnnnnngk
.kkoorcccnrrkk
..krrrnnnnrgk
...kkkkkkkkk
"""
PAD = """
..fffook
.fuuuoook
kuoooorrk
koffffrrk
koooorrgk
krrrgggnk
.kgnnnkk
..kkkk
"""
HIP = """
..kkkkk
.kpsggnk
kpsggnnk
ksggnnnk
kgnnnnk
.kkkkk
"""
LEG = """
.kppsk
kpssgk
ksggnk
kgnnnk
.kpssk
.ksggk
.kgnnk
..kkk
"""
BOOT = """
.kkppkk
kpsssgkk
kfpppppsk
kggggggnk
.kkkkkkk
"""
KNEE = """
..ksskk
.kpssggkk
kssggnnnk
kgnnnkkk
.kkkk
"""
GLOVE = """
.kksskk
kppsssgk
ksgggnnk
kgnnnngk
.kkkkkk
"""
ARM = ("""
...kkk
..ffpskk
.kppspsskk
..kssggnppkk
...kkkngssggkk
......kkggnnnk
........kkkkk
""","""
..kkkkkk
.fpppssgkkkkkk
kpssssggkpppssk
kgggggnnkssggnk
.kkkkkkkkgnnnnk
.........kkkkk
""")
# Per-frame composition: chest x/y, helmet offset x/y, near boot x/lift,
# far boot x/lift, glove x/y. All coordinates in unscaled cell pixels.
POSES = {
"idle":[
(24,20,0,0,16,0,25,1,31,29),(24,19,0,0,16,0,25,1,31,28),
(24,20,1,-1,16,0,25,1,32,28),(24,21,0,0,16,0,25,1,30,30)],
"run":[
(24,20,2,0,10,1,29,0,35,26),(25,21,2,0,13,4,27,0,34,28),
(25,19,2,-1,18,6,24,0,30,29),(26,18,2,0,24,4,18,1,25,28),
(25,20,2,0,29,0,11,1,22,27),(24,21,2,0,27,0,13,4,24,29),
(24,19,2,-1,23,0,18,6,29,28),(24,18,2,0,17,1,24,4,34,26)],
"dash":[
(21,24,2,0,15,0,26,0,28,30),(25,24,4,1,9,2,23,0,35,28),
(28,23,4,0,10,4,26,1,38,26),(26,22,2,0,14,1,28,0,34,29)],
"cut_1":[
(22,21,-1,0,15,0,25,1,25,25),(21,22,0,-1,14,0,25,0,21,21),
(26,20,2,0,13,0,29,0,36,22),(28,22,2,0,14,0,30,0,39,28),
(27,23,2,0,15,0,29,0,34,32),(25,21,1,0,16,0,27,0,32,30)],
"cut_2":[
(25,23,1,0,15,0,28,0,30,32),(23,24,0,0,14,0,27,0,24,34),
(27,22,2,0,13,0,30,0,38,31),(28,19,1,0,14,0,30,0,38,22),
(26,18,0,0,15,0,28,0,32,18),(24,20,0,-1,16,0,26,0,30,25)],
"finisher":[
(23,22,0,0,14,0,27,0,26,27),(21,23,-1,-1,13,0,27,0,20,22),
(20,21,0,-1,12,0,26,0,16,15),(21,19,0,-1,12,0,26,0,20,11),
(26,18,2,0,13,1,29,0,36,15),(29,21,3,0,12,1,31,0,40,25),
(30,25,3,0,13,0,31,0,40,33),(28,26,2,0,14,0,30,0,36,35),
(27,24,1,0,15,0,29,0,34,33),(25,22,0,0,16,0,26,0,31,30)],
"dash_strike":[
(21,23,2,0,13,0,25,0,24,26),(22,25,3,0,12,0,26,0,25,28),
(28,22,3,0,11,3,28,0,39,25),(30,23,3,0,12,4,30,0,41,26),
(28,24,3,0,13,1,29,0,39,29),(26,22,1,0,16,0,28,0,34,29)],
"hurt":[
(21,20,-2,-1,15,0,24,1,26,24),(20,22,-2,0,14,0,25,0,24,28),
(23,23,0,1,16,0,26,0,29,31)],
"death":[
(22,20,-2,0,15,0,25,1,27,27),(20,22,-2,-1,14,0,26,0,25,31),
(21,24,0,1,14,0,27,0,26,34),(22,26,1,1,13,0,27,0,27,36),
(23,28,2,1,12,0,28,0,30,36),(24,29,3,2,11,0,28,0,33,37),
(24,30,5,3,10,0,27,0,36,37),(23,30,7,5,9,0,26,0,39,37),
(22,30,9,6,8,0,26,0,41,37)],
"spawn":[
(24,28,1,3,15,0,26,0,32,36),(24,27,1,2,15,0,26,0,32,35),
(24,26,1,2,15,0,26,0,32,34),(24,24,0,1,15,0,26,0,31,33),
(24,21,0,0,16,0,26,0,31,30),(24,18,0,-1,16,0,25,1,32,26),
(24,19,1,0,16,0,25,1,32,28),(24,20,0,0,16,0,25,1,31,29)],
"revive":[
(22,29,5,2,10,0,27,0,34,36),(23,27,3,1,12,0,27,0,33,34),
(24,23,2,0,14,0,26,0,32,31),(25,18,0,-2,15,1,26,1,33,24),
(24,19,0,-1,16,0,25,0,32,26),(24,20,0,0,16,0,25,1,31,29)]}

TIMES = dict(idle=[200,160,200,160],run=[80,75,85,80]*2,dash=[30,45,45,30],
             cut_1=[42,60,35,49,60,54],cut_2=[46,56,40,44,64,50],
             dash_strike=[40,62,34,50,62,52],finisher=[35,35,50,60,40,60,85,55,45,35],
             hurt=[40,60,50],death=[50,60,65,75,90,90,100,110,160],
             spawn=[80,70,60,60,50,55,60,65],revive=[65,55,50,80,65,65])

def paint(c,grid,x,y,palette,left=False,axis=24,off=False):
    for j,line in enumerate(grid.strip().splitlines()):
        for i,ch in enumerate(line):
            if ch!=".":
                px = 2*axis-x-i if left else x+i
                index = 2 if off and ch in "ca" else INK[ch]
                c.im.putpixel((px,y+j),palette[index])


def body(action,palette):
    def draw(c,f,r):
        x,y,hx,hy,b1,l1,b2,l2,h,v = POSES[action][f]
        rear,left = r%2,r>=2
        if rear:
            h,v = h+2,v-3
        def put(grid,u,w):
            paint(c,grid,u,w,palette,left,off=(action=="death" and f>=3 or action=="spawn" and f<3))
        for bx,lift in ((b2,l2),(b1,l1)):
            # Two overlapping hip plates bridge the extended stride.
            put(HIP,(2*x+bx)//3-2,y+5)
            put(HIP,(x+2*bx)//3-1,26-lift//2)
            put(LEG,bx+1,28-lift)
            put(KNEE,bx,30-lift)
            put(BOOT,bx,35-lift)
        put(PAD,x+3,y)
        put(PACK if rear else CHEST,x-7,y)
        put(PAD,x-11,y-1)
        put(BACK if rear else HELM,x-9+hx,y-12+hy)
        put(EAR,x-11+hx,y-8+hy)
        if action=="revive" and f<5:
            put("..hh..\n..hh..\nhhhhhh\nhhhhhh\n..hh..\n..hh..",x-3,y+1)
        if action=="hurt" and f==0:
            put("wwwwww\n.wwww",x,y-6)
        if not rear and action!="death":
            put(HIP,h-8,v-3)
        if not rear or action=="death":
            put(GLOVE,h-4,v-2)
        shoulder = (h-9,v-1) if rear else (h-10,v-2)
        def joint(u,w):
            return (48-u if left else u,w)
        return {"hand":joint(h,v),"shoulder":joint(*shoulder)}
    return draw


def arm(palette):
    def draw(c,f,r):
        paint(c,ARM[f],1,3,palette,bool(r),axis=8)
        return {"joint":(13 if r else 3,6)}
    return draw
