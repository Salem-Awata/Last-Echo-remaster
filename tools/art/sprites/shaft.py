"""Screen-space Archive scenery. Indexed shaft masonry and two wrapping films."""
from .interceptors import layer

BASES = ("archive_shaft","furnace_well","coolant_well")
LOOPS = {"gantry":16,"cables":8}

# Far conveyor housings, punched spines and narrow window slots.
CLIP = """
..mmmmmmmmmmmmmmss..
.msssssssssssssssbb.
mssbbbbbbbbbbbbbbbsb
ssbmmmmmmssmmmmssbsb
ssbssssssbbssssbbbsb
sbbbbbbbbbbbbbbbbbbb
.sssssbbbbbbbbbbbbb.
"""
LIGHT = """
.sssssssssssssssssssssssssssb.
sbbbbbbbbbbbbbbbbbbbbbbbbbbbbk
sbllllllbbllllllbbllllllllllbk
.bbbbbbbbbbbbbbbbbbbbbbbbbbbbk
"""
GRATE = """
..ssssssssssssssssssssssssssbb..
.ssbbbbbbbbbbbbbbbbbbbbbbbbbbbb.
ssbuuubutttbutttbutttbutttbuttbk
sbbuuubuuubuuubuuubuuubuuubuuubk
sbbooubuoobuoobuoobuoobuoobuoobk
sbbuuubuuubuuubuuubuuubuuubuuubk
sbbtttbtttbtttbtttbtttbtttbtttbk
.bbbbbbbbbbbbbbbbbbbbbbbbbbbbbk.
"""
COUPLER = """
...sssssssssssb...
..sbbbbbbbbbbbbk..
.sbbssssssssssbbk.
sbbssbbbbbbbbbsbbk
sbbbbppppppppbbbbk
.bbbbbbbbbbbbbbbk.
..sbbbbbbbbbbbbk..
...bbbbbbbbbbbk...
"""


def rib(c,x,y,width,base,edge,recess):
    """Receding twin flanges on a vertical shaft tile."""
    c.box(x,y,width,400-y,recess)
    c.box(x+2,y,width-6,400-y,base)
    c.box(x+2,y,3,400-y,edge)
    c.box(x+9,y,width-16,400-y,recess)
    c.box(x+10,y,width-17,400-y,base)
    for v in range(y+32,400,84):
        c.box(x-2,v,width+4,10,recess)
        c.box(x-2,v,width+4,2,edge)
        c.box(x+2,v+2,width-6,5,base)


def girth(c,y,base,edge,recess):
    # Upper lip of an octagonal register, descending on both sides.
    for x in range(640):
        v = y+abs(x-320)//2
        c.box(x,v,1,25,recess)
        c.box(x,v,1,3,edge)
        c.box(x,v+3,1,7,base)
        c.box(x,v+14,1,2,base)
        c.box(x,v+21,1,2,base)


def vault(name,palette):
    def paint(c,i,row):
        put = layer(c,palette,False)
        # Steel, oxide and violet each use different depth planes.
        hot = name=="furnace_well"
        wet = name=="coolant_well"
        c.box(0,0,640,400,22 if wet else 1)
        for x in (8,112,214,318,420,522,624):
            c.box(x,0,48,400,8)
            c.box(x+4,0,18,400,1)
            c.box(x+28,0,2,400,9)
        for y in (-64,144):
            girth(c,y,9,2,8)
        for x,y,w in ((-24,-36,84),(82,-54,51),(188,-30,37),(405,-17,37),
                      (505,-70,51),(586,-28,84)):
            rib(c,x,y,w,9,2,8)
            for v in range((y+10)%84,394,84):
                put(CLIP,max(6,x+10),v,{"m":"s"})
        # Sector-specific bays occupy the far sides. Leave the play plane quiet.
        if hot:
            for x,y in ((26,52),(536,71),(110,297),(461,301)):
                c.box(x,y,78,79,8)
                c.box(x+4,y+3,70,69,16)
                for j in range(4):
                    for dx in (7,40):
                        put(GRATE,x+dx,y+8+15*j,{"o":"u"} if j!=2 else {})
                c.box(x+2,y+71,74,3,17)
            for x in (103,493,576,600):
                rib(c,x,-16,22,16,17,8)
        elif wet:
            # Cut-off conduit banks disappearing into the reservoir.
            for x in (28,60,136,475,555,588):
                rib(c,x,-42,24,22,2,8)
                for v in (64,144,264):
                    put(COUPLER,x+3,v)
            for x,y,w in ((0,315,222),(222,315,196),(418,315,222)):
                c.box(x,y,w,96,22)
                c.box(x,y,w,3,2)
                for dx,dy,n in ((5,9,60),(34,22,42),(14,39,33),(55,68,31),(96,51,43),
                                (126,18,29),(148,13,51),(155,40,26),(185,55,18)):
                    c.box(x+dx,y+dy,n,2,9)
                    c.box(x+dx+6,y+dy-2,n//2,2,2)
                for dx,dy in ((52,12),(140,22),(146,29),(61,48)):
                    c.box(x+dx,y+dy,13,2,23)
        else:
            for x,y in ((17,51),(143,12),(453,44),(566,84),(83,301),(500,312)):
                c.box(x,y,52,76,8)
                c.box(x+3,y,46,71,9)
                for j in range(4):
                    c.box(x+6,y+6+j*15,40,12,1)
                    c.box(x+7,y+6+j*15,38,2,2)
                    c.box(x+22,y+10+j*15,8,2,9)
                put(LIGHT,x+10,y+65,{"l":"m","m":"s"})
        # Broad retaining beams, with no small marks in the center.
        for x in (0,608):
            rib(c,x,-58,32,1,9,8)
        for y in (22,246):
            girth(c,y,1,9,8)
    return paint


def gantry(c,i,row):
    # One continuous span across the horizontal boundary, including the rail.
    for y,h,color in ((63,2,9),(72,2,8),(80,2,2),(82,5,1),(87,4,8),(104,3,8)):
        c.box(0,y,320,h,color)
    for x in range(8,320,40):
        c.box(x,63,3,17,8)
        c.box(x,63,1,16,9)
    for x in range(0,320,40):
        for u in range(40):
            c.box(x+u,90+min(u,39-u)*3//4,1,4,8)
    for x in (38,254):
        c.box(x,74,18,43,8)
        c.box(x+2,74,12,37,1)
        c.box(x+3,78,2,29,9)
        c.box(x+2,101,12,3,9)


def cables(c,i,row):
    # Paired catenaries share level tangents at the tile boundaries.
    for y,sag,width,color in ((24,68,3,8),(35,61,2,8),(148,25,2,1)):
        for x in range(320):
            d = min(x,319-x)
            c.box(x,y+sag*d*d//(159*159),1,width,color)
    for x in (151,164):
        c.box(x,0,4,200,8)
        c.box(x,0,1,200,9)
    for y in (46,90,142):
        c.box(148,y,23,9,8)
        c.box(149,y,21,2,9)
        c.box(152,y+4,14,2,1)


def vignette(c,i,row):
    # Fixed corner baffles. Opaque pixel steps, no multiply blend or screen noise.
    for y in range(100):
        depth = min(y,99-y)
        for extent,color in ((80,1),(54,8),(25,0)):
            w = extent-depth*2
            if w>0:
                c.box(0,y,w,1,color)
                c.box(160-w,y,w,1,color)
