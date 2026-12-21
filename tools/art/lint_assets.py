"""Audit generated PNGs against an independent list of required cells."""
import json
from PIL import Image
from generate import OUT, P, HEX, ANGLES, VIEWS

# Native width, height, columns, rows, pivot x/y.
EXPECTED = {
    "player/service_unit_idle": (48,48,4,4,24,40),
    "player/service_unit_run": (48,48,8,4,24,40),
    "enemies/fork_scout_idle": (40,40,4,4,20,36),
    "enemies/fork_scout_windup": (40,40,4,4,20,36),
    "weapons/capacitor_blade_master": (32,12,1,1,5,6),
    "weapons/capacitor_blade": (56,56,1,8,28,28),
    "weapons/cut_1": (96,96,5,16,48,48),
    "world/tread": (48,48,5,1,24,12),
    "world/bulkhead": (48,64,16,1,24,52),
    "world/contact_shadow": (48,24,2,1,24,12),
    "loot/salvage_coin": (16,16,6,1,8,8),
    "ui/panel": (12,12,1,1,0,0),
    "ui/button": (16,16,4,1,0,0),
    "ui/reticle": (17,17,3,1,8,8),
    "ui/font": (6,8,16,6,0,0),
    "icons/edge": (16,16,1,1,8,8),
}


def require(ok,msg):
    if not ok:
        raise SystemExit("FAIL "+msg)


def main():
    data = json.loads((OUT/"manifest.json").read_bytes())
    entries = data["assets"]
    files = {p.relative_to(OUT).with_suffix("").as_posix() for p in OUT.rglob("*.png")}
    require(data["palette"]==HEX,"palette declaration")
    doubles = {v["double"][:-4] for v in entries.values() if "double" in v}
    for group in (files-doubles,set(EXPECTED)):
        require(group==entries.keys(),f"manifest mismatch {group ^ entries.keys()}")
    count = 0
    allowed = {p[:3] for p in P}
    for key,(w,h,n,m,x,y) in EXPECTED.items():
        a = entries[key]
        require(a["path"]==key+".png" and a["cell"]==[w,h],key+" path/cell")
        require(a["pivot"]==[x,y] and 0<=x<w and 0<=y<h,key+" pivot")
        require(a["frames"]==n and len(a["rows"])==m,key+" layout")
        if m in (4,8,16):
            require(a["rows"]==(VIEWS if m==4 else ANGLES[::16//m]),key+" direction order")
        timed = m==4 or key in ("weapons/cut_1","loot/salvage_coin")
        require(len(a["durations_ms"])==n and all(isinstance(t,int) and t>=int(timed)
                for t in a["durations_ms"]),key+" duration")
        require(len(a["sockets"])==m,key+" socket rows")
        with Image.open(OUT/a["path"]) as im:
            require(im.mode=="RGBA" and im.size==(w*n,h*m),key+" sheet size/mode")
            if "double" in a:
                with Image.open(OUT/a["double"]) as large:
                    expected = im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST)
                    require(large.size==expected.size and large.tobytes()==expected.tobytes(),key+" 2x")
            for _,color in im.getcolors(im.width*im.height):
                require(color[3] in (0,255),key+" partial alpha")
                require(color[:3] in allowed,key+" invalid color "+str(color))
            for j,row in enumerate(a["sockets"]):
                require(len(row)==n,key+" socket columns")
                for i,points in enumerate(row):
                    require(all(0<=u<w and 0<=v<h for u,v in points.values()),key+" socket bounds")
                    crop = im.crop((i*w,j*h,(i+1)*w,(j+1)*h))
                    if m==4 and j>=2:
                        right = im.crop((i*w,(j-2)*h,(i+1)*w,(j-1)*h))
                        def feet(pic):
                            bottom = pic.getbbox()[3]-1
                            return {u-x for u in range(w) if pic.getpixel((u,bottom))[3]}
                        require(feet(crop)=={-u for u in feet(right)},key+" foot column")
                        for k,(u,v) in points.items():
                            require(a["sockets"][j-2][i][k]==[2*x-u,v],key+" mirror socket")
                    require(bool(crop.getbbox()) or (key=="ui/font" and i==j==0),key+" empty cell")
        count += n*m
    print(f"PASS {len(entries)} native + {len(doubles)} double sheets, {count} cells | 24-color whitelist | alpha 0/255 | manifest, sizes, pivots, mirrored feet, sockets, timing OK")


if __name__=="__main__":
    main()
