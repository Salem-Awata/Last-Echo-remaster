"""Hand-pixelled shop stamps. Rows are left aligned in a centered bounding box."""
INK = {"w":15, "s":4, "b":3, "c":5, "a":18, "g":21, "y":19, "d":2}
GRIDS = {
    # Extension rail, fan, hooked tooth, broken plate, cutoff, echo blades.
    "reach": """
.........w
.........ww
.........wsw
ww.......wcsw
ws..wwwwwwccsw
ws..ccccccccsb
ws.......csb
ws.......cb
ww.......b
""",
    "sweep": """
.....wwwww
...wwsssssww
..wssccccccsw
.wscbb...bbcsw
wscb.......bcs
scb.........bc
cb....ww.....b
b.....ss
.....bssb
....bssssb
""",
    "fang": """
wwwwwwwwwwww
.wsssssssssb
..bsssssssb
...bbbwsssb
.....wsssc
.....wsscb
....wsscb
....wscb
...wscb
..wscb
.wscb
.scb
.cb
""",
    "crush": """
.....wwww
.....wssb
.....wssb
..wwwwwwwwww
..wssssssssb
..wssssssssb
..bbbbbbbbbb
ya....yy....ay
.ya...yy...ay
....a....a
wwwww....wwwww
wsssss..wssssb
bsssb....bsssb
bbbb......bbbb
""",
    "cull": """
..wwwwwwwwww
..wsssssssss
..wsssssssb
..wssssbb
..wssbb
..wbb
..b
yy........yy
.yy......yy
..yy....yy
...y....y
..wwwwwwwwww
..bssssssssb
..bbbbbbbbbb
""",
    "refrain": """
.....ww....ww
....wws...wws
...wssb..wssb
..wscb..wscb
..wscb..wscb
.wscb..wscb
.wscb..wscb
.wcb...wcb
.scb...scb
.cb....cb
.b.....b
""",
    "heart": """
..wwww..wwww
.wssssswwsssb
wssgggsssgggsb
wsggggggggggsb
wsggggggggggsb
bsggggggggggsb
.bsggggggggsb
..bsggggggsb
...bsggggsb
....bsggsb
.....bssb
......bb
""",
    "guard": """
.....ww
..wwwsswww
wwssssssssww
wsbbbbbbbbss
wsb..ss..bsb
wsb..ss..bsb
wsb..ss..bsb
bssb.ss.bssb
.bsb.ss.bsb
.bssbssbssb
..bssssssb
...bbssbb
.....bb
""",
    "phoenix": """
....wwwww
..wwsssssw..s
.wssb...bswss
wsb......ssss
ws....g.bbbbb
sb...ggg
sb..ggggg
sb...ggg....s
bs....g....ws
bss.......wss
.bssb...bwss
..bbssssssb
....bbbbb
""",
    "stride": """
.wwwwww
.wssssc
.bbbbcc
.wssssb
.bbbbsb
.wsssssw
.wssbbsswww
.wssbbsssssw
.bsssssssssb
............
.wwwwwwwwwww
.bbb..bb.bbb
""",
    "lunge": """
..aa
...aa
....aa
....ss...www
....wswwwwwww
wwwwwwcccccccc
bbbbwsbbbbbbb
....sb...bbb
....aa
...aa
..aa
""",
    "reflex": """
.....wwwww
.w..wsssssw
.wwwsb...bsw
.wssb.....bsw
.sssss.....ss
.bbbbb..cc.sb
.......cc..sb
......cc...sb
.....cc....sb
....cccccc.sb
.......cc..b
......cc
.....cc
....cc
""",
    "afterimage": """
bbbbbb
bsssb...wwwww
bsssb...wsssb
bsssb...wsssb
bssssb..wsssb
bsssssb.wsssb
bbbbbbb.wsssb
.......wsssssw
.......wssssss
.......bbbbbbb
""",
    "rhythm": """
.....ww
.....ws
.....ws
..ww.ws....ww
..ws.ws....ws
..ws.ws.ww.ws
..ws.ws.ws.ws
..ws.ws.ws.ws
..bb.bb.bb.bb
cccccccccccccc
cccccccccccccc
""",
    "tempo": """
.....wwww
.....bbbb
....wwwwww
..wwssssssww
.wsbb..cs.bsw
wsb....cs..bsb
ws.....cs...sb
ws.....csss.sb
wsb....bbb.bsb
bsb........bsb
.bssb....bssb
..bbssssssbb
....bbbbbb
""",
    "mend": """
.......www
......wssb...s
.....wssb...ss
.....wssb..wss
.....wsssssssb
.....wssssssb
....wsssgggb
...wssgbbbb
..wssgb
.wssgb
wssgb
ws.gb
bssb
.bb
""",
    "toll": """
.......yyyyy
......yaaayyy
.....yaayyyaab
.....yaayayaab
.....yaayyyaab
.yyyyybayyaab
yaaaaabbbbbb
.bbbbb
yaaaaay
.bbbbb.yyyyyy
yaaaaaybaaaab
.bbbbb.yyyyyy
""",
    "repair": """
....wwww
....wggg
....wggg
....wggg
wwwwwgggwwww
wggggggggggg
wggggggggggg
wggggggggggg
bbbbggggbbbb
....gggg
....gggg
....bbbb
""",
    "overclock": """
...ss.ss.ss
...bb.bb.bb
..wwwwwwwwww
ssws....cc.sbb
..ws...cc..s
..ws..cc...s
ssws.ccccc.sbb
..ws....c..s
..ws...c...s
ssws..c....sbb
..bssssssssb
...ss.ss.ss
...bb.bb.bb
""",
}


def stamp(name):
    rows = GRIDS[name].split()
    width = max(map(len, rows))
    assert width <= 14 and len(rows) <= 14
    pixels = {(x+(17-width)//2, y+(16-len(rows))//2): INK[ch]
              for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "."}

    def paint(cell, frame, view):
        for x, y in pixels:
            for dx, dy in ((1,0), (0,1), (-1,0), (0,-1)):
                if (x+dx,y+dy) not in pixels and (dx+dy > 0 or pixels[x,y] != 15):
                    cell.box(x+dx,y+dy,1,1,0)
        for (x,y), color in pixels.items():
            cell.box(x,y,1,1,color)
    return paint
