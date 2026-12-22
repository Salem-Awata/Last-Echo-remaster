"""All original and derived art bindings. Coordinates are unscaled source pixels."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
LEGACY_ASSETS = ROOT / "legacy/asset_archive"
KNIGHT = LEGACY_ASSETS / "knight/Spritesheets/With shadows"  # Legacy inspection only.
KNIGHT_FILES = {k: KNIGHT / (k+".png") for k in ("Idle","Walk","Run","TakeDamage","Rolling")}
ATLAS = ASSETS / "tileset.png"  # 32px diamonds and upright scenery.
TOWER = ASSETS / "tower/Tower-Sheet.png"  # Only slots 8 through 15 loop cleanly.
CASTLE = LEGACY_ASSETS / "castle/castle-Sheet.png"  # Kept for legacy crest helper.
MAGE = LEGACY_ASSETS / "mage/Mage-Sheet.png"  # Six frames per directional cast.
# File, frame width, height, occupied frame count for each horizontal strip.
STRIPS = {
    "hunter": {
        "idle": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/1 - Idle.png", 240, 128, 12),
        "walk": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/2 - Run.png", 240, 128, 8),
        "jump": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/3 - jump.png", 240, 128, 4),
        "mid_air": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/4 - mid-air.png", 240, 128, 1),
        "fall": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/5 - fall.png", 240, 128, 4),
        "dash": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/6 - dash.png", 240, 128, 4),
        "jump_up_attack": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/7 - jump-up-attack.png", 240, 128, 4),
        "jump_down_attack": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/8 - jump-down-attack.png", 240, 128, 4),
        "idle_up_attack": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/9 - idle-up-attack.png", 240, 128, 4),
        "attack": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/10 - attack 1.png", 240, 128, 3),
        "alternate": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/11 - attack 3.png", 240, 128, 5),
        "dash_attack": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/12 - dash attack.png", 240, 128, 3),
        "special_dash": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/13 - spetial dash.png", 240, 128, 5),
        "hurt": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/14 - hit.png", 240, 128, 1),
        "die": ("legacy/asset_archive/shadow_series/SHADOW Series - The Free Assets/SHADOW Series - The Blind Huntress/Sprite Sheet/15 - death.png", 240, 128, 10),
    },
    "stalker": {
        "idle": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Blood Monster_A/Blood Monster_A/Blood Monster_A_Idle.png", 100, 100, 6),
        "walk": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Blood Monster_A/Blood Monster_A/Blood Monster_A_Walk.png", 100, 100, 8),
        "attack": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Blood Monster_A/Blood Monster_A/Blood Monster_A_Attack01.png", 100, 100, 8),
        "alternate": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Blood Monster_A/Blood Monster_A/Blood Monster_A_Attack02.png", 100, 100, 8),
        "hurt": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Blood Monster_A/Blood Monster_A/Blood Monster_A_Hurt.png", 100, 100, 4),
        "die": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Blood Monster_A/Blood Monster_A/Blood Monster_A_Death.png", 100, 100, 4),
    },
    "brute": {
        "idle": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Demon_A/Demon_A/Demon_A_Idle.png", 100, 100, 6),
        "walk": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Demon_A/Demon_A/Demon_A_Walk.png", 100, 100, 8),
        "attack": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Demon_A/Demon_A/Demon_A_Attack02.png", 100, 100, 7),
        "alternate": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Demon_A/Demon_A/Demon_A_Attack01.png", 100, 100, 7),
        "hurt": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Demon_A/Demon_A/Demon_A_Hurt.png", 100, 100, 4),
        "die": ("legacy/asset_archive/demon_blood_monster/Characters(100x100 split)/Demon_A/Demon_A/Demon_A_Death.png", 100, 100, 4),
    },
    "ranger": {
        "idle": ("legacy/asset_archive/shadow_series/SHADOW Series - Hallokin (free)/png (free)/idle.png", 192, 128, 6),
        "walk": ("legacy/asset_archive/shadow_series/SHADOW Series - Hallokin (free)/png (free)/run.png", 192, 128, 4),
        "attack": ("legacy/asset_archive/shadow_series/SHADOW Series - Hallokin (free)/png (free)/attack-2.png", 192, 128, 7),
        "alternate": ("legacy/asset_archive/shadow_series/SHADOW Series - Hallokin (free)/png (free)/jump - attack forwared.png", 192, 128, 5),
        "hurt": ("legacy/asset_archive/shadow_series/SHADOW Series - Hallokin (free)/png (free)/hit.png", 192, 128, 1),
    },
    "phantom": {
        "idle": ("legacy/asset_archive/shadow_series/SHADOW Series - Shadeflit (Free)/idle.png", 277, 161, 6),
        "walk": ("legacy/asset_archive/shadow_series/SHADOW Series - Shadeflit (Free)/run.png", 277, 161, 6),
        "turn": ("legacy/asset_archive/shadow_series/SHADOW Series - Shadeflit (Free)/run-turn.png", 277, 161, 1),
    },
    "architect": {
        "idle": ("legacy/asset_archive/shadow_series/SHADOW Series - The Shadowed Wetlands Boss v1.1/Sprite Sheet/idle.png", 247, 87, 14),
        "walk": ("legacy/asset_archive/shadow_series/SHADOW Series - The Shadowed Wetlands Boss v1.1/Sprite Sheet/walk.png", 247, 87, 14),
        "attack": ("legacy/asset_archive/shadow_series/SHADOW Series - The Shadowed Wetlands Boss v1.1/Sprite Sheet/Attack 1.png", 247, 87, 10),
        "alternate": ("legacy/asset_archive/shadow_series/SHADOW Series - The Shadowed Wetlands Boss v1.1/Sprite Sheet/Attack 2.png", 247, 87, 9),
        "windup": ("legacy/asset_archive/shadow_series/SHADOW Series - The Shadowed Wetlands Boss v1.1/Sprite Sheet/new/Pre-Attack 3.png", 247, 87, 3),
        "special": ("legacy/asset_archive/shadow_series/SHADOW Series - The Shadowed Wetlands Boss v1.1/Sprite Sheet/new/mid-Attack 3.png", 247, 87, 4),
        "recover": ("legacy/asset_archive/shadow_series/SHADOW Series - The Shadowed Wetlands Boss v1.1/Sprite Sheet/new/end-Attack 3.png", 247, 87, 7),
        "hurt": ("legacy/asset_archive/shadow_series/SHADOW Series - The Shadowed Wetlands Boss v1.1/Sprite Sheet/new/hit.png", 247, 87, 1),
        "die": ("legacy/asset_archive/shadow_series/SHADOW Series - The Shadowed Wetlands Boss v1.1/Sprite Sheet/new/death.png", 247, 87, 33),
    },
}
SHEETS = {k:{name:v[:2] for name,v in clips.items()} for k,clips in STRIPS.items()}
SHEETS["ravager"] = {}  # Mage uses a directional grid instead of horizontal strips.
# Source canvas anchor, display height, physical radius, facing mode and action split.
# The same footprint is preserved for directional variants of each role.
ACTORS = {
    "stalker": ((52,58), 31, .26, "mirror", .5),  # Low blood creature, early anticipation.
    "brute": ((53,59), 40, .29, "mirror", .43),  # Heavy blade needs a broader stance.
    "ranger": ((57,80), 36, .22, "mirror", .19),  # Forward strikes match the beam.
    "phantom": ((62,106), 37, .23, "mirror", .3),  # Keep the trailing blade outside the body.
    "ravager": ((16,44), 36, .23, "directions", .5),  # Mage separates healing from tanking.
    "architect": ((83,87), 52, .34, "mirror", .35),  # Stable pivot through the long sweep.
    "drone": ((32,46), 29, .23, "directions", .4),  # Fast bite fits a flanker.
    "borer": ((32,46), 27, .26, "directions", .45),  # Burrow anticipation for a rusher.
    "ram": ((32,46), 34, .29, "directions", .5),  # Stocky charge fits the heavy role.
    "courier": ((32,46), 37, .23, "directions", .5),  # Antlers mark the forest support.
}
PHASES = {1:("attack",)*3, 2:("alternate",)*3,
          3:("windup","special","recover")}  # Tie the warning to the actual pattern.
# Direction rows SE, SW, NE, NW. Each clip is (first column, count).
MAGE_ROWS = (18,15,0,3,6,9,12,21)
DIRECTIONAL = {
    "ravager": (MAGE,(32,48),MAGE_ROWS,{"idle":(0,6),"walk":(6,6),"attack":(12,6)}),

}
TOWER_IDLE = tuple(range(8,16))
PROPS = {"wall":26,"cover":34,"destructible_crate":35,"destructible_barrel":33}
# Seven floor weights, border heights, corner pair, edge caps, trees, trap and mote colors.
REGIONS = {
    "cold": ((6,38,34,10,6,3,3),.75,(26,27),(10,11,12),(42,43),(106,236,255),(19,47,63)), # ice and fir
    "ash": ((7,19,21,17,14,12,10),.45,(26,27),(11,10,12),(40,41),(255,134,45),(75,32,14)), # ruins and cinders
    "dusk": ((12,15,16,24,17,9,7),.26,(26,27),(10,12,11),(42,43,44),(231,143,255),(54,24,76)), # overgrown slopes
}
STRAIGHTS = ((21,22),(23,24))  # Orient along each isometric axis.
PAVING = (20,25)  # Thin inset stones in corridors.
PALETTES = {'ash': (350, 48, 0.77),
 'cold': (205, 32, 0.85),
 'crimson': (350, 58, 0.9),
 'dusk': (270, 38, 0.92),
 'gold': (42, 52, 0.96)}
BIOMES = {'ash': {'corridor': (72, 48, 57),
         'floor': (59, 39, 49),
         'name': 'Ember Wilds'},
 'cold': {'corridor': (42, 67, 87),
          'floor': (26, 50, 68),
          'name': 'Steel Archive'},
 'dusk': {'corridor': (61, 48, 92),
          'floor': (48, 37, 76),
          'name': 'Void Marsh'}}
RUNTIME_SHEETS = (ATLAS.relative_to(ROOT).as_posix(),TOWER.relative_to(ROOT).as_posix())
# Reference heights keep feet and body size stable even when weapons extend past the body.
BODY = dict(stalker=16, brute=21, ranger=23, phantom=42, architect=57,
            ravager=34, drone=29, borer=16, ram=23, courier=34)
DEATH_TIME = {"architect": 3.3, "drone": .6}  # Allow longer authored collapses to finish.
GRID_SIZE = {"ravager": (6,24), "drone": (48,4), "borer": (74,4), "ram": (11,4), "courier": (45,4)}

# The old compact exports contain multiple motions. Opt in for comparisons only.
COMPACT_HUNTER = False
HUNTER_DIR = Path(STRIPS["hunter"]["idle"][0]).parent
STRIPS["hunter"].update({
    "long_attack": (str(HUNTER_DIR/"5. Attack 131 x 56.png"),131,56,15),  # Full combination.
    "long_dash": (str(HUNTER_DIR/"6. Dash 112 x 56.png"),112,56,10),  # Out and back.
})
SHEETS["hunter"].update({k:v[:2] for k,v in STRIPS["hunter"].items()})
SHADOW = ASSETS / "shadow_series"
MOSS = SHADOW / "SHADOW Series - The Free Assets/SHADOW Series - Pixel Tile Map Asset Pack 3/tile map.png"
ISLANDS = ((16,80,127,50),(305,80,127,44))  # Wide ledges without the hollow map frames.
TOWER_ATTACK = tuple(range(16,23))  # Orb expands then bursts.
TOWER_RUIN = 24  # Broken base on the last row.
SENTINEL = {"idle":"ShieldBlockMid","walk":"Walk","windup":"ShieldBlockStart",
            "attack":"MeleeSpin","hurt":"TakeDamage","die":"Die"}  # Guard, plant and sweep.
KNIGHT_FILES.update({name:KNIGHT/(name+".png") for name in SENTINEL.values()})
# Screen E, SE, S, SW, W, NW, N, NE. Knight and Mage have different row orders.
KNIGHT_GRID = (128,128,15,8)  # Uniform grid including painted shadows.
KNIGHT_ROWS = (0,1,2,3,4,5,6,7)
HUNTER_CLIPS = {"Idle": "idle", "Run": "walk", "Dash": "dash", "Attack1": "attack",
                "Attack3": "alternate", "DashAttack": "dash_attack", "Hit": "hurt", "Death": "die"}

# Match the body, even when a blade or trail extends outside the idle canvas.
HUNTER_FEET = {"jump_down_attack":33, "jump_up_attack":1, "idle_up_attack":2,
               "attack":2, "alternate":2, "special_dash":2}
COMPACT_PIVOTS = {"long_attack":(16,18,19,97,96,98,108,110,99,93,89,96,98,19,17),
                  "long_dash":(18,96,93,94,96,96,18,19,20,19)}

STAIRS = (30,31,32)  # Transition masonry, separate from the walkable plane.

ACTORS["sentinel"] = ((64,98), 37, .30, "directions", .45)  # Guard fits a heavy footprint.
BODY["sentinel"] = 56
# The four exported critters now have independent behaviors.
ROSTERS = {
    "cold": ("stalker","brute","ranger","sentinel","ravager"),  # Guarded archive.
    "ash": ("drone","ram","brute","borer","courier"),  # Wildlife and heavy melee.
    "dusk": ("stalker","phantom","ranger","ravager","brute","drone","borer","ram","courier","sentinel"),  # Mixed finale.
}

for machine in ("drone","ram","borer","courier","sentinel"):
    SHEETS[machine] = {}  # Grid sources bypass the horizontal strip reader.

# Shared world and interface cues. Neutral borders remain visible in grayscale.
CUES = {
    "damage": ((224,40,67),(255,255,255)),
    "protected": ((179,222,255),),
    "healing": ((91,255,158),),
    "wood": ((55,42,33),(199,165,136),(134,94,63),(99,69,47),(173,129,94),(49,49,49)),
    "pickup": ((255,204,91),),
}
DANGER, BORDER = CUES["damage"]
GUARD, HEAL, COIN = (CUES[k][0] for k in ("protected","healing","pickup"))

# RGB at medium brightness, mix strength. Preserve source brightness variation.
STONE = {"cold": ((77,117,158),.72), "ash": ((156,86,65),.62),
         "dusk": ((103,82,151),.72)}

# Sampled steel shadows and caps, service lights, oxidized metal and alarms.
INK, GUN, SLATE, STEEL, FROST, SERVICE, RUST, ALARM = PALETTE = (
    (12,20,33),(28,43,61),(53,76,99),(103,137,160),
    (204,228,232),(72,222,228),(199,110,66),(231,66,74))
DANGER,BORDER,GUARD,HEAL,COIN = ALARM,FROST,FROST,SERVICE,RUST
CUES.update(damage=(ALARM,FROST),protected=(FROST,),healing=(SERVICE,),
            wood=(INK,RUST,RUST,GUN,STEEL,SLATE),pickup=(RUST,))
