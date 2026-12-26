"""
LAST ECHO - Procedural Grid Network Generation
==============================================

A deterministic, seed-based generator for compact industrial layouts:
rectangular rooms of random sizes joined by SHORT orthogonal corridors
with 90-degree turns. Pure logic - no Pygame dependency.

Modular connection-point growth (inspired by R.E.P.O.'s modular level
assembly): the map is not scattered randomly. Generation starts with a
single room and GROWS the network - each new room module is attached to
a free connection point (side) of an existing module, a short corridor
gap away. Relationships between spaces are created first; geometry
follows. This keeps corridors short and maps compact by construction.

Wave scaling
------------
room count grows with the wave number and caps at MAX_ROOMS:

    rooms_for_wave(wave) = min(15, ceil(1 + (wave - 1) * 3 / 7))

    wave  1 ->  1 room      wave 10 ->  5 rooms
    wave  2 ->  2 rooms     wave 15 ->  7 rooms
    wave  5 ->  3 rooms     wave 25 -> 12 rooms
                                wave 33+ -> 15 rooms (max)

Generation pipeline
-------------------
1. ROOMS: grow from a first module near a random corner of the grid.
   After growth, the spawn room is chosen as the most peripheral
   connected module (a dead-end farthest from the layout centroid), so
   the player always starts at the map edge. Each iteration picks a
   connectable module, a free side, a short gap (2-4 cells by default)
   and a random room size; the candidate is kept if it is in bounds and
   does not overlap other modules (with padding). Every module is
   connected to the network - no isolated rooms.
2. GRAPH: every growth step adds a connection edge between matching
   sides. "linear" grows a chain instead of a tree. Extra loop edges
   between nearby modules add alternative routes (distance-limited, so
   loops also stay short).
3. CORRIDORS: Manhattan routing between room edges (L-shaped, Z-shaped
   multi-turn, horizontal-first / vertical-first), collision-checked
   against other rooms; existing corridors may be reused.
4. VALIDATION: BFS flood-fill over the collision grid ensures every
   required room is reachable from the spawn, no walkable component
   lacks a room, and no corridor dead-ends in empty space. Invalid maps
   are regenerated with deterministically derived seeds.

Performance notes
-----------------
- Rooms are large (8-14 x 6-10 cells) for combat space; default grid is
  96x72, compact 72x56, extended 144x96.
- Enemy navigation uses A* (astar_path) with a Manhattan heuristic -
  much faster than BFS on large maps while giving identical shortest
  paths.
- NumPy is an OPTIONAL accelerator (pip install numpy): when installed,
  validation uses a vectorized flood-fill over the whole grid instead of
  per-cell Python BFS. Without NumPy everything runs in pure Python with
  identical results.

Map personalities (generation tendencies, not templates):
    linear    - chain of rooms, no loops, very short gaps
    branching - tree with dead ends, few loops
    complex   - many loops and alternative routes
    compact   - small grid, minimal gaps, shortest corridors
    extended  - larger grid, bigger gaps (longer corridors allowed)
    hybrid    - randomly picks one of the above per generation

Usage:
    python mapgen.py                # self-test across seeds/personalities/waves
    python mapgen.py --seed 42      # print one generated map as ASCII
    python mapgen.py --wave 10      # print a wave-10 map (5 rooms)
"""

import logging
import math
import random
from collections import deque
from dataclasses import dataclass, replace
import heapq

from last_echo.collision import GridLookup
from last_echo.grid_flags import (
    LARGE_LANE, ORIENTATIONS, baseline_unreachable, clearance_error_score,
    flags_signature, reachable_cells, restore_obstacle, standable_cells,
    stamp_template, validate_clearance, validate_large_region,
)
from last_echo.templates import TEMPLATES, template_for_wave

try:
    import numpy as np
except ImportError:  # NumPy is an optional accelerator, not a requirement.
    np = None

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())  # library: don't print unless configured

EMPTY = 0
CORRIDOR = 1
ROOM = 2
SPECIAL = 3

WALKABLE = {CORRIDOR, ROOM, SPECIAL}

DIRECTIONS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}

MAX_ROOMS = 15

ROOM_TYPE_WEIGHTS = {"arena": 5, "treasure": 2, "hub": 2, "lab": 1}

PERSONALITY_PRESETS = {
    "linear": {
        "loop_probability": 0.0, "chain": True, "room_padding": 2,
        "corridor_gap_max": 3,
    },
    "branching": {"loop_probability": 0.05, "chain": False},
    "complex": {"loop_probability": 0.4, "chain": False},
    "compact": {
        "loop_probability": 0.2, "chain": False, "room_padding": 2,
        "grid_width": 72, "grid_height": 56,
        "corridor_gap_min": 2, "corridor_gap_max": 3,
        "room_count_min": 6, "room_count_max": 12,
    },
    "extended": {
        "loop_probability": 0.15, "chain": False, "room_padding": 3,
        "grid_width": 144, "grid_height": 96,
        "corridor_gap_min": 2, "corridor_gap_max": 5,
    },
}


def rooms_for_wave(wave):
    """Target room count for a wave: 1 at wave 1, ~7 at wave 15, max 15."""
    wave = max(1, int(wave))
    return min(MAX_ROOMS, math.ceil(1 + (wave - 1) * 3 / 7))


class GenerationError(Exception):
    """Raised when one generation attempt must be discarded."""


@dataclass
class GeneratorConfig:
    grid_width: int = 96
    grid_height: int = 72
    room_count: int = 0  # 0 = random within [room_count_min, room_count_max]
    room_count_min: int = 4
    room_count_max: int = 10
    room_width_min: int = 8
    room_width_max: int = 14
    room_height_min: int = 6
    room_height_max: int = 10
    room_padding: int = 2
    corridor_gap_min: int = 2
    corridor_gap_max: int = 4
    chain: bool = False
    loop_probability: float = 0.2
    loop_max_distance: int = 20
    optional_room_chance: float = 0.0
    max_sealed_rooms: int = 0
    personality: str = "hybrid"
    max_routing_attempts: int = 12
    max_generation_attempts: int = 20
    # Legacy template port (logical grid only):
    corridor_width: int = 2       # main routes are 2 cells wide by default
    wave: int = 1                 # drives which template gets stamped
    stamp_templates: bool = True  # False = plain rooms/corridors only
    grow_combat_rooms: bool = True  # arena/boss rooms may grow toward 18x10
    combat_room_width_max: int = 18
    combat_room_height_max: int = 10
    template_override: str = ""  # dev inspection: force a template key


class Room:
    def __init__(self, room_id, x, y, w, h, room_type="arena", required=True):
        self.id = room_id
        self.x, self.y, self.w, self.h = x, y, w, h
        self.room_type = room_type
        self.required = required

    @property
    def center(self):
        return (self.x + self.w // 2, self.y + self.h // 2)

    def contains(self, x, y):
        return self.x <= x < self.x + self.w and self.y <= y < self.y + self.h

    def cells(self):
        for y in range(self.y, self.y + self.h):
            for x in range(self.x, self.x + self.w):
                yield (x, y)

    def edge_cells(self, side):
        if side == "N":
            return [(x, self.y) for x in range(self.x, self.x + self.w)]
        if side == "S":
            return [(x, self.y + self.h - 1) for x in range(self.x, self.x + self.w)]
        if side == "W":
            return [(self.x, y) for y in range(self.y, self.y + self.h)]
        return [(self.x + self.w - 1, y) for y in range(self.y, self.y + self.h)]

    def outside_cell(self, side, edge_cell):
        dx, dy = DIRECTIONS[side]
        return (edge_cell[0] + dx, edge_cell[1] + dy)

    def __repr__(self):
        return f"Room({self.id},{self.room_type}@{self.x},{self.y} {self.w}x{self.h})"


class MapGrid:
    """Logical collision grid, independent of rendering.

    cells  : floor/corridor cell types (gameplay walkability for now).
    flags  : separate per-cell obstacle layer from templates.py. It never
             changes cell types, so visuals/props cannot alter the plain
             layout; validation and the later collision step use
             is_traversable(), which respects the flags.
    """

    def __init__(self, width, height, fill=EMPTY):
        self.width, self.height = width, height
        self.cells = [[fill] * width for _ in range(height)]
        self.flags = [[None] * width for _ in range(height)]
        self.blocked = set()  # cells whose flag.blocks_move is True
        self.flags_version = 0  # invalidates grid_flags flood-fill caches
        self._lookup = None

    @property
    def lookup(self):
        """Prepared collision answers. Change cells only through set() and set_flag()."""
        if self._lookup is None:
            self._lookup = GridLookup(self)
        return self._lookup

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def get(self, x, y):
        return self.cells[y][x] if self.in_bounds(x, y) else None

    def set(self, x, y, value):
        if self.in_bounds(x, y):
            self.cells[y][x] = value
            if self._lookup is not None:
                self._lookup.refresh(x, y)

    def is_walkable(self, x, y):
        return (self.in_bounds(x, y)
                and self.cells[y][x] in WALKABLE)

    def flag_at(self, x, y):
        return self.flags[y][x] if self.in_bounds(x, y) else None

    def set_flag(self, x, y, flag):
        if not self.in_bounds(x, y):
            return
        old = self.flags[y][x]
        if old is not None and old.blocks_move:
            self.blocked.discard((x, y))
        self.flags[y][x] = flag
        if flag is not None and flag.blocks_move:
            self.blocked.add((x, y))
        self.flags_version += 1
        if self._lookup is not None:
            self._lookup.refresh(x, y)

    def clear_flags_in(self, cells):
        for (x, y) in cells:
            self.set_flag(x, y, None)

    def is_traversable(self, x, y):
        """Walkable cell type AND not blocked by an obstacle flag."""
        return (self.in_bounds(x, y) and self.cells[y][x] in WALKABLE
                and (x, y) not in self.blocked)

    def walkable_mask(self):
        """Boolean NumPy array of walkable cells, or None without NumPy.

        EMPTY=0 and every walkable type is > 0, so the mask is a single
        vectorized comparison over the whole grid.
        """
        if np is None:
            return None
        return np.asarray(self.cells, dtype=np.int8) > 0


class MapGraph:
    def __init__(self):
        self.edges = []  # (room_a, room_b, side_a, side_b)

    def add_edge(self, edge):
        self.edges.append(edge)

    def has_edge(self, a, b):
        return any({e[0].id, e[1].id} == {a.id, b.id} for e in self.edges)

    def degree(self, room):
        return sum(1 for e in self.edges if room in (e[0], e[1]))


def bfs_path(grid, start, goal):
    """Shortest walkable path (4-directional) or None. Used for navigation."""
    if not grid.is_walkable(*start) or not grid.is_walkable(*goal):
        return None
    parents = {start: None}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        if current == goal:
            path = []
            while current is not None:
                path.append(current)
                current = parents[current]
            return path[::-1]
        x, y = current
        for dx, dy in DIRECTIONS.values():
            neighbor = (x + dx, y + dy)
            if neighbor not in parents and grid.is_walkable(*neighbor):
                parents[neighbor] = current
                queue.append(neighbor)
    return None


def astar_path(grid, start, goal):
    """A* path with Manhattan heuristic - much faster than BFS on large maps.

    Used for enemy navigation; explores far fewer cells than BFS when the
    goal is far away. Returns list of cells or None.
    """
    if not grid.is_traversable(*start) or not grid.is_traversable(*goal):
        return None

    def heuristic(cell):
        return abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])

    open_heap = [(heuristic(start), 0, start)]
    came_from = {start: None}
    g_score = {start: 0}
    while open_heap:
        _f, g, current = heapq.heappop(open_heap)
        if g > g_score.get(current, math.inf):
            continue  # stale heap entry
        if current == goal:
            path = []
            while current is not None:
                path.append(current)
                current = came_from[current]
            return path[::-1]
        x, y = current
        for dx, dy in DIRECTIONS.values():
            neighbor = (x + dx, y + dy)
            if not grid.is_traversable(*neighbor):
                continue
            tentative = g + 1
            if tentative < g_score.get(neighbor, math.inf):
                g_score[neighbor] = tentative
                came_from[neighbor] = current
                heapq.heappush(open_heap,
                               (tentative + heuristic(neighbor), tentative, neighbor))
    return None


class MapGenerator:
    def __init__(self, config=None):
        self.base_config = config or GeneratorConfig()
        self.config = self.base_config
        self.rooms = []
        self.graph = MapGraph()
        self.corridors = []
        self.doors = set()
        self.grid = None
        self.spawn = None
        self.start_room = None
        self.personality = self.base_config.personality
        self.seed = None
        self.stamped = []  # (room_id, template_key, orientation, placed)
        self.spawn_gates = set()  # validated edge gates for the spawn step
        self.spawn_gate_candidates = {}  # room.id -> candidate edge cells
        self.drop_log = []  # structured obstacle drop/validation records
        self.accepted_stamps = set()  # (room, template, orientation, keepout mode)

    # ------------------------------------------------------------------ API

    def generate(self, seed):
        """Generate a valid map for seed. Deterministic: same seed, same map.

        Two independent random streams per attempt:
          rng         - layout (rooms/corridors), seed derived from `seed`
          visual_rng  - template choice/stamping, seed + 1001
        So visual changes can never alter the logical layout.
        """
        for _step in self.iter_generation(seed):
            pass
        return self

    def iter_generation(self, seed):
        """Yield between bounded generation steps for async callers.

        The synchronous ``generate`` API exhausts this iterator. Async loading
        can instead yield to the event loop after each step, without threads.
        """
        self.seed = seed
        last_errors = []
        for attempt in range(self.config.max_generation_attempts):
            attempt_seed = seed + 7919 * attempt
            rng = random.Random(attempt_seed)
            visual_rng = random.Random(attempt_seed + 1001)
            try:
                for step in self._generate_once(rng, visual_rng):
                    yield step
                yield "map-validator"
                errors = MapValidator(self.grid, self.rooms, self.spawn).validate()
                yield "map-validated"
                if not errors:
                    return self
                last_errors = errors
            except GenerationError as exc:
                last_errors = [str(exc)]
        raise RuntimeError(
            f"No valid map for seed {seed} after "
            f"{self.config.max_generation_attempts} attempts: {last_errors[:3]}"
        )

    # ------------------------------------------------------------ generation

    def _generate_once(self, rng, visual_rng):
        yield "start"
        self._resolve_personality(rng)
        cfg = self.config
        self.drop_log = []
        self.accepted_stamps = set()
        self.spawn_gates = set()
        self.grid = MapGrid(cfg.grid_width, cfg.grid_height)
        self.rooms, self.graph = yield from self.iter_generate_network(rng)
        yield "network"
        if cfg.grow_combat_rooms:
            self._grow_combat_rooms()
        yield "room-growth"
        self._rasterize_rooms()
        yield "rooms"
        self.corridors = self.route_corridors(rng)
        yield "routes"
        self._rasterize_corridors()
        self._compute_doors()
        yield "corridors"
        self.spawn = self.start_room.center
        if not self.grid.is_walkable(*self.spawn):
            raise GenerationError("spawn is not walkable")
        self._compute_spawn_gates()
        yield "spawn-gates"
        self.stamped = []
        if cfg.stamp_templates:
            yield from self._stamp_templates(visual_rng)
        yield "stamped"
        # Gates are selected from the final walkable rim, like the legacy
        # compute_gates(): candidates that are not large-class reachable are
        # not presented as valid spawn gates.
        self.spawn_gates = self._valid_spawn_gates()
        yield "valid-spawn-gates"
        # Final proof: all large-class standable cells must be one connected
        # region containing doors/mouths, required room centers, spawn and
        # the validated enemy spawn gates.
        required = self.required_large_cells()
        yield "required-cells"
        errors = validate_clearance(self.grid, self.spawn)
        yield "clearance"
        errors += self._spawn_gate_errors()
        yield "spawn-gate-validation"
        errors += validate_large_region(self.grid, self.spawn, required)
        yield "large-region"
        if errors:
            raise GenerationError(f"clearance/region validation failed: {errors[:2]}")
        yield "validated"

    def _resolve_personality(self, rng):
        choice = self.base_config.personality
        if choice == "hybrid":
            choice = rng.choice(list(PERSONALITY_PRESETS.keys()))
        self.personality = choice
        preset = PERSONALITY_PRESETS.get(choice, {})
        self.config = replace(self.base_config, **preset)

    @staticmethod
    def _intersects_with_padding(a, b, padding):
        ax, ay, aw, ah = a
        bx, by, bw, bh = b
        return (ax - padding < bx + bw and bx < ax + aw + padding
                and ay - padding < by + bh and by < ay + ah + padding)

    def _fits(self, x, y, w, h, rooms):
        candidate = (x, y, w, h)
        return not any(self._intersects_with_padding(
            candidate, (r.x, r.y, r.w, r.h), self.config.room_padding) for r in rooms)

    def _candidate_position(self, rng, parent, side, gap, w, h):
        """Position a new module just outside one side of the parent module.

        The offset along the edge is randomized so corridors can turn.
        """
        cfg = self.config
        px, py, pw, ph = parent.x, parent.y, parent.w, parent.h
        if side == "E":
            x = px + pw + gap
            y = py + rng.randint(-(h - 1), ph - 1)
        elif side == "W":
            x = px - gap - w
            y = py + rng.randint(-(h - 1), ph - 1)
        elif side == "S":
            y = py + ph + gap
            x = px + rng.randint(-(w - 1), pw - 1)
        else:  # N
            y = py - gap - h
            x = px + rng.randint(-(w - 1), pw - 1)
        if x < 1 or y < 1 or x + w > cfg.grid_width - 1 or y + h > cfg.grid_height - 1:
            return None
        return (x, y)

    def _native_room_size(self):
        """Return the native template footprint, or None for plain maps."""
        cfg = self.config
        # A single start room has no combat template to fit.
        if cfg.room_count == 1 or not cfg.stamp_templates or not cfg.grow_combat_rooms:
            return None
        key = cfg.template_override or template_for_wave(cfg.wave, "boss")
        if key not in TEMPLATES:
            raise GenerationError(f"unknown template override: {key}")
        template = TEMPLATES[key]
        return template["min_room_width"], template["min_room_height"]

    def generate_network(self, rng):
        """Synchronous compatibility wrapper for network generation."""
        iterator = self.iter_generate_network(rng)
        while True:
            try:
                next(iterator)
            except StopIteration as stop:
                return stop.value

    def iter_generate_network(self, rng):
        """Generate modules, yielding every 16 placement attempts."""
        cfg = self.config
        native_size = self._native_room_size()
        width_min, width_max = cfg.room_width_min, cfg.room_width_max
        height_min, height_max = cfg.room_height_min, cfg.room_height_max
        if native_size:
            # Room types are assigned after the network is built. Use the
            # native footprint for every module so whichever module becomes
            # the spawn/arena/boss room can satisfy the template minimum.
            width_min = max(width_min, native_size[0])
            width_max = max(width_max, width_min)
            height_min = max(height_min, native_size[1])
            height_max = max(height_max, height_min)
        if cfg.room_count > 0:
            target = min(cfg.room_count, MAX_ROOMS)
        else:
            target = rng.randint(cfg.room_count_min, cfg.room_count_max)
        target = max(1, target)

        rooms = []
        graph = MapGraph()
        used_sides = {}  # room.id -> set of sides already used for growth
        sealed = set()   # ids of optional modules with no connections

        # First module near a random corner: the spawn is never mid-map.
        w = rng.randint(width_min, width_max)
        h = rng.randint(height_min, height_max)
        corner = rng.choice(["NW", "NE", "SW", "SE"])
        margin = rng.randint(1, 3)
        if corner in ("NW", "SW"):
            x = margin
        else:
            x = cfg.grid_width - w - 1 - margin
        if corner in ("NW", "NE"):
            y = margin
        else:
            y = cfg.grid_height - h - 1 - margin
        x = max(1, min(cfg.grid_width - w - 2, x))
        y = max(1, min(cfg.grid_height - h - 2, y))
        first = Room(0, x, y, w, h, room_type="start", required=True)
        rooms.append(first)
        used_sides[first.id] = set()
        chain_end = first

        gap_lo = max(cfg.corridor_gap_min, cfg.room_padding)
        gap_hi = max(cfg.corridor_gap_max, gap_lo)

        max_attempts = target * 300
        attempts = 0
        while len(rooms) < target and attempts < max_attempts:
            attempts += 1
            if attempts % 16 == 0:
                yield f"network-attempt-{attempts}"
            if cfg.chain:
                if graph.degree(chain_end) >= 4:
                    break
                parent = chain_end
            else:
                growable = [r for r in rooms
                            if r.id not in sealed and graph.degree(r) < 4]
                if not growable:
                    break
                parent = rng.choice(growable)

            free_sides = [s for s in DIRECTIONS if s not in used_sides[parent.id]]
            if not free_sides:
                if cfg.chain:
                    break
                continue
            side = rng.choice(free_sides)
            gap = rng.randint(gap_lo, gap_hi)

            if attempts > target * 100:
                w, h = width_min, height_min
            else:
                w = rng.randint(width_min, width_max)
                h = rng.randint(height_min, height_max)

            pos = self._candidate_position(rng, parent, side, gap, w, h)
            if pos is None or not self._fits(pos[0], pos[1], w, h, rooms):
                continue

            room = Room(len(rooms), pos[0], pos[1], w, h)
            rooms.append(room)
            used_sides[room.id] = set()

            if (len(rooms) > 1 and len(sealed) < cfg.max_sealed_rooms
                    and rng.random() < cfg.optional_room_chance):
                # Sealed module: placed nearby but never connected.
                room.required = False
                sealed.add(room.id)
            else:
                room.required = True
                graph.add_edge((parent, room, side, OPPOSITE[side]))
                used_sides[parent.id].add(side)
                used_sides[room.id].add(OPPOSITE[side])
                chain_end = room

        if len(rooms) < target:
            raise GenerationError(f"growth stalled at {len(rooms)}/{target} rooms")

        # Spawn room: the most peripheral connected module - a dead-end
        # farthest from the layout centroid when possible - so the player
        # always starts at the edge of the map, never mid-map.
        connected_rooms = [r for r in rooms if r.id not in sealed]
        cx = sum(r.center[0] for r in connected_rooms) / len(connected_rooms)
        cy = sum(r.center[1] for r in connected_rooms) / len(connected_rooms)
        leaves = [r for r in connected_rooms if graph.degree(r) <= 1]
        candidates = leaves if leaves else connected_rooms
        start = max(candidates,
                    key=lambda r: (r.center[0] - cx) ** 2 + (r.center[1] - cy) ** 2)
        self.start_room = start

        # Boss room: the connected module farthest from the spawn.
        others = [r for r in connected_rooms if r is not start]
        boss = None
        if others:
            sx, sy = start.center
            boss = max(others,
                       key=lambda r: abs(r.center[0] - sx) + abs(r.center[1] - sy))

        types = list(ROOM_TYPE_WEIGHTS.keys())
        weights = list(ROOM_TYPE_WEIGHTS.values())
        for room in rooms:
            if room.id in sealed:
                room.room_type = "treasure"  # sealed vaults
                room.required = False
            elif room is start:
                room.room_type = "start"
                room.required = True
            elif room is boss:
                room.room_type = "boss"
                room.required = True
            else:
                room.room_type = rng.choices(types, weights=weights)[0]
                room.required = True

        # Extra loop edges between nearby connected modules (short routes).
        if not cfg.chain:
            linked = [r for r in rooms if r.id not in sealed]
            pairs = [(a, b) for i, a in enumerate(linked) for b in linked[i + 1:]
                     if not graph.has_edge(a, b)]
            rng.shuffle(pairs)
            for a, b in pairs:
                if rng.random() >= cfg.loop_probability:
                    continue
                if graph.degree(a) >= 4 or graph.degree(b) >= 4:
                    continue
                ac, bc = a.center, b.center
                if abs(ac[0] - bc[0]) + abs(ac[1] - bc[1]) > cfg.loop_max_distance:
                    continue
                graph.add_edge(self._make_edge(rng, a, b))

        return rooms, graph

    def _rasterize_rooms(self):
        for room in self.rooms:
            for (x, y) in room.cells():
                self.grid.set(x, y, ROOM)

    def _room_at(self, x, y):
        for room in self.rooms:
            if room.contains(x, y):
                return room
        return None

    def _make_edge(self, rng, a, b):
        ac, bc = a.center, b.center
        dx, dy = bc[0] - ac[0], bc[1] - ac[1]
        if abs(dx) >= abs(dy):
            side_a = "E" if dx >= 0 else "W"
        else:
            side_a = "S" if dy >= 0 else "N"
        if rng.random() < 0.25:
            side_a = rng.choice(list(DIRECTIONS.keys()))
        side_b = OPPOSITE[side_a] if rng.random() < 0.75 else rng.choice(list(DIRECTIONS.keys()))
        return (a, b, side_a, side_b)

    # --------------------------------------------------------------- routing

    @staticmethod
    def _h_line(x1, x2, y):
        step = 1 if x2 >= x1 else -1
        return [(x, y) for x in range(x1, x2 + step, step)]

    @staticmethod
    def _v_line(y1, y2, x):
        step = 1 if y2 >= y1 else -1
        return [(x, y) for y in range(y1, y2 + step, step)]

    @staticmethod
    def _join(*parts):
        path = []
        for part in parts:
            for cell in part:
                if not path or path[-1] != cell:
                    path.append(cell)
        return path

    def _candidate_paths(self, rng, start, end):
        (sx, sy), (ex, ey) = start, end
        paths = []
        if sx == ex or sy == ey:
            paths.append(self._join(self._h_line(sx, ex, sy), self._v_line(sy, ey, ex)))
        else:
            paths.append(self._join(self._h_line(sx, ex, sy), self._v_line(sy, ey, ex)))
            paths.append(self._join(self._v_line(sy, ey, sx), self._h_line(sx, ex, ey)))
            midx = rng.randint(min(sx, ex), max(sx, ex))
            paths.append(self._join(self._h_line(sx, midx, sy),
                                    self._v_line(sy, ey, midx),
                                    self._h_line(midx, ex, ey)))
            midy = rng.randint(min(sy, ey), max(sy, ey))
            paths.append(self._join(self._v_line(sy, midy, sx),
                                    self._h_line(sx, ex, midy),
                                    self._v_line(midy, ey, ex)))
        rng.shuffle(paths)
        return paths

    def _path_clear(self, path, room_a, room_b):
        for (x, y) in path:
            if not self.grid.in_bounds(x, y):
                return False
            if self.grid.get(x, y) == ROOM:
                owner = self._room_at(x, y)
                if owner not in (room_a, room_b):
                    return False
        return True

    def _route_with_retries(self, rng, a, side_a, b, side_b):
        for _ in range(self.config.max_routing_attempts):
            edge_a = rng.choice(a.edge_cells(side_a))
            edge_b = rng.choice(b.edge_cells(side_b))
            start = a.outside_cell(side_a, edge_a)
            end = b.outside_cell(side_b, edge_b)
            for path in self._candidate_paths(rng, start, end):
                if self._path_clear(path, a, b):
                    return path
        return None

    def route_corridors(self, rng):
        corridors = []
        for (a, b, side_a, side_b) in self.graph.edges:
            path = self._route_with_retries(rng, a, side_a, b, side_b)
            if path is None:
                raise GenerationError(f"could not route corridor {a.id}->{b.id}")
            corridors.append(path)
        return corridors

    def _rasterize_corridors(self):
        """Rasterize corridors with the configured width (default 2 cells).

        Each path cell also claims `corridor_width - 1` cells to one
        perpendicular side (right side of travel). At turns BOTH segment
        directions are applied, so the turn keeps its width instead of
        pinching to one cell. Width 1 reproduces the old behaviour exactly.
        """
        width = max(1, self.config.corridor_width)
        for path in self.corridors:
            for i, (x, y) in enumerate(path):
                if self.grid.get(x, y) == EMPTY:
                    self.grid.set(x, y, CORRIDOR)
                directions = set()
                if i > 0:
                    directions.add(self._step_direction(path[i - 1], (x, y)))
                if i + 1 < len(path):
                    directions.add(self._step_direction((x, y), path[i + 1]))
                for (dx, dy) in directions:
                    px, py = (0, 1) if dx != 0 else (1, 0)
                    for k in range(1, width):
                        cx, cy = x + px * k, y + py * k
                        if self.grid.get(cx, cy) == EMPTY:
                            self.grid.set(cx, cy, CORRIDOR)

    @staticmethod
    def _step_direction(a, b):
        return (int(math.copysign(1, b[0] - a[0])) if b[0] != a[0] else 0,
                int(math.copysign(1, b[1] - a[1])) if b[1] != a[1] else 0)

    def _compute_doors(self):
        """One door per corridor endpoint - never whole strips of wall.

        Doors are derived from corridor path endpoints, so a corridor
        running parallel along a room wall does not light up every
        adjacent wall tile.
        """
        self.doors = set()
        for path in self.corridors:
            for endpoint in (path[0], path[-1]):
                x, y = endpoint
                for dx, dy in DIRECTIONS.values():
                    if self.grid.get(x + dx, y + dy) == ROOM:
                        self.doors.add((x + dx, y + dy))


    # ------------------------------------------------------- legacy templates

    def _compute_spawn_gates(self):
        """Collect edge-gate candidates; final gates are validated later.

        Like legacy compute_gates(), candidates come from room rims and are
        filtered by walkability after obstacles are rasterized. Every edge
        cell is a candidate; the final spawn_gates set contains only cells
        in the large-class connected region. Enemy spawning itself is still
        unchanged until the spawn step.
        """
        rooms = [room for room in self.rooms
                 if room.room_type != "start" and room.required]
        if not rooms:
            rooms = [room for room in self.rooms if room.required] or self.rooms
        self.spawn_gate_candidates = {}
        self.spawn_gates = set()
        for room in rooms:
            candidates = set()
            for side in DIRECTIONS:
                candidates.update(room.edge_cells(side))
            self.spawn_gate_candidates[room.id] = {
                cell for cell in candidates if self.grid.is_walkable(*cell)}

    def _valid_spawn_gates(self):
        """Candidate rim cells reachable by the large class from spawn."""
        region = (reachable_cells(self.grid, self.spawn, LARGE_LANE)
                  & standable_cells(self.grid, LARGE_LANE))
        return {cell for candidates in self.spawn_gate_candidates.values()
                for cell in candidates if cell in region}

    def _spawn_gate_errors(self):
        """Require at least one validated gate in every candidate room."""
        valid = self._valid_spawn_gates()
        errors = []
        for room_id, candidates in self.spawn_gate_candidates.items():
            if candidates and not candidates & valid:
                errors.append(
                    f"large lane: no valid spawn gate in room {room_id}")
        return errors

    def _validate_for_stamp(self, baseline, required):
        """Clearance plus spawn-gate coverage for one stamping attempt."""
        errors = validate_clearance(self.grid, self.spawn,
                                    lanes=(LARGE_LANE,), baseline=baseline,
                                    required_cells=required)
        errors += self._spawn_gate_errors()
        return errors

    def required_large_cells(self):
        """Cells that must belong to the one large-class connected region."""
        required = {self.spawn}
        required.update(self.doors)  # room-side doors
        for room in self.rooms:
            if room.required:
                required.add(room.center)
        for path in self.corridors:
            required.add(path[0])  # corridor mouths / edge-gate candidates
            required.add(path[-1])
        required.update(self.spawn_gates)
        return {cell for cell in required if self.grid.in_bounds(*cell)}

    def _grow_combat_rooms(self):
        """Grow arena/boss rooms to the template's native minimum.

        Native sizing normally happens while the network is built. This pass
        also covers custom configurations and verifies the guarantee before
        corridors are routed. If a layout cannot provide the minimum, its
        generation attempt is rejected instead of silently stamping a small
        room. Plain maps keep the previous opportunistic growth behavior.
        """
        cfg = self.config
        native_size = self._native_room_size()
        for room in self.rooms:
            if room.room_type not in ("arena", "boss"):
                continue
            others = [r for r in self.rooms if r is not room]
            if native_size:
                target_w = max(room.w, native_size[0])
                target_h = max(room.h, native_size[1])
                width_step = 1
            else:
                target_w = cfg.combat_room_width_max
                target_h = cfg.combat_room_height_max
                width_step = 2
            growth_steps = target_w + target_h + 1 if native_size else 8
            for _ in range(growth_steps):
                grew = False
                if room.w < target_w and room.w + width_step <= target_w:
                    new_w = room.w + width_step
                    if (room.x + new_w <= cfg.grid_width - 1
                            and self._fits(room.x, room.y, new_w, room.h, others)):
                        room.w = new_w
                        grew = True
                if room.h < target_h:
                    new_h = room.h + 1
                    if (room.y + new_h <= cfg.grid_height - 1
                            and self._fits(room.x, room.y, room.w, new_h, others)):
                        room.h = new_h
                        grew = True
                if not grew:
                    break
            if native_size and (room.w < target_w or room.h < target_h):
                raise GenerationError(
                    f"cannot grow room {room.id} to {target_w}x{target_h}")

    def _keepout_cells(self, room, expanded=False):
        """Cells that must stay clear: room centre, spawn, doors/mouths.

        exact mode keeps the required cells and corridor-mouth neighbors.
        expanded mode adds a 3x3 landing area around doors for the large
        class. Gate candidates are filtered after stamping instead of being
        forced to survive at one fixed midpoint.
        """
        keep = {room.center, self.spawn}
        keep.update(self.doors)
        if expanded:
            for (x, y) in self.doors:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        keep.add((x + dx, y + dy))
        for (x, y) in self.doors:
            for dx, dy in DIRECTIONS.values():
                cell = (x + dx, y + dy)
                if self.grid.get(*cell) == CORRIDOR:
                    keep.add(cell)
        return keep

    def _prune_non_defining(self, room, baseline, required, placed_records):
        """Synchronous compatibility wrapper for pruning repair."""
        iterator = self.iter_prune_non_defining(
            room, baseline, required, placed_records)
        while True:
            try:
                next(iterator)
            except StopIteration as stop:
                return stop.value

    def iter_prune_non_defining(self, room, baseline, required, placed_records):
        """Try repairs, yielding after each bounded validation trial.

        Only non-defining obstacles are candidates. A removal is kept only
        when it reduces the numeric clearance/gate error score; otherwise it
        is restored. The bound keeps pathological maps from triggering a
        long validation cascade during generation.
        """
        def score_now():
            return (clearance_error_score(
                        self.grid, self.spawn, baseline=baseline,
                        required_cells=required, lanes=(LARGE_LANE,))
                    + len(self._spawn_gate_errors()))

        errors = self._validate_for_stamp(baseline, required)
        score = score_now()
        yield "prune-check"
        if score == 0 or score > 6:
            return list(placed_records), errors
        remaining = list(placed_records)
        candidates = [item for item in reversed(remaining)
                      if not item["defining"]]
        trials = 0
        while candidates and score and trials < 4:
            item = candidates.pop(0)
            self.grid.clear_flags_in(item["cells"])
            trials += 1
            new_score = score_now()
            yield f"prune-trial-{trials}"
            if new_score < score:
                dropped = dict(item)
                dropped["reason"] = "validation_pruned"
                dropped["errors"] = self._validate_for_stamp(baseline, required)
                self.drop_log.append(dropped)
                remaining.remove(item)
                score = new_score
            else:
                restore_obstacle(self.grid, item)
        errors = self._validate_for_stamp(baseline, required)
        return remaining, errors

    def _stamp_templates(self, visual_rng):
        """Stamp wave templates into combat rooms with validation retries.

        For each arena/boss room: pick the template for this wave (or the
        dev override), try the four orientations in a visual-RNG order,
        and keep the first one whose clearance validation passes. A defining
        obstacle dropped by a keepout/overlap/cap rejects that orientation;
        obstacles removed by a failed validation are logged individually.
        If none works, fall back to an EMPTY room and log the reason.
        Template choice and orientation order use visual_rng (seed + 1001),
        never the layout RNG, so the logical layout stays deterministic.
        """
        cfg = self.config
        baseline = baseline_unreachable(self.grid, self.spawn,
                                        lanes=(LARGE_LANE,))
        required = self.required_large_cells()
        if any(baseline.values()):
            logger.warning("seed %s: baseline map already has unreachable "
                           "cells before stamping", self.seed)
        yield "stamp-baseline"
        for room in self.rooms:
            if room.room_type not in ("arena", "boss"):
                continue
            key = cfg.template_override or template_for_wave(cfg.wave, room.room_type)
            if key is None:
                continue
            if key not in TEMPLATES:
                raise GenerationError(f"unknown template override: {key}")
            template = TEMPLATES[key]
            room_cells = set(room.cells())
            orientations = list(ORIENTATIONS)
            visual_rng.shuffle(orientations)
            stamped = False
            for orientation in orientations:
                # Try the least destructive keepout first. Expanded door
                # landings are a fallback for validation, never a reason to
                # accept a stamp that lost a defining obstacle.
                for expanded in (False, True):
                    keepout_mode = "expanded" if expanded else "exact"
                    yield f"stamp-attempt-{room.id}-{orientation}-{keepout_mode}"
                    self.grid.clear_flags_in(room_cells)
                    keepouts = self._keepout_cells(room, expanded=expanded)
                    drop_start = len(self.drop_log)
                    placed_records = []
                    placed = stamp_template(
                        self.grid, room, template, orientation, keepouts,
                        drop_log=self.drop_log, placed_log=placed_records,
                        template_key=key, keepout_mode=keepout_mode)
                    attempt_drops = self.drop_log[drop_start:]
                    defining_dropped = any(item["defining"]
                                           for item in attempt_drops)
                    if defining_dropped:
                        self.grid.clear_flags_in(room_cells)
                        logger.info("seed %s room %s: %s/%s rejected because "
                                    "a defining obstacle was dropped",
                                    self.seed, room.id, orientation, keepout_mode)
                        break  # expanded keepouts are a superset; try next orientation
                    if placed == 0:
                        break
                    errors = self._validate_for_stamp(baseline, required)
                    remaining = placed_records
                    if errors:
                        remaining, errors = yield from self.iter_prune_non_defining(
                            room, baseline, required, placed_records)
                    if errors:
                        # Every obstacle still present is a validation drop.
                        # Earlier pruned records already have their own reason.
                        for item in remaining:
                            dropped = dict(item)
                            dropped["reason"] = "validation_failed"
                            dropped["errors"] = list(errors)
                            self.drop_log.append(dropped)
                            logger.info(
                                "drop %s room %s %s/%s obstacle %d (%s): "
                                "validation_failed: %s",
                                key, room.id, orientation, keepout_mode,
                                item["index"], item["kind"], errors[:1])
                        self.grid.clear_flags_in(room_cells)
                        logger.info("seed %s room %s: %s/%s failed: %s",
                                    self.seed, room.id, orientation,
                                    keepout_mode, errors[:1])
                        if not expanded and any(
                                "required cells unreachable" in error
                                or "no valid spawn gate" in error
                                for error in errors):
                            continue  # expanded door landing may fix access
                        break
                    placed = len(remaining)
                    stamped = True
                    self.accepted_stamps.add(
                        (room.id, key, orientation, keepout_mode))
                    self.stamped.append((room.id, key, orientation, placed))
                    logger.info("seed %s room %s: stamped %s (%s/%s), "
                                "%d obstacles", self.seed, room.id, key,
                                orientation, keepout_mode, placed)
                    break
                if stamped:
                    break
            if not stamped:
                self.grid.clear_flags_in(room_cells)
                logger.warning(
                    "seed %s room %s: template %s failed validation in all "
                    "orientations; fell back to an EMPTY room",
                    self.seed, room.id, key)
            yield f"stamp-room-{room.id}"
        yield "stamp-done"


# ---------------------------------------------------------------- validation

class MapValidator:
    def __init__(self, grid, rooms, spawn):
        self.grid = grid
        self.rooms = rooms
        self.spawn = spawn

    def validate(self):
        errors = []
        errors += self._check_rooms()
        errors += self._check_connectivity()
        errors += self._check_dangling_corridors()
        return errors

    def _check_rooms(self):
        errors = []
        grid = self.grid
        for room in self.rooms:
            if not (0 <= room.x and 0 <= room.y
                    and room.x + room.w <= grid.width
                    and room.y + room.h <= grid.height):
                errors.append(f"room {room.id} outside map bounds")
        for i, a in enumerate(self.rooms):
            for b in self.rooms[i + 1:]:
                if (a.x < b.x + b.w and b.x < a.x + a.w
                        and a.y < b.y + b.h and b.y < a.y + a.h):
                    errors.append(f"rooms {a.id} and {b.id} overlap")
        if not grid.is_walkable(*self.spawn):
            errors.append("spawn is not walkable")
        return errors

    def _components(self):
        grid = self.grid
        comp_id = {}
        components = []
        for y in range(grid.height):
            for x in range(grid.width):
                if grid.get(x, y) in WALKABLE and (x, y) not in comp_id:
                    cid = len(components)
                    cells = []
                    queue = deque([(x, y)])
                    comp_id[(x, y)] = cid
                    while queue:
                        cx, cy = queue.popleft()
                        cells.append((cx, cy))
                        for dx, dy in DIRECTIONS.values():
                            neighbor = (cx + dx, cy + dy)
                            if grid.is_walkable(*neighbor) and neighbor not in comp_id:
                                comp_id[neighbor] = cid
                                queue.append(neighbor)
                    components.append(cells)
        return comp_id, components

    def _component_labels(self):
        """Return (label_at, count); label_at(x, y) -> component id or None.

        Uses NumPy vectorized flood-fill when available (fast on large
        grids), otherwise the pure-Python BFS implementation.
        """
        if np is not None:
            return self._component_labels_numpy()
        comp_id, components = self._components()
        return (lambda x, y: comp_id.get((x, y))), len(components)

    def _component_labels_numpy(self):
        walkable = self.grid.walkable_mask()
        labels = np.full(walkable.shape, -1, dtype=np.int32)
        ys, xs = np.nonzero(walkable)
        count = 0
        for y, x in zip(ys.tolist(), xs.tolist()):
            if labels[y, x] != -1:
                continue
            frontier = np.zeros(walkable.shape, dtype=bool)
            frontier[y, x] = True
            while frontier.any():
                labels[frontier] = count
                expanded = np.zeros_like(frontier)
                expanded[1:, :] |= frontier[:-1, :]
                expanded[:-1, :] |= frontier[1:, :]
                expanded[:, 1:] |= frontier[:, :-1]
                expanded[:, :-1] |= frontier[:, 1:]
                frontier = expanded & walkable & (labels == -1)
            count += 1

        def label_at(x, y):
            if not self.grid.in_bounds(x, y):
                return None
            value = labels[y, x]
            return int(value) if value >= 0 else None

        return label_at, count

    def _check_connectivity(self):
        errors = []
        label_at, count = self._component_labels()
        if label_at(*self.spawn) is None:
            return ["spawn not in any walkable component"]
        spawn_comp = label_at(*self.spawn)
        room_comp = {}
        for room in self.rooms:
            room_comp[room.id] = label_at(*room.center)
            if room.required and room_comp[room.id] != spawn_comp:
                errors.append(
                    f"required room {room.id} ({room.room_type}) unreachable from spawn")
        for cid in range(count):
            if not any(room_comp.get(room.id) == cid for room in self.rooms):
                errors.append(f"walkable component {cid} contains no room")
        return errors

    def _check_dangling_corridors(self):
        errors = []
        grid = self.grid
        for y in range(grid.height):
            for x in range(grid.width):
                if grid.get(x, y) != CORRIDOR:
                    continue
                neighbors = [(x + dx, y + dy) for dx, dy in DIRECTIONS.values()]
                walkable_neighbors = [n for n in neighbors if grid.is_walkable(*n)]
                touches_room = any(grid.get(*n) == ROOM for n in neighbors)
                if len(walkable_neighbors) <= 1 and not touches_room:
                    errors.append(f"dangling corridor endpoint at {(x, y)}")
        return errors


# ------------------------------------------------------------------ self test

FLAG_CHARS = {
    "wall": "#", "pillar": "O", "cover": "=",
    "destructible_crate": "C", "destructible_barrel": "B", "hazard": "~",
}


def _ascii_map(generator, crop=None):
    grid = generator.grid
    if crop is None:
        x0, y0, x1, y1 = 0, 0, grid.width, grid.height
    else:
        x0, y0, x1, y1 = crop
    lines = []
    for y in range(y0, y1):
        row = []
        for x in range(x0, x1):
            cell = grid.get(x, y)
            flag = grid.flag_at(x, y)
            if (x, y) == generator.spawn:
                row.append("P")
            elif (x, y) in generator.doors:
                row.append("D")
            elif flag is not None:
                row.append(FLAG_CHARS.get(flag.kind, "?"))
            elif cell == ROOM:
                row.append(" ")
            elif cell == CORRIDOR:
                row.append(".")
            else:
                row.append("#")
        lines.append("".join(row))
    return "\n".join(lines)


def _room_crop(generator, room, margin=2):
    return (max(0, room.x - margin), max(0, room.y - margin),
            min(generator.grid.width, room.x + room.w + margin),
            min(generator.grid.height, room.y + room.h + margin))


def _check_generated(generator, label, failures, layouts):
    errors = MapValidator(generator.grid, generator.rooms, generator.spawn).validate()
    errors += validate_clearance(generator.grid, generator.spawn)
    errors += validate_large_region(
        generator.grid, generator.spawn, generator.required_large_cells())
    if errors:
        failures.append(f"{label}: {errors[:3]}")
        return
    layouts.add(tuple(tuple(row) for row in generator.grid.cells))
    start = generator.spawn
    boss = next((r for r in generator.rooms if r.room_type == "boss"), None)
    if boss is not None and bfs_path(generator.grid, start, boss.center) is None:
        failures.append(f"{label}: no path start->boss")


def self_test(seeds_per_personality=50):
    personalities = ["linear", "branching", "complex", "compact", "extended", "hybrid"]
    total = 0
    failures = []
    layouts = set()

    for personality in personalities:
        for seed in range(seeds_per_personality):
            label = f"{personality}/seed {seed}"
            total += 1
            generator = MapGenerator(GeneratorConfig(personality=personality))
            try:
                generator.generate(seed)
            except RuntimeError as exc:
                failures.append(f"{label}: {exc}")
                continue
            _check_generated(generator, label, failures, layouts)
            again = MapGenerator(GeneratorConfig(personality=personality))
            again.generate(seed)
            if (again.grid.cells != generator.grid.cells
                    or flags_signature(again.grid) != flags_signature(generator.grid)
                    or again.spawn_gates != generator.spawn_gates
                    or again.accepted_stamps != generator.accepted_stamps):
                failures.append(f"{label}: not deterministic")

    # Wave scaling: formula and generated room counts.
    expected = {1: 1, 2: 2, 5: 3, 10: 5, 15: 7, 20: 10, 25: 12, 40: 15}
    for wave, want in expected.items():
        got = rooms_for_wave(wave)
        if got != want:
            failures.append(f"rooms_for_wave({wave}) = {got}, expected {want}")
    for wave in [1, 2, 5, 10, 15, 25, 40]:
        target = rooms_for_wave(wave)
        tolerance = min(2, target // 3)
        for seed in range(10):
            label = f"wave {wave}/seed {seed}"
            total += 1
            generator = MapGenerator(GeneratorConfig(room_count=target))
            try:
                generator.generate(seed)
            except RuntimeError as exc:
                failures.append(f"{label}: {exc}")
                continue
            _check_generated(generator, label, failures, layouts)
            count = len(generator.rooms)
            if not (target - tolerance <= count <= target):
                failures.append(f"{label}: {count} rooms, target {target} (+/-{tolerance})")

    # Template coverage: every legacy template must stamp at least once in
    # the sample seeds, and every generated map must pass the new clearance
    # validation (checked inside _check_generated).
    template_waves = {"foundry": 3, "reactor": 7, "depot": 13,
                      "killbox": 17, "boss": 10}
    seen_templates = set()
    for key, wave in template_waves.items():
        for seed in range(5):
            label = f"template {key}/wave {wave}/seed {seed}"
            total += 1
            generator = MapGenerator(GeneratorConfig(
                room_count=rooms_for_wave(wave), wave=wave))
            try:
                generator.generate(seed)
            except RuntimeError as exc:
                failures.append(f"{label}: {exc}")
                continue
            _check_generated(generator, label, failures, layouts)
            for (_room_id, stamped_key, _orientation, _placed) in generator.stamped:
                if stamped_key == key:
                    seen_templates.add(key)
    for key in template_waves:
        if key not in seen_templates:
            failures.append(f"template {key} never stamped in sample seeds")

    print(f"Generated and validated {total} maps "
          f"({len(layouts)} unique layouts): 6 personalities + 7 wave sizes "
          f"+ 5 template waves.")
    if failures:
        print(f"FAILURES ({len(failures)}):")
        for failure in failures[:20]:
            print("  " + failure)
        return 1
    print("All maps valid, connected where required, deterministic. PASS")
    return 0


if __name__ == "__main__":
    import sys
    if "--dump-templates" in sys.argv:
        # Full, uncropped ASCII maps: one seed per legacy template.
        import json
        show_drops = "--drop-log" in sys.argv
        logging.basicConfig(level=logging.INFO if show_drops else logging.WARNING)
        print("Legend: # wall  O pillar  = cover  C crate  B barrel  ~ hazard")
        print("        . corridor  (space) room floor  P spawn  D door")
        dumps = [(101, 3, "foundry"), (202, 7, "reactor"), (303, 13, "depot"),
                 (404, 17, "killbox"), (505, 10, "boss")]
        for seed, wave, key in dumps:
            gen = MapGenerator(GeneratorConfig(
                room_count=rooms_for_wave(wave), wave=wave))
            gen.generate(seed)
            print(f"\n=== seed={seed} wave={wave} template={key} "
                  f"stamped={gen.stamped} accepted={sorted(gen.accepted_stamps)} "
                  f"gates={len(gen.spawn_gates)} ===")
            print(_ascii_map(gen))
            if show_drops:
                print(f"DROP LOG ({len(gen.drop_log)} records):")
                for item in gen.drop_log:
                    print(json.dumps(item, sort_keys=True))
    elif "--seed" in sys.argv or "--wave" in sys.argv:
        seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 42
        wave = int(sys.argv[sys.argv.index("--wave") + 1]) if "--wave" in sys.argv else None
        config = GeneratorConfig(room_count=rooms_for_wave(wave), wave=wave) if wave else GeneratorConfig()
        gen = MapGenerator(config)
        gen.generate(seed)
        suffix = f" wave={wave} target={rooms_for_wave(wave)}" if wave else ""
        print(f"seed={seed} personality={gen.personality}{suffix} "
              f"rooms={len(gen.rooms)} corridors={len(gen.corridors)} "
              f"stamped={gen.stamped}")
        print(_ascii_map(gen))
    else:
        sys.exit(self_test())
