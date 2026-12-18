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

import math
import random
from collections import deque
from dataclasses import dataclass, replace
import heapq

try:
    import numpy as np
except ImportError:  # NumPy is an optional accelerator, not a requirement.
    np = None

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
    """Logical collision grid, independent of rendering."""

    def __init__(self, width, height, fill=EMPTY):
        self.width, self.height = width, height
        self.cells = [[fill] * width for _ in range(height)]

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def get(self, x, y):
        return self.cells[y][x] if self.in_bounds(x, y) else None

    def set(self, x, y, value):
        if self.in_bounds(x, y):
            self.cells[y][x] = value

    def is_walkable(self, x, y):
        return self.get(x, y) in WALKABLE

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
    if not grid.is_walkable(*start) or not grid.is_walkable(*goal):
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
            if not grid.is_walkable(*neighbor):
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

    # ------------------------------------------------------------------ API

    def generate(self, seed):
        """Generate a valid map for seed. Deterministic: same seed, same map."""
        last_errors = []
        for attempt in range(self.config.max_generation_attempts):
            attempt_seed = seed + 7919 * attempt
            rng = random.Random(attempt_seed)
            try:
                self._generate_once(rng)
                errors = MapValidator(self.grid, self.rooms, self.spawn).validate()
                if not errors:
                    self.seed = seed
                    return self
                last_errors = errors
            except GenerationError as exc:
                last_errors = [str(exc)]
        raise RuntimeError(
            f"No valid map for seed {seed} after "
            f"{self.config.max_generation_attempts} attempts: {last_errors[:3]}"
        )

    # ------------------------------------------------------------ generation

    def _generate_once(self, rng):
        self._resolve_personality(rng)
        cfg = self.config
        self.grid = MapGrid(cfg.grid_width, cfg.grid_height)
        self.rooms, self.graph = self.generate_network(rng)
        self._rasterize_rooms()
        self.corridors = self.route_corridors(rng)
        self._rasterize_corridors()
        self._compute_doors()
        self.spawn = self.start_room.center
        if not self.grid.is_walkable(*self.spawn):
            raise GenerationError("spawn is not walkable")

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

    def generate_network(self, rng):
        """Grow the module network from one start room via connection points."""
        cfg = self.config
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
        w = rng.randint(cfg.room_width_min, cfg.room_width_max)
        h = rng.randint(cfg.room_height_min, cfg.room_height_max)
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
                w, h = cfg.room_width_min, cfg.room_height_min
            else:
                w = rng.randint(cfg.room_width_min, cfg.room_width_max)
                h = rng.randint(cfg.room_height_min, cfg.room_height_max)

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

        tolerance = min(2, target // 3)
        if len(rooms) < max(1, target - tolerance):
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
        for path in self.corridors:
            for (x, y) in path:
                if self.grid.get(x, y) == EMPTY:
                    self.grid.set(x, y, CORRIDOR)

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

def _ascii_map(generator):
    grid = generator.grid
    lines = []
    for y in range(grid.height):
        row = []
        for x in range(grid.width):
            cell = grid.get(x, y)
            if (x, y) == generator.spawn:
                row.append("P")
            elif (x, y) in generator.doors:
                row.append("D")
            elif cell == ROOM:
                row.append(" ")
            elif cell == CORRIDOR:
                row.append(".")
            else:
                row.append("#")
        lines.append("".join(row))
    return "\n".join(lines)


def _check_generated(generator, label, failures, layouts):
    errors = MapValidator(generator.grid, generator.rooms, generator.spawn).validate()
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
            if again.grid.cells != generator.grid.cells:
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

    print(f"Generated and validated {total} maps "
          f"({len(layouts)} unique layouts): 6 personalities + 7 wave sizes.")
    if failures:
        print(f"FAILURES ({len(failures)}):")
        for failure in failures[:20]:
            print("  " + failure)
        return 1
    print("All maps valid, connected where required, deterministic. PASS")
    return 0


if __name__ == "__main__":
    import sys
    if "--seed" in sys.argv or "--wave" in sys.argv:
        seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 42
        wave = int(sys.argv[sys.argv.index("--wave") + 1]) if "--wave" in sys.argv else None
        config = GeneratorConfig(room_count=rooms_for_wave(wave)) if wave else GeneratorConfig()
        gen = MapGenerator(config)
        gen.generate(seed)
        suffix = f" wave={wave} target={rooms_for_wave(wave)}" if wave else ""
        print(f"seed={seed} personality={gen.personality}{suffix} "
              f"rooms={len(gen.rooms)} corridors={len(gen.corridors)}")
        print(_ascii_map(gen))
    else:
        sys.exit(self_test())
