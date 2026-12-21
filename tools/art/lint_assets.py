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
    "enemies/fork_scout_move": (40,40,6,4,20,36),
    "enemies/fork_scout_attack": (40,40,4,4,20,36),
    "enemies/fork_scout_hurt": (40,40,2,4,20,36),
    "enemies/fork_scout_death": (40,40,6,4,20,36),
    "enemies/elite_badge": (16,16,4,1,8,8),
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


PAINTED = ["front_right","front_left","rear_right","rear_left"]
for name in ("archive_shaft","furnace_well","coolant_well"):
    EXPECTED["sky/"+name]=(640,400,1,1,0,0)
for name in ("gantry","cables"):
    EXPECTED["sky/"+name]=(320,200,1,1,0,0)
EXPECTED["sky/vignette"]=(160,100,1,1,0,0)
WEAPONS = ("clamp","piston","overload")
for weapon,n in zip(WEAPONS,(5,5,6)):
    for stage,count in (("wind",8),("active",n),("recover",5)):
        EXPECTED[f"boss/{weapon}_{stage}"]=(96,96,count,4,48,80)
for name,n in dict(architect_idle=6,architect_move=8,architect_hurt=3,architect_death=16,
                   core_plates=3,core_open_2=8,core_open_3=8).items():
    EXPECTED["boss/"+name]=(96,96,n,4,48,80)
TRAP_TIMING = {"inactive":420,"warning":225,"active":105}
for machine in ("spike_cassette","steam_vent","pressure_plate","electric_panel","laser_pair"):
    for phase in TRAP_TIMING:
        EXPECTED[f"traps/{machine}_{phase}"] = (48,48,4,1,24,36)
for name,n in dict(idle=4,move=4,windup=5,attack=4,hurt=2,death=6,heal=5).items():
    EXPECTED["enemies/relay_"+name]=(48,48,n,4,24,40)
for name,n in dict(idle=4,move=8,windup=3,attack=4,hurt=2,death=6,escape=5).items():
    EXPECTED["enemies/dispatch_unit_"+name]=(48,48,n,4,24,40)
for name,n in dict(idle=4,move=6,windup=5,attack=4,hurt=2,death=7).items():
    EXPECTED["enemies/rail_plow_"+name]=(56,48,n,4,28,40)
for name,n in dict(idle=4,move=6,windup=6,attack=5,hurt=2,death=6).items():
    EXPECTED["enemies/core_drill_"+name]=(48,48,n,4,24,40)
for name,n in dict(idle=4,move=4,windup=4,attack=3,hurt=2,death=5,split=4).items():
    EXPECTED["enemies/indexer_"+name]=(40,40,n,4,20,36)
for name,n in dict(idle=4,move=4,windup=4,attack=5,hurt=2,death=6).items():
    EXPECTED["enemies/phase_skid_"+name]=(48,48,n,4,24,40)
for name,n in dict(idle=4,move=6,windup=5,attack=5,hurt=3,death=7,block=3).items():
    EXPECTED["enemies/gate_guard_"+name]=(56,56,n,4,28,48)

for name,n in dict(idle=4,move=6,windup=5,attack=3,hurt=2,death=6).items():
    EXPECTED["enemies/optic_sentry_"+name]=(48,48,n,4,24,40)
for name,n in {"idle":8,"lock":5,"fire":3,"hurt":2,"break":6,"ruin":1}.items():
    EXPECTED["enemies/mortar_column_"+name]=(48,72,n,1,24,60)

for name,n in dict(idle=4,move=6,windup=6,attack=5,hurt=2,death=8).items():
    EXPECTED["enemies/stack_press_"+name]=(56,56,n,4,28,48)

for name,n in dict(dash=4,cut_1=6,cut_2=6,finisher=10,dash_strike=6,hurt=3,
                   death=9,spawn=8,revive=6).items():
    EXPECTED["player/service_unit_"+name]=(48,48,n,4,24,40)
EXPECTED.update({
    "player/halo":(32,16,4,1,16,8),
    "weapons/forearm":(16,12,2,2,3,6),
    "weapons/energized":(56,56,2,8,28,28),
    "weapons/cut_2":(96,96,5,16,48,48),
    "weapons/finish":(128,128,5,16,64,64),
    "weapons/dash":(128,128,4,16,64,64),
    "weapons/spark":(24,24,5,16,12,12),
    "weapons/flash":(24,24,3,16,12,12),
    "weapons/guard":(24,24,4,16,12,12),
})


P2 = {"world/shutter":(48,72,8,2,24,60)}
for name in ("repair_kit","charge_cell","access_key"):
    P2["loot/"+name] = (16,16,4,1,8,8)
for name in ("resonance","laminate","slipstream","magnet","health","speed","dash"):
    P2["icons/"+name] = (16,16,1,1,8,8)
EXPECTED.update(P2)
ENVIRONMENT = {
    "electrical_arc":(24,24,4,12,12,45), "oil_dust":(16,16,5,8,8,50),
    "hot_sparks":(12,12,4,6,6,60), "steam":(32,48,6,16,44,70),
    "pickup_glint":(16,16,5,8,8,45), "repair_cross":(24,24,5,12,12,50),
    "ambient_motes":(8,8,3,4,4,0), "phase_shock":(128,64,8,64,32,75),
    "arrival":(48,48,6,24,36,70),
}
for name,(w,h,n,x,y,ms) in ENVIRONMENT.items():
    EXPECTED["fx/"+name]=(w,h,n,1,x,y)
EXPECTED.update({
    "fx/warning_patterns":(8,8,4,1,0,0),
    "fx/sentry_beam":(16,8,4,1,0,4),
    "fx/mortar_impact":(48,48,6,1,24,24),
    "fx/shutdown_small":(64,64,6,1,32,32),
    "fx/shutdown_core":(64,64,10,1,32,32),
    "fx/dash_wake":(48,24,4,1,24,12),
})
EXPECTED.update({"ui/title_logo":(216,40,1,1,108,20),"ui/menu_plates":(320,168,6,1,160,84)})
HUD = {
    "ui/card": (24,24,0,"idle hover locked sold denied"),
    "ui/rarity_trim": (24,24,0,"common rare legendary"),
    "ui/commands": (16,16,8,"reroll continue play retry restart resume menu quit pause map sound shake effects"),
    "ui/input_caps": (16,16,8,"group mouse_l mouse_r blank"),
    "ui/instrument_bezels": (16,16,0,"vitals wave score boss hint"),
    "ui/meter_strips": (16,10,0,"hp dash boss enemy"),
    "ui/hud_symbols": (12,12,6,"hp dash coin threat wave score streak boss remaining"),
    "ui/status_chips": (12,12,6,"boost revival shield combo_1 combo_2 combo_3 flawless"),
    "ui/map_pins": (12,12,6,"unknown explored player boss"),
}
for key,(w,h,pivot,names) in HUD.items():
    EXPECTED[key] = (w,h,len(names.split()),1,pivot,pivot)
SHOP = ("reach sweep fang crush cull refrain heart guard phoenix stride lunge reflex "
        "afterimage rhythm tempo mend toll repair overclock").split()
for name in SHOP:
    EXPECTED["icons/"+name] = (16,16,1,1,8,8)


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
    stamps = {}
    count = 0
    allowed = {p[:3] for p in P}
    for key,(w,h,n,m,x,y) in EXPECTED.items():
        a = entries[key]
        require(a["path"]==key+".png" and a["cell"]==[w,h],key+" path/cell")
        require(a["pivot"]==[x,y] and 0<=x<w and 0<=y<h,key+" pivot")
        require(a["frames"]==n and len(a["rows"])==m,key+" layout")
        if key.removeprefix("fx/") in ENVIRONMENT:
            duration = ENVIRONMENT[key[3:]][-1]
            require(a["durations_ms"]==[duration]*n and a["priority"]=="P1" and a["wired"]
                    and not a["loop"] and a["rows"]==["fixed"] and "double" in a
                    and a["state"]==("effect" if duration else "static"),key+" environment metadata")
            if not duration:
                require(a["states"]==["dust","cinder","droplet"],key+" biome order")
        elif key.startswith("fx/"):
            require(a["state"]=="effect" and a["wired"] and all(t>0 for t in a["durations_ms"]),key+" FX timing")
        if key in HUD:
            priority = "P0" if key in ("ui/instrument_bezels","ui/meter_strips","ui/hud_symbols","ui/card") else "P1"
            require(a["states"]==HUD[key][3].split() and a["state"]=="static"
                    and a["rows"]==["fixed"] and a["durations_ms"]==[0]*n
                    and a["wired"] is True and a["priority"]==priority and not a["loop"]
                    and a["sockets"]==[[{}]*n] and not a["hit_markers"],key+" instrument metadata")
            require(a.get("preview_only",[])==(["combo_3"] if key=="ui/status_chips" else []),
                    key+" reserved chips")
            if w==24:
                require(a["inset"]==(10 if key=="ui/card" else 11),key+" corner size")
            if key=="ui/instrument_bezels":
                require(a["inset"]==5,key+" cap size")
        if key.startswith("sky/"):
            require(a["state"]=="static" and a["rows"]==["fixed"] and
                    a["durations_ms"]==[0] and a["hit_markers"]==[],key+" static")
            require(a["wired"] is True and a["priority"]==("P0" if key=="sky/archive_shaft" else "P1"),key+" wiring")
            require(a["loop"]==(w==320),key+" tile loop")
            if w==320:
                require(a["parallax_divisor"]==(16 if key=="sky/gantry" else 8),key+" depth")
        if key in P2:
            require(a.get("wired") is False and a.get("priority")=="P2",key+" wiring")
            if key=="world/shutter":
                require(a["rows"]==["col","row"] and a["states"]==["closed"]+["opening"]*6+["open"],key+" states")
                require(all(t>0 for t in a["durations_ms"][1:-1]) and
                        a["durations_ms"][::7]==[0,0],key+" holds")
            else:
                state = "icon" if n==1 else "blink" if key.endswith("key") else "pulse"
                require(a["state"]==state and (n==1 or a["loop"]),key+" state")
        painted = key.startswith("enemies/gate_guard_")
        if painted:
            require(a["rows"]==PAINTED,key+" painted directions")
        elif m in (4,8,16):
            require(a["rows"]==(VIEWS if m==4 else ANGLES[::16//m]),key+" direction order")
        timed = m==4 or key in ("player/halo","loot/salvage_coin") or key.startswith("weapons/") and n>1
        timed = timed or key in P2 and n==4
        if key.startswith("boss/"):
            state = key.split("_",1)[1]
            timed = state!="plates"
            require(a["state"]==state and a["loop"]==(state in ("idle","move")),key+" state")
            require(a["wired"] is True and a["priority"]=="P0" and "double" in a,key+" wiring")
            require(a["hit_markers"]==([0] if state=="active" else []),key+" impact")
            clock = dict(hurt=150,death=3300,plates=0,open_2=600,open_3=600,
                         wind=1050,active=250,recover=1000).get(state)
            if state in ("wind","active","recover"):
                require(a["phase"]==WEAPONS.index(key[5:].split("_")[0])+1,key+" phase")
            if clock is not None:
                require(sum(a["durations_ms"])==clock,key+" clock")
        trap = key.startswith("traps/")
        if trap:
            timed = True
            phase = key.rsplit("_",1)[1]
            require(a["state"]==phase and a["rows"]==["fixed"] and not a["loop"],key+" state")
            require(a["wired"] is True and a["priority"]=="P0" and "double" in a,key+" wiring")
            require(a["durations_ms"]==[TRAP_TIMING[phase]]*4,key+" cycle")
            require(a["hit_markers"]==([0,1,2,3] if phase=="active" else []),key+" damage")
        plow = key.startswith("enemies/rail_plow_")
        drill = key.startswith("enemies/core_drill_")
        relay = key.startswith("enemies/relay_")
        courier = key.startswith("enemies/dispatch_unit_")
        if relay or courier or plow or drill or painted or key.startswith(("enemies/fork_scout_", "enemies/stack_press_", "enemies/optic_sentry_",
                           "enemies/mortar_column_", "enemies/indexer_", "enemies/phase_skid_")) or key=="enemies/elite_badge":
            timed = n>1
            state = "pulse" if key=="enemies/elite_badge" else key.split("_")[-1]
            priority = "P1" if relay or courier or plow or drill or key.startswith("enemies/phase_skid_") else "P0"
            require(a.get("wired") is True and a.get("priority")==priority and "double" in a,key+" wiring")
            require(a["state"]==state and a["loop"]==(state in ("idle","move","pulse")),key+" state")
            markers = [0] if not courier and state in ("attack","fire","split") else []
            if plow and state=="attack":
                markers = [0,1,2,3]
            require(a["hit_markers"]==markers,key+" impact")
            clocks = dict(windup=320,attack=120,hurt=150,death=400)
            if relay:
                clocks.update(windup=600,attack=200,heal=250)
            if courier:
                clocks.update(windup=380,attack=280,escape=400)
            if painted:
                clocks.update(windup=880,attack=320,block=250)
            if plow:
                clocks.update(windup=880,attack=430)
            if drill:
                clocks.update(windup=1250,attack=320)
                if state=="windup":
                    require(sum(a["durations_ms"][:4])==780,key+" underground travel")
            if key.startswith("enemies/indexer_"):
                clocks.update(windup=650,attack=270,death=600,split=270)
            if key.startswith("enemies/phase_skid_"):
                clocks.update(windup=480,attack=160)
            if key.startswith("enemies/stack_press_"):
                clocks.update(windup=800,attack=200)
            if key.startswith("enemies/optic_sentry_"):
                clocks.update(windup=850,attack=180)
            if key.startswith("enemies/mortar_column_"):
                clocks = {"idle":1280,"lock":1000,"fire":200,"hurt":150,"break":400,"ruin":0}
                require(a["rows"]==["fixed"],key+" view")
                if state=="idle":
                    require(a["durations_ms"]==[160]*8,key+" idle cadence")
            if state in clocks:
                require(sum(a["durations_ms"])==clocks[state],key+" clock")
        require(a["palette_version"]==1 and a["mirror_allowed"]==((m==4 and not painted) or key=="weapons/forearm"),key+" metadata")
        require(all(0<=idx<n for idx in a["hit_markers"]),key+" markers")
        require(len(a["durations_ms"])==n and all(isinstance(t,int) and t>=int(timed)
                for t in a["durations_ms"]),key+" duration")
        require(len(a["sockets"])==m,key+" socket rows")
        with Image.open(OUT/a["path"]) as im:
            require(im.mode=="RGBA" and im.size==(w*n,h*m),key+" sheet size/mode")
            if key.startswith("icons/"):
                if key not in P2:
                    require(a["wired"] is True and a["priority"]=="P0" and a["rows"]==["fixed"]
                            and a["state"]=="icon" and a["loop"] is False
                            and a["durations_ms"]==[0] and a["sockets"]==[[{}]]
                            and not a["hit_markers"],key+" static shop metadata")
                panel = Image.new("RGB",(16,16),P[1][:3])
                panel.paste(im,mask=im.getchannel("A"))
                gray = panel.convert("L").tobytes()
                require(sum(v>=144 for v in gray)>=8,key+" faint stamp")
                for other, values in stamps.items():
                    require(sum(abs(u-v)>=60 for u,v in zip(gray,values))>=16,
                            key+" too close in grayscale to "+other)
                stamps[key] = gray
            if key.startswith("sky/"):
                require(im.getchannel("A").getextrema()==((255,255) if w==640 else (0,255)),key+" coverage")
                if w==320:
                    require(im.crop((0,0,1,h)).tobytes()==im.crop((w-1,0,w,h)).tobytes(),key+" horizontal seam")
                    require(im.crop((0,0,w,1)).tobytes()==im.crop((0,h-1,w,h)).tobytes(),key+" vertical seam")
                if w==160:
                    require(a["corner"]==[80,50] and not im.getpixel((80,50))[3],key+" center")
                    require(all(im.getpixel((x,y))[3] for x in (0,159) for y in (0,99)),key+" corners")
            if "double" in a:
                with Image.open(OUT/a["double"]) as large:
                    expected = im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST)
                    require(large.size==expected.size and large.tobytes()==expected.tobytes(),key+" 2x")
            for _,color in im.getcolors(im.width*im.height):
                require(color[3] in (0,255),key+" partial alpha")
                require(color[:3] in allowed,key+" invalid color "+str(color))
            for j,row in enumerate(a["sockets"]):
                seen = {}
                require(len(row)==n,key+" socket columns")
                for i,points in enumerate(row):
                    require(all(0<=u<w and 0<=v<h for u,v in points.values()),key+" socket bounds")
                    crop = im.crop((i*w,j*h,(i+1)*w,(j+1)*h))
                    if key in HUD:
                        require(crop.tobytes() not in seen,key+" duplicate instrument")
                        seen[crop.tobytes()] = i
                        if w==24:
                            b = a["inset"]
                            for t in range(b+1,w-b):
                                require(all(crop.getpixel((t,q))==crop.getpixel((b,q)) and
                                            crop.getpixel((q,t))==crop.getpixel((q,b))
                                            for q in range(w)),key+" repeat seam")
                            if key=="ui/rarity_trim":
                                require(sum(crop.getpixel((t,5))[3]>0 for t in range(w))==2*(i+1)
                                        and crop.getbbox()==(19-3*i,4,21,11),key+" tab count")
                        elif key=="ui/instrument_bezels":
                            for t in range(6,11):
                                require(all(crop.getpixel((t,q))==crop.getpixel((5,q)) and
                                            crop.getpixel((q,t))==crop.getpixel((q,5))
                                            for q in range(16)),key+" repeat seam")
                        elif key=="ui/meter_strips":
                            require(crop.getchannel("A").getextrema()==(255,255),key+" gaps")
                        else:
                            require(crop.convert("L").getextrema()[1]>=150,key+" low contrast")
                    if key.startswith("boss/"):
                        require("core" in points,key+" alignment")
                        if state in ("wind","active","recover"):
                            u,v = points["emitter"]
                            require((u-x)*(1 if j<2 else -1)>16,key+" emitter side")
                        if key.startswith("boss/core_"):
                            require(points["core"]==[48,48] and "port_a" in points and
                                    "port_b" in points,key+" ports")
                            lit = sum(crop.getpixel((u if j<2 else 96-u,40))==P[4]
                                      for u in (37,46,55))
                            require(lit==(i+1 if state=="plates" else int(state[-1])),key+" index banks")
                        else:
                            require(crop.getbbox()[3]==80,key+" tread height")
                    if trap:
                        counts = {color:count for count,color in crop.getcolors()}
                        if phase!="active":
                            require(P[15] not in counts and crop.getbbox()[1]>=24,key+" early activation")
                        if phase=="inactive":
                            require(P[7] not in counts,key+" premature alarm")
                        if phase=="warning":
                            # Inspect every frame, especially the first and dim beats.
                            require(counts.get(P[4],0)>=95 and counts.get(P[7],0)>=30,key+" warning")
                            gray = crop.convert("L")
                            require(sum(n for n,v in gray.getcolors() if v>=210)>=95 and
                                    sum(n for n,v in gray.getcolors() if v<75)>=80,key+" grayscale")
                            for v in (26,45):
                                require(crop.getpixel((23,v))==P[4],key+" frost border")
                            if "pressure_plate" in key:
                                require(crop.getpixel((23,35+i%2))==P[4],key+" buried cue")
                        if "electric_panel" in key:
                            require(all(crop.getpixel((u,34)) in (P[13],P[4],P[15])
                                        for u in range(20,26)),key+" bolt crossbar")
                    if relay and state=="heal":
                        u,v = points["antenna"]
                        require(crop.getpixel((u,v))==P[15] and crop.getpixel((u,v-3))==P[21],key+" repair cross")
                    if relay and state=="idle":
                        require(crop.getbbox()[3]<=y-4,key+" hover")
                    if courier and state!="death" and (state!="escape" or i<4):
                        require(any(color==P[19] for _,color in crop.getcolors()),key+" case highlight")
                    if courier and state=="escape":
                        bottom = crop.getbbox()[3]
                        require(not i or bottom<prev_boot,key+" lift")
                        prev_boot = bottom
                    if plow or drill:
                        l,t,right,bottom = crop.getbbox()
                        if state in ("idle","move"):
                            require((right-l>=48 and bottom-t<=28) if plow else
                                    (right-l<=28 and bottom-t>=32),key+" silhouette")
                        height = points["brake" if plow else "tip"][1]
                        if state=="windup" and i:
                            require(height>previous_y,key+" brake/sink")
                        if drill and state=="attack" and 0<i<=2:
                            require(height<previous_y,key+" resurface")
                        previous_y = height
                    if key.startswith("enemies/indexer_") and state!="death":
                        u,v = points["hub"]
                        require(crop.getpixel((u,v))[3] and crop.getbbox()[2]-crop.getbbox()[0]>=36,key+" rotor")
                    if key in ("enemies/indexer_idle","enemies/phase_skid_idle"):
                        l,t,right,bottom = crop.getbbox()
                        if key.endswith("indexer_idle"):
                            require(bottom<=y-4 and bottom-t>=24,key+" hover clearance")
                        else:
                            require(bottom==y and right-l>=39 and bottom-t<=24,key+" low runners")
                    if key.startswith("enemies/optic_sentry_"):
                        reach = abs(points["lens"][0]-x)
                        if key.endswith("windup") and i:
                            require(reach>last_reach,key+" telescope")
                        last_reach = reach
                    if key.startswith("enemies/mortar_column_") and not key.endswith("ruin"):
                        height = points["bore"][1]
                        if key.endswith("lock") and i:
                            require(height<last_height,key+" barrel lift")
                        last_height = height
                    if key.startswith("enemies/stack_press_"):
                        bounds = crop.getbbox()
                        require("press" in points and bounds and bounds[2]-bounds[0]>=45,key+" mass")
                        if key.endswith("windup") and i:
                            require(bounds[1]<previous_top,key+" lift")
                        if key.endswith("death") and i:
                            require(bounds[1]>previous_top,key+" collapse")
                        previous_top = bounds[1]
                    if timed or key=="world/shutter" or key.startswith("fx/"):
                        raw = crop.tobytes()
                        require(raw not in seen,f"{key} row {j} duplicate {i} and {seen.get(raw)}")
                        seen[raw] = i
                    if key=="world/bulkhead":
                        for u,v in ((0,23),(47,24)):
                            for k in range(1,40):
                                a1 = crop.getpixel((u,12+k))
                                require(a1[3] and a1==crop.getpixel((v,23+k)),f"wall seam {i}/{u}/{k}")
                    if key=="weapons/forearm" and j:
                        require(points["joint"]==[16-a["sockets"][0][i]["joint"][0],6],"arm mirror")
                    if painted:
                        u,v = points["shield"]
                        require((u-x)*(1 if j in (0,2) else -1)>0,key+" shield side")
                        if j%2:
                            opposite = im.crop((i*w+1,(j-1)*h,(i+1)*w,j*h))
                            reflected = opposite.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                            require(crop.crop((1,0,w,h)).tobytes()!=reflected.tobytes(),key+" reflected art")
                    elif m==4 and j>=2:
                        right = im.crop((i*w,(j-2)*h,(i+1)*w,(j-1)*h))
                        def feet(pic):
                            bottom = pic.getbbox()[3]-1
                            return {u-x for u in range(w) if pic.getpixel((u,bottom))[3]}
                        require(feet(crop)=={-u for u in feet(right)},key+" foot column")
                        for k,(u,v) in points.items():
                            require(a["sockets"][j-2][i][k]==[2*x-u,v],key+" mirror socket")
                    require(bool(crop.getbbox()) or (key=="ui/font" and i==j==0),key+" empty cell")
        count += n*m
    print(f"PASS {len(entries)} native + {len(doubles)} double sheets, {count} cells | 24-color whitelist | alpha 0/255 | manifest, sizes, pivots, mirrored feet, sockets, timing, unique animation frames, wall seams OK")


if __name__=="__main__":
    main()
