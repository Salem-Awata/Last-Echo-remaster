from functools import lru_cache
from pathlib import Path
import pygame

ROOT = Path(__file__).resolve().parent.parent
SHADOW = "assets/shadow_series/"
FREE = SHADOW + "SHADOW Series - The Free Assets/"
DEMON = "assets/demon_blood_monster/Characters(100x100 split)/"
HUNT = FREE + "SHADOW Series - The Blind Huntress/Sprite Sheet/"
HALL = SHADOW + "SHADOW Series - Hallokin (free)/png (free)/"
SHADE = SHADOW + "SHADOW Series - Shadeflit (Free)/"
BOSS = SHADOW + "SHADOW Series - The Shadowed Wetlands Boss v1.1/Sprite Sheet/"
BLOOD = DEMON + "Blood Monster_A/Blood Monster_A/Blood Monster_A_"
FIEND = DEMON + "Demon_A/Demon_A/Demon_A_"

# Each entry gives the sheet path and the width of one frame.
SHEETS = {
    "hunter": {"idle": (HUNT + "1. Idle 48 x 48.png", 48),
               "walk": (HUNT + "2. Run 48 x 48.png", 48)},
    "stalker": {"idle": (BLOOD + "Idle.png", 100), "walk": (BLOOD + "Walk.png", 100)},
    "brute": {"idle": (FIEND + "Idle.png", 100), "walk": (FIEND + "Walk.png", 100)},
    "ranger": {"idle": (HALL + "idle.png", 192), "walk": (HALL + "run.png", 192)},
    "phantom": {"idle": (SHADE + "idle.png", 277), "walk": (SHADE + "run.png", 277)},
    "ravager": {"idle": (FIEND + "Idle.png", 100), "walk": (FIEND + "Walk.png", 100)},
    "architect": {"idle": (BOSS + "idle.png", 247), "walk": (BOSS + "walk.png", 247)},
}
# The complete Huntress pack has a consistent 240 x 128 frame size.
HUNT_FULL = FREE + "SHADOW Series - The Blind Huntress/Sprite Sheet/"
SHEETS["hunter"] = {
    "idle": (HUNT_FULL + "1 - Idle.png", 240),
    "walk": (HUNT_FULL + "2 - Run.png", 240),
    "jump": (HUNT_FULL + "3 - jump.png", 240),
    "mid_air": (HUNT_FULL + "4 - mid-air.png", 240),
    "fall": (HUNT_FULL + "5 - fall.png", 240),
    "dash": (HUNT_FULL + "6 - dash.png", 240),
    "jump_up_attack": (HUNT_FULL + "7 - jump-up-attack.png", 240),
    "jump_down_attack": (HUNT_FULL + "8 - jump-down-attack.png", 240),
    "idle_up_attack": (HUNT_FULL + "9 - idle-up-attack.png", 240),
    "attack": (HUNT_FULL + "10 - attack 1.png", 240),
    "alternate": (HUNT_FULL + "11 - attack 3.png", 240),
    "dash_attack": (HUNT_FULL + "12 - dash attack.png", 240),
    "special_dash": (HUNT_FULL + "13 - spetial dash.png", 240),
    "hurt": (HUNT_FULL + "14 - hit.png", 240),
    "die": (HUNT_FULL + "15 - death.png", 240),
}
# Native action sheets where the pack provides them.
SHEETS["stalker"].update({
    "attack": (BLOOD + "Attack01.png", 100), "alternate": (BLOOD + "Attack02.png", 100),
    "hurt": (BLOOD + "Hurt.png", 100), "die": (BLOOD + "Death.png", 100),
})
SHEETS["brute"].update({
    "attack": (FIEND + "Attack02.png", 100), "alternate": (FIEND + "Attack01.png", 100),
    "hurt": (FIEND + "Hurt.png", 100), "die": (FIEND + "Death.png", 100),
})
SHEETS["ravager"].update({
    "attack": (FIEND + "Attack01.png", 100), "alternate": (FIEND + "Attack02.png", 100),
    "hurt": (FIEND + "Hurt.png", 100), "die": (FIEND + "Death.png", 100),
})
SHEETS["ranger"].update({
    "attack": (HALL + "attack-2.png", 192), "alternate": (HALL + "attack up.png", 192),
    "hurt": (HALL + "hit.png", 192),
})
SHEETS["architect"].update({
    "attack": (BOSS + "Attack 1.png", 247), "alternate": (BOSS + "Attack 2.png", 247),
    "windup": (BOSS + "new/Pre-Attack 3.png", 247),
    "special": (BOSS + "new/mid-Attack 3.png", 247),
    "recover": (BOSS + "new/end-Attack 3.png", 247),
    "hurt": (BOSS + "new/hit.png", 247), "die": (BOSS + "new/death.png", 247),
})
RUNTIME_SHEETS = tuple(sorted({path for poses in SHEETS.values() for path, _ in poses.values()}))


@lru_cache(maxsize=64)
def load_sheet(path, width):
    """Split a horizontal sheet and find a shared crop for stable feet."""
    try:
        sheet = pygame.image.load(str(ROOT / path))
    except (FileNotFoundError, pygame.error):
        return None
    if sheet.get_width() % width:
        return None
    frames = [sheet.subsurface((x, 0, width, sheet.get_height())).copy()
              for x in range(0, sheet.get_width(), width)]
    bounds = None
    for frame in frames:
        rect = frame.get_bounding_rect()
        if rect.width and rect.height:
            bounds = rect if bounds is None else bounds.union(rect)
    if bounds is None:
        return None
    return tuple(frame.subsurface(bounds).copy() for frame in frames)


@lru_cache(maxsize=768)
def scaled_frame(kind, state, step, facing_left, height):
    entry = SHEETS.get(kind, {}).get(state)
    if not entry:
        return None
    frames = load_sheet(*entry)
    if not frames:
        return None
    frame = frames[step % len(frames)]
    width = max(1, round(frame.get_width() * height / frame.get_height()))
    image = pygame.transform.scale(frame, (width, height))
    if kind == "ravager":
        image.fill((220, 150, 195, 255), special_flags=pygame.BLEND_RGBA_MULT)
    return pygame.transform.flip(image, True, False) if facing_left else image


def sprite_image(kind, state, elapsed, facing_left, height):
    pose = state if state in SHEETS.get(kind, {}) else "idle"
    entry = SHEETS.get(kind, {}).get(pose)
    frames = load_sheet(*entry) if entry else None
    if not frames:
        return None
    rate = 10 if pose == "walk" else 7
    return scaled_frame(kind, pose, int(elapsed * rate) % len(frames), facing_left, max(1, height))


@lru_cache(maxsize=48)
def raw_frames(path, width):
    try:
        sheet = pygame.image.load(str(ROOT / path))
    except (FileNotFoundError, pygame.error):
        return None
    if sheet.get_width() % width:
        return None
    return tuple(sheet.subsurface((x, 0, width, sheet.get_height())).copy()
                 for x in range(0, sheet.get_width(), width))


def frame_bounds(frames):
    bounds = None
    for frame in frames:
        rect = frame.get_bounding_rect()
        if rect.width and rect.height:
            bounds = rect if bounds is None else bounds.union(rect)
    return bounds


@lru_cache(maxsize=48)
def aligned_actions(entry, idle_entry):
    # Keep the body at the idle sheet's foot position, even when an effect
    # extends far to one side of the action sheet.
    frames = raw_frames(*entry)
    idle = raw_frames(*idle_entry)
    if not frames or not idle:
        return None
    bounds, base = frame_bounds(frames), frame_bounds(idle)
    if bounds is None or base is None:
        return None
    center = base.centerx
    radius = max(center - bounds.left, bounds.right - center, 1)
    top, bottom = min(bounds.top, base.top), max(bounds.bottom, base.bottom)
    result = []
    for frame in frames:
        canvas = pygame.Surface((radius * 2, bottom - top), pygame.SRCALPHA)
        canvas.blit(frame, (radius - center, -top))
        result.append(canvas)
    return tuple(result)


@lru_cache(maxsize=512)
def action_frame(kind, pose, frame_number, facing_left, height):
    # Scale action poses using the idle body height so they retain their size.
    entry = SHEETS.get(kind, {}).get(pose)
    idle = SHEETS.get(kind, {}).get("idle")
    frames = aligned_actions(entry, idle) if entry and idle else None
    base = load_sheet(*idle) if idle else None
    if not frames or not base:
        return None
    frame = frames[min(frame_number, len(frames) - 1)]
    scale = height / base[0].get_height()
    size = (max(1, round(frame.get_width() * scale)), max(1, round(frame.get_height() * scale)))
    image = pygame.transform.scale(frame, size)
    if kind == "ravager":
        image.fill((220, 150, 195, 255), special_flags=pygame.BLEND_RGBA_MULT)
    return pygame.transform.flip(image, True, False) if facing_left else image


def action_image(kind, pose, progress, facing_left, height):
    entry = SHEETS.get(kind, {}).get(pose)
    frames = load_sheet(*entry) if entry else None
    if not frames:
        return None
    step = min(len(frames) - 1, max(0, int(progress * len(frames))))
    return action_frame(kind, pose, step, facing_left, height)


def hunter_pose(player, now):
    if player.health <= 0:
        if not hasattr(player, "sprite_death_start"):
            player.sprite_death_start = now
        return "die", min(1.0, (now - player.sprite_death_start) / 0.8)
    if getattr(player, "visual_hurt", 0) > 0:
        return "hurt", 1 - player.visual_hurt / 0.15
    if player.dash_time > 0:
        attack_time = getattr(player, "attack_time", 0.0)
        attack_pose = getattr(player, "attack_pose", "")
        if attack_time > 0 and attack_pose in ("dash_attack", "special_dash"):
            duration = max(0.001, getattr(player, "attack_duration", 0.3))
            return attack_pose, 1 - attack_time / duration
        duration = max(0.001, getattr(player, "dash_duration", 0.15))
        elapsed = duration - player.dash_time
        if elapsed < duration * 0.18:
            return "jump", elapsed / max(duration * 0.18, 0.001)
        if elapsed < duration * 0.36:
            return "mid_air", (elapsed - duration * 0.18) / max(duration * 0.18, 0.001)
        if elapsed > duration * 0.82:
            return "fall", (elapsed - duration * 0.82) / max(duration * 0.18, 0.001)
        return "dash", (elapsed - duration * 0.36) / max(duration * 0.46, 0.001)
    attack_time = getattr(player, "attack_time", 0.0)
    if attack_time > 0:
        duration = max(0.001, getattr(player, "attack_duration", 0.3))
        return getattr(player, "attack_pose", "attack"), 1 - attack_time / duration
    dx, dy = getattr(player, "visual_motion", (0, 0))
    return ("walk" if abs(dx) + abs(dy) > 0.00001 else "idle"), now


def draw_hunter(surface, player, x, foot_y, zoom):
    now = pygame.time.get_ticks() / 1000
    state, progress = hunter_pose(player, now)
    dx, dy = getattr(player, "visual_motion", (0, 0))
    if state in ("dash", "jump", "mid_air", "fall"):
        dx, dy = player.dash_direction
    elif getattr(player, "attack_time", 0.0) > 0:
        dx, dy = player.attack_direction
    if abs(dx) + abs(dy) < 0.00001:
        dx, dy = player.aim_x, player.aim_y
    left = dx - dy < 0
    height = round(45 * zoom)
    if state in ("dash", "dash_attack", "special_dash", "jump_up_attack",
                 "jump_down_attack", "idle_up_attack", "attack", "alternate",
                 "hurt", "die"):
        image = action_image("hunter", state, max(0, progress), left, height)
    else:
        image = sprite_image("hunter", state, progress, left, height)
    if image is None:
        return False
    surface.blit(image, (round(x - image.get_width() / 2), round(foot_y - image.get_height())))
    return True


@lru_cache(maxsize=128)
def hunter_ghost(left, height, opacity):
    image = scaled_frame("hunter", "walk", 0, left, height)
    if image is None:
        return None
    image = image.copy()
    image.set_alpha(opacity)
    return image


def draw_hunter_ghost(surface, x, foot_y, zoom, direction, life):
    left = direction[0] - direction[1] < 0
    opacity = max(0, min(160, round(life / 0.15 * 160 / 20) * 20))
    image = hunter_ghost(left, max(1, round(45 * zoom)), opacity)
    if image:
        surface.blit(image, (round(x - image.get_width() / 2), round(foot_y - image.get_height())))


@lru_cache(maxsize=256)
def event_frame(kind, state, step, facing_left, height):
    image = scaled_frame(kind, "idle", 0, facing_left, height)
    if image is None:
        return None
    image = image.copy()
    if state == "hurt":
        image.fill((255, 170, 170, 255), special_flags=pygame.BLEND_RGBA_MULT)
    elif state == "die":
        image = pygame.transform.scale(image, (image.get_width(), max(1, round(height * (1 - step * 0.2)))))
        image.set_alpha(max(30, 230 - step * 60))
    return image


@lru_cache(maxsize=256)
def fallback_action(kind, state, step, facing_left, height):
    # Shadeflit has no action sheet. A small change of shape gives it a pulse.
    image = scaled_frame(kind, "idle", 0, facing_left, height)
    if image is None:
        return None
    if state == "windup":
        width = max(1, round(image.get_width() * (1 - step * 0.035)))
        return pygame.transform.scale(image, (width, height))
    if state == "attack":
        width = max(1, round(image.get_width() * (1 + step * 0.06)))
        return pygame.transform.scale(image, (width, max(1, round(height * (1 - step * 0.025)))))
    return image


def enemy_image(pose, height):
    from last_echo.npc_states import ATTACK_PROFILES
    facing_left = pose.direction in (1, 3)
    windup, active, recovery, _ = ATTACK_PROFILES.get(
        pose.kind, ATTACK_PROFILES["stalker"])
    state = pose.state
    if state in ("hurt", "die"):
        image = action_image(pose.kind, state, pose.elapsed / (0.15 if state == "hurt" else 0.4),
                             facing_left, height)
        if image is not None:
            return image
        return event_frame(pose.kind, state, min(3, int(pose.elapsed * 10)), facing_left, height)
    if state in ("windup", "attack", "recover"):
        progress = min(1.0, pose.elapsed / {"windup": windup, "attack": active,
                                           "recover": recovery}[state])
        if pose.kind == "architect" and pose.phase >= 3:
            clip = {"windup": "windup", "attack": "special", "recover": "recover"}[state]
            image = action_image(pose.kind, clip, progress, facing_left, height)
        else:
            alternate = pose.variant or (pose.kind == "architect" and pose.phase == 2)
            clip = "alternate" if alternate and "alternate" in SHEETS.get(pose.kind, {}) else "attack"
            # Play the first part during preparation and the rest during impact.
            clip_progress = {"windup": progress * 0.28,
                             "attack": 0.28 + progress * 0.72,
                             "recover": 1.0 - progress * 0.25}[state]
            image = action_image(pose.kind, clip, clip_progress, facing_left, height)
        if image is not None:
            return image
        return fallback_action(pose.kind, state, min(3, int(progress * 4)), facing_left, height)
    return sprite_image(pose.kind, state, pose.elapsed, facing_left, height)
