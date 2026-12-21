"""Stamped lettering and fixed-size archive menu plates."""
LETTERS = {
    "L": ["##....","##....","##....","##....","##....","######"],
    "A": [".####.","##..##","##..##","######","##..##","##..##"],
    "S": [".#####","##....","#####.","....##","....##","#####."],
    "T": ["######","..##..","..##..","..##..","..##..","..##.."],
    "E": ["######","##....","#####.","##....","##....","######"],
    "C": [".#####","##....","##....","##....","##....",".#####"],
    "H": ["##..##","##..##","######","##..##","##..##","##..##"],
    "O": [".####.","##..##","##..##","##..##","##..##",".####."],
}
def logo(c,i,r):
    x=8
    for ch in "LAST ECHO":
        if ch==" ":
            x+=12
            continue
        for y,line in enumerate(LETTERS[ch]):
            for u,mark in enumerate(line):
                if mark=="#":
                    c.box(x+3*u+2,7+4*y+2,3,4,0)
        for y,line in enumerate(LETTERS[ch]):
            for u,mark in enumerate(line):
                if mark=="#":
                    c.box(x+3*u,7+4*y,3,4,4 if y<3 else 12)
                    if y==0:
                        c.box(x+3*u,7,3,1,15)
        x+=24
    c.box(8,34,198,2,3)
    c.box(8,34,36,2,5)

def plate(c,i,r):
    accent=(5,12,7,21,12,18)[i]
    c.shell(0,0,320,168,1,12,2)
    c.box(4,4,312,43,8)
    c.box(4,47,312,1,3)
    for x in (4,308):
        c.box(x,4,8,2,accent)
        c.box(x,162,8,2,accent)
    for y in (54,70,86,102,118,134):
        c.box(5,y,3,9,2)
        c.box(312,y,3,9,2)
    c.box(12,156,296,1,2)
    for j in range(i+1):
        c.box(15+5*j,159,3,3,accent)

def export(emit):
    emit("ui/title_logo",(216,40),(108,20),[0],logo,state="static",loop=False,wired=True,priority="P1")
    emit("ui/menu_plates",(320,168),(160,84),[0]*6,plate,states=["title","pause","defeat","victory","loading","shop"],state="static",loop=False,wired=True,priority="P1")
