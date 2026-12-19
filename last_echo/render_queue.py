"""Small deterministic queue for world objects that need depth sorting."""

from dataclasses import dataclass


ACTOR_LAYER = 0
PROP_LAYER = 1
WALL_LAYER = 2


@dataclass
class RenderItem:
    """One drawable object and the screen position of its feet."""

    depth: float
    layer: int
    kind: str
    data: object
    foot_anchor: tuple
    sequence: int = 0

    def sort_key(self):
        return (self.depth, self.layer, self.sequence)
