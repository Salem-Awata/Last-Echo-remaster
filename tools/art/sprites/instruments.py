"""Indexed microglyphs, instrument housings and seamless meter stock."""
INK = dict(w=15, f=4, b=3, s=12, c=5, g=21, r=7, d=20, y=19, a=18, o=6, k=0)
# Spaces separate scanlines. The order here is also the manifest order.
SYMBOLS = {
    "hp": "...www ...wgg ...wgg wwwwggwww wgggggggg wgggggggg ...ggg ...ggg ...ggg",
    "dash": "ww..ww .wc..wc ..wc..wc ...wc..wc ...cc..cc ..cc..cc .cc..cc cc..cc",
    "coin": "..yyyy .yyaayy yyyaayyo yayyyyyo yayaaayo yayyyyao aayaayao .ayyaao ..oooo",
    "threat": "....ww ...wrrw ...wrrr ..wrkkrr ..rrkkrr .rrrkkrrr .rrrkkrrr rrrrrrrrrr rrrrkkrrrr dddddddddd",
    "wave": "wwwwww wfffffff wfbbbbfff wfffffff wfffff wf wf wf bb",
    "score": "......ww ......wf ...ww.wf ...wf.wf ww.wf.wf wf.wf.wf wf.wf.wf bbbbbbbb",
    "streak": "..www.www .wfbb.bfw wfb....bfw wf..ww..fw wf.wffw.fw wf..bb..fw bfb....bfb .bfbb.bbfb ..bbb.bbb",
    "boss": "ww..ww..ww wr..rr..rr wrr.rr.rrr wrrrrrrrrr .dddddddd .ff....ff .ff.rr.ff .ff....ff ..bbbbbb",
    "remaining": "..ffffff .fb.....f fb......bf f..rrrr..f f..rwwr..f f..rrrr..f fb......bf .fb.....f ..ffffff",
}
CHIPS = {
    "boost": "....wwww ...wwcc ..wwcc .wwcc wcccccccc ...cccc ...ccc ..ccc .cc",
    "revival": "..wwww .wg..gg.g wg....ggg g....gggg g..ww g..ww...g gg.....gg .gg...gg ..ggggg",
    "shield": "....ww ..wwffww wwffbbffww wfb....bff wf......ff wf......ff .ff....ff .bff..ffb ..bffffb ....bb",
    "combo_1": "..ww .www ..wc ..wc ..wc ..wc wccccc ...... bbbbbb",
    "combo_2": ".wwww wccccw ....cc ...cc ..cc .cc cccccc ...... bbbbbb",
    "combo_3": "wwwww ....cc ....cc .wwww ....cc ....cc ccccc ...... bbbbbb",
    "flawless": "....ww ...wffw ..wffffw .wffbbffw wffb..bffw wffb..bffw .ffbbbbff ..ffffff ...ffff ....ff",
}
PINS = {
    "unknown": ".ssssss ssbbbbss sb.ww.bs sbw..wbs sb..w.bs sb....bs sb..w.bs ssbbbbss .ssssss",
    "explored": "...ff ..ffff .ffbbff ffbbbbff ffbbbbff .ffbbff ..ffff ...ff",
    "player": "....ww ...wccw ..wccccw .wccccccw wccccccccw cccc..cccc cc......cc ....ww ....cc",
    "boss": "ww..ww..ww rr..rr..rr rrrrrrrrrr .rrrrrrrr .rkkkkkkr .rkwrrwkr .rkkkkkkr ..rrrrrr ...rrrr ....rr",
}


def glyphs(grids):
    def paint(c,i,row):
        lines = list(grids.values())[i].split()
        x0 = (12-max(map(len,lines)))//2
        y0 = (12-len(lines))//2
        pixels = [(x0+x,y0+y,INK[ch]) for y,line in enumerate(lines)
                  for x,ch in enumerate(line) if ch!="."]
        for x,y,_ in pixels:
            c.box(x-1,y,3,1,0)
            c.box(x,y-1,1,3,0)
        for x,y,tone in pixels:
            c.box(x,y,1,1,tone)
    return paint


def bezel(c,i,row):
    # Five-pixel corner caps stay fixed. Only the unmarked middle six tile.
    c.box(2,0,12,16,0)
    c.box(0,2,16,12,0)
    c.box(1,1,14,14,2)
    c.box(2,2,12,12,8)
    c.box(3,3,10,10,1)
    c.box(2,1,12,1,11)
    c.box(1,2,1,12,11)
    tone = (5,4,12,7,3)[i]
    for x in (2,11):
        c.box(x,1,3,1,tone)
        c.box(x,14,3,1,3)
    if i==0:
        c.box(1,2,2,3,14)
        c.box(1,11,2,3,5)
    elif i==1:
        c.box(2,2,3,1,12)
        c.box(11,2,3,1,12)
    elif i==2:
        c.box(13,2,2,3,4)
        c.box(13,11,2,3,11)
    elif i==3:
        for x in (1,13):
            c.box(x,2,2,3,7)
            c.box(x,11,2,3,20)
    else:
        c.box(2,2,2,2,3)
        c.box(12,12,2,2,11)


def meter(c,i,row):
    # Clip the last repeat at the exact fill width. Enemy uses middle four rows.
    light,mid,shadow = [(15,21,3),(14,5,11),(4,7,20),(4,7,20)][i]
    c.box(0,0,16,10,shadow)
    c.box(0,0,16,1,light)
    c.box(0,1,16,7,mid)
    if i==3:
        c.box(0,3,16,1,light)
        c.box(0,6,16,1,shadow)
    else:
        c.box(15,1,1,7,shadow)
        if i==1:
            c.line(shadow,11,7,14,1)
        if i==2:
            c.box(14,0,2,10,shadow)


def export(emit):
    def sheet(key,size,pivot,states,paint,priority="P0",**extras):
        emit("ui/"+key,size,pivot,[0]*len(states),paint,states=list(states),
             state="static",loop=False,wired=True,priority=priority,**extras)
    sheet("instrument_bezels",(16,16),(0,0),"vitals wave score boss hint".split(),bezel,inset=5)
    sheet("meter_strips",(16,10),(0,0),"hp dash boss enemy".split(),meter)
    sheet("hud_symbols",(12,12),(6,6),SYMBOLS,glyphs(SYMBOLS))
    sheet("status_chips",(12,12),(6,6),CHIPS,glyphs(CHIPS),"P1",preview_only=["combo_3"])
    sheet("map_pins",(12,12),(6,6),PINS,glyphs(PINS),"P1")
