"""Compose review images from exported cells, independent of the game."""
import json
from PIL import Image, ImageDraw
from generate import ROOT, OUT, P

DOC = ROOT/"docs/style_test"
INFO = json.loads((OUT/"manifest.json").read_bytes())["assets"]
SHEETS = {k:Image.open(OUT/a["path"]) for k,a in INFO.items()}
UNIT = "player/service_unit_idle"
SCOUT = "enemies/fork_scout_windup"
BLADE = "weapons/capacitor_blade"
CUT = "weapons/cut_1"


def cell(key,i=0,j=0):
    w,h = INFO[key]["cell"]
    return SHEETS[key].crop((i*w,j*h,(i+1)*w,(j+1)*h))


def stamp(dst,key,x,y,i=0,j=0):
    u,v = INFO[key]["pivot"]
    dst.alpha_composite(cell(key,i,j),(x-u,y-v))


def text(dst,x,y,string,color=4):
    for ch in string:
        idx = ord(ch)-32
        dst.paste(P[color],(x,y,x+6,y+8),cell("ui/font",idx%16,idx//16).getchannel("A"))
        x += 6


def panel(dst,x,y,w,h,key="ui/panel",state=0):
    src = cell(key,state)
    n = src.width
    for a in range(w):
        for b in range(h):
            def pos(i,size):
                return i if i<4 else n-size+i if i>=size-4 else 4+(i-4)%(n-8)
            dst.putpixel((x+a,y+b),src.getpixel((pos(a,w),pos(b,h))))


def scale(im,k):
    return im.resize((im.width*k,im.height*k),Image.Resampling.NEAREST)


def room():
    dst = Image.new("RGBA",(640,400),P[0])
    d = ImageDraw.Draw(dst)
    def xy(i,j):
        return 320+24*(i-j),87+12*(i+j)
    cells = sorted(((i,j) for i in range(11) for j in range(11)),key=sum)
    walls = {(i,j) for i,j in cells if i*j==0 or (i==10 or j==10) and min(i,j)<3}
    for i,j in cells:
        f = (i*3+j*5+i*j)%3
        if (i+j*3)%7==0:
            f = 3
        if (i,j) in [(2,5),(7,3),(8,8),(3,8)]:
            f = 4
        stamp(dst,"world/tread",*xy(i,j),f)
    for i,j in cells:
        x,y = xy(i,j)
        if (i,j) in walls:
            mask = sum(1<<k for k,(a,b) in enumerate([(1,0),(0,1),(-1,0),(0,-1)])
                       if (i+a,j+b) in walls)
            stamp(dst,"world/bulkhead",x,y,mask)
        if (i,j)==(5,6):
            stamp(dst,"world/contact_shadow",x,y,1)
            stamp(dst,UNIT,x,y)
            hx,hy = INFO[UNIT]["sockets"][0][0]["hand"]
            stamp(dst,BLADE,x+hx-24,y+hy-40,0,7)
            stamp(dst,CUT,x,y-11,2,14)
        if (i,j)==(6,4):
            stamp(dst,"world/contact_shadow",x,y)
            stamp(dst,SCOUT,x,y,3,2)
        if (i,j)==(7,7):
            stamp(dst,"loot/salvage_coin",x,y-6)
    stamp(dst,"ui/reticle",394,207,1)
    panel(dst,14,14,139,39)
    stamp(dst,"icons/edge",30,33)
    text(dst,46,22,"UNIT 07",5)
    text(dst,105,22,"84/100")
    for k in range(12):
        d.rectangle((46+8*k,34,51+8*k,39),P[4 if k<10 else 2])
    d.rectangle((46,42,139,43),P[5])
    panel(dst,487,14,139,39)
    text(dst,499,22,"STEEL ARCHIVE")
    text(dst,499,36,"SECTOR 01",12)
    stamp(dst,"loot/salvage_coin",589,39)
    text(dst,601,36,"30",19)
    text(dst,16,377,"01 / SERVICE FLOOR",12)
    panel(dst,540,363,84,24,"ui/button",1)
    text(dst,555,372,"[M]  MAP")
    return dst.convert("RGB")


def contacts(key):
    a = INFO[key]
    w,h = a["cell"]
    n,m = a["frames"],len(a["rows"])
    # Group angle rows in a compact matrix for the blade.
    cols = 4 if key==BLADE else 1
    width = max(210,cols*(n*(w+2)+46))
    dst = Image.new("RGBA",(width,16+(m//cols)*(h+3)),P[0])
    text(dst,4,4,key.upper(),5)
    for j,row in enumerate(a["rows"]):
        x,y = j%cols*(n*(w+2)+46),15+j//cols*(h+3)
        tag = ("FR","RR","FL","RL")[j] if m==4 else str(row) if m>1 else "01"
        text(dst,x+3,y+h//2-3,tag,13)
        for i in range(n):
            left = x+44+i*(w+2)
            dst.paste(P[9],(left,y,left+w,y+h))
            dst.alpha_composite(cell(key,i,j),(left,y))
    scale(dst.convert("RGB"),4).save(DOC/(key.split("/")[-1]+"_4x.png"))


def wall_strip():
    paths = [
        {(i,0) for i in range(-3,4)}, {(0,i) for i in range(-3,4)},
        {(0,0),(1,0),(2,0),(0,1),(0,2)},
        {(i,0) for i in range(-2,3)} | {(0,1),(0,2)},
        {(i,0) for i in range(-2,3)} | {(0,i) for i in range(-2,3)}]
    dst = Image.new("RGBA",(1050,164),P[0])
    for n,path in enumerate(paths):
        text(dst,12+n*210,8,("COLUMN","ROW","CORNER","TEE","CROSS")[n],5)
        for i,j in sorted(path,key=sum):
            mask = sum(1<<k for k,(a,b) in enumerate([(1,0),(0,1),(-1,0),(0,-1)])
                       if (i+a,j+b) in path)
            stamp(dst,"world/bulkhead",105+n*210+24*(i-j),105+12*(i+j),mask)
    scale(dst.convert("RGB"),2).save(DOC/"wall_strip.png")


def main():
    DOC.mkdir(parents=True,exist_ok=True)
    wall_strip()
    im = room()
    for k in (1,2,3):
        scale(im,k).save(DOC/f"room_{k}x.png")
    im.convert("L").save(DOC/"room_gray.png")
    for key in INFO:
        contacts(key)


if __name__=="__main__":
    main()
