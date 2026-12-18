"""
LAST ECHO - Procedural Grid Network Generation
==============================================

A deterministic, seed-based generator for interconnected industrial
layouts: rectangular rooms of random sizes joined by narrow orthogonal
corridors with 90-degree turns. Pure logic - no Pygame dependency, so it
can be tested headless.

Algorithm
---------
1. ROOMS: seeded random non-overlapping rectangles on a logical grid,
   with configurable size ranges and minimum padding between rooms.
2. GRAPH: every *required* room is connected by a random spanning tree
   (Prim's algorithm with random edge choice). Extra edges add loops and
   alternative routes. The "linear" personality chains rooms instead of
   building a tree. A configurable share of rooms is *optional* and is
   deliberately left sealed - not every room is connected.
3. CORRIDORS: Manhattan routing between room edges. Candidate routes are
   L-shaped (horizontal-first / vertical-first) and Z-shaped (multi-turn),
   shuffled and collision-checked against other rooms and map bounds.
   Existing corridors may be reused. Failed routes fail the generation
   attempt, which is retried with a deterministically derived seed.
4. VALIDATION: BFS flood-fill over the collision grid ensures every
   required room is reachable from the spawn, no walkable component
   lacks a room, and no corridor dead-ends in empty space. Invalid maps
   are never accepted silently.

Map personalities (generation tendencies, not templates):
    linear    - chain of rooms, no loops
    branching - tree with dead ends, few loops
    complex   - many loops and alternative routes
    compact   - small grid, rooms close together, short corridors
    extended  - large grid, rooms far apart, long corridors
    hybrid    - randomly picks one of the above per generation

Usage:
    python mapgen.py                # self-test across seeds/personalities
    python mapgen.py --seed 42      # print one generated map as ASCII
"""

import random
from collections import deque
from dataclasses import dataclass, replace

EMPTY = 0
CORRIDOR = 1
ROOM = 2
SPECIAL = 3

WALKABLE = {CORRIDOR, ROOM, SPECIAL}

DIRECTIONS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}

ROOM_TYPE_WEIGHTS = {"arena": 5, "treasure": 2, "hub": 2, "lab": 1}

PERSONALITY_PRESETS = {
    "linear": {"loop_probability": 0.0, "chain": True, "room_padding": 2},
    "branching": {"loop_probability": 0.05, "chain": False, "room_padding": 2},
    "complex": {"loop_probability": 0.45, "chain": False, "room_padding": 2},
    "compact": {
        "loop_probability": 0.25, "chain": False, "room_padding": 1,
        "grid_width": 64, "grid_height": 48,
        "room_count_min": 10, "room_count_max": 16,
    },
    "extended": {
        "loop_probability": 0.15, "chain": False, "room_padding": 4,
        "grid_width": 128, "grid_height": 80,
        "room_count_min": 8, "room_count_max": 14,
    },
}


class GenerationError(Exception):
    """Raised when one generation attempt must be discarded."""


@dataclass
class GeneratorConfig:
    grid_width: int = 96
    grid_height: int = 64
    room_count_min: int = 8
    room_count_max: int = 16
    room_width_min: int = 4
    room_width_max: int = 10
    room_height_min: int = 4
    room_height_max: int = 8
    room_padding: int = 2
    chain: bool = False
    loop_probability: float = 0.25
    optional_room_chance: float = 0.15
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
        self.personality = self.config.personality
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
        self.rooms = self.generate_rooms(rng)
        self._rasterize_rooms()
        self.graph = self.generate_connection_graph(rng)
        self.corridors = self.route_corridors(rng)
        self._rasterize_corridors()
        self._compute_doors()
        self.spawn = self.rooms[0].center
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

    def generate_rooms(self, rng):
        cfg = self.config
        target = rng.randint(cfg.room_count_min, cfg.room_count_max)
        rooms = []
        for _ in range(target * 80):
            if len(rooms) >= target:
                break
            w = rng.randint(cfg.room_width_min, cfg.room_width_max)
            h = rng.randint(cfg.room_height_min, cfg.room_height_max)
            x = rng.randint(1, cfg.grid_width - w - 2)
            y = rng.randint(1, cfg.grid_height - h - 2)
            candidate = (x, y, w, h)
            if any(self._intersects_with_padding(candidate, (r.x, r.y, r.w, r.h),
                                                 cfg.room_padding) for r in rooms):
                continue
            rooms.append(Room(len(rooms), x, y, w, h))
        if len(rooms) < 2:
            raise GenerationError(f"only {len(rooms)} rooms placed")

        start = rooms[0]
        start.room_type = "start"
        start.required = True
        sx, sy = start.center
        boss = max(rooms[1:],
                   key=lambda r: abs(r.center[0] - sx) + abs(r.center[1] - sy))
        boss.room_type = "boss"
        boss.required = True
        types = list(ROOM_TYPE_WEIGHTS.keys())
        weights = list(ROOM_TYPE_WEIGHTS.values())
        for room in rooms:
            if room in (start, boss):
                continue
            room.room_type = rng.choices(types, weights=weights)[0]
            # Optional rooms are sealed: not every room is connected.
            room.required = rng.random() >= cfg.optional_room_chance
        return rooms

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

    def generate_connection_graph(self, rng):
        cfg = self.config
        graph = MapGraph()
        required = [r for r in self.rooms if r.required]

        chain = self.config.chain

        if chain and len(required) >= 2:
            order = required[:]
            rng.shuffle(order)
            for a, b in zip(order, order[1:]):
                graph.add_edge(self._make_edge(rng, a, b))
            return graph

        # Randomized Prim: random spanning tree guarantees connectivity.
        # in_tree is a list (not a set) so iteration order is deterministic.
        in_tree = [required[0]]
        in_tree_ids = {required[0].id}
        while len(in_tree) < len(required):
            candidates = [(a, b) for a in in_tree for b in required if b.id not in in_tree_ids]
            a, b = rng.choice(candidates)
            graph.add_edge(self._make_edge(rng, a, b))
            in_tree.append(b)
            in_tree_ids.add(b.id)

        # Extra edges: loops and alternative routes with controlled randomness.
        pairs = [(a, b) for i, a in enumerate(required) for b in required[i + 1:]
                 if not graph.has_edge(a, b)]
        rng.shuffle(pairs)
        max_distance = max(cfg.grid_width, cfg.grid_height) // 2
        for a, b in pairs:
            if rng.random() >= cfg.loop_probability:
                continue
            if graph.degree(a) >= 4 or graph.degree(b) >= 4:
                continue
            ac, bc = a.center, b.center
            if abs(ac[0] - bc[0]) + abs(ac[1] - bc[1]) > max_distance:
                continue
            graph.add_edge(self._make_edge(rng, a, b))
        return graph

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
                raise GenerationError(
                    f"could not route corridor {a.id}->{b.id}")
            corridors.append(path)
        return corridors

    def _rasterize_corridors(self):
        for path in self.corridors:
            for (x, y) in path:
                if self.grid.get(x, y) == EMPTY:
                    self.grid.set(x, y, CORRIDOR)

    def _compute_doors(self):
        self.doors = set()
        for y in range(self.grid.height):
            for x in range(self.grid.width):
                if self.grid.get(x, y) != CORRIDOR:
                    continue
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

    def _check_connectivity(self):
        errors = []
        comp_id, components = self._components()
        if self.spawn not in comp_id:
            return ["spawn not in any walkable component"]
        spawn_comp = comp_id[self.spawn]
        room_comp = {}
        for room in self.rooms:
            room_comp[room.id] = comp_id.get(room.center)
            if room.required and room_comp[room.id] != spawn_comp:
                errors.append(
                    f"required room {room.id} ({room.room_type}) unreachable from spawn")
        for cid in range(len(components)):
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


def self_test(seeds_per_personality=50):
    personalities = ["linear", "branching", "complex", "compact", "extended", "hybrid"]
    total = 0
    failures = []
    layouts = set()
    for personality in personalities:
        for seed in range(seeds_per_personality):
            generator = MapGenerator(GeneratorConfig(personality=personality))
            total += 1
            try:
                generator.generate(seed)
            except RuntimeError as exc:
                failures.append(f"{personality}/seed {seed}: {exc}")
                continue
            errors = MapValidator(generator.grid, generator.rooms, generator.spawn).validate()
            if errors:
                failures.append(f"{personality}/seed {seed}: {errors[:3]}")
                continue
            layouts.add(tuple(tuple(row) for row in generator.grid.cells))
            start = generator.rooms[0].center
            boss = next(r for r in generator.rooms if r.room_type == "boss")
            if bfs_path(generator.grid, start, boss.center) is None:
                failures.append(f"{personality}/seed {seed}: no path start->boss")
            # Determinism: same seed must reproduce the identical grid.
            again = MapGenerator(GeneratorConfig(personality=personality))
            again.generate(seed)
            if again.grid.cells != generator.grid.cells:
                failures.append(f"{personality}/seed {seed}: not deterministic")
    print(f"Generated and validated {total} maps "
          f"({len(layouts)} unique layouts) across {len(personalities)} personalities.")
    if failures:
        print(f"FAILURES ({len(failures)}):")
        for failure in failures[:20]:
            print("  " + failure)
        return 1
    print("All maps valid, connected where required, deterministic. PASS")
    return 0


if __name__ == "__main__":
    import sys
    if "--seed" in sys.argv:
        seed = int(sys.argv[sys.argv.index("--seed") + 1])
        gen = MapGenerator()
        gen.generate(seed)
        print(f"seed={seed} personality={gen.personality} "
              f"rooms={len(gen.rooms)} corridors={len(gen.corridors)}")
        print(_ascii_map(gen))
    else:
        sys.exit(self_test())
