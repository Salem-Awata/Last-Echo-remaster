"""Card housings, stamped commands and small keycaps for the Steel UI."""

# Scanlines drawn on an inset 14px grid. The last row of metal is in shadow.
COMMANDS = {
    "reroll": ".wwwwwwwwww. wwwwwwwwwwww ww..wwww..ww ww..wwww..ww wwwwwwwwwwww wwwww..wwwww wwwww..wwwww wwwwwwwwwwww ww..wwww..ww ww..wwww..ww wwwwwwwwwwww .wwwwwwwwww.",
    "continue": "......ww ......www .......www ........www wwwwwwwwwwww wwwwwwwwwwwww bbbbbbbbwww .......www ......www ......ww",
    "play": "ww www wwww wwwwww wwwwwwww wwwwwwwwww wwwwwwwwwwww wwwwwwwwww wwwwwwww wwwwww wwww www ww",
    "retry": "....ww ...www ..wwww .wwwwwwwwww wwwwwwwwwwww .wwww.....www ..www......ww ...ww......ww ...........ww ..........www ..wwwwwwwwww ..wwwwwwwww",
    "restart": "ww..wwwwww ww.wwwwwwww wwwww....www wwww......ww wwwww.....ww wwwwww....ww ..........ww ..........ww ww.......www www.....www .wwwwwwwww ..wwwwwww",
    "resume": "ww..ww ww..www ww..wwww ww..wwwww ww..wwwwww ww..wwwwwww ww..wwwwwwww ww..wwwwwww ww..wwwwww ww..wwwww ww..wwww ww..www ww..ww",
    "menu": "ww..wwwwwwww ww..wwwwwwww ............ ............ ww..wwwwwwww ww..wwwwwwww ............ ............ ww..wwwwwwww ww..wwwwwwww",
    "quit": ".....ww .....ww ..ww.ww.ww .ww..ww..ww ww...ww...ww ww...ww...ww ww........ww ww........ww .ww......ww ..ww....ww ...wwwwww ....wwww",
    "pause": "wwww..wwww wwww..wwww wwww..wwww wwww..wwww wwww..wwww wwww..wwww wwww..wwww wwww..wwww wwww..wwww wwww..wwww wwww..wwww wwww..wwww",
    "map": "...ww......ww .wwwwww..wwww ww.ww..www.ww ww.ww..ww..ww ww.ww..ww..ww ww.ww..ww..ww ww.ww..ww..ww ww.ww..ww..ww ww.ww..ww..ww ww.ww..ww..ww wwww..wwwww.w ww......ww",
    "sound": ".....ww...ww ....www....ww ...wwww.ww..ww wwwwwww..ww.ww wwwwwww..ww.ww wwwwwww..ww.ww wwwwwww..ww.ww ...wwww.ww..ww ....www....ww .....ww...ww",
    "shake": "..w........w .ww.wwwwww.ww ww..ww..ww..ww .ww.ww..ww.ww ..w.ww..ww.w ....ww..ww ..w.ww..ww.w .ww.ww..ww.ww ww..ww..ww..ww .ww.wwwwww.ww ..w........w",
    "effects": "....ww ....ww ...wwww ..wwwwww wwwwwwwwww wwwwwwwwww ..wwwwww ...wwww....w ....ww....www ....ww...wwwww ..........www ...........w",
}


def stamp(c,rows):
    rows = rows.split()
    x0,y0 = (16-max(map(len,rows)))//2,(16-len(rows))//2
    assert min(x0,y0)>=1
    for y,line in enumerate(rows):
        for x,p in enumerate(line):
            if p!=".":
                c.box(x+x0,y+y0,1,2,3)
                c.box(x+x0,y+y0,1,1,4 if p=="w" else 12)


def command(c,i,row):
    stamp(c,list(COMMANDS.values())[i])


def cap(c,i,row):
    if i==0:
        # Inverted T of four key tops.
        for x,y in ((6,2),(1,8),(6,8),(11,8)):
            c.box(x,y,4,6,0)
            c.box(x,y,4,4,12)
            c.box(x,y,4,1,4)
            c.box(x,y+4,4,1,3)
    elif i in (1,2):
        c.box(4,1,8,14,0)
        c.box(2,3,12,10,0)
        c.box(4,2,8,12,3)
        c.box(3,3,10,10,3)
        c.box(4,8,8,5,2)
        c.box(3,7,10,1,0)
        for side in (1,2):
            x = 4 if side==1 else 9
            c.box(x,2,3,5,15 if side==i else 2)
            c.box(x,6,3,1,5 if side==i else 11)
    else:
        c.box(1,2,14,13,0)
        c.box(2,1,12,14,0)
        c.box(2,2,12,12,11)
        c.box(2,2,12,1,4)
        c.box(2,3,1,9,12)
        c.box(3,3,10,9,9)


def card(c,i,row):
    # Fixed 10px corner stamps and four seamless pixels across each repeat.
    rim = (11,5,2,12,7)[i]
    face = (1,9,8,8,8)[i]
    c.box(2,0,20,24,0)
    c.box(0,2,24,20,0)
    c.box(1,1,22,22,rim)
    c.box(2,2,20,20,0)
    c.box(3,3,18,18,face)
    c.box(3,3,18,1,(2,11,9,2,20)[i])
    c.box(3,20,18,1,8)
    if i==1:
        for x in (1,17):
            for y in (1,21):
                c.box(x,y,6,2,14)
                c.box(x if x==1 else 21,1 if y==1 else 17,2,6,14)
    elif i==2:
        # Padlock, closed shackle and a recessed key slot.
        c.box(15,14,5,4,12)
        c.box(16,15,3,3,8)
        c.box(14,17,7,4,12)
        c.box(17,18,1,2,1)
        for offset in (0,3):
            c.line(3,3+offset,20,6+offset,17)
            c.line(11,3+offset,19,6+offset,16)
    elif i==3:
        for y in (0,1):
            c.line(21,14,17+y,16,19+y,20,15+y)
    elif i==4:
        for y in (0,1):
            c.line(4,15,14+y,20,19+y)
            c.line(4,20,14+y,15,19+y)
        c.box(1,4,2,16,7)
        c.box(21,4,2,16,7)
    else:
        c.box(1,1,7,1,12)
        c.box(1,2,1,5,12)


def trim(c,i,row):
    # Anchor the tab count to the upper-right cap. Leave the card rim exposed.
    for j in range(i+1):
        x = 19-3*j
        c.box(x,4,2,7,0)
        c.box(x,4,2,5,(12,4,18)[i])
        c.box(x,4,2,1,(4,15,19)[i])


def export(emit):
    for name,size,states,paint in (
        ("card",24,"idle hover locked sold denied".split(),card),
        ("rarity_trim",24,"common rare legendary".split(),trim),
        ("commands",16,list(COMMANDS),command),
        ("input_caps",16,"group mouse_l mouse_r blank".split(),cap),
    ):
        extra = {"inset":10 if name=="card" else 11} if size==24 else {}
        emit("ui/"+name,(size,size),(0,0) if size==24 else (8,8),[0]*len(states),paint,
             states=states,state="static",loop=False,wired=True,
             priority="P0" if name=="card" else "P1",**extra)
