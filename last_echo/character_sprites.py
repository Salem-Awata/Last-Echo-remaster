from functools import lru_cache
from pathlib import Path
import pygame

from last_echo.assets_config import ROOT, SHEETS, RUNTIME_SHEETS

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
    if pose in art.COMPACT_PIVOTS:
        source = raw_frames(*entry)[frame_number]
        frame = pygame.Surface((240,53),pygame.SRCALPHA)
        frame.blit(source,(120-art.COMPACT_PIVOTS[pose][frame_number],0))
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


from last_echo import assets_config as art
from last_echo.assets_config import HUNTER_CLIPS, STRIPS
CLIPS = {name:(clip,STRIPS["hunter"][clip][3]) for name,clip in HUNTER_CLIPS.items()}

def hunter_state(player):
    if player.health <= 0:
        return "Death"
    if getattr(player, "visual_hurt", 0) > 0:
        return "Hit"
    if getattr(player, "attack_time", 0) > 0:
        return player.swing
    if player.dash_time > 0:
        return "Dash"
    return "Run" if any(player.visual_motion) else "Idle"


def aimed_clip(player, state):
    clip = CLIPS[state][0]
    if state == "DashAttack":
        return "special_dash" if getattr(player, "special", False) else clip
    if state in ("Attack1", "Attack3"):
        dx, dy = player.attack_direction
        if abs(dx+dy)*.5 > abs(dx-dy):
            if dx+dy > 0:
                return "jump_down_attack"
            return "idle_up_attack" if state == "Attack1" else "jump_up_attack"
    if art.COMPACT_HUNTER and clip in ("attack", "dash"):
        return "long_" + clip
    return clip


def hunter_pose(player, now):
    state = hunter_state(player)
    clip = aimed_clip(player,state)
    count = STRIPS['hunter'][clip][3]
    if state == "Death":
        if not hasattr(player, "sprite_death_start"):
            player.sprite_death_start = now
        progress = min(1, (now - player.sprite_death_start) / 0.8)
    elif state == "Hit":
        progress = 1 - player.visual_hurt / 0.15
    elif state == "Dash":
        progress = 1 - player.dash_time / player.dash_duration
    elif state in ("Run", "Idle"):
        progress = (getattr(player, "clock", now) * (11 if state == "Run" else 7) / count) % 1
    else:
        progress = player.attack_elapsed / player.attack_duration
    return clip, progress


def hunter_frame(player):
    clip, progress = hunter_pose(player, pygame.time.get_ticks() / 1000)
    count = STRIPS['hunter'][clip][3]
    return clip, min(count - 1, int(progress * count))


def draw_hunter(surface, player, x, foot_y, zoom):
    clip, step = hunter_frame(player)
    image = action_frame("hunter", clip, step, player.left, max(1, round(32 * zoom)))
    pygame.draw.ellipse(surface, (28, 33, 45), (x-round(8*zoom), foot_y-round(3*zoom),
                                               round(16*zoom), round(6*zoom)))
    if image:
        offset = round(art.HUNTER_FEET.get(clip,0)*round(32*zoom)/39)
        surface.blit(image, image.get_rect(midbottom=(x, foot_y+offset)))
    return image is not None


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
    image = hunter_ghost(left, max(1, round(32 * zoom)), opacity)
    if image:
        surface.blit(image, (round(x - image.get_width() / 2), round(foot_y - image.get_height())))


from last_echo.assets_config import ACTORS, BODY, DIRECTIONAL, STRIPS, PHASES, DEATH_TIME


@lru_cache(None)
def grid_image(skin):
    return pygame.image.load(str(DIRECTIONAL[skin][0]))


@lru_cache(None)
def knight_grid(clip):
    return pygame.image.load(art.KNIGHT_FILES[art.SENTINEL[clip]])


def clip_length(skin, clip):
    if skin=="sentinel":
        return art.KNIGHT_GRID[2] if clip in art.SENTINEL else 0
    if skin in DIRECTIONAL:
        return DIRECTIONAL[skin][3].get(clip,(0,0))[1]
    return STRIPS[skin].get(clip,(None,0,0,0))[3]


@lru_cache(maxsize=4096)
def enemy_cell(skin, clip, index, direction, height, effect):
    (cx,cy),_,_,mode,_ = ACTORS[skin]
    if skin=="sentinel":
        w,h,_,_ = art.KNIGHT_GRID
        source = knight_grid(clip).subsurface((w*index,h*art.KNIGHT_ROWS[direction],w,h))
    elif mode == "directions":
        _,(w,h),rows,clips = DIRECTIONAL[skin]
        column = clips[clip][0]+index
        row = rows[direction]
        if skin=="ravager":
            row += column//6
            column %= 6
        source = grid_image(skin).subsurface((column*w,row*h,w,h))
    else:
        source = raw_frames(*SHEETS[skin][clip])[index]
    rect = source.get_bounding_rect()
    if not rect:
        return pygame.Surface((1,1),pygame.SRCALPHA), 0
    radius = max(cx-rect.left,rect.right-cx)
    top = min(rect.top,cy-1)
    # Pad equally around the pivot. Preserve pixels below the anchor via draw offset.
    frame = pygame.Surface((2*radius,max(cy,rect.bottom)-top),pygame.SRCALPHA)
    frame.blit(source,(radius-cx,-top))
    if skin=="ranger":
        for x in range(frame.get_width()):
            for y in range(frame.get_height()):
                c=frame.get_at((x,y))
                if c.a and c.r>170 and c.r>c.g*1.35 and c.g>c.b:
                    frame.set_at((x,y),(*art.DANGER,c.a))
    if mode=="mirror" and direction in (1,3):
        frame = pygame.transform.flip(frame,True,False)
    scale = height/BODY[skin]
    size = tuple(max(1,round(n*scale)) for n in frame.get_size())
    frame = pygame.transform.scale(frame,size)
    if effect=="hurt":
        frame.fill((125,35,30),special_flags=pygame.BLEND_RGB_ADD)
    if isinstance(effect,int):
        frame.set_alpha(255-effect*48)
    return frame, round((max(cy,rect.bottom)-cy)*scale)


def select_clip(pose):
    from last_echo.npc_states import ATTACK_PROFILES
    skin = pose.skin or pose.kind
    state = pose.state
    clip = state
    effect = None
    if state in ("idle","walk"):
        return clip,int(pose.elapsed*(8 if state=="idle" else 11))%clip_length(skin,clip),None
    if state in ("hurt","die"):
        t = pose.elapsed/(.15 if state=="hurt" else DEATH_TIME.get(skin,.4))
        if not clip_length(skin,state):
            return "idle",0,"hurt" if state=="hurt" else min(5,int(t*6))
    else:
        part = ("windup","attack","recover").index(state)
        t = min(1,pose.elapsed/ATTACK_PROFILES[pose.kind][part])
        split = ACTORS[skin][4]
        if skin=="architect":
            clip = PHASES[pose.phase][part]
        elif skin=="badger" and part==0:
            return ("windup", min(24,int(t*40)), None) if t<.625 else ("tunnel",min(4,int((t-.625)*13)),None)
        elif skin=="ranger":
            clip = "alternate"
        elif skin=="phantom":
            clip = ("turn","walk","walk")[part]
            if part == 2:
                t = 1
        else:
            clip = "alternate" if pose.variant and clip_length(skin,"alternate") else "attack"
        if skin not in ("architect","phantom") and clip_length(skin,"windup"):
            if part==0:
                clip="windup"
            elif part==2:
                t=1
        elif skin!="phantom" and not (skin=="architect" and pose.phase==3):
            t = (t*split,split+t*(1-split),1)[part]
    count = clip_length(skin,clip)
    return clip,min(count-1,int(t*count)),effect


def enemy_render(pose,height):
    clip,index,effect = select_clip(pose)
    skin = pose.skin or pose.kind
    direction = pose.direction % 2 if ACTORS[skin][3]=="mirror" else pose.direction
    return enemy_cell(skin,clip,index,direction,height,effect)


def enemy_image(pose,height):
    return enemy_render(pose,height)[0]


def warm_actors(skins, zoom):
    height = max(1, round(32 * zoom))
    for left in (True, False):
        for clip, (_,_,_,count) in STRIPS['hunter'].items():
            if clip in ('jump','fall','mid_air') or (clip in art.COMPACT_PIVOTS and not art.COMPACT_HUNTER):
                continue
            for index in range(count):
                action_frame("hunter", clip, index, left, height)
        for opacity in range(0, 161, 20):
            hunter_ghost(left, height, opacity)
    for skin in skins:
        height = max(8, round(ACTORS[skin][1] * zoom))
        clips = art.SENTINEL if skin=="sentinel" else DIRECTIONAL[skin][3] if skin in DIRECTIONAL else STRIPS[skin]
        for facing in range(8 if skin=="sentinel" else len(DIRECTIONAL[skin][2]) if skin in DIRECTIONAL else 2):
            for clip in clips:
                for index in range(clip_length(skin, clip)):
                    enemy_cell(skin, clip, index, facing, height, None)
            for effect in ("hurt", *range(6)):
                enemy_cell(skin, "idle", 0, facing, height, effect)
