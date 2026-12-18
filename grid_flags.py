"""Logical obstacle flags, template stamping and clearance validation.

Student explanation: the map grid stores floor/corridor cell types. On top
of that we keep a second, separate layer of FLAGS per cell (what kind of
obstacle is here, and what it blocks). Gameplay still uses the plain cell
types for now; the flags layer is the LOGICAL truth that validation and
(the later collision/raycast step) will use. Visual choices never change
these flags, so the layout stays deterministic per seed.

Clearance rule (approved G0 decision): a lane must be at least
2 * radius + margin cells wide for an enemy class. With PX_PER_TILE=48:
  small class (r=11px) -> 1 cell, brute (r=22px) and boss (r=30px) -> 2 cells.
Validation flood-fills from the spawn using that lane rule AFTER obstacles
are rasterized; it is not the old flat "3 tiles" rule.
"""

import math
from collections import deque
from dataclasses import dataclass

from constants import CLEARANCE_MARGIN, PX_PER_TILE


@dataclass
class CellFlags:
    kind: str
    blocks_move: bool
    blocks_shots: bool
    blocks_sight: bool
    hazard: bool = False
    destructible: bool = False
    hp: float = 0.0
    explosive: bool = False


# Logical meaning of each template kind. Destructibles block UNTIL destroyed;
# hazards are walkable but cost extra in pathfinding (cost handled later).
OBSTACLE_FLAGS = {
    "wall": dict(blocks_move=True, blocks_shots=True, blocks_sight=True),
    "pillar": dict(blocks_move=True, blocks_shots=True, blocks_sight=True),
    "cover": dict(blocks_move=True, blocks_shots=True, blocks_sight=False),
    "destructible_crate": dict(blocks_move=True, blocks_shots=True,
                               blocks_sight=True, destructible=True, hp=30.0),
    "destructible_barrel": dict(blocks_move=True, blocks_shots=True,
                                blocks_sight=True, destructible=True,
                                hp=12.0, explosive=True),
    "hazard": dict(blocks_move=False, blocks_shots=False, blocks_sight=False,
                   hazard=True),
}

# Radius classes in legacy pixels, converted to lane widths in cells.
SMALL_RADIUS_PX = 11.0   # crawler / Stalker class
BRUTE_RADIUS_PX = 22.0   # Brute class
BOSS_RADIUS_PX = 30.0    # Architect boss (about 0.63 tile radius)


def lane_for_radius(radius_px):
    """Lane width in whole cells: ceil(2 * radius + margin), at least 1."""
    radius_cells = radius_px / PX_PER_TILE
    return max(1, math.ceil(2 * radius_cells + CLEARANCE_MARGIN))


SMALL_LANE = lane_for_radius(SMALL_RADIUS_PX)  # 1 cell
LARGE_LANE = max(lane_for_radius(BRUTE_RADIUS_PX),
                 lane_for_radius(BOSS_RADIUS_PX))  # 2 cells
VALIDATION_LANES = (SMALL_LANE, LARGE_LANE)

ORIENTATIONS = ("normal", "mirror_x", "mirror_y", "rotate180")


def can_move(grid, a, b, lane):
    """True if an entity with the given lane width can step from a to b.

    lane 1: the destination cell just has to be traversable.
    lane 2: the destination cell plus one perpendicular neighbour on at
    least one side must be traversable - a 2-cell-wide band along the
    movement direction. This is the "lane >= 2*radius + margin" rule.
    """
    bx, by = b
    if not grid.is_traversable(bx, by):
        return False
    if lane <= 1:
        return True
    dx, dy = bx - a[0], by - a[1]
    if abs(dx) + abs(dy) != 1:
        return False
    if dx != 0:  # horizontal move -> the band runs vertically
        for side in (1, -1):
            if all(grid.is_traversable(bx, by + side * k) for k in range(lane)):
                return True
        return False
    # vertical move -> the band runs horizontally
    for side in (1, -1):
        if all(grid.is_traversable(bx + side * k, by) for k in range(lane)):
            return True
    return False


def reachable_cells(grid, start, lane):
    """Flood fill from start using the lane rule. Returns a set of cells."""
    seen = {start}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        x, y = current
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            neighbor = (x + dx, y + dy)
            if neighbor not in seen and can_move(grid, current, neighbor, lane):
                seen.add(neighbor)
                queue.append(neighbor)
    return seen


def standable_cells(grid, lane):
    """Cells where an entity of this lane class can actually stand.

    lane 1 (small enemies): every traversable cell.
    lane 2 (brute/boss): only cells that can be ENTERED with a 2-cell-wide
    band. A cell squeezed in a 1-cell gap between two obstacles is not
    walkable for the large class, so it is not part of its walkable area.
    """
    if lane <= 1:
        return {(x, y) for y in range(grid.height) for x in range(grid.width)
                if grid.is_traversable(x, y)}
    candidates = set()
    for y in range(grid.height):
        for x in range(grid.width):
            if not grid.is_traversable(x, y):
                continue
            cell = (x, y)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                neighbor = (x + dx, y + dy)
                if (grid.is_traversable(*neighbor)
                        and can_move(grid, neighbor, cell, lane)):
                    candidates.add(cell)
                    break
    return candidates


def unreachable_walkable(grid, start, lane):
    """Walkable cells (for this lane class) the flood fill could not reach."""
    reachable = reachable_cells(grid, start, lane)
    return sorted(standable_cells(grid, lane) - reachable)


def validate_clearance(grid, spawn, lanes=VALIDATION_LANES, baseline=None):
    """Return error strings if any walkable cell is unreachable.

    "Walkable" is per radius class: the small class must reach EVERY
    traversable cell; the large class must reach every cell it can stand
    in (cells in too-narrow gaps are not walkable for that class).

    baseline: optional {lane: set(cells)} of cells that were ALREADY
    unreachable before stamping. Those are ignored here (they are a map
    generation problem, not a template problem) so per-room retries only
    react to disconnections caused by the stamp itself.
    """
    errors = []
    for lane in lanes:
        unreachable = unreachable_walkable(grid, spawn, lane)
        if baseline is not None:
            skip = baseline.get(lane, set())
            unreachable = [cell for cell in unreachable if cell not in skip]
        if unreachable:
            errors.append(
                f"lane {lane}: {len(unreachable)} unreachable cells, "
                f"e.g. {unreachable[:5]}")
    return errors


def baseline_unreachable(grid, spawn, lanes=VALIDATION_LANES):
    """Snapshot unreachable cells before any template is stamped."""
    return {lane: set(unreachable_walkable(grid, spawn, lane)) for lane in lanes}


def orient_obstacle(ob, orientation):
    """Mirror/rotate a fractional obstacle inside the room (logical grid).

    Asymmetric legacy layouts may read better rotated 45 degrees in the
    isometric view, so retries can try mirrored variants. This changes ONLY
    the visual/logical stamp position, never the room's walkable connectivity
    rules - validation still has to pass afterwards.
    """
    fx, fy, fw, fh = ob["fx"], ob["fy"], ob["fw"], ob["fh"]
    if orientation in ("mirror_x", "rotate180"):
        fx = 1.0 - fx - fw
    if orientation in ("mirror_y", "rotate180"):
        fy = 1.0 - fy - fh
    return {"kind": ob["kind"], "fx": fx, "fy": fy, "fw": fw, "fh": fh}


def obstacle_cells(grid, room, ob):
    """Rasterize one fractional obstacle into room cells (at least 1 cell)."""
    x0 = room.x + ob["fx"] * room.w
    x1 = room.x + (ob["fx"] + ob["fw"]) * room.w
    y0 = room.y + ob["fy"] * room.h
    y1 = room.y + (ob["fy"] + ob["fh"]) * room.h
    ix0, ix1 = int(round(x0)), int(round(x1))
    iy0, iy1 = int(round(y0)), int(round(y1))
    if ix1 - ix0 < 1:
        ix1 = ix0 + 1  # thin cover still occupies one cell
    if iy1 - iy0 < 1:
        iy1 = iy0 + 1
    ix0 = max(room.x, ix0)
    ix1 = min(room.x + room.w, ix1)
    iy0 = max(room.y, iy0)
    iy1 = min(room.y + room.h, iy1)
    if ix1 <= ix0 or iy1 <= iy0:
        return []
    return [(x, y) for y in range(iy0, iy1) for x in range(ix0, ix1)]


def stamp_template(grid, room, template, orientation, keepouts,
                   max_obstacles=18):
    """Stamp one template into a room's flag layer.

    An obstacle is dropped entirely if it touches a keepout cell (room
    centre, spawn, doors/corridor mouths) or overlaps an existing flag -
    same philosophy as the legacy keepout filtering. Returns the number of
    obstacles placed (capped at max_obstacles).
    """
    placed = 0
    for ob in template["obstacles"]:
        if placed >= max_obstacles:
            break
        cells = obstacle_cells(grid, room, orient_obstacle(ob, orientation))
        if not cells:
            continue
        if set(cells) & keepouts:
            continue
        if any(grid.flag_at(x, y) is not None for x, y in cells):
            continue
        flags = OBSTACLE_FLAGS[ob["kind"]]
        for (x, y) in cells:
            grid.set_flag(x, y, CellFlags(kind=ob["kind"], **flags))
        placed += 1
    return placed


def flags_signature(grid):
    """Deterministic signature of the flag layer, for determinism tests."""
    signature = []
    for y in range(grid.height):
        for x in range(grid.width):
            flag = grid.flag_at(x, y)
            if flag is not None:
                signature.append((x, y, flag.kind))
    return tuple(signature)
