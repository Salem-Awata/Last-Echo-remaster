"""
Legacy LAST ECHO map templates as fractions of a room.

Source: legacy/old_main.py authored arena layouts (860x492 px playfield,
origin x=50, y=112). Each obstacle is stored as fractions so the SAME
template scales to any room size:

    fx = (x - 50) / 860   fy = (y - 112) / 492
    fw = w / 860          fh = h / 492

Kinds and their logical flags (see grid_flags.OBSTACLE_FLAGS):
  wall / pillar          -> block move + shots + sight
  cover (low wall)       -> block move + shots, NOT sight
  destructible_crate     -> blocks until destroyed (hp 30)
  destructible_barrel    -> blocks until destroyed (hp 12, explodes)
  hazard                 -> walkable, costs extra in pathfinding

Legacy pillars are (center_x, center_y, radius); they are converted here
to their bounding square so rasterization stays a simple rectangle.
Destructibles are labelled by authored width: <=24 px = barrel, else crate.
"""

TEMPLATE_ORDER = ["foundry", "reactor", "depot", "killbox"]

BOSS_WAVE_INTERVAL = 5  # Architect waves use the boss template.

TEMPLATES = {
    "foundry": {
        "min_room_width": 18,
        "min_room_height": 10,
        "name": "Foundry Approach",
        "obstacles": [
            {"kind": "wall", "fx": 0.383721, "fy": 0.280488, "fw": 0.030233, "fh": 0.223577, "defining": True},
            {"kind": "wall", "fx": 0.586047, "fy": 0.280488, "fw": 0.030233, "fh": 0.223577, "defining": True},
            {"kind": "pillar", "fx": 0.2, "fy": 0.345528, "fw": 0.065116, "fh": 0.113821},
            {"kind": "pillar", "fx": 0.734884, "fy": 0.345528, "fw": 0.065116, "fh": 0.113821},
            {"kind": "wall", "fx": 0.232558, "fy": 0.747967, "fw": 0.139535, "fh": 0.04065},
            {"kind": "wall", "fx": 0.627907, "fy": 0.747967, "fw": 0.139535, "fh": 0.04065},
            {"kind": "hazard", "fx": 0.593023, "fy": 0.626016, "fw": 0.093023, "fh": 0.105691},
            {"kind": "cover", "fx": 0.174419, "fy": 0.544715, "fw": 0.093023, "fh": 0.03252},
            {"kind": "cover", "fx": 0.732558, "fy": 0.544715, "fw": 0.093023, "fh": 0.03252},
            {"kind": "cover", "fx": 0.453488, "fy": 0.199187, "fw": 0.093023, "fh": 0.03252},
            {"kind": "destructible_crate", "fx": 0.290698, "fy": 0.199187, "fw": 0.039535, "fh": 0.060976},
            {"kind": "destructible_crate", "fx": 0.334884, "fy": 0.199187, "fw": 0.039535, "fh": 0.060976},
            {"kind": "destructible_barrel", "fx": 0.662791, "fy": 0.900407, "fw": 0.025581, "fh": 0.044715},
            {"kind": "destructible_barrel", "fx": 0.695349, "fy": 0.900407, "fw": 0.025581, "fh": 0.044715},
            {"kind": "destructible_barrel", "fx": 0.67907, "fy": 0.843496, "fw": 0.025581, "fh": 0.044715},
        ],
    },
    "reactor": {
        "min_room_width": 18,
        "min_room_height": 10,
        "name": "Reactor Ring",
        "obstacles": [
            {"kind": "wall", "fx": 0.267442, "fy": 0.280488, "fw": 0.025581, "fh": 0.121951, "defining": True},
            {"kind": "wall", "fx": 0.706977, "fy": 0.280488, "fw": 0.025581, "fh": 0.121951, "defining": True},
            {"kind": "wall", "fx": 0.406977, "fy": 0.646341, "fw": 0.186047, "fh": 0.044715, "defining": True},
            {"kind": "pillar", "fx": 0.455814, "fy": 0.105691, "fw": 0.065116, "fh": 0.113821},
            {"kind": "hazard", "fx": 0.116279, "fy": 0.382114, "fw": 0.081395, "fh": 0.182927},
            {"kind": "hazard", "fx": 0.802326, "fy": 0.382114, "fw": 0.081395, "fh": 0.182927},
            {"kind": "cover", "fx": 0.174419, "fy": 0.727642, "fw": 0.104651, "fh": 0.03252},
            {"kind": "cover", "fx": 0.72093, "fy": 0.727642, "fw": 0.104651, "fh": 0.03252},
            {"kind": "cover", "fx": 0.348837, "fy": 0.077236, "fw": 0.104651, "fh": 0.03252},
            {"kind": "destructible_crate", "fx": 0.232558, "fy": 0.138211, "fw": 0.039535, "fh": 0.060976},
            {"kind": "destructible_crate", "fx": 0.295349, "fy": 0.138211, "fw": 0.039535, "fh": 0.060976},
            {"kind": "destructible_barrel", "fx": 0.151163, "fy": 0.707317, "fw": 0.025581, "fh": 0.044715},
            {"kind": "destructible_barrel", "fx": 0.151163, "fy": 0.813008, "fw": 0.025581, "fh": 0.044715},
            {"kind": "destructible_barrel", "fx": 0.837209, "fy": 0.178862, "fw": 0.025581, "fh": 0.044715},
        ],
    },
    "depot": {
        "min_room_width": 18,
        "min_room_height": 10,
        "name": "Depot Rows",
        "obstacles": [
            {"kind": "wall", "fx": 0.22093, "fy": 0.382114, "fw": 0.139535, "fh": 0.044715, "defining": True},
            {"kind": "wall", "fx": 0.639535, "fy": 0.382114, "fw": 0.139535, "fh": 0.044715, "defining": True},
            {"kind": "wall", "fx": 0.406977, "fy": 0.686992, "fw": 0.186047, "fh": 0.044715, "defining": True},
            {"kind": "pillar", "fx": 0.467442, "fy": 0.081301, "fw": 0.065116, "fh": 0.113821},
            {"kind": "hazard", "fx": 0.127907, "fy": 0.382114, "fw": 0.069767, "fh": 0.162602},
            {"kind": "hazard", "fx": 0.802326, "fy": 0.382114, "fw": 0.069767, "fh": 0.162602},
            {"kind": "cover", "fx": 0.174419, "fy": 0.626016, "fw": 0.093023, "fh": 0.03252},
            {"kind": "cover", "fx": 0.732558, "fy": 0.626016, "fw": 0.093023, "fh": 0.03252},
            {"kind": "cover", "fx": 0.360465, "fy": 0.077236, "fw": 0.104651, "fh": 0.03252},
            {"kind": "destructible_crate", "fx": 0.22093, "fy": 0.829268, "fw": 0.039535, "fh": 0.060976},
            {"kind": "destructible_crate", "fx": 0.286047, "fy": 0.829268, "fw": 0.039535, "fh": 0.060976},
            {"kind": "destructible_barrel", "fx": 0.837209, "fy": 0.849593, "fw": 0.025581, "fh": 0.044715},
            {"kind": "destructible_barrel", "fx": 0.897674, "fy": 0.849593, "fw": 0.025581, "fh": 0.044715},
        ],
    },
    "killbox": {
        "min_room_width": 18,
        "min_room_height": 10,
        "name": "Kill Box",
        "obstacles": [
            {"kind": "wall", "fx": 0.348837, "fy": 0.280488, "fw": 0.025581, "fh": 0.142276, "defining": True},
            {"kind": "wall", "fx": 0.625581, "fy": 0.280488, "fw": 0.025581, "fh": 0.142276, "defining": True},
            {"kind": "wall", "fx": 0.348837, "fy": 0.695122, "fw": 0.025581, "fh": 0.142276, "defining": True},
            {"kind": "wall", "fx": 0.625581, "fy": 0.695122, "fw": 0.025581, "fh": 0.142276, "defining": True},
            {"kind": "hazard", "fx": 0.406977, "fy": 0.646341, "fw": 0.053488, "fh": 0.081301},
            {"kind": "hazard", "fx": 0.539535, "fy": 0.646341, "fw": 0.053488, "fh": 0.081301},
            {"kind": "cover", "fx": 0.116279, "fy": 0.382114, "fw": 0.104651, "fh": 0.03252},
            {"kind": "cover", "fx": 0.77907, "fy": 0.382114, "fw": 0.104651, "fh": 0.03252},
            {"kind": "cover", "fx": 0.162791, "fy": 0.829268, "fw": 0.104651, "fh": 0.03252},
            {"kind": "cover", "fx": 0.732558, "fy": 0.829268, "fw": 0.104651, "fh": 0.03252},
            {"kind": "destructible_crate", "fx": 0.290698, "fy": 0.077236, "fw": 0.039535, "fh": 0.060976},
            {"kind": "destructible_crate", "fx": 0.372093, "fy": 0.077236, "fw": 0.039535, "fh": 0.060976},
            {"kind": "destructible_barrel", "fx": 0.686047, "fy": 0.178862, "fw": 0.025581, "fh": 0.044715},
            {"kind": "destructible_barrel", "fx": 0.746512, "fy": 0.178862, "fw": 0.025581, "fh": 0.044715},
            {"kind": "destructible_barrel", "fx": 0.755814, "fy": 0.910569, "fw": 0.025581, "fh": 0.044715},
        ],
    },
    "boss": {
        "min_room_width": 18,
        "min_room_height": 10,
        "name": "Architect's Gate",
        "obstacles": [
            {"kind": "cover", "fx": 0.290698, "fy": 0.300813, "fw": 0.104651, "fh": 0.03252, "defining": True},
            {"kind": "cover", "fx": 0.604651, "fy": 0.300813, "fw": 0.104651, "fh": 0.03252, "defining": True},
            {"kind": "cover", "fx": 0.290698, "fy": 0.707317, "fw": 0.104651, "fh": 0.03252, "defining": True},
            {"kind": "cover", "fx": 0.604651, "fy": 0.707317, "fw": 0.104651, "fh": 0.03252, "defining": True},
            {"kind": "pillar", "fx": 0.139535, "fy": 0.443089, "fw": 0.069767, "fh": 0.121951, "defining": True},
            {"kind": "pillar", "fx": 0.790698, "fy": 0.443089, "fw": 0.069767, "fh": 0.121951, "defining": True},
            {"kind": "destructible_crate", "fx": 0.232558, "fy": 0.869919, "fw": 0.039535, "fh": 0.060976},
            {"kind": "destructible_crate", "fx": 0.290698, "fy": 0.869919, "fw": 0.039535, "fh": 0.060976},
            {"kind": "destructible_barrel", "fx": 0.709302, "fy": 0.869919, "fw": 0.025581, "fh": 0.044715},
            {"kind": "destructible_barrel", "fx": 0.762791, "fy": 0.869919, "fw": 0.025581, "fh": 0.044715},
        ],
    },
}


# Nine by seven plans. The middle cross and perimeter give doors circulation space.
PLANS = {
    "stacks": (".........",".##...##.","...c.c...",".........","...c.c...",".##...##.","........."),
    "relay": (".........","..p...p..","..b...b..",".........","..c...c..","..p...p..","........."),
    "cross": (".........",".##...##.",".#.....#.",".........",".#.....#.",".##...##.","........."),
    "ring": (".........","..##.##..",".#.....#.",".........",".#.....#.","..##.##..","........."),
    "vault": (".........",".cc...cc.","...p.p...",".........","...p.p...",".bb...bb.","........."),
    "switchback": (".........",".###.....","......cc.",".........",".cc......",".....###.","........."),
    "gallery": (".........",".p.....p.",".c.===.c.",".........",".c.===.c.",".p.....p.","........."),
    "airlock": (".........","...#.#...",".bc#.#cb.",".........",".bc#.#cb.","...#.#...","........."),
}
SYMBOLS={"#":"wall","p":"pillar","c":"destructible_crate","b":"destructible_barrel","=":"cover"}
for key,rows in PLANS.items():
    TEMPLATES[key]=dict(name=key.title(),min_room_width=12,min_room_height=10,
        obstacles=[dict(kind=SYMBOLS[ch],fx=x/9,fy=y/7,
                        fw=.11 if ch=="#" else .05,fh=.14 if ch=="#" else .06)
                   for y,row in enumerate(rows) for x,ch in enumerate(row) if ch in SYMBOLS])


def template_for_wave(wave, room_type):
    """Pick the template key for a wave and room type, or None to skip stamping.

    Every fifth wave is a boss wave: only the boss room is stamped (with the
    boss template); normal arena rooms stay empty that wave. Other waves
    stamp arena AND boss rooms with the wave template (legacy index rule
    min(3, (wave-1)//5): 1-5 foundry, 6-9 reactor, 11-15 depot, 16+ killbox).
    """
    wave = max(1, int(wave))
    if wave % BOSS_WAVE_INTERVAL == 0:
        return "boss" if room_type == "boss" else None
    if room_type not in ("arena", "boss"):
        return None
    index = min(3, max(0, (wave - 1) // 5))
    return TEMPLATE_ORDER[index]
