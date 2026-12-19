"""Small cached pixel figures for enemy rendering."""
from functools import lru_cache
from dataclasses import dataclass
import pygame
from last_echo.character_sprites import enemy_image

ENEMY_COLORS = {
    "stalker": (193, 65, 87),
    "brute": (194, 111, 58),
    "phantom": (145, 105, 223),
    "ravager": (215, 65, 65),
    "ranger": (72, 174, 193),
    "architect": (205, 48, 79),
}


def enemy_kind(wave, index):
    if wave % 5 == 0 and index == 0:
        return "architect"
    kinds = ("stalker", "brute", "ranger", "phantom", "ravager")
    unlocked = min(len(kinds), 1 + (wave - 1) // 3)
    return kinds[index % unlocked]


@lru_cache(maxsize=1024)
def enemy_frame(kind, direction, step, hurt, size, pose='walk'):
    """Draw at pixel resolution and scale once for each cached frame."""
    surf = pygame.Surface((24, 32), pygame.SRCALPHA)
    dark = (19, 23, 36)
    metal = (61, 69, 89)
    light = (100, 111, 131)
    glow = (255, 170, 170) if hurt else ENEMY_COLORS[kind]
    wide = kind in ("brute", "architect")
    left, right = (3, 21) if wide else (6, 18)
    stride = (0, 2, 0, -2)[step % 4] if pose == 'walk' else 0
    if kind == "phantom":
        pygame.draw.polygon(surf, dark, [(7, 11), (17, 11), (21, 26),
                                        (15, 24), (12, 29), (5, 25), (3, 27)])
    else:
        pygame.draw.rect(surf, dark, (left + 2, 20, 5, 10 + stride))
        pygame.draw.rect(surf, dark, (right - 6, 20, 5, 10 - stride))
        pygame.draw.polygon(surf, dark, [(left, 11), (right, 11), (right+1, 21),
                                       (right-2, 25), (left, 24), (left-1, 18)])
    pygame.draw.polygon(surf, metal, [(left+2, 13), (right-2, 13),
                                      (right-3, 21), (left+2, 22)])
    if wide:
        pygame.draw.rect(surf, light, (1, 12, 6, 5))
        pygame.draw.rect(surf, light, (17, 12, 6, 5))
    if kind == "ravager":
        for x in (4, 8, 16, 20):
            pygame.draw.polygon(surf, light, [(x-2, 13), (x, 7), (x+2, 13)])
    pygame.draw.polygon(surf, dark, [(6, 11), (8, 4), (13, 2), (18, 5), (19, 12), (13, 15)])
    pygame.draw.polygon(surf, metal, [(8, 9), (10, 5), (14, 4), (17, 7), (16, 11), (10, 12)])
    if direction in (0, 1):
        pygame.draw.rect(surf, glow, (10, 9, 6, 2))
    else:
        pygame.draw.line(surf, glow, (9, 10), (15, 10), 1)
    pygame.draw.line(surf, glow, (10, 16), (14, 18), 2)
    if kind == "architect":
        pygame.draw.polygon(surf, glow, [(8, 4), (7, 0), (11, 3), (15, 0), (17, 4)])
    if pose == "attack":
        # A brief change of posture when the existing contact event occurs.
        shift = (0, 2, 1)[step % 3]
        if shift:
            tilted = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
            tilted.blit(surf, (shift, -1))
            surf = tilted
    elif pose == "hurt":
        surf = pygame.transform.rotate(surf, 7 if step % 2 else -7)
    elif pose == "die":
        height = max(4, round(32 * (1 - 0.22 * step)))
        surf = pygame.transform.scale(surf, (24, height))
        surf.set_alpha(max(40, 220 - 55 * step))
    elif pose == "idle" and step % 2:
        shifted = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        shifted.blit(surf, (0, 1))
        surf = shifted
    if direction in (1, 3):
        surf = pygame.transform.flip(surf, True, False)
    height = max(1, round(size * surf.get_height() / 32)) if pose == "die" else size
    return pygame.transform.scale(surf, (max(1, round(size * 24 / 32)), height))


@dataclass
class EnemyPose:
    x: float
    y: float
    kind: str
    direction: int
    state: str
    elapsed: float
    phase: int = 1
    variant: int = 0


class EnemyAnimations:
    """Visual-only clocks and short-lived snapshots of departed enemies."""
    def __init__(self):
        self.live = {}
        self.departed = []

    def update(self, enemies, dt):
        current = {}
        for enemy in enemies:
            key = id(enemy)
            dx, dy = getattr(enemy, "visual_direction", (0, 0))
            attack_phase = getattr(enemy, "attack_phase", "ready")
            if enemy.hit_flash > 0:
                state = "hurt"
            elif attack_phase in ("windup", "attack", "recover"):
                state = attack_phase
            elif not hasattr(enemy, "attack_phase") and enemy.attack_timer > 0.82:
                state = "attack"
            elif abs(dx) + abs(dy) > 0.00001:
                state = "walk"
            else:
                state = "idle"
            previous = self.live.get(key)
            elapsed = previous.elapsed + dt if previous and previous.state == state else 0
            phase = 1
            if enemy.kind == "architect":
                from last_echo.constants import architect_phase
                phase = architect_phase(enemy.health, enemy.max_health)
            if state in ("windup", "attack", "recover"):
                elapsed = getattr(enemy, "phase_time", elapsed)
            count = getattr(enemy, "attack_count", 0) + (1 if state == "windup" else 0)
            current[key] = EnemyPose(enemy.x, enemy.y, enemy.kind,
                                     getattr(enemy, "sprite_direction", 0), state, elapsed,
                                     phase, count % 2)
        self.departed = [
            EnemyPose(p.x, p.y, p.kind, p.direction, "die", p.elapsed + dt)
            for p in self.departed if p.elapsed + dt < 0.4
        ]
        for key, previous in self.live.items():
            if key not in current:
                self.departed.append(EnemyPose(previous.x, previous.y, previous.kind,
                                               previous.direction, "die", 0))
        self.live = current

    def pose_for(self, enemy):
        return self.live.get(id(enemy))


def draw_enemy_pose(surface, pose, x, foot_y, zoom):
    rates = {"idle": 3, "walk": 9, "windup": 8, "attack": 16, "recover": 8, "hurt": 16, "die": 10}
    counts = {"idle": 2, "walk": 4, "windup": 3, "attack": 3, "recover": 3, "hurt": 2, "die": 4}
    step = int(pose.elapsed * rates[pose.state])
    if pose.state == "die":
        step = min(3, step)
    else:
        step %= counts[pose.state]
    size = max(8, round((55 if pose.kind == "architect" else 32) * zoom))
    image = enemy_image(pose, size)
    if image is None:
        image = enemy_frame(pose.kind, pose.direction, step, pose.state == "hurt",
                            size, pose.state)
    surface.blit(image, (round(x - image.get_width() / 2), round(foot_y - image.get_height())))


def draw_enemy_sprite(surface, enemy, x, foot_y, zoom, pose=None):
    if pose is None:
        pose = EnemyPose(enemy.x, enemy.y, enemy.kind,
                         getattr(enemy, "sprite_direction", 0), "idle", 0)
    draw_enemy_pose(surface, pose, x, foot_y, zoom)
