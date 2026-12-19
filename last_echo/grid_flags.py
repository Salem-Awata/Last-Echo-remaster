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

import logging
import math
from collections import deque
from dataclasses import dataclass

from last_echo.constants import CLEARANCE_MARGIN, PX_PER_TILE

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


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


def _traversable_cells(grid):
    """Cached set of cells open to movement for the current flag version."""
    cache = _clearance_cache(grid)
    key = ("traversable",)
    if key not in cache:
        cache[key] = {(x, y) for y in range(grid.height)
                      for x in range(grid.width)
                      if grid.is_traversable(x, y)}
    return cache[key]


def can_move(grid, a, b, lane, open_cells=None):
    """True if an entity with the given lane width can step from a to b.

    lane 1: the destination cell just has to be traversable.
    lane 2: the destination cell plus one perpendicular neighbour on at
    least one side must be traversable - a 2-cell-wide band along the
    movement direction. This is the "lane >= 2*radius + margin" rule.
    """
    bx, by = b
    if open_cells is None:
        open_cells = _traversable_cells(grid)
    if b not in open_cells:
        return False
    if lane <= 1:
        return True
    dx, dy = bx - a[0], by - a[1]
    if abs(dx) + abs(dy) != 1:
        return False
    if dx != 0:  # horizontal move -> the band runs vertically
        for side in (1, -1):
            if all((bx, by + side * k) in open_cells for k in range(lane)):
                return True
        return False
    # vertical move -> the band runs horizontally
    for side in (1, -1):
        if all((bx + side * k, by) in open_cells for k in range(lane)):
            return True
    return False


def _clearance_cache(grid):
    """Return a cache invalidated whenever the flag layer changes.

    Generation validates the same final grid several times (per-room retry,
    final clearance and region proof). Caching those flood fills avoids
    repeating the expensive work without changing any result.
    """
    version = getattr(grid, "flags_version", 0)
    cached = getattr(grid, "_clearance_cache", None)
    if cached is None or cached[0] != version:
        cached = (version, {})
        grid._clearance_cache = cached
    return cached[1]


def reachable_cells(grid, start, lane):
    """Flood fill from start using the lane rule. Returns a set of cells."""
    cache = _clearance_cache(grid)
    key = ("reachable", lane, start)
    if key in cache:
        return cache[key]
    seen = {start}
    queue = deque([start])
    open_cells = _traversable_cells(grid)
    while queue:
        current = queue.popleft()
        x, y = current
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            neighbor = (x + dx, y + dy)
            if neighbor not in seen and can_move(
                    grid, current, neighbor, lane, open_cells):
                seen.add(neighbor)
                queue.append(neighbor)
    cache[key] = seen
    return seen


def standable_cells(grid, lane):
    """Cells where an entity of this lane class can actually stand.

    lane 1 (small enemies): every traversable cell.
    lane 2 (brute/boss): only cells that can be ENTERED with a 2-cell-wide
    band. A cell squeezed in a 1-cell gap between two obstacles is not
    walkable for the large class, so it is not part of its walkable area.
    """
    cache = _clearance_cache(grid)
    key = ("standable", lane)
    if key in cache:
        return cache[key]
    if lane <= 1:
        candidates = set(_traversable_cells(grid))
        cache[key] = candidates
        return candidates
    open_cells = _traversable_cells(grid)
    candidates = set()
    for cell in open_cells:
        x, y = cell
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            neighbor = (x + dx, y + dy)
            if (neighbor in open_cells
                    and can_move(grid, neighbor, cell, lane, open_cells)):
                candidates.add(cell)
                break
    cache[key] = candidates
    return candidates


def unreachable_walkable(grid, start, lane):
    """Walkable cells (for this lane class) the flood fill could not reach."""
    reachable = reachable_cells(grid, start, lane)
    return sorted(standable_cells(grid, lane) - reachable)


def validate_clearance(grid, spawn, lanes=VALIDATION_LANES, baseline=None,
                       required_cells=None):
    """Return error strings if any walkable cell is unreachable.

    "Walkable" is per radius class: the small class must reach EVERY
    traversable cell; the large class must reach every cell it can stand
    in (cells in too-narrow gaps are not walkable for that class).

    baseline: optional {lane: set(cells)} of cells that were ALREADY
    unreachable before stamping. Those are ignored here (they are a map
    generation problem, not a template problem) so per-room retries only
    react to disconnections caused by the stamp itself.

    required_cells: optional important cells (doors, centers, spawn gates).
    They must be reachable from spawn at the large lane during each stamp
    attempt. The final map additionally uses validate_large_region() to
    prove that the whole large-class region is one component.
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
    if required_cells is not None and LARGE_LANE in lanes:
        reachable = reachable_cells(grid, spawn, LARGE_LANE)
        missing = sorted(set(required_cells) - reachable)
        if missing:
            errors.append(
                f"large lane required cells unreachable: {missing[:8]}")
    return errors


def large_region_components(grid):
    """Connected components of all large-class standable cells."""
    candidates = standable_cells(grid, LARGE_LANE)
    remaining = set(candidates)
    components = []
    while remaining:
        start = min(remaining)
        component = reachable_cells(grid, start, LARGE_LANE) & candidates
        # A standable start is always in its own component.
        component.add(start)
        components.append(component)
        remaining.difference_update(component)
    return components


def validate_large_region(grid, spawn, required_cells=None):
    """Prove one large-class region containing every required cell.

    This is deliberately stronger than a single flood fill from spawn: it
    rejects a second disconnected standable island even when spawn's
    component happens to contain all room centers.
    """
    components = large_region_components(grid)
    if not components:
        return ["large lane: no standable cells"]
    if len(components) != 1:
        sizes = sorted((len(component) for component in components), reverse=True)
        return [f"large lane: {len(components)} disconnected regions, sizes {sizes[:5]}"]
    region = components[0]
    required = set(required_cells or ())
    required.add(spawn)
    missing = sorted(required - region)
    if missing:
        return [f"large lane: required cells outside the connected region: {missing[:8]}"]
    return []


def baseline_unreachable(grid, spawn, lanes=VALIDATION_LANES):
    """Snapshot unreachable cells before any template is stamped."""
    return {lane: set(unreachable_walkable(grid, spawn, lane)) for lane in lanes}


def clearance_error_score(grid, spawn, baseline=None, required_cells=None,
                          lanes=VALIDATION_LANES):
    """Numeric validation error count used to guide bounded pruning."""
    score = 0
    for lane in lanes:
        unreachable = unreachable_walkable(grid, spawn, lane)
        if baseline is not None:
            skip = baseline.get(lane, set())
            unreachable = [cell for cell in unreachable if cell not in skip]
        score += len(unreachable)
    if required_cells is not None:
        reachable = reachable_cells(grid, spawn, LARGE_LANE)
        score += len(set(required_cells) - reachable)
    return score


def restore_obstacle(grid, record):
    """Restore a placed obstacle after a speculative pruning trial."""
    flags = OBSTACLE_FLAGS[record["kind"]]
    for (x, y) in record["cells"]:
        grid.set_flag(x, y, CellFlags(kind=record["kind"], **flags))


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
    oriented = dict(ob)  # preserve defining/metadata fields
    oriented.update({"fx": fx, "fy": fy, "fw": fw, "fh": fh})
    return oriented


def obstacle_cells(grid, room, ob):
    """Rasterize one fractional obstacle into room cells (at least 1 cell).

    Each edge is rounded independently, then a thin rectangle is expanded
    to one cell. Thus a 16 px cover or a 20-26 px wall occupies a whole
    logical cell even when its fractional size is less than one cell; this
    can narrow a lane by a full cell and is why clearance is validated
    after rasterization rather than from the authored pixel dimensions.
    """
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
                   max_obstacles=18, drop_log=None, placed_log=None,
                   template_key=None, keepout_mode="exact"):
    """Stamp one template into a room's flag layer.

    An obstacle is dropped entirely if it touches a keepout cell (room
    centre, spawn, doors/corridor mouths) or overlaps an existing flag -
    same philosophy as the legacy keepout filtering. Returns the number of
    obstacles placed (capped at max_obstacles).

    drop_log and placed_log are optional structured lists. Every rejected
    obstacle gets a record with its reason; placed records let the caller
    log obstacles removed later when validation rejects an orientation.
    Defining obstacles are marked in the records so the caller can reject
    a gutted template instead of accepting it.
    """
    placed = 0
    template_name = template_key or template.get("name", "unknown")

    def record(ob, index, reason, cells=None):
        item = {
            "template": template_name,
            "room": room.id,
            "orientation": orientation,
            "keepout_mode": keepout_mode,
            "index": index,
            "kind": ob["kind"],
            "defining": bool(ob.get("defining", False)),
            "reason": reason,
        }
        if cells is not None:
            item["cells"] = list(cells)
        if drop_log is not None and reason != "placed":
            drop_log.append(item)
        if placed_log is not None and reason == "placed":
            placed_log.append(item)
        if reason != "placed":
            logger.info("drop %s room %s %s obstacle %d (%s): %s",
                        template_name, room.id, orientation, index,
                        ob["kind"], reason)
        return item

    for index, ob in enumerate(template["obstacles"]):
        if placed >= max_obstacles:
            record(ob, index, "obstacle_cap")
            continue
        cells = obstacle_cells(grid, room, orient_obstacle(ob, orientation))
        if not cells:
            record(ob, index, "empty_raster")
            continue
        if set(cells) & keepouts:
            record(ob, index, "keepout", cells)
            continue
        if any(grid.flag_at(x, y) is not None for x, y in cells):
            record(ob, index, "overlap", cells)
            continue
        flags = OBSTACLE_FLAGS[ob["kind"]]
        for (x, y) in cells:
            grid.set_flag(x, y, CellFlags(kind=ob["kind"], **flags))
        record(ob, index, "placed", cells)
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
