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


def render(scene, clean=False):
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
    if scene.prime:
        scene.prime(g, rm.enemy_animations)
    if clean:
        rm.floor_marks.clear()
    game.text_image.cache_clear()
    # Legacy tower animation reads SDL uptime even when simulation time is fixed.
    with patch.object(game, "pointer", return_value=cursor), patch.object(pg.time, "get_ticks", return_value=1000):
        game.draw_playfield(g, rm, cam, DT, None, False, not clean, False, 1.0)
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
    original = art.blit

    def trace(dst, key, pos, z=1, i=0, r=0, **options):
        check(z == 1, f"Wrong source scale for {key}")
        seen.add(key)
        return original(dst, key, pos, z, i, r, **options)

    def blank(*args, **kwargs):
        return pg.Surface((1, 1), pg.SRCALPHA)

    def without_rim(image):
        body = pg.Surface((image.get_width()+2, image.get_height()+2), pg.SRCALPHA)
        body.blit(image, (1, 1))
        return body

    counts = []
    for scene in task.scenes:
        with patch.object(art, "blit", trace):
            native = render(scene)
        presented(native)
        native.save(out / (scene.name + ".png"))
        native.convert("L").save(out / (scene.name + "_gray.png"))
        # Remove atmosphere, translucent wear and legacy enemy rim shadows,
        # then remove steel draws. The saved frame retains all three.
        # Only unchanged legacy pixels can excuse off-palette samples in this pass.
        with patch("last_echo.enemy_visuals.rim", without_rim):
            clean = render(scene, True)
            with patch.object(art, "blit"), patch.object(art, "panel"), patch.object(art, "button"), \
                    patch.object(art.fonts[1], "render", blank), patch.object(art.fonts[2], "render", blank):
                legacy = render(scene, True)
        diff = ImageChops.difference(clean, legacy).getbbox()
        check(diff, f"{scene.name} contains no replacement pixels")
        def samples(pic):
            return pic.get_flattened_data() if hasattr(pic, "get_flattened_data") else pic.getdata()
        changed = sum(a != b and a not in PALETTE for a, b in zip(samples(clean), samples(legacy)))
        full = sum(n for n, rgb in native.getcolors(640 * 400) if rgb not in PALETTE)
        counts.append(f"{scene.name}: {changed} unexpected, {full} outside palette in full composite")
    (out / "pixels.txt").write_text("\n".join(counts) + "\nDirect steel blits\n" +
                                    "\n".join(sorted(seen)) + "\n", encoding="utf8")
    check(all(": 0 unexpected," in line for line in counts), "Unexpected colors, see pixels.txt")
    check(seen, "No steel blits observed")
    for key in keys:
        a = art.entries[key]
        for r in range(len(a["rows"])):
            for i in range(a["frames"]):
                cell = art.cells[key, 1, r, i]
                check(pg.image.tobytes(cell, "RGBA") == preview.cell(key, i, r).tobytes(),
                      f"Loader differs from PNG for {key} {r}/{i}")
    return (f"{len(counts)} RGB + grayscale pairs, exact 2x, 0 unexpected steel pixels. "
            "Legacy colors remain in composites. See [pixel counts](pixels.txt).")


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
