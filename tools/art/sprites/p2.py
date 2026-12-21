"""Indexed cutouts. Dots are clear, upper-case letters are material swatches."""
INK = dict(zip("knsbpfwcoragv", (0,1,2,3,12,4,15,5,17,18,19,21,23)))

ICONS = {
    # Two acoustic lobes around a piercing blade.
    "resonance": """
...........ww
...p.....wwfw
..pf....wfcp.
.pf..p.wfcp..
pf..pfwfcp..p
pf.pfwfcp..pf
pf.pwfcp..pfp
.p.wfcp...pf.
..ffcp..ppf.p
..bfb...pp.pf
.pbbfp....pf.
pfb..p..ppf..
fb......pp...
""",
    "laminate": """
......ww......
....wwffpp....
..wwffffppbb..
wwffffppbbssbb
..ffppbbssbb..
pb..bbssbb..pp
ffbb..bb..ppbb
..ffbb..ppbb..
pb..ffppbb..pb
ffbb..bb..ppbb
..ffbb..ppbb..
....ffppbb....
......bb......
""",
    "slipstream": """
........ff....
......ffwwf...
....ffwwwwwf..
..ffwwwwwwwwf.
ffpppppppppppf
...........ff.
.....cc..cff..
...cc..ccff...
.cc..cc.ff....
...cc..ff.....
.cc...ff......
.....ff.......
""",
    "magnet": """
wwww.....wwww
ffff.....ffff
pppp.....pppp
.............
rrro.....rrro
rrro.....rrro
rrro.....rrro
rrro.....rrro
.rrro...rrro.
.rrrroorrro..
..rrrrrrro...
...oooooo....
""",
    "health": """
..ffff.....fff..
.ff..ff...ff.pp.
ff....ff.ff...pp
f.....gggg.....p
......gggg......
....gggggggg....
....gggggggg....
..p...gggg...p..
...p..gggg..p...
....pp....pp....
.....pp..pp.....
......pppp......
""",
    "speed": """
....wwwwww....
..wwffppppbb..
.wfp......pbb.
wfp.......ffbb
wf.......ff.bb
fp......ff..bb
pp....wwf...bb
bb...wwff...bb
bb...pffp...bb
.bb...pp...bb.
..bb......bb..
...pppppppp...
""",
    "dash": """
....pppppp....
...p......p...
..p..ffff..p..
.p..ff..ff..p.
.p..ff..ff..p.
...ff..ff..ff.
..ff..ff..ff..
.ff..ff..ff...
.p..ff..ff..p.
.p..ff..ff..p.
..p..ffff..p..
...p......p...
....pppppp....
""",
}

LOOT = {
    "repair_kit": """
.....kkkk.....
....kffppk....
.kkkkskkbkkkk.
kwwffffffffppk
kfpssssssssbpk
kpssssggsssbpk
ksssssggssssbk
knnnggggggnnnk
ksssggggggssbk
kpssssggsssbpk
kpssssggsssbpk
.kbbssssssbbk.
..kkkkkkkkkk..
""",
    "charge_cell": """
...kkkkkk...
..kwffpppk..
..kbbbbssk..
.kwaaaaarrk.
kfnnnnaannrk
kfnnnaannnrk
kfnnaannnnrk
kfnnaaaannrk
kfnnnnaannrk
kfnnnaannnrk
.krroooorok.
.kpppppbbbk.
..kssssssk..
...kkkkkk...
""",
    "access_key": """
..kkkkkk.......
.kwaaaaak......
kwarrrooak.....
karkkkkrok.....
kark..krrkkkkk.
kark..kraaaaark
karkkkkrarrorok
.kaaaarrrokkrok
..krrrrrrk.krok
...kkkkkk..kkk.
""",
}


def stamp(c,grid,palette,offset=0):
    rows = grid.strip().splitlines()
    w = len(rows[0])
    assert w<=16 and all(len(row)==w for row in rows)
    for y,row in enumerate(rows):
        for x,ch in enumerate(row):
            if ch!=".":
                c.im.putpixel(((16-w)//2+x,(16-len(rows))//2+y+offset),palette[INK[ch]])


def pickup(name,palette):
    def draw(c,f,r):
        dy = (0,-1,-1,0)[f]
        stamp(c,LOOT[name],palette,dy)
        # One travelling reflection along the raised edge.
        x,y = {"repair_kit":(2,4),"charge_cell":(4,4),"access_key":(2,4)}[name]
        c.box(x+f,y+dy,2,1,(4,15,15,13)[f])
        if name=="repair_kit":
            c.box(7,7+dy,2,2,(21,4,15,21)[f])
    return draw


# Shutter elevation in local coordinates. Two cast rails frame six interlocked
# steel leaves. Project each column along the two diamond axes during export.
HEADER = """
..ffffffffffffffffffffffffffffffffff..
.fppppppppppppppppppppppppppppppppppb.
fbbssssssssssssssssssssssssssssssssbbk
fpsnnnnbbbnnnnnnnnnnnnnnnnnnbbbnnnnsbk
fpnnnnnbbbnnnnccccccccnnnnnnbbbnnnnsbk
fpssssssssssssssssssssssssssssssssssbk
bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbk
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
""".strip().splitlines()
RAIL = """
fpbsnk
fpbsnk
fpbsnk
fsssnk
ppbsnk
pbbbnk
pkksnk
psssnk
""".strip().splitlines()
LEAF = """
bppppppppppppppppppppppppb
bssssssssssssssssssssssssb
bssbbbbbbbbbbbbbbbbbbbbssb
bssssssssssssssssssssssssb
snnsnnnnnnnnnnnnnnnnnnsnns
kkkkkkkkkkkkkkkkkkkkkkkkkk
""".strip().splitlines()
LATCH = """
fppppppppppppppppppppppppb
brroossrroossrroossrroossb
broossrroossrroossrroossrb
boossrroossrroossrroossrrb
bssssssssssssssssssssssssb
kkkkkkkkkkkkkkkkkkkkkkkkkk
""".strip().splitlines()


def shutter(palette):
    def draw(c,f,r):
        lift = (0,2,6,12,20,28,33,36)[f]
        for x in range(38):
            # Foot center at (24,60), half-height rise per column.
            u = 5+x
            v = 12+(x-19 if r==0 else 18-x)//2
            def column(dx,y,ch):
                c.im.putpixel((u+dx,v+y),palette[INK[ch]])
            side = -1 if r==0 else 1
            for j in range(1,5):
                column(side*j,-((j+1)//2),"f" if j==4 else "p")
            if x==(0 if not r else 37):
                for j in range(1,5):
                    for y in range(1,48):
                        column(side*j,y-((j+1)//2),"b" if not r else "n")
            for y,row in enumerate(HEADER):
                column(0,y,row[x] if row[x]!="." else "b")
            if x<6 or x>=32:
                for y in range(40):
                    ch = RAIL[y%8][x if x<6 else 37-x]
                    if x>=32 and ch=="f":
                        ch = "b"
                    if y>=36:
                        ch = ("p","s","n","k")[y-36]
                    column(0,y+8,ch)
            else:
                for y in range(36-lift):
                    t = y+lift
                    row = (LATCH if t>=30 else LEAF)[t%6]
                    column(0,y+8,row[x-6])
    return draw


def export(emit,palette):
    meta = dict(wired=False,priority="P2")
    emit("world/shutter",(48,72),(24,60),[0,90,75,60,60,75,90,0],
         shutter(palette),["col","row"],states=["closed"]+["opening"]*6+["open"],**meta)
    for name in LOOT:
        emit("loot/"+name,(16,16),(8,8),[180,110,150,110],pickup(name,palette),
             state="blink" if name=="access_key" else "pulse",loop=True,**meta)
    for name,grid in ICONS.items():
        emit("icons/"+name,(16,16),(8,8),[0],
             lambda c,f,r: stamp(c,grid,palette),state="icon",**meta)
