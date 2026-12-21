"""Seeded SDL captures and review boards for the art gate."""
import math
import os
import random
from unittest.mock import patch

from PIL import Image, ImageChops
from engine_shots import game, pg, pixels, PALETTE
import preview
import scenes

DT = 1 / 60


def check(ok, message):
    if not ok:
        raise ValueError(message)


def initialize(steel):
    os.environ["LAST_ECHO_ART"] = "steel" if steel else "off"
    game.text_image.cache_clear()
    game.init_display(42)
    check(bool(game.steel) == steel, "Unexpected renderer")


def render(scene, clean=False, overlay=None):
    random.seed(scene.seed)
    g = game.Game(scene.seed, scene.wave)
    p = g.player
    theta = math.radians(scene.angle)
    aim = p.x + 4 * math.cos(theta), p.y + 4 * math.sin(theta)
    for i in range(scene.ticks):
        g.update(DT, (0, 0), scene.attack and i == 0, aim, scene.dash and i == 0)
    cam = game.play_camera()
    if game.steel:
        cam.set_zoom(1)
    cam.center_on(p.x, p.y)
    if scene.setup:
        scene.setup(game, g, cam)
    if game.steel:
        check(cam.zoom == 1, "Review scenes require zoom 1")
    cam.x, cam.y = round(cam.x), round(cam.y)
    x, y = cam.world_to_screen(*aim)
    cursor = round(x), round(y + cam.zoomed_half_height - 14 * cam.zoom)
    rm = game.RenderMap(g.generator, scene.seed)
    if scene.overview:
        cam.enter_overview(g.grid.width,g.grid.height,rm.content_cells)
        cam.x,cam.y = round(cam.x/cam.zoom),round(cam.y/cam.zoom)
        cam.set_zoom(1)
    if scene.prime:
        scene.prime(g, rm.enemy_animations)
    if clean:
        rm.floor_marks.clear()
    game.text_image.cache_clear()
    # Legacy tower animation reads SDL uptime even when simulation time is fixed.
    cursor = scene.cursor or cursor
    with (patch.object(game, "pointer", return_value=cursor),
          patch.object(pg.mouse,"get_pos",return_value=tuple(2*v for v in cursor)),
          patch.object(pg.mouse,"get_pressed",return_value=(False,False,False)),
          patch.object(pg.time, "get_ticks", return_value=1000)):
        game.draw_playfield(g, rm, cam, DT, scene.menu, scene.overview, not clean, False, 1.0)
        if scene.menu:
            if scene.menu=="loading":
                game.background.draw(game.screen,biome="cold")
                game.draw_loading(scene.wave)
            else:
                game.draw_menu(scene.menu,g)
            if scene.menu=="pause":
                game.draw_steel_options(.6,True,True)
        if game.steel and scene.menu!="loading" and (scene.menu or g.state!="playing"):
            game.steel.cursor(game.screen,cursor,"pointer")
    if overlay is not None:
        boss = next(e for e in g.enemies if e.kind=="architect")
        key,index,_,_ = game.steel.enemy_frame(rm.enemy_animations.pose_for(boss),boss)
        check(scene.name.removesuffix("_rear")==f"{key.split('/')[-1]}_{index+1}",scene.name+" exposure mismatch")
        # Diagnostic copy only. Never extend the live danger cue into recovery.
        layer = game.screen.copy()
        game.warning(layer,game.enemy_warning_points(boss,cam),0)
        diagnostic = pixels(layer)
        diagnostic.save(overlay/(scene.name+"_outline.png"))
        diagnostic.convert("L").save(overlay/(scene.name+"_outline_gray.png"))
    return pixels(game.screen)


def flag_off(out, references):
    initialize(False)
    errors = []
    for scene in scenes.REFERENCE:
        actual = render(scene)
        name = scene.name + ".png"
        actual.save(out / ("off_" + name))
        with Image.open(references / name) as ref:
            if ref.size != actual.size or ref.mode != actual.mode or ref.tobytes() != actual.tobytes():
                errors.append(name)
    check(not errors, f"Flag-off mismatch {errors}")
    return f"{len(scenes.REFERENCE)} exact RGB matches at default camera zoom"


def presented(native):
    game.present()
    shown = pixels(game.window)
    check(native.size == (640, 400) and shown.size == (1280, 800), "Wrong display grid")
    check(shown.tobytes() == preview.scale(native, 2).tobytes(), "Mixed or blurred 2x blocks")


def screenshots(out, task, keys):
    initialize(True)
    art = game.steel
    seen = set()
    motes = set()
    original = art.blit
    pattern = art.patterned_shape

    def trace_pattern(dst,key,points,progress,outline=None):
        seen.add(key)
        return pattern(dst,key,points,progress,outline)
    instruments = set()
    cards = set()
    card = art.card

    def trace_card(dst,rect,state,rarity=None):
        cards.add(("ui/card",state))
        if rarity:
            cards.add(("ui/rarity_trim",rarity))
        return card(dst,rect,state,rarity)
    bezel, meter = art.bezel, art.meter

    def trace_bezel(dst,rect,name):
        instruments.add(("ui/instrument_bezels",name))
        return bezel(dst,rect,name)

    def trace_meter(dst,name,rect,ratio):
        instruments.add(("ui/meter_strips",name))
        return meter(dst,name,rect,ratio)

    def trace(dst, key, pos, z=1, i=0, r=0, **options):
        check(z == 1, f"Wrong source scale for {key}")
        seen.add(key)
        if key=="fx/ambient_motes":
            motes.add(i)
        if key in ("ui/input_caps","ui/commands"):
            cards.add((key,art.entries[key]["states"][i]))
        if key in ("ui/hud_symbols","ui/map_pins","ui/status_chips"):
            instruments.add((key,art.entries[key]["states"][i]))
        return original(dst, key, pos, z, i, r, **options)

    def blank(*args, **kwargs):
        return pg.Surface((1, 1), pg.SRCALPHA)

    def without_rim(image):
        body = pg.Surface((image.get_width()+2, image.get_height()+2), pg.SRCALPHA)
        body.blit(image, (1, 1))
        return body

    counts = []
    for scene in task.scenes:
        with (patch.object(art, "blit", trace), patch.object(art,"meter",trace_meter),
              patch.object(art,"bezel",trace_bezel),patch.object(art,"card",trace_card),
              patch.object(art,"patterned_shape",trace_pattern)):
            native = render(scene,overlay=out if task is scenes.TASKS["T10"] else None)
        if task is scenes.TASKS["T12"]:
            # Compare opaque pixels at each actual card, including locked services.
            page = int(scene.name.split("_")[1])-1
            page_cards = scenes.CARDS[3*page:3*page+3]+["Repair","Overclock"]
            for i,(rect,name) in enumerate(zip(game.shop_buttons(),page_cards)):
                x = rect.centerx-8 if i<3 else rect.left+14
                y = rect.top+(10 if i<3 else 21)
                tile = preview.cell("icons/"+name.lower())
                crop = native.crop((x,y,x+16,y+16))
                expected = crop.copy()
                expected.paste(tile,(0,0),tile.getchannel("A"))
                check(expected.tobytes()==crop.tobytes(),name+" icon position or overlap")
        presented(native)
        native.save(out / (scene.name + ".png"))
        native.convert("L").save(out / (scene.name + "_gray.png"))
        # Remove atmosphere, translucent wear and legacy enemy rim shadows,
        # then remove steel draws. The saved frame retains all three.
        # Only unchanged legacy pixels can excuse off-palette samples in this pass.
        with patch("last_echo.enemy_visuals.rim", without_rim):
            clean = render(scene, True)
            with patch.object(art, "blit"), patch.object(art, "panel"), patch.object(art, "button"), \
                    patch.object(art,"meter"), patch.object(art,"bezel"), patch.object(art,"overview"), patch.object(art,"card"), patch.object(art,"patterned_shape"), \
                    patch.object(art.fonts[1], "render", blank), patch.object(art.fonts[2], "render", blank):
                # The opaque base is itself a Steel draw. Never compare with
                # the previous frame left in the framebuffer when it is muted.
                game.screen.fill(preview.P[0])
                legacy = render(scene, True)
        diff = ImageChops.difference(clean, legacy).getbbox()
        check(diff, f"{scene.name} contains no replacement pixels")
        def samples(pic):
            return pic.get_flattened_data() if hasattr(pic, "get_flattened_data") else pic.getdata()
        changed = sum(a != b and a not in PALETTE for a, b in zip(samples(clean), samples(legacy)))
        full = sum(n for n, rgb in native.getcolors(640 * 400) if rgb not in PALETTE)
        counts.append(f"{scene.name}: {changed} unexpected, {full} outside palette in full composite")
    if task is scenes.TASKS["T17"]:
        check(motes=={0,1,2},"Missing sector motes")
        check(set(keys)<=seen,f"Environment FX missing {set(keys)-seen}")
    if task is scenes.TASKS["T16"]:
        check(set(keys)<={k for k in seen},f"FX draw coverage {set(keys)-seen}")
    if task is scenes.TASKS["T14"]:
        expected = {(key,s) for key in keys for s in art.entries[key]["states"]}
        check(cards==expected,f"Card and command coverage {expected ^ cards}")
        seen.update(f"{key}/{state}" for key,state in cards)
    if task is scenes.TASKS["T13"]:
        expected = {(key,s) for key in keys for s in art.entries[key]["states"] if s!="combo_3"}
        check(instruments==expected,f"Instrument coverage {expected ^ instruments}")
        seen.update(f"{key}/{state}" for key,state in instruments)
    (out / "pixels.txt").write_text("\n".join(counts) + "\nDirect steel blits\n" +
                                    "\n".join(sorted(seen)) + "\n", encoding="utf8")
    check(all(": 0 unexpected," in line for line in counts), "Unexpected colors, see pixels.txt")
    check(seen, "No steel blits observed")
    if task is scenes.TASKS["T12"]:
        check(set(keys) == {k for k in seen if k.startswith("icons/")}, "Shop draw coverage")
    for key in keys:
        a = art.entries[key]
        for r in range(len(a["rows"])):
            for i in range(a["frames"]):
                cell = art.cells[key, 1, r, i]
                check(pg.image.tobytes(cell, "RGBA") == preview.cell(key, i, r).tobytes(),
                      f"Loader differs from PNG for {key} {r}/{i}")
    return (f"{len(counts)} RGB + grayscale pairs, exact 2x, 0 unexpected steel pixels. "
            "Legacy colors remain in composites. See [pixel counts](pixels.txt).")


def machine_lineups(out,labels):
    """Compare machines at a shared foot line."""
    for label in labels:
        clips = ["idle","move","windup","attack","hurt","death"]
        if label=="indexer":
            clips.append("split")
        if label in ("relay","dispatch_unit"):
            clips.append("heal" if label=="relay" else "escape")
        board = Image.new("RGBA",(63*len(clips)+2,150),preview.P[9])
        for j in range(2):
            preview.text(board,6,6+j*75,("FRONT","REAR")[j],5)
            for i,clip in enumerate(clips):
                key = "enemies/"+label+"_"+clip
                entry = preview.INFO[key]
                u,v = entry["pivot"]
                frame = {"windup":entry["frames"]-1,"move":1,"death":entry["frames"]-1,
                         "split":2,"heal":2,"escape":2}.get(clip,0)
                if label=="core_drill" and clip in ("windup","attack"):
                    frame = 2
                x,y = 32+i*63,57+j*75
                board.alpha_composite(preview.cell(key,frame,j),(x-u,y-v))
                preview.text(board,x-3*len(clip),y+5,clip.upper())
        large = preview.scale(board.convert("RGB"),3)
        large.save(out/(label+"_lineup.png"))
        large.convert("L").save(out/(label+"_lineup_gray.png"))


def excavation_boards(out):
    machine_lineups(out,("rail_plow","core_drill"))
    for label,names in (
        ("burrow",("sink_1","sink_3","sink_5","sink_6","resurface_1","resurface_2","resurface_3","resurface_5")),
        ("rush",("brake_1","rush_lane","brake_4","brake_locked","rush_1","rush_2","rush_3","rush_4")),
    ):
        board = Image.new("RGBA",(4*180,2*138),preview.P[9])
        for i,name in enumerate(names):
            x,y = i%4*180,i//4*138
            with Image.open(out/(name+".png")) as shot:
                board.paste(shot.crop((231,127,409,245)),(x,y))
            preview.text(board,x+5,y+123,name.upper())
        large = preview.scale(board.convert("RGB"),2)
        large.save(out/(label+"_sequence.png"))
        large.convert("L").save(out/(label+"_sequence_gray.png"))


def flight_boards(out):
    machine_lineups(out,("indexer","phase_skid"))
    strip = Image.new("RGBA",(6*92,90),preview.P[9])
    for i,title in enumerate(("LOCK","SPLIT 1","SPLIT 2","SPLIT 3","SPLIT 4","RECOVERY")):
        with Image.open(out/f"split_{i}.png") as shot:
            strip.paste(shot.crop((286,164,376,236)),(92*i,0))
        preview.text(strip,92*i+6,76,title)
    large = preview.scale(strip.convert("RGB"),3)
    large.save(out/"replication.png")
    large.convert("L").save(out/"replication_gray.png")


def trap_boards(out):
    from scenes import TRAP_SHEETS, TRAP_PHASES
    floor = preview.cell("world/tread",0)
    for phases,label in ((TRAP_PHASES,"cycle"),(TRAP_PHASES[1:2],"warning_only")):
        board = Image.new("RGBA",(110+4*52*len(phases),288),preview.P[9])
        for j,name in enumerate(TRAP_SHEETS):
            y = 22+j*53
            preview.text(board,5,y+29,name.replace("_"," ").upper())
            for p,(state,_,_) in enumerate(phases):
                for i in range(4):
                    x = 110+(4*p+i)*52
                    if not j:
                        preview.text(board,x,7,state[:4].upper()+" "+str(i+1))
                    # Preserve the actual camera, grading and floor under each plate.
                    with Image.open(out/f"{state}_{i+1}.png") as shot:
                        left = 320+(j-2)*48-24
                        board.paste(shot.crop((left,164,left+48,212)),(x,y))
        large = preview.scale(board.convert("RGB"),2 if label=="cycle" else 3)
        large.save(out/(label+".png"))
        large.convert("L").save(out/(label+"_gray.png"))

    board = Image.new("RGBA",(110+4*58,412),preview.P[9])
    for j,name in enumerate(TRAP_SHEETS):
        y = 22+j*78
        preview.text(board,5,y+29,name.replace("_"," ").upper())
        for k,state in enumerate(("floor","inactive","warning","active")):
            x = 110+k*58
            if not j:
                preview.text(board,x,7,state.upper())
            board.alpha_composite(floor,(x,y+24))
            if k:
                board.alpha_composite(preview.cell(f"traps/{name}_{state}",0 if k==2 else 2),(x,y))
    large = preview.scale(board.convert("RGB"),3)
    large.save(out/"floor_comparison.png")
    large.convert("L").save(out/"floor_comparison_gray.png")


def boss_strip(out,label,names,cols,width=160):
    board = Image.new("RGB",(cols*width,132*math.ceil(len(names)/cols)),preview.P[9][:3])
    for i,name in enumerate(names):
        with Image.open(out/(name+".png")) as shot:
            board.paste(shot.crop((320-width//2,108,318+width//2,238)),
                        (width*(i%cols),132*(i//cols)))
    large = preview.scale(board,2)
    large.save(out/(label+".png"))
    large.convert("L").save(out/(label+"_gray.png"))


def shaft_boards(out):
    from last_echo.camera import Camera
    from last_echo.steel_art import ArchiveBackground
    # Boards may be built in a separate worker without an initialized display.
    if not game.steel:
        initialize(True)
    sky = ArchiveBackground(game.steel)
    dst = pg.Surface((640,400))
    strip = Image.new("RGB",(640,3*144),preview.P[9][:3])
    for i,(x,y) in enumerate(((0,0),(128,64),(256,128))):
        sky.draw(dst,Camera(x,y,1))
        crop = pixels(dst).crop((0,0,640,142))
        strip.paste(crop,(0,144*i))
    strip.save(out/"parallax.png")
    strip.convert("L").save(out/"parallax_gray.png")
    for biome,name in (("cold","archive"),("ash","furnace"),("dusk","coolant")):
        sky.draw(dst,Camera(0,0,1),biome=biome)
        pic = pixels(dst)
        check(all(rgb in PALETTE for _,rgb in pic.getcolors(640*400)),name+" background palette")
        pic.save(out/(name+"_layers.png"))
        pic.convert("L").save(out/(name+"_layers_gray.png"))


def shop_boards(out, keys):
    gallery = list(keys)+["icons/"+k for k in
                          ("resonance","laminate","slipstream","magnet","health","speed","dash")]
    for zoom in (1,4):
        h = 16*zoom+30
        sheet = Image.new("RGBA",(9*90,3*h),preview.P[1])
        for i,key in enumerate(gallery):
            x,y = i%9*90+45,i//9*h
            label = key.split("/")[-1].upper()
            sheet.alpha_composite(preview.scale(preview.cell(key),zoom),(x-8*zoom,y+8))
            preview.text(sheet,x-3*len(label),y+h-16,label,4 if i<20 else 12)
        sheet.convert("RGB").save(out/f"icons_{zoom}x.png")
        sheet.convert("L").save(out/f"icons_{zoom}x_gray.png")


def boards(out, keys):
    import batch1_shots
    roster = out / "roster"
    roster.mkdir(exist_ok=True)
    with patch.object(batch1_shots, "OUT", roster):
        batch1_shots.silhouettes()
    # Compare one representative exposure per sheet at the same pixel pitch.
    samples = [(preview.UNIT, 0), ("enemies/fork_scout_idle", 0)]
    keyframes = {"loot/salvage_coin":0, "enemies/mortar_column_fire":0,
                 "enemies/mortar_column_lock":4, "enemies/optic_sentry_windup":4}
    samples += [(k, keyframes.get(k,preview.INFO[k]["frames"] // 2)) for k in keys if k not in dict(samples)]
    pics = [(key, preview.cell(key, i)) for key, i in samples]
    width = max(max(pic.width + 12, 6 * len(key.split("/")[-1]) + 12) for key, pic in pics)
    height = max(pic.height for _, pic in pics) + 32
    cols = min(len(pics), max(1, 900 // width))
    size = cols * width, math.ceil(len(pics) / cols) * height
    lineup = Image.new("RGBA", size, preview.P[9])
    shadow = Image.new("RGBA", size, preview.P[10])
    for j, (key, pic) in enumerate(pics):
        x = j % cols * width + (width - pic.width) // 2
        y = (j // cols + 1) * height - 23
        label = key.split("/")[-1].upper()
        pos = x, y - pic.height
        lineup.alpha_composite(pic, pos)
        shadow.paste((0, 0, 0, 255), pos, pic.getchannel("A"))
        for board in (lineup, shadow):
            preview.text(board, j % cols * width + (width - 6 * len(label)) // 2, y + 6, label)
    lineup.convert("RGB").save(out / "lineup.png")
    lineup.convert("L").save(out / "lineup_gray.png")
    shadow.convert("RGB").save(out / "silhouettes.png")
    if "icons/reach" in keys:
        shop_boards(out,keys)
    if "sky/archive_shaft" in keys:
        shaft_boards(out)
    if "enemies/indexer_split" in keys and (out/"split_0.png").exists():
        flight_boards(out)
    if "traps/pressure_plate_warning" in keys and (out/"warning_1.png").exists():
        trap_boards(out)
    if "boss/core_plates" in keys and (out/"phase_1.png").exists():
        boss_strip(out,"phases",[f"phase_{i}" for i in (1,2,3)],3,264)
        for p in (2,3):
            boss_strip(out,f"transition_{p}",[f"shift_{p}_{j}" for j in range(8)],4)
        boss_strip(out,"shutdown",[f"shutdown_{j}" for j in range(16)],4,104)
    if "boss/clamp_wind" in keys and (out/"clamp_wind_1_outline.png").exists():
        for key in keys:
            label = key.split("/")[-1]
            names = [f"{label}_{i+1}_outline" for i in range(preview.INFO[key]["frames"])]
            boss_strip(out,label+"_geometry",names,4 if len(names)==8 else 3,240)
    if "enemies/core_drill_idle" in keys and (out/"sink_1.png").exists():
        excavation_boards(out)
    if "enemies/relay_idle" in keys and (out/"heal_1.png").exists():
        machine_lineups(out,("relay","dispatch_unit"))
        for action in ("heal","flee","depart"):
            strip = Image.new("RGB",(5*140,96),preview.P[9][:3])
            for i in range(5):
                with Image.open(out/f"{action}_{i+1}.png") as shot:
                    strip.paste(shot.crop((250,144,388,240)),(140*i,0))
            strip = preview.scale(strip,2)
            strip.save(out/(action+"_sequence.png"))
            strip.convert("L").save(out/(action+"_sequence_gray.png"))

    # Use full paths in names so two different clips named idle cannot collide.
    for key in keys:
        a = preview.INFO[key]
        w, h = a["cell"]
        n, m = a["frames"], len(a["rows"])
        left = 10 + 6 * max(len(str(row)) for row in a["rows"])
        right = max(left + n * (w + 2), 10 + len(key) * 6)
        sheet = Image.new("RGBA", (right, 16 + m * (h + 3)), preview.P[0])
        preview.text(sheet, 4, 4, key.upper(), 5)
        for j, row in enumerate(a["rows"]):
            y = 15 + j * (h + 3)
            preview.text(sheet, 3, y + h // 2 - 3, str(row).upper())
            for i in range(n):
                x = left + i * (w + 2)
                sheet.paste(preview.P[9], (x, y, x + w, y + h))
                sheet.alpha_composite(preview.cell(key, i, j), (x, y))
        preview.scale(sheet.convert("RGB"), 4).save(out / (key.replace("/", "__") + "_4x.png"))
    return f"Color and gray lineup, task and legacy comparison silhouettes, {len(keys)} contact sheets at 4x"
