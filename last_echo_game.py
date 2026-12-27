"""
STEEL ARCHIVE / field guide
A repair android patrols a failing archive. Chunky riveted plates, stepped
corners, narrow instrument lights and exposed conduits. Ink, gunmetal,
slate, steel, frost, cyan, rust and alarm red. Cyan marks service hardware,
rust marks salvage. Security drones, sentries and corrupted industrial
constructs use distinct silhouettes. Quiet machinery punctuated by alarms.

LAST ECHO - Isometric Wave Combat Prototype
=============================================

Playable prototype built on the procedural map generator (mapgen.py).
Concept reference: isometric wave combat - cursor aimed sword combat,
enemies that path toward the player, HP bars, wave counter, score.

Controls:
    WASD        - move
    Mouse       - aim; click or hold left to slash
    Space/RMB   - dash; click during dash for a dash attack
    Shift       - run
    M           - toggle map overview
    Mouse wheel - zoom
    F1          - debug overlay (logical obstacle blocks)
    F3          - wave metrics overlay
    F4          - atmosphere effects toggle
    F9          - dev reload of the current seed/wave
    T           - dev cycle through the five inspection templates
    R           - retry (on game over)
    ESC         - quit

Usage:
    python last_echo_game.py              # random seed
    python last_echo_game.py 12345        # fixed seed
    python last_echo_game.py --seed 12345 --wave 5
    python last_echo_game.py --seed 12345 --wave 7 --template reactor
"""

from functools import lru_cache
import asyncio
import os
from datetime import date
import copy
from collections import OrderedDict
import math
import random
import sys

import pygame

from last_echo.difficulty import (
    CORE_PROTECTION_SECONDS, DEFAULT_DIFFICULTY, DIFFICULTIES, cycle, difficulty,
)
from last_echo.echo_mind import Blackboard, Profile, separate
from last_echo.constants import (
    DASH_DURATION, DASH_COOLDOWN, DASH_SPEED_MULTIPLIER, PLAYER_SPEED,
    ENEMY_SPEED_SCALE, architect_health_scale, architect_phase, FINAL_WAVE,
    LATE_WAVE_START, LATE_SPEED_CAP, wave_scaling, late_elite_chance,
    ENEMY_DAMAGE_SCALE, ENEMY_HEALTH_SCALE, ENEMY_PHANTOM_SPEED_BONUS,
    ELITE_SPEED_MULTIPLIER,
    STEEL_WAVE_START, STEEL_BORER_TUNNEL_WINDOW, steel_shop_price, steel_reroll_price,
    STEEL_MODIFIER_LABELS, STEEL_MINIBOSS_HEALTH, STEEL_MINIBOSS_DAMAGE,
    STEEL_MINIBOSS_SPEED, STEEL_ELITE_BOSS_HEALTH, STEEL_ELITE_BOSS_DAMAGE,
    STEEL_ELITE_BOSS_ADDS, STEEL_SUPPORT_BUFF_DAMAGE, STEEL_SUPPORT_BUFF_SPEED,
    STEEL_SUPPORT_BUFF_DURATION, steel_miniboss_wave, steel_miniboss_kind,
    steel_wave_modifier, steel_modifier_multipliers, steel_elite_boss_wave,
    steel_warning_color,
)
from last_echo.npc_states import (npc_goal, update_attack_state, clear_view, ATTACK_PROFILES,
                                  attack_contains, attack_outline, player_lead, ranger_hit,
                                  ranger_lane_points)
from last_echo import miniboss_attacks
from last_echo import late_attacks, steel_tactics
from last_echo.audio import Audio
from last_echo.asset_visuals import scenery, islands, wood
from last_echo.assets_config import DEATH_TIME, TOWER_RUIN, TOWER_ATTACK, STAIRS, ACTORS, ROSTERS, REGIONS, PAVING
from last_echo.camera import Camera
from last_echo.collision import can_stand, cell_half_size, slide_move
from last_echo.machines import draw_unit
from last_echo.rewards import Rewards, UPGRADES, shop_choices, boss_upgrade, PERKS, WEIGHTS, RARITY, profile, save
from last_echo.ui_panels import PixelFont, icon, ALARM, STEEL, INK, panel, button, text_image, TEXT, CYAN, GOLD
from last_echo.constants import SHOP_PRICES
from last_echo.enemy_visuals import enemy_kind, draw_enemy_sprite, draw_enemy_pose, EnemyAnimations
from last_echo.visual_background import SpaceBackground
from last_echo.sprite_colors import BIOMES, biome_for_wave
from last_echo.asset_visuals import (
    draw_terrain, draw_wall_tile, draw_moon_prop, floor_mark, border_style, draw_traps, prop_sprite,
)
from last_echo.moon_visuals import draw_tower, castle_landmark
from last_echo.iso_projection import (
    HALF_HEIGHT, HALF_WIDTH, SCREEN_HEIGHT, SCREEN_WIDTH,
    render_projected_to_screen, render_world_to_screen,
)
from last_echo.mapgen import (
    CORRIDOR, EMPTY, ROOM, SPECIAL, WALKABLE,
    GeneratorConfig, MapGenerator, astar_path, rooms_for_wave,
)
from last_echo.render_queue import ACTOR_LAYER, PROP_LAYER, WALL_LAYER, RenderItem
from last_echo.templates import TEMPLATES

PLAYER_RADIUS = 0.20
LEGACY_PULSE_ENABLED = False
from last_echo.constants import (PLAYER_DAMAGE, SLASH_RANGE, SLASH_DURATION, SLASH_ARC_HALF_DEGREES,
    SLASH_DAMAGE_START, SLASH_DAMAGE_END, PLAYER_ATTACK_COOLDOWN, COMBO_WINDOW)

DEBUG_CORRIDOR_COLOR = (40, 90, 140)
DEBUG_ROOM_PALETTE = [
    (50, 90, 60), (70, 70, 100), (90, 70, 50), (50, 80, 90),
    (80, 50, 70), (60, 85, 85), (85, 85, 50), (55, 60, 95),
]

# F1 debug mode paints the logical obstacle flags as colored isometric
# blocks, so the stamped templates are visible without real sprites.
DEBUG_BLOCK_COLORS = {
    "wall": (120, 130, 150),
    "pillar": (160, 120, 200),
    "cover": (80, 150, 170),
    "destructible_crate": (180, 130, 70),
    "destructible_barrel": (210, 80, 60),
}
DEBUG_BLOCK_HEIGHT = {  # fraction of the normal wall height
    "wall": 1.0, "pillar": 1.0, "cover": 0.35,
    "destructible_crate": 0.7, "destructible_barrel": 0.7,
}
DEBUG_HAZARD_COLOR = (170, 100, 40)


def screen_facing(vx, vy):
    """Convert grid movement to one of four screen-facing quadrants."""
    sx, sy = vx - vy, (vx + vy) * 0.5
    return (0 if sy >= 0 else 2) + int(sx < 0)


# ===========================================================================
# Game logic (no Pygame calls - headless testable)
# ===========================================================================

class Player:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.max_health = 100
        self.health = 100
        self.speed = PLAYER_SPEED
        self.radius = PLAYER_RADIUS
        for attr,_,_ in PERKS.values():
            if not hasattr(self, attr):
                setattr(self,attr,0)
        self.reach, self.arc, self.window = SLASH_RANGE, SLASH_ARC_HALF_DEGREES, COMBO_WINDOW
        self.damage = PLAYER_DAMAGE
        self.revive_guard = 0.0
        self.buffer = 0
        self.aim_x, self.aim_y = 1.0, 0.0
        self.dash_time = 0.0
        self.dashing = False            # Whether any part of this update was a dash.
        self.dash_duration = DASH_DURATION
        self.dash_cooldown = 0.0
        self.dash_direction = (0.0, 0.0)
        self.dash_trail = []
        self.attack_time = 0.0
        self.attack_duration = SLASH_DURATION
        self.attack_cooldown = 0.0
        self.attack_button_down = False
        self.special = False
        self.attack_pose = "attack"
        self.attack_direction = (1.0, 0.0)
        self.attack_elapsed = 0.0
        self.attack_lunged = False
        self.swing_reach = self.reach
        self.slash_hits = set()
        self.combo_step = 0
        self.combo_timer = 0.0
        self.swing = "Attack1"
        self.visual_hurt = 0.0
        self.clock = 0.0
        self.visual_motion = (0, 0)
        self.visual_move_requested = False
        self.left = False
        self.vel = [0.0, 0.0]
        self.direction = 0


class Enemy:
    def __init__(self, x, y, wave):
        self.x, self.y = float(x), float(y)
        self.start_x, self.start_y = self.x, self.y
        self.kind = 'stalker'
        stats = wave_scaling(wave)
        self.max_health = stats["health"]
        self.health = self.max_health
        self.speed = stats["speed"]
        self.base_speed = self.speed
        self.damage = stats["damage"]
        self.spawn_delay = stats["spawn_delay"]
        self.spawn_timer = 0.0
        self.radius = 0.26
        self.attack_timer = 0.0
        self.path = []
        self.repath_timer = 0.0
        self.hit_flash = 0.0
        self.elite = False
        self.miniboss = False
        self.pattern = 1
        self.aura = 3
        self.trail = []
        self.guard = (1,0)
        self.summoned = False
        self.escape = 9.
        self.rush_hit = False


def player_dps(player, boosted=False):
    """Sustained slash DPS using the combo finisher and echo repeats."""
    cooldown = PLAYER_ATTACK_COOLDOWN / (1 + max(0.0, player.haste))
    flat_bonus = 6 if boosted else 0
    first = round(player.damage) + flat_bonus
    finisher = round(player.damage * (1.3 + player.finish)) + flat_bonus
    finisher_hits = 1 + max(0, int(player.echo))
    return (first + finisher * finisher_hits) / (2 * cooldown)


def whole_hp(value):
    return max(0, int(round(value)))


def displayed_hp(current):
    if current <= 0:
        return 0
    return max(1, int(round(current)))


def health_text(current, maximum):
    return f"{displayed_hp(current)}/{whole_hp(maximum)}"


class Tower:
    """Stationary, destructible mortar. Lock the target before the warning."""
    def __init__(self,x,y):
        self.x, self.y = x,y
        self.hp = 2
        self.timer = 1.5 + (x+y)%3*.4
        self.target = None

    def frame(self):
        if not self.hp:
            return TOWER_RUIN
        if self.target:
            return TOWER_ATTACK[min(len(TOWER_ATTACK)-1,int(len(TOWER_ATTACK)*(1-self.timer)))]
        return None

    def update(self,g,dt):
        p = g.player
        deployed = any(getattr(enemy, "spawn_timer", 0.0) <= 0
                       for enemy in g.enemies)
        if not self.hp or not deployed:
            self.target = None
            return
        self.timer = max(0,self.timer-dt)
        if self.timer:
            return
        if self.target:
            if math.dist((p.x,p.y),self.target)<.72 and not p.dash_time:
                g.take_hit("turret",6)
            impact = Effect(*self.target,DANGER,.72)
            impact.art_kind = "mortar_impact"
            g.effects.append(impact)
            self.target = None
            self.timer = 3.5
        elif math.dist((self.x,self.y),(p.x,p.y)) < 4:
            self.target = (p.x,p.y)
            self.timer = 1.


class Effect:
    """Short-lived visual effect (muzzle flash, hit spark, explosion)."""

    def __init__(self, x, y, color, radius=0.3, life=0.25, growth=1.5):
        self.x, self.y = x, y
        self.color = color
        self.radius = radius
        self.life = life
        self.max_life = life
        self.growth = growth


def slash_contains(origin_x, origin_y, direction_x, direction_y, target_x, target_y,
                   target_radius=0.0, reach=SLASH_RANGE, arc=SLASH_ARC_HALF_DEGREES):
    """Test a target against the same forward cone displayed by the F1 overlay."""
    dx, dy = target_x - origin_x, target_y - origin_y
    forward = dx * direction_x + dy * direction_y
    lateral = abs(dx * direction_y - dy * direction_x)
    half_angle = math.radians(arc)
    if math.atan2(lateral, forward) <= half_angle:
        return math.hypot(dx, dy) <= reach + target_radius
    along = min(reach, max(0, forward*math.cos(half_angle)+lateral*math.sin(half_angle)))
    return math.hypot(forward-along*math.cos(half_angle),
                      lateral-along*math.sin(half_angle)) <= target_radius


def slash_outline(player):
    """World-space points for the melee cone, shared by drawing and debug."""
    dx, dy = player.attack_direction
    facing_angle = math.atan2(dy, dx)
    half_angle = math.radians(player.arc)
    points = [(player.x, player.y)]
    for step in range(13):
        angle = facing_angle - half_angle + 2 * half_angle * step / 12
        points.append((player.x + math.cos(angle) * player.reach,
                       player.y + math.sin(angle) * player.reach))
    return points


def make_generator_config(wave=None, template_override=None):
    wave = max(1, int(wave or 1))
    config = GeneratorConfig(room_count=rooms_for_wave(wave), wave=wave)
    if wave == 1:
        # A compact start room still leaves space around the player.
        config.room_width_min, config.room_width_max = 12, 14
        config.room_height_min, config.room_height_max = 8, 10
    if template_override:
        config.template_override = template_override
    return config


class Game:
    def __init__(self, seed, wave=None, template_override=None, generator=None,
                 level=DEFAULT_DIFFICULTY):
        # Levels are a Steel feature. The legacy mode always plays Normal.
        self.level = difficulty(level if steel else DEFAULT_DIFFICULTY)
        if generator is None:
            config = make_generator_config(wave, template_override)
            generator = MapGenerator(config)
            generator.generate(seed)
        self.generator = generator
        self.grid = self.generator.grid
        self.rooms = self.generator.rooms
        self.seed = seed
        self.rng = random.Random(seed)
        self.next_wave_generator = None
        self.next_wave_pending = False
        self.next_wave_error = ""

        spawn_x, spawn_y = self.generator.spawn
        self.player = Player(spawn_x, spawn_y)
        self.player.revive = self.level.start_cores
        self.enemies = []
        self.effects = []
        self.breakdown = dict(kills=0, chain=0, elite=0, risk=0, clear=0, speed=0, flawless=0)
        self.streak = 0
        self.board = []
        self.score = 0
        self.freeze = self.shake = 0
        self.numbers = []
        self.beams = []
        self.echoes = []
        self.boost = False
        self.rewards = Rewards()
        self.shop_options = []
        self.sold = None
        self.shop_bought = False
        self.shop_completed = False
        self.shop_round = 0
        self.shop_purchases = 0
        self.shop_repairs = 0
        self.boss_reward = None
        self.wave = 0
        self.wave_break = 0.0
        self.state = "playing"
        self.spawn_wave(max(1, wave or self.generator.config.wave or 1))

    def adopt_generator(self, generator):
        """Use a prepared map for the next wave, preserving player progress."""
        self.generator = generator
        self.grid = generator.grid
        self.rooms = generator.rooms
        self.player.x, self.player.y = map(float, generator.spawn)
        self.player.vel = [0.0, 0.0]
        self.player.visual_motion = (0, 0)
        self.player.visual_move_requested = False
        self.player.dash_trail.clear()
        self.player.attack_time = self.player.combo_timer = self.player.dash_time = 0
        self.player.buffer = 0
        self.enemies = []
        self.effects = []
        self.rewards.drops.clear()
        self.echoes.clear()
        self.beams.clear()

    # ------------------------------------------------------------- spawning

    @property
    def active_enemies(self):
        return [enemy for enemy in self.enemies
                if getattr(enemy, "spawn_timer", 0.0) <= 0]

    def make_enemy(self, x, y, kind="stalker", elite=False, wave=None, miniboss=False):
        """Create one enemy from the shared wave scaling for its wave."""
        wave = max(1, int(self.wave if wave is None else wave))
        stats = wave_scaling(wave)
        enemy = Enemy(x, y, wave)
        enemy.kind = enemy.skin = kind
        enemy.elite = bool(elite)
        enemy.miniboss = bool(miniboss)
        enemy.damage = stats["damage"] * ENEMY_DAMAGE_SCALE.get(kind, 1.0)
        enemy.speed = (stats["speed"] * ENEMY_SPEED_SCALE.get(kind, 1.0)
                       * (ELITE_SPEED_MULTIPLIER if enemy.elite else 1.0))
        if kind == "phantom":
            enemy.speed *= ENEMY_PHANTOM_SPEED_BONUS
        enemy.max_health = stats["health"] * ENEMY_HEALTH_SCALE.get(kind, 1.0)
        if kind == "architect":
            enemy.max_health *= architect_health_scale(wave)
        if steel:
            if kind == "architect" and enemy.elite and steel_elite_boss_wave(wave):
                enemy.max_health *= STEEL_ELITE_BOSS_HEALTH
                enemy.damage *= STEEL_ELITE_BOSS_DAMAGE
            if enemy.miniboss:
                enemy.max_health *= STEEL_MINIBOSS_HEALTH
                enemy.damage *= STEEL_MINIBOSS_DAMAGE
                enemy.speed *= STEEL_MINIBOSS_SPEED
            hp_mult, damage_mult = steel_modifier_multipliers(steel_wave_modifier(wave))
            enemy.max_health *= hp_mult
            enemy.damage *= damage_mult
            enemy.max_health *= self.level.enemy_health
            enemy.damage *= self.level.enemy_damage
        enemy.health = enemy.max_health
        if steel and wave >= LATE_WAVE_START:
            enemy.speed = min(LATE_SPEED_CAP, enemy.speed)
        enemy.base_speed = enemy.speed
        enemy.radius = ACTORS[enemy.skin][2]
        return enemy

    def update_spawns(self, dt):
        for enemy in self.enemies:
            timer = getattr(enemy, "spawn_timer", 0.0)
            if timer <= 0:
                continue
            timer = max(0.0, timer - dt)
            if timer <= 1e-9:
                timer = 0.0
                if steel:
                    enemy.deployed_at = self.player.clock
            enemy.spawn_timer = timer

    def spawn_wave(self, number):
        self.explored = set()
        self.traps = []
        self.broken = set()
        self.boss_fall = 0
        self.towers = {c: Tower(*c) for c in self.grid.blocked
                       if self.grid.flag_at(*c).kind=="pillar"}
        self.trap_cycle = -1
        previous = getattr(self,"room_profiles",{})
        self.previous_profile = max(previous.values(),key=lambda r:r.seconds,default=Profile())
        self.room_profiles = {}
        self.mind = Blackboard(self.grid,number,self.seed)
        self.started = self.player.clock
        self.clean = True
        self.wave = max(1, number)
        number = self.wave
        self.rewards.configure_wave(self.wave, bool(steel))
        for room in self.rooms:
            if room.room_type=="treasure":
                self.rewards.world_drop(*room.center)
        self.wave_break = 0.0
        self.next_wave_error = ""
        self.shop_completed = False
        self.threat = 1 + (number-1)//3
        stats = wave_scaling(number)
        count = stats["count"]
        late = bool(steel) and number >= LATE_WAVE_START
        self.wave_modifier = steel_wave_modifier(number) if steel else None
        for index in range(count):
            pos = self.find_spawn_point()
            if pos is not None:
                pool = ROSTERS[biome_for_wave(number)]
                if number < 5:
                    pool = pool[:number]
                boss = number%5==0 and not index
                kind = "architect" if boss else pool[(index+number)%len(pool)]
                pick = count-1-index
                if number>=6 and pick<self.level.counter_picks:
                    counters = self.previous_profile.preferences(pool)
                    if counters:
                        kind = counters[pick%len(counters)]
                if kind=="courier" and any(e.kind=="courier" for e in self.enemies):
                    kind = pool[0]
                miniboss = (bool(steel) and not boss and index == 0
                            and steel_miniboss_wave(number))
                if miniboss:
                    kind = steel_miniboss_kind(number)
                elite = number >= 4 and index == 1
                if late and self.rng.random() < late_elite_chance(number):
                    elite = True
                if steel and boss and steel_elite_boss_wave(number):
                    elite = True
                if miniboss:
                    elite = False
                enemy = self.make_enemy(pos[0], pos[1], kind, elite, miniboss=miniboss)
                enemy.spawn_timer = index * stats["spawn_delay"]
                self.enemies.append(enemy)
        from last_echo.traps import layout
        self.trap_types = layout(self,number)
        self.traps = list(self.trap_types)

    def find_spawn_point(self):
        """Random room cell far from the player."""
        px, py = self.player.x, self.player.y
        candidates = [r for r in self.rooms if r.required and r.room_type != "start"]
        if not candidates:
            candidates = [r for r in self.rooms if r.required]
        for _ in range(200):
            room = self.rng.choice(candidates)
            x = self.rng.randint(room.x, room.x + room.w - 1)
            y = self.rng.randint(room.y, room.y + room.h - 1)
            if not self.grid.is_walkable(x, y):
                continue
            flag = self.grid.flag_at(x, y)
            if flag is not None and flag.blocks_move:
                continue
            if abs(x - px) + abs(y - py) < 8:
                continue
            if all(math.hypot(x-e.x,y-e.y)>.75 for e in self.enemies):
                return (x, y)
        return None

    # -------------------------------------------------------------- updating

    def walkable_at(self, x, y, radius=PLAYER_RADIUS):
        return can_stand(self.grid, x, y, radius)

    def update(self, dt, move, attack, aim, dash=False):
        if self.state != "playing":
            return
        self.player.visual_move_requested = bool(move[0] or move[1])
        if attack and not self.player.attack_button_down:
            self.player.buffer = .22
        if self.freeze > 0 and not dash:
            self.freeze -= dt
            self.player.attack_button_down = bool(attack)
            return
        self.shake = max(0, self.shake-dt)
        self.numbers = [(x,y,n,t-dt) for x,y,n,t in self.numbers if t>dt]
        before = self.player.health, self.player.dash_cooldown
        self.update_spawns(dt)
        self.update_player(dt, move, attack, aim, dash)
        self.update_enemies(dt)
        self.boss_fall = max(0,self.boss_fall-dt)
        if self.enemies:
            self.update_floor(dt)
        active = self.active_enemies
        if active:
            p = self.player
            room = next((r.id for r in self.rooms if r.contains(round(p.x),round(p.y))),-1)
            self.room_profiles.setdefault(room,Profile()).observe(
                p,active,dt,p.dash_cooldown>before[1],before[0]-p.health)
        self.update_effects(dt)
        coins = self.rewards.coins
        self.rewards.collect(self.player)
        if steel and self.rewards.coins>coins:
            self.player.salvage_time = self.player.clock
        self.check_wave(dt)

    def update_player(self, dt, move, attack, aim, dash=False):
        """Cut an update at the moment a dash attack starts to hit.

        A dash moves far in one update. Without the cut, a slow computer would test
        the first hit later, so from another place, than a fast one.
        """
        player = self.player
        opens = player.attack_time - player.attack_duration*(1-SLASH_DAMAGE_START)
        if player.swing == "DashAttack" and 0 < opens < dt-1e-9:
            self.step_player(opens+1e-9, move, attack, aim, dash)
            first = player.visual_motion
            self.step_player(dt-opens-1e-9, move, attack, aim)
            player.visual_motion = first[0]+player.visual_motion[0], first[1]+player.visual_motion[1]
        else:
            self.step_player(dt, move, attack, aim, dash)

    def step_player(self, dt, move, attack, aim, dash=False):
        self.beams = [(a,b,t-dt) for a,b,t in self.beams if t>dt]
        player = self.player
        player.visual_hurt = max(0.0, getattr(player, "visual_hurt", 0.0) - dt)
        player.revive_guard = max(0.0, player.revive_guard - dt)
        player.attack_time = max(0.0, player.attack_time - dt)
        player.attack_cooldown = max(0.0, player.attack_cooldown - dt)
        player.combo_timer = max(0.0, player.combo_timer - dt)
        if not player.combo_timer and not player.attack_time:
            player.combo_step = 0
        old_x, old_y = player.x, player.y
        mc, mr = move
        player.visual_move_requested = bool(mc or mr)
        # Screen-space directions have equal speed on the isometric view.
        player.dash_cooldown = max(0.0, player.dash_cooldown - dt)
        player.dash_trail = [(x, y, life - dt) for x, y, life in player.dash_trail
                             if life > dt]
        if dash and player.dash_cooldown <= 0:
            dc, dr = mc, mr
            if math.hypot(dc, dr) < 0.001:
                dc, dr = aim[0] - player.x, aim[1] - player.y
                if math.hypot(dc, dr) < 0.001:
                    dc, dr = player.aim_x, player.aim_y
            sx, sy = dc - dr, (dc + dr) * 0.5
            length = math.hypot(sx, sy)
            if length:
                sx, sy = sx / length, sy / length
                player.dash_direction = ((sx + 2 * sy) / 2, (2 * sy - sx) / 2)
                player.dash_time = DASH_DURATION
                player.dash_cooldown = DASH_COOLDOWN * self.rewards.dash_multiplier
                player.attack_time = 0
                player.vel = [0.0, 0.0]

        speed = player.speed * (1.5 if getattr(player, "visual_running", False) else 1.0)
        # A press during any part of the last dash update still counts as a dash attack.
        player.dashing = player.dash_time > 1e-9
        if player.dash_time > 0:
            dash_dt = min(dt, player.dash_time)
            dc, dr = player.dash_direction
            player.dash_trail.append((player.x, player.y, 0.15))
            player.x, player.y = slide_move(
                self.grid, player.x, player.y, dc * player.speed * DASH_SPEED_MULTIPLIER * dash_dt,
                dr * player.speed * DASH_SPEED_MULTIPLIER * dash_dt, player.radius)
            player.dash_time = max(0.0, player.dash_time - dt)
        else:
            k = min(1.0, 14 * dt)
            player.vel[0] += (mc * speed - player.vel[0]) * k
            player.vel[1] += (mr * speed - player.vel[1]) * k
            player.x, player.y = slide_move(
                self.grid, player.x, player.y,
                player.vel[0] * dt, player.vel[1] * dt,
                player.radius)

        player.clock += dt
        player.visual_motion = (player.x - old_x, player.y - old_y)

        # Aim toward the mouse position in grid space.
        ax, ay = aim[0] - player.x, aim[1] - player.y
        length = math.hypot(ax, ay)
        if length > 0.01:
            angle = math.atan2(ay,ax)
            player.aim_x, player.aim_y = math.cos(angle), math.sin(angle)

        pressed = bool(attack)
        new_press = pressed and not player.attack_button_down
        player.attack_button_down = pressed
        player.buffer = .22 if new_press else max(0, player.buffer-dt)
        if (pressed or player.buffer) and player.attack_cooldown <= 1e-8 and not player.visual_hurt:
            player.buffer = 0
            player.special = bool(player.combo_timer and player.dashing)
            player.swing = ("DashAttack" if player.dashing else
                            "Attack3" if player.combo_timer > 0 else "Attack1")
            player.attack_pose = {"Attack1":"attack","Attack3":"alternate","DashAttack":"dash_attack"}[player.swing]
            player.attack_duration = SLASH_DURATION / (1+player.haste)
            # A dash has already moved in this update, so its swing counts the update too.
            player.attack_time = player.attack_duration - (dt if player.dashing else 0)
            player.attack_cooldown = PLAYER_ATTACK_COOLDOWN / (1+player.haste)
            player.attack_elapsed = 0.0
            player.attack_direction = (player.aim_x, player.aim_y)
            player.slash_hits.clear()
            player.attack_lunged = False
            player.swing_reach = player.reach * (1.4 if player.dashing else 1.0)
            if LEGACY_PULSE_ENABLED:
                self.fire(player)
            repeats = player.echo if player.swing == "Attack3" else player.trail if player.dashing else 0
            for index in range(repeats):
                ghost = copy.copy(player)
                ghost.slash_hits = set()
                self.echoes.append((.28+.14*index,ghost))
            player.combo_step = {"Attack1":1,"Attack3":2,"DashAttack":0}[player.swing]
            player.combo_timer = player.window if player.combo_step == 1 else 0.0

        facing = player.attack_direction if player.attack_time else player.visual_motion
        if abs(facing[0]) + abs(facing[1]) > 1e-6:
            player.direction = screen_facing(*facing)
        if abs(facing[0] - facing[1]) > 1e-6:
            player.left = facing[0] < facing[1]
        if player.attack_time > 0:
            player.attack_elapsed = player.attack_duration - player.attack_time
            progress = player.attack_elapsed / max(player.attack_duration, 1e-6)
            if not player.attack_lunged and progress >= SLASH_DAMAGE_START:
                player.attack_lunged = True
                dx, dy = player.attack_direction
                player.x, player.y = slide_move(self.grid, player.x, player.y,
                                                dx*.12, dy*.12, player.radius)
            if SLASH_DAMAGE_START <= progress <= SLASH_DAMAGE_END:
                self.apply_player_slash()


        for delay, ghost in self.echoes[:]:
            self.echoes.remove((delay,ghost))
            if delay > dt:
                self.echoes.append((delay-dt,ghost))
            else:
                self.effects.append(Effect(ghost.x,ghost.y,CYAN,ghost.reach))
                if LEGACY_PULSE_ENABLED:
                    self.fire(ghost)
                else:
                    self.apply_player_slash(ghost)

    def fire(self,player):
        """Trace a pulse along the continuous world bearing until the first contact."""
        dx,dy = player.attack_direction
        start = player.x,player.y
        width = .08 + max(0,player.arc-SLASH_ARC_HALF_DEGREES)*.006
        for i in range(1,round(10*player.reach*20)+1):
            x,y = player.x+dx*i/20,player.y+dy*i/20
            cell = round(x),round(y)
            if not self.grid.is_traversable(*cell):
                self.apply_player_slash(player,cell)
                break
            target = next((e for e in self.active_enemies if math.hypot(e.x-x,e.y-y)<e.radius+width),None)
            if target:
                self.apply_player_slash(player,target)
                break
        self.beams.append((start,(x,y),.085))

    def apply_player_slash(self, ghost=None, contact=None):
        player = ghost or self.player
        dx, dy = player.attack_direction
        for x,y in (tuple(self.grid.blocked) if contact is None else
                    [contact] if isinstance(contact,tuple) and contact in self.grid.blocked else []):
            flag = self.grid.flag_at(x,y)
            tower = self.towers.get((x,y))
            if tower and tower.hp and tower not in player.slash_hits and clear_view(
                    self.grid, player.x, player.y, x, y) and (contact is not None or slash_contains(
                    player.x,player.y,dx,dy,x,y,.3,player.swing_reach,player.arc)):
                player.slash_hits.add(tower)
                tower.hp -= 1
                tower.target = None
                tower.timer = 1.5
                if not tower.hp:
                    self.grid.set_flag(x,y,None)
                continue
            if (flag.kind.startswith("destructible") and
                    clear_view(self.grid, player.x, player.y, x, y) and
                    (contact is not None or slash_contains(player.x,player.y,dx,dy,x,y,.3,player.swing_reach,player.arc))):
                self.grid.set_flag(x,y,None)
                self.broken.add(((x-y)*HALF_WIDTH,(x+y)*HALF_HEIGHT))
                self.rewards.world_drop(x,y)
        for enemy in self.enemies[:]:
            if getattr(enemy, "spawn_timer", 0.0) > 0 or enemy in player.slash_hits:
                continue
            if contact is not None and contact is not enemy:
                continue
            if contact is None and not slash_contains(player.x, player.y, dx, dy, enemy.x, enemy.y,
                                  enemy.radius, player.swing_reach, player.arc):
                continue
            if not clear_view(self.grid, player.x, player.y, enemy.x, enemy.y):
                continue
            player.slash_hits.add(enemy)
            if enemy.kind=="sentinel" and getattr(enemy,"attack_phase","ready") in ("ready","windup"):
                gx,gy = enemy.guard
                rx,ry = player.x-enemy.x,player.y-enemy.y
                if gx*rx+gy*ry > math.hypot(rx,ry)*.32:
                    self.effects.append(Effect(enemy.x,enemy.y,GUARD,.4))
                    if steel:
                        steel.blocks[enemy] = self.effects[-1]
                    continue
            damage = round(player.damage * (2+player.rush if player.special else
                            1.5+player.rush if player.swing == "DashAttack" else
                            1.3+player.finish if player.swing == "Attack3" else 1))
            damage += 6 if self.boost else 0
            enemy.health -= damage
            if enemy.health <= enemy.max_health * min(.5,player.execute):
                enemy.health = 0
            self.heal_player(player.leech)
            self.freeze, self.shake = .035, .09
            self.numbers.append((enemy.x,enemy.y,damage,.45))
            if getattr(enemy,"attack_phase","ready")=="ready":
                enemy.x, enemy.y = slide_move(self.grid, enemy.x, enemy.y, dx*.16, dy*.16, enemy.radius)
            enemy.hit_flash = 0.15
            self.effects.append(Effect(enemy.x, enemy.y, DANGER, 0.2, 0.2))
            if enemy.health <= 0:
                if enemy.kind=="courier":
                    self.award(kills=350)
                    self.rewards.bonus_coins(10)
                if enemy.kind=="architect":
                    self.boss_fall = DEATH_TIME["architect"]
                    self.rewards.bonus_coins(30)
                self.enemies.remove(enemy)
                self.streak = min(10,self.streak+1)
                self.award(kills=100, chain=10*(self.streak-1), risk=25*(self.threat-1),
                           elite=500 if enemy.kind=="architect" else
                           300 if getattr(enemy,"miniboss",False) else
                           150 if enemy.elite else 0)
                self.rewards.bonus_coins(player.bounty)
                self.rewards.kill_drop(enemy.x, enemy.y)
                burst = Effect(enemy.x, enemy.y, DANGER, 0.5, 0.4, 2.5)
                burst.art_kind = "shutdown_small"
                self.effects.append(burst)

    def trap_time(self):
        return (self.player.clock-self.started)/max(0.8, 3.0-.45*((self.wave-1)//5))

    def summon_adds(self, boss, count=2):
        made = 0
        for a, b in ((2,0), (-2,0), (0,2), (0,-2), (2,2), (-2,-2)):
            x, y = round(boss.x) + a, round(boss.y) + b
            if (self.walkable_at(x, y, .23) and (x, y) not in self.traps
                    and all(math.dist((x, y), (e.x, e.y)) > .7
                            for e in [self.player, *self.enemies])):
                add = self.make_enemy(x, y, "drone")
                add.summoned = True
                if steel:
                    add.deployed_at = self.player.clock
                self.enemies.append(add)
                made += 1
                if made == count:
                    break

    def heal_player(self, amount):
        p = self.player
        amount = max(0, int(round(amount)))
        p.health = min(whole_hp(p.max_health), whole_hp(p.health) + amount)

    def _lose_player_health(self, amount):
        p = self.player
        p.health = max(0, whole_hp(p.health) - max(1, int(round(amount))))
        if not p.health:
            if p.revive:
                p.revive -= 1
                p.health = max(1, whole_hp(p.max_health) // 2)
                if steel:
                    p.revive_guard = CORE_PROTECTION_SECONDS
            else:
                self.state = "gameover"

    def take_hit(self,source,damage):
        p = self.player
        if p.dash_time or p.revive_guard or self.state!="playing":
            return
        self.last_hit = source
        self._lose_player_health(round(damage - p.armor))
        self.clean = False
        self.streak = 0
        p.visual_hurt = .15
        p.attack_time = p.combo_timer = 0
        self.effects.append(Effect(p.x,p.y,DANGER,.35,.3))

    def update_floor(self,dt=1/60):
        for tower in self.towers.values():
            tower.update(self,dt)
        p = self.player
        for i,room in enumerate(self.rooms):
            if room.contains(round(p.x),round(p.y)):
                self.explored.add(i)
        time = self.trap_time()
        if (time%1 > .86 and self.trap_cycle != int(time)
                and not p.dash_time and not p.revive_guard
                and any(math.dist((p.x,p.y),c)<.5 for c in self.traps)):
            self.trap_cycle = int(time)
            self.clean = False
            self.streak = 0
            self.last_hit = "trap"
            self._lose_player_health(8)
            p.visual_hurt = .15
            p.attack_time = 0

    def update_enemies(self, dt):
        player = self.player
        active = self.active_enemies
        if not active:
            return
        if self.mind.grid is not self.grid:
            self.mind = Blackboard(self.grid,self.wave,self.seed)
        self.mind.begin(player,active)
        late_steel = bool(steel) and self.wave >= LATE_WAVE_START
        tactics_active = bool(steel) and self.wave >= STEEL_WAVE_START
        selected = (steel_tactics.select_attackers(active, player, self.grid, self.wave,
                                                   self.level.attack_group)
                    if tactics_active else set())
        surround = (steel_tactics.assign_surround(self.grid, active, player, selected)
                    if tactics_active else {})
        for enemy in active[:]:
            buffed = bool(steel) and getattr(enemy, "support_buff", 0) > player.clock
            if enemy.kind == "ravager":
                enemy.aura -= dt
                if enemy.aura <= 0:
                    enemy.aura = 3
                    for ally in active:
                        if ally is not enemy and math.hypot(enemy.x-ally.x,enemy.y-ally.y)<3:
                            ally.health = min(ally.max_health, ally.health+5)
                            self.effects.append(Effect(ally.x,ally.y,HEAL))
                            if steel:
                                self.effects[-1].repair_pair = enemy,ally
                                ally.support_buff = player.clock + STEEL_SUPPORT_BUFF_DURATION
            enemy.trail = [(x,y,t-dt) for x,y,t in enemy.trail if t>dt]
            if enemy.kind == "architect":
                phase = architect_phase(enemy.health, enemy.max_health)
                enemy.base_speed = getattr(enemy, "base_speed", enemy.speed)
                enemy.speed = enemy.base_speed * (1 + .2 * (phase - 1))
                if phase != getattr(enemy, "last_phase", 1):
                    enemy.last_phase = phase
                    self.shake = .3
                    self.effects.append(Effect(enemy.x, enemy.y, DANGER, 1.0, .6, 4))
                    if steel:
                        self.effects[-1].art_kind = "phase_shock"
                        steel.shifts[enemy] = phase,self.effects[-1]
                    adds = (STEEL_ELITE_BOSS_ADDS if steel and enemy.elite
                            and steel_elite_boss_wave(self.wave) else 2)
                    self.summon_adds(enemy, adds)
            enemy.attack_timer = max(0.0, enemy.attack_timer - dt)
            enemy.hit_flash = max(0.0, enemy.hit_flash - dt)
            enemy.visual_direction = (0.0, 0.0)
            dist = math.hypot(player.x - enemy.x, player.y - enemy.y)
            reach = ATTACK_PROFILES.get(enemy.kind, ATTACK_PROFILES["stalker"])[3]
            visible = dist <= reach and clear_view(self.grid, enemy.x, enemy.y, player.x, player.y)
            previous_phase = getattr(enemy, "attack_phase", "ready")
            if steel and getattr(enemy, "miniboss_special", None):
                miniboss_attacks.update(enemy, player, dt, player.clock, self.grid, self.take_hit)
                continue
            if steel and miniboss_attacks.trigger_in_range(
                    enemy, player, self.grid, self.wave, player.clock):
                miniboss_attacks.start(enemy, player, self.grid, self.wave, player.clock,
                                       self.level.warning_time)
                miniboss_attacks.update(enemy, player, dt, player.clock, self.grid, self.take_hit)
                continue
            if enemy.kind=="courier" and dist<6:
                enemy.escape -= dt
                if enemy.escape<=0:
                    self.enemies.remove(enemy)
                    continue
            if enemy.kind=="sentinel" and previous_phase=="ready" and dist:
                enemy.guard = ((player.x-enemy.x)/dist,(player.y-enemy.y)/dist)
            self.mind.think(enemy,player,dist,reach,visible,dt)
            if tactics_active:
                steer = steel_tactics.coordinate(
                    enemy, player, self.grid, selected, surround, reach)
                if steer is not None:
                    enemy.action, enemy.goal = steer
            profile = steel_tactics.attack_profile(enemy.kind, self.wave) if tactics_active else None
            if self.level.warning_time != 1:
                windup, *rest = profile or ATTACK_PROFILES.get(enemy.kind, ATTACK_PROFILES["stalker"])
                profile = (windup*self.level.warning_time, *rest)
                enemy.windup_duration = profile[0]
            special = late_steel and late_attacks.is_special(enemy)
            if special:
                hit = late_attacks.update(enemy, player, dist, visible and (
                    previous_phase!="ready" or enemy.action=="attack"), dt, player.clock,
                    active, profile=profile)
            else:
                hit = update_attack_state(enemy, dist, dt, visible and (
                    previous_phase!="ready" or enemy.action=="attack"), profile=profile)
            windup_started = enemy.attack_phase == "windup" and previous_phase != "windup"
            if windup_started and (previous_phase == "ready"
                                   or (late_steel and enemy.kind == "ram")):
                enemy.target = (player.x,player.y)
                enemy.origin = (enemy.x,enemy.y)
                enemy.rush_hit = False
                enemy.pattern = architect_phase(enemy.health,enemy.max_health) if enemy.kind == "architect" else 1
                if enemy.kind == "ranger":
                    enemy.attack_start = (enemy.x, enemy.y)
                    lead_x, lead_y = player_lead(player, dt)
                    enemy.attack_end = (player.x + lead_x, player.y + lead_y)
                    aim_x = enemy.attack_end[0] - enemy.attack_start[0]
                    aim_y = enemy.attack_end[1] - enemy.attack_start[1]
                    aim_dist = math.hypot(aim_x, aim_y)
                    enemy.attack_facing = ((aim_x / aim_dist, aim_y / aim_dist)
                                           if aim_dist > 0.001 else (1.0, 0.0))
                else:
                    enemy.attack_facing = (((player.x - enemy.x) / dist,
                                            (player.y - enemy.y) / dist)
                                           if dist > 0.001 else (1.0, 0.0))
            if special and windup_started:
                late_attacks.start_windup(enemy, player, dt=dt)
            if tactics_active and windup_started:
                steel_tactics.begin_windup(enemy, player, self.grid, self.wave, profile)
            if enemy.attack_phase != "ready":
                # Keep the direction fixed during the warning so the player can move away.
                vx, vy = getattr(enemy, "attack_facing", (1.0, 0.0))
                enemy.sprite_direction = screen_facing(vx, vy)
                impact = previous_phase=="windup" and enemy.attack_phase=="attack"
                if enemy.kind=="courier":
                    hit = False
                    if enemy.attack_phase=="attack":
                        enemy.x,enemy.y = slide_move(self.grid,enemy.x,enemy.y,-vx*dt*3,-vy*dt*3,enemy.radius)
                if enemy.kind=="drone" and impact and not enemy.summoned:
                    enemy.summoned = True
                    for a,b in ((1,0),(0,1),(-1,0),(0,-1)):
                        x,y = round(enemy.x)+a,round(enemy.y)+b
                        if (self.walkable_at(x,y,.23) and (x,y) not in self.traps and
                                all(math.dist((x,y),(e.x,e.y))>.7 for e in [player,*self.enemies])):
                            drone = self.make_enemy(x,y,"drone")
                            drone.summoned = True
                            drone.spawn_timer = 0.0
                            self.enemies.append(drone)
                            if steel:
                                drone.deployed_at = player.clock
                                steel.split_attacks[enemy] = enemy.attack_count
                            break
                if enemy.kind=="ram":
                    hit = False
                    if enemy.attack_phase=="attack":
                        step = min(7.6*dt, max(0,reach-math.dist(enemy.origin,(enemy.x,enemy.y))))
                        enemy.x,enemy.y = slide_move(self.grid,enemy.x,enemy.y,vx*step,vy*step,enemy.radius)
                        if (not enemy.rush_hit and math.dist((enemy.x,enemy.y),(player.x,player.y))<.42
                                and attack_contains("ram",player.x-enemy.origin[0],player.y-enemy.origin[1],(vx,vy))):
                            enemy.rush_hit = True
                            self.take_hit("ram", enemy.damage * (
                                STEEL_SUPPORT_BUFF_DAMAGE if buffed else 1.0))
                if enemy.kind=="borer":
                    borer_move_at = (
                        max(0.0, getattr(enemy, "windup_duration", ATTACK_PROFILES["borer"][0])
                            - STEEL_BORER_TUNNEL_WINDOW)
                        if tactics_active else .78)
                    if enemy.attack_phase=="windup" and enemy.phase_time>borer_move_at:
                        step = min(dt*6,max(0,math.dist(enemy.target,(enemy.x,enemy.y))-.36))
                        enemy.x,enemy.y = slide_move(self.grid,enemy.x,enemy.y,vx*step,vy*step,enemy.radius)
                    hit = impact and math.dist(enemy.target,(player.x,player.y))<.78 and dist<.85 and visible
                if hit and player.dash_time <= 0:
                    if special and enemy.kind == "ranger":
                        connected = late_attacks.shot_hits(enemy, player)
                    elif enemy.kind == "ranger":
                        connected = ranger_hit(player, enemy.attack_start, enemy.attack_end)
                    else:
                        connected = attack_contains(
                            enemy.kind, player.x - enemy.x,
                            player.y - enemy.y, (vx, vy), enemy.pattern)
                    if connected:
                        self.take_hit(enemy.kind, enemy.damage * (
                            STEEL_SUPPORT_BUFF_DAMAGE if buffed else 1.0))
                if enemy.kind=="phantom" and enemy.attack_phase=="attack":
                    enemy.trail.append((enemy.x,enemy.y,.14))
                    enemy.x,enemy.y = slide_move(self.grid,enemy.x,enemy.y,vx*10*dt,vy*10*dt,enemy.radius)
                continue

            if enemy.action in ("attack","wait"):
                continue
            tx,ty = enemy.goal
            dx, dy = tx - enemy.x, ty - enemy.y
            distance = math.hypot(dx, dy)
            if distance < 0.001:
                continue
            speed = enemy.speed * (STEEL_SUPPORT_BUFF_SPEED if buffed else 1.0)
            step = min(distance, speed * dt)
            dx, dy = dx / distance * step, dy / distance * step
            old_x, old_y = enemy.x, enemy.y
            enemy.x, enemy.y = slide_move(
                self.grid, enemy.x, enemy.y, dx, dy, enemy.radius)
            enemy.visual_direction = (enemy.x - old_x, enemy.y - old_y)
            if abs(enemy.visual_direction[0]) + abs(enemy.visual_direction[1]) > 0.00001:
                vx, vy = enemy.visual_direction
                enemy.sprite_direction = screen_facing(vx, vy)
            if math.hypot(*enemy.visual_direction)<.00001:
                enemy.goal = (round(enemy.x),round(enemy.y))
        separate(self.grid,active,dt)

    def update_effects(self, dt):
        for effect in self.effects:
            effect.life -= dt
            effect.radius += effect.growth * dt
        self.effects = [e for e in self.effects if e.life > 0]

    def apply_perk(self, name):
        attr, amount, _ = PERKS[name]
        setattr(self.player,attr,getattr(self.player,attr)+amount)
        if attr == "max_health":
            self.heal_player(amount)
        self.rewards.dash_multiplier = 1/(1+self.player.recovery)

    def buy_shop_option(self, index):
        if self.state != "shop" or self.shop_bought or not 0 <= index < len(self.shop_options):
            return False
        price = self.shop_price(index)
        if self.rewards.coins < price:
            return False
        self.rewards.coins -= price
        self.apply_perk(self.shop_options[index])
        self.sold = index
        self.shop_bought = True
        if steel:
            self.shop_purchases += 1
        return True

    def shop_price(self, index):
        """Wave-scaled price for one of the three sector upgrade cards."""
        if index < 3 and not 0 <= index < len(self.shop_options):
            return 0
        if not 0 <= index <= 5:
            return 0
        if steel:
            return steel_shop_price(index, self.wave, self.shop_purchases)
        if index < 3:
            return round(SHOP_PRICES["ability"] * (1 + 0.15 * (self.wave - 1)))
        return (SHOP_PRICES["heal"], 20)[index - 3] if index in (3, 4) else 0

    def reroll_price(self):
        if steel:
            return steel_reroll_price(self.wave, self.shop_round)
        return 5

    def reroll_shop(self):
        price = self.reroll_price()
        if self.state != "shop" or self.rewards.coins < price or self.shop_bought:
            return False
        self.rewards.coins -= price
        self.shop_round += 1
        self.shop_options = self.roll_shop(self.wave + self.shop_round * 100)
        return True

    def roll_shop(self, wave):
        # Steel revives come only from Echo Cores, so its shop has no Phoenix.
        return shop_choices(self.seed, wave, ("Phoenix",) if steel else ())

    def repairs_left(self):
        """Repairs still allowed in this shop, or None without a limit."""
        limit = self.level.repairs_per_shop
        return None if limit is None else max(0, limit-self.shop_repairs)

    def repair(self):
        p = self.player
        if p.health >= p.max_health or self.repairs_left() == 0:
            return False
        if not self.rewards.buy("heal", p, self.shop_price(3)):
            return False
        self.shop_repairs += 1
        return True

    def offer_boss_reward(self):
        """One choice after a boss: Echo Core, a rare upgrade, or coins."""
        self.boss_reward = [("upgrade", boss_upgrade(self.seed, self.wave, self.shop_options)),
                            ("coins", self.shop_price(0))]
        if self.level.max_cores:
            self.boss_reward.insert(0, ("core", None))

    def can_take_boss_reward(self, index):
        if self.state != "shop" or not self.boss_reward or not 0 <= index < len(self.boss_reward):
            return False
        return self.boss_reward[index][0] != "core" or self.player.revive < self.level.max_cores

    def take_boss_reward(self, index):
        if not self.can_take_boss_reward(index):
            return False
        kind, value = self.boss_reward[index]
        if kind == "core":
            self.player.revive += 1
        elif kind == "upgrade":
            self.apply_perk(value)
        else:
            self.rewards.coins += value
        self.boss_reward = None
        return True

    def leave_shop(self):
        if self.state == "shop":
            self.boss_reward = None
            self.state = "playing"
            self.shop_completed = True
            self.wave_break = 0.05

    def award(self, **items):
        for key,value in items.items():
            self.breakdown[key] += value
            self.score += value

    def check_wave(self, dt):
        if self.state in ("won","gameover"):
            return
        if self.enemies or self.boss_fall:
            return
        if self.wave_break <= 0:
            self.boost = False
            self.heal_player(self.player.regen)
            self.award(clear=250, flawless=200 if self.clean else 0, speed=max(0,300-int(6*(self.player.clock-self.started))))
            self.wave_break = 3.0
            return
        if self.next_wave_pending and self.next_wave_generator is None:
            # Keep the intro screen up until the prepared map is ready.
            self.wave_break = 0.05
            return
        self.wave_break -= dt
        if self.wave_break <= 0:
            if not self.shop_completed:
                self.wave_break = 0.05
                self.state = "shop"
                self.shop_round = 0
                self.shop_repairs = 0
                self.shop_options = self.roll_shop(self.wave)
                self.shop_bought = False
                if steel and self.wave%5 == 0:
                    self.offer_boss_reward()
                return
            if self.next_wave_generator is None:
                # The next map may still be preparing after the shop closes.
                self.wave_break = 0.05
                return
            self.adopt_generator(self.next_wave_generator)
            self.next_wave_generator = None
            self.next_wave_pending = False
            self.spawn_wave(self.wave + 1)


# ===========================================================================
# Isometric rendering
# ===========================================================================

def parse_args(argv):
    seed = None
    wave = None
    i = 0
    while i < len(argv):
        if argv[i] == "--wave" and i + 1 < len(argv):
            wave = int(argv[i + 1])
            i += 2
        elif argv[i] == "--seed" and i + 1 < len(argv):
            seed = int(argv[i + 1])
            i += 2
        elif argv[i].lstrip("-").isdigit():
            seed = int(argv[i])
            i += 1
        else:
            i += 1
    if seed is None:
        seed = random.randrange(0, 2**31)
    return seed, wave


def parse_level(argv):
    """--level easy|normal|hard|hardcore, or None."""
    for name, value in zip(argv, argv[1:]):
        if name == "--level" and value.lower() in DIFFICULTIES:
            return value.lower()
    return None


def env_start_wave():
    if os.environ.get("LAST_ECHO_ART") != "steel":
        return None
    try:
        wave = int(os.environ.get("LAST_ECHO_START_WAVE", ""))
    except ValueError:
        return None
    return wave if wave >= 1 else None


def parse_template_override(argv):
    """Return a validated --template KEY for dev map inspection."""
    if "--template" in argv:
        index = argv.index("--template")
        if index + 1 < len(argv) and argv[index + 1] in TEMPLATES:
            return argv[index + 1]
    return None


# (template key, representative wave) used by the T inspection hotkey.
TEMPLATE_PRESETS = (
    ("foundry", 3),
    ("reactor", 7),
    ("depot", 13),
    ("killbox", 17),
    ("boss", 10),
)


def next_template_preset(current):
    """Cycle through the five templates, starting at foundry if unset."""
    keys = [key for key, _wave in TEMPLATE_PRESETS]
    if current not in keys:
        return TEMPLATE_PRESETS[0]
    return TEMPLATE_PRESETS[(keys.index(current) + 1) % len(keys)]


# Display-related globals. They stay None at import time and are created
# ONCE by init_display() (called from main). Importing this module must
# have NO side effects: no window, no fonts, no argument parsing.
steel = None
screen = None
clock = None
title_font = None
font = None
small_font = None
big_font = None
background = None

cyan = (71, 221, 242)
from last_echo.assets_config import DANGER, GUARD, HEAL
from last_echo.asset_visuals import warning, warning_ring
line_color = (46, 79, 98)
wall_top = (71, 96, 116)
wall_left = (34, 52, 70)
wall_right = (48, 72, 90)


def add_soft_light(surface, center, color, radius):
    glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for size in range(radius, 0, -4):
        alpha = (radius - size) * 22 // radius
        pygame.draw.circle(glow, (*color, alpha), (radius, radius), size)
    surface.blit(glow, (center[0] - radius, center[1] - radius))


def make_background(seed=0):
    if steel:
        from last_echo.steel_art import ArchiveBackground
        return ArchiveBackground(steel)
    return SpaceBackground(seed)


def set_background(seed):
    global background
    background = make_background(seed)


def init_display(seed=0):
    """Create the window, clock, fonts and background exactly once.

    Called from main() (and from tests). Keeping this out of module level
    means importing last_echo_game has no side effects, which matters for
    tests and for web builds (Pygbag).
    """
    global steel, window, screen, clock, title_font, font, small_font, big_font, background
    pygame.init()
    window = pygame.display.set_mode((2*SCREEN_WIDTH,2*SCREEN_HEIGHT),
        0 if sys.platform == "emscripten" else pygame.SCALED)
    screen = pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT)).convert()
    steel = None
    if os.environ.get("LAST_ECHO_ART") == "steel":
        from last_echo.steel_art import SteelArt
        steel = SteelArt()
        pygame.mouse.set_visible(False)
    clock = pygame.time.Clock()
    title_font = PixelFont(2)
    font = PixelFont(2)
    small_font = PixelFont(1)
    big_font = PixelFont(3)
    background = make_background(seed)


def on_screen(sx, sy, margin=180):
    return -margin <= sx <= SCREEN_WIDTH + margin and -margin <= sy <= SCREEN_HEIGHT + margin


def projected_world(wx, wy, cam):
    return render_projected_to_screen(wx, wy, cam)


def actor_foot_anchor(entity, cam):
    sx, sy = render_world_to_screen(entity.x, entity.y, cam)
    return sx, sy + round(cam.zoomed_half_height)


def diamond_points(x, y, cam):
    hw = round(cam.zoomed_half_width)
    hh = round(cam.zoomed_half_height)
    th = round(cam.zoomed_tile_height)
    return [(x, y), (x + hw, y + hh), (x, y + th), (x - hw, y + hh)]


def inset_points(points, center_x, center_y, amount):
    return [(round(center_x + (x - center_x) * amount),
             round(center_y + (y - center_y) * amount)) for x, y in points]


def draw_floor(sx, sy, color, is_door, pulse, cam, tile_id=None, target=None, shade=0, palette="cold"):
    target = screen if target is None else target
    x, y = round(sx), round(sy)
    points = diamond_points(x, y, cam)
    if tile_id is not None and draw_terrain(target, x, y, cam, tile_id, shade, palette):
        return
    pygame.draw.polygon(target, color, points)
    pygame.draw.polygon(target, line_color, points, 1)
    center_y = y + round(cam.zoomed_half_height)
    if is_door:
        light = (45, 154 + pulse, 183 + pulse)
        pygame.draw.polygon(target, (19, 91, 117), inset_points(points, x, center_y, 0.8))
        pygame.draw.polygon(target, light, inset_points(points, x, center_y, 0.7), 3)
    else:
        inner = inset_points(points, x, center_y, 0.82)
        pygame.draw.line(target, (40, 72, 90), inner[0], inner[1], 1)


def draw_wall(sx, sy, cam, style=(0, False)):
    x, y = round(sx), round(sy)
    if draw_wall_tile(screen, x, y, cam, *style):
        return
    base = diamond_points(x, y, cam)
    top = [(px, py - cam.wall_height) for px, py in base]
    left_side = [top[3], top[2], base[2], base[3]]
    right_side = [top[1], top[2], base[2], base[1]]
    pygame.draw.polygon(screen, wall_left, left_side)
    pygame.draw.polygon(screen, wall_right, right_side)
    pygame.draw.polygon(screen, wall_top, top)
    pygame.draw.polygon(screen, (94, 125, 143), top, 1)


def _shade(color, factor):
    return tuple(max(0, min(255, round(c * factor))) for c in color)


def draw_block(sx, sy, cam, color, height_factor=1.0):
    """Debug isometric cube for one logical obstacle cell (F1 mode).

    Same diamond footprint as a wall tile, but with a custom color and
    height so cover looks low and crates/barrels look in between.
    """
    x, y = round(sx), round(sy)
    base = diamond_points(x, y, cam)
    height = max(2, round(cam.wall_height * height_factor))
    top = [(px, py - height) for px, py in base]
    left_side = [top[3], top[2], base[2], base[3]]
    right_side = [top[1], top[2], base[2], base[1]]
    pygame.draw.polygon(screen, _shade(color, 0.55), left_side)
    pygame.draw.polygon(screen, _shade(color, 0.75), right_side)
    pygame.draw.polygon(screen, color, top)
    pygame.draw.polygon(screen, _shade(color, 1.25), top, 1)


@lru_cache(maxsize=24)
def light(radius, color):
    disk = pygame.Surface((radius*2,radius*2))
    for r in range(radius,0,-1):
        pygame.draw.circle(disk,tuple(round(c*(1-r/radius)**2) for c in color),(radius,radius),r)
    return disk


def atmosphere(game, cam, biome):
    t = game.player.clock
    tint = REGIONS[biome][6]
    for i in range(5):
        x = int(i*357+t*9-cam.x*.1)%1700-220
        y = int(300*math.sin(i+t*.13)+400)
        screen.blit(light(220,tuple(c//4 for c in tint)),(x-220,y-220),special_flags=pygame.BLEND_ADD)
    for i in range({"ash":85,"cold":42,"dusk":62}[biome]):
        x = (97*i+12*math.sin(i+t)-cam.x*.25)%SCREEN_WIDTH
        y = (73*i-t*(-12 if biome=="cold" else 19)-cam.y*.25)%SCREEN_HEIGHT
        pygame.draw.circle(screen,tuple(90+c for c in tint),(x,y),1+i%2)
    screen.blit(vignette(),(0,0),special_flags=pygame.BLEND_MULT)


@lru_cache(maxsize=1)
def vignette():
    mask = pygame.Surface((128,80))
    mask.fill((185,185,196))
    for i in range(80,39,-1):
        shade = min(255,185+2*(80-i))
        pygame.draw.ellipse(mask,(shade,shade,min(255,shade+10)),(64-i,40-i*.64,i*2,i*1.28))
    return pygame.transform.scale(mask,(SCREEN_WIDTH,SCREEN_HEIGHT))


def draw_player(player, cam):
    s = cam.zoom
    x, y = actor_foot_anchor(player, cam)
    for tx, ty, life in player.dash_trail:
        px, py = render_world_to_screen(tx, ty, cam)
        if steel:
            steel.effect(screen,"fx/dash_wake",(px,py+cam.zoomed_half_height),1-life/.15,int(s))
        else:
            pygame.draw.line(screen,CYAN,(px,py),(px+3*s,py),2)
    if steel:
        phase = player.attack_elapsed / player.attack_duration
        active = None
        if player.attack_time and SLASH_DAMAGE_START <= phase <= SLASH_DAMAGE_END:
            active = (phase-SLASH_DAMAGE_START)/(SLASH_DAMAGE_END-SLASH_DAMAGE_START)
        draw_unit(screen,player,x,y,s,steel,active)
        return
    if player.attack_time > 0:
        progress = player.attack_elapsed / max(player.attack_duration, 1e-6)
        if SLASH_DAMAGE_START <= progress <= SLASH_DAMAGE_END:
            center = math.atan2(player.attack_direction[1], player.attack_direction[0])
            half = math.radians(player.arc)
            sweep = half * (progress - .5)
            points = []
            for step in range(5):
                angle = center + sweep - half + 2 * half * step / 4
                wx = player.x + math.cos(angle) * player.swing_reach
                wy = player.y + math.sin(angle) * player.swing_reach
                sx, sy = render_world_to_screen(wx, wy, cam)
                points.append((sx, sy + round(cam.zoomed_half_height)))
            pygame.draw.lines(screen, CYAN, False, points, max(1, round(2*s)))
            pygame.draw.lines(screen, GUARD, False, points[1:4], max(1, round(s)))
    if getattr(player,"halo",False):
        pygame.draw.ellipse(screen,GUARD,(x-10*s,y-4*s,20*s,8*s),2)
    aim = player.aim_x, player.aim_y
    if player.attack_time > 0:
        player.aim_x, player.aim_y = player.attack_direction
    draw_unit(screen, player, x, y, s)
    player.aim_x, player.aim_y = aim


def enemy_warning_world_points(enemy, facing=None):
    if enemy.kind == "ranger":
        if facing is None and hasattr(enemy, "attack_end"):
            start, end = late_attacks.shot_segment(enemy)
        else:
            start, end = late_attacks.shot_segment(enemy, facing)
        return ranger_lane_points(start, end)
    facing = facing or getattr(enemy, "attack_facing", (1.0, 0.0))
    return [(enemy.x + dx, enemy.y + dy)
            for dx, dy in attack_outline(enemy.kind, facing, enemy.pattern)]


def _project_warning_polygon(world_points, cam):
    points = []
    for wx, wy in world_points:
        sx, sy = render_world_to_screen(wx, wy, cam)
        points.append((sx, sy + round(cam.zoomed_half_height)))
    return points


def enemy_warning_polygons(enemy, cam):
    if steel and getattr(enemy, "miniboss_special", None):
        polygons = miniboss_attacks.warning_polygons(enemy)
    else:
        polygons = [enemy_warning_world_points(enemy)]
    return [_project_warning_polygon(polygon, cam) for polygon in polygons]


def enemy_warning_points(enemy,cam,facing=None):
    return _project_warning_polygon(enemy_warning_world_points(enemy, facing), cam)


def draw_enemy(enemy, cam, pose=None):
    s = cam.zoom
    x, y = actor_foot_anchor(enemy, cam)
    rear_edge = None
    if getattr(enemy, "attack_phase", "ready") == "windup":
        windup = getattr(enemy, "windup_duration",
                         ATTACK_PROFILES.get(enemy.kind, ATTACK_PROFILES["stalker"])[0])
        progress = min(1.0, enemy.phase_time / windup)
        special = bool(steel) and getattr(enemy, "miniboss_special", None)
        if enemy.kind=="borer" and not special:
            u,v = render_world_to_screen(*enemy.target,cam)
            warning_ring(screen,(u,v+cam.zoomed_half_height),26*s,progress,steel)
        if enemy.kind=="ram" and not special:
            pygame.draw.circle(screen,DANGER,(x,y),round(4*s*(1+math.sin(30*progress))),2)
        late_dirs = getattr(enemy, "late_shot_dirs", ()) if steel and enemy.kind == "ranger" else ()
        if special:
            polygons = enemy_warning_polygons(enemy, cam)
        elif late_dirs:
            polygons = [enemy_warning_points(enemy, cam, facing) for facing in late_dirs]
        else:
            polygons = [] if enemy.kind in ("borer","courier") else [enemy_warning_points(enemy,cam)]
        for points in polygons:
            if len(points) > 2:
                if steel:
                    steel.warning(screen, points, progress,
                                  steel_warning_color(enemy.kind, enemy.elite))
                else:
                    warning(screen, points, progress)
                if steel and enemy.kind=="architect" and enemy.pattern!=3 and pose and pose.direction>=2:
                    rear_edge = points+[points[0]]
    elif steel and enemy.kind=="architect" and pose and pose.state=="attack":
        trace = steel.boss_impact(screen,(x,y),pose,enemy_warning_points(enemy,cam),int(s))
        if pose.direction>=2 and pose.phase!=3:
            rear_edge = trace
    if enemy.kind=="ravager" and enemy.aura<.8 and not steel:
        pygame.draw.ellipse(screen,HEAL,(x-102*s,y-51*s,204*s,102*s),3)
        pygame.draw.line(screen,HEAL,(x-6*s,y-45*s),(x+6*s,y-45*s),3)
        pygame.draw.line(screen,HEAL,(x,y-51*s),(x,y-39*s),3)
    if steel and enemy.kind=="phantom":
        if enemy.trail:
            path = []
            for px,py,t in enemy.trail:
                u,v = render_world_to_screen(px,py,cam)
                path.append((u,v+cam.zoomed_half_height,t))
            steel.skid_trail(screen,path+[(x,y,0)],int(s))
    elif enemy.kind=="phantom":
        if getattr(enemy,"attack_phase","")=="windup":
            glow = light(round(27*s),(151,96,238))
            screen.blit(glow,glow.get_rect(center=(x,y-14*s)),special_flags=pygame.BLEND_RGB_ADD)
        if pose and enemy.trail:
            from last_echo.character_sprites import enemy_image
            trail = enemy_image(pose,max(8,round(ACTORS[pose.skin or pose.kind][1]*s))).copy()
            for px,py,t in enemy.trail[::3]:
                u,v = render_world_to_screen(px,py,cam)
                trail.set_alpha(int(750*t))
                screen.blit(trail,trail.get_rect(midbottom=(u,v+cam.zoomed_half_height)))
    radius = max(3,round(enemy.radius*39*s))
    shadow = pygame.Rect(x-radius,y-radius//2,2*radius,radius)
    if steel:
        steel.blit(screen,"world/contact_shadow",(x,y),int(s),int(enemy.radius>.27))
        if enemy.kind=="architect":
            steel.track_shadows(screen,(x,y),int(s))
    else:
        pygame.draw.ellipse(screen,(19,23,37),shadow)
    if enemy.elite and not steel:
        pygame.draw.ellipse(screen,GUARD,shadow.inflate(8,4),2)
    lens = None
    if steel and steel.has_enemy(enemy.kind):
        if pose is None:
            from last_echo.enemy_visuals import EnemyPose
            pose = EnemyPose(enemy.x,enemy.y,enemy.kind,getattr(enemy,"sprite_direction",0),"idle",0)
        lens = steel.draw_enemy(screen,(x,y),int(s),pose,enemy)
        if rear_edge:
            # Near-vertical rear shots can be wholly covered by the chassis.
            # Keep the outline legible without repainting the solid fill.
            pygame.draw.lines(screen,DANGER,False,rear_edge,3*int(s))
            pygame.draw.lines(screen,(204,228,232),False,rear_edge,int(s))
        if enemy.kind=="ravager":
            steel.repair_pulse(screen,(x,y),int(s),pose,enemy,lambda ally: actor_foot_anchor(ally,cam))
    else:
        draw_enemy_sprite(screen, enemy, x, y, s, pose)
    miniboss = bool(getattr(enemy,"miniboss",False))
    if enemy.elite or miniboss or enemy.health < enemy.max_health:
        body_height = ACTORS[getattr(enemy,"skin",enemy.kind)][1]
        if steel and steel.has_enemy(enemy.kind):
            body_height = max(body_height,steel.enemy_height(enemy.kind))
    if enemy.elite or miniboss:
        top = y-round((body_height+10)*s)
        if steel:
            steel.elite_badge(screen,(x,top-6*s),int(s))
        else:
            pygame.draw.polygon(screen,GUARD,[(x-7,top),(x,top-8),(x+7,top),(x,top+8)])
    if enemy.kind == "ranger" and getattr(enemy,"attack_phase","") == "attack":
        dirs = getattr(enemy, "late_shot_dirs", ()) if steel else ()
        if dirs:
            start_world = getattr(enemy, "attack_start", (enemy.x, enemy.y))
            for vx,vy in dirs:
                end_world = late_attacks.shot_end(enemy, (vx, vy), start_world)
                end_x, end_y = render_world_to_screen(*end_world, cam)
                end = (end_x, end_y + round(cam.zoomed_half_height))
                steel.sentry_beam(screen,lens or (x,y),end,
                                 enemy.phase_time/ATTACK_PROFILES["ranger"][1])
        else:
            vx,vy = enemy.attack_facing
            end_world = getattr(enemy, "attack_end",
                                late_attacks.shot_end(enemy, (vx, vy)))
            end_x, end_y = render_world_to_screen(*end_world, cam)
            end = (end_x, end_y + round(cam.zoomed_half_height))
            if steel:
                steel.sentry_beam(screen,lens or (x,y),end,
                                 enemy.phase_time/ATTACK_PROFILES["ranger"][1])
            else:
                pygame.draw.line(screen,DANGER,lens or (x,y),end,3)
                if lens:
                    pygame.draw.line(screen,GUARD,lens,end,1)
    if enemy.health < enemy.max_health or enemy.elite or miniboss:
        w = max(2, round(24 * s))
        h = max(2, round(3 * s))
        ratio = max(0.0, enemy.health / enemy.max_health)
        bar = pygame.Rect(x - w // 2, y - round((body_height+7) * s), w, h)
        if steel:
            steel.meter(screen,"enemy",bar,ratio)
            return
        pygame.draw.rect(screen, (40, 20, 25), bar)
        pygame.draw.rect(screen, (255, 90, 90),
                         (bar.x, bar.y, round(w * ratio), h))


def draw_effect(effect, cam):
    sx, sy = render_world_to_screen(effect.x, effect.y, cam)
    ratio = max(0.0, effect.life / effect.max_life)
    if steel:
        name = getattr(effect,"art_kind",None)
        if name:
            steel.effect(screen,"fx/"+name,(sx,sy+cam.zoomed_half_height),1-ratio,int(cam.zoom))
        else:
            # Existing generic cues retain their role colors in stepped sparks.
            tone = effect.color if ratio>.5 else (135,167,184)
            for i in range(4):
                a = i*math.pi/2
                d = max(3,round(effect.radius*cam.zoomed_half_width))
                x,y = round(sx+d*math.cos(a)),round(sy+d*.5*math.sin(a))
                pygame.draw.rect(screen,tone,(x,y,2,2))
        return
    color = tuple(round(c * ratio) for c in effect.color)
    r = max(1, round(effect.radius * cam.zoomed_half_width))
    pygame.draw.circle(screen, color, (round(sx), round(sy)), r, 2)


def build_render_queue(render_map, game, cam, debug=False):
    """Build one depth-sorted pass for walls, debug props and actors."""
    items = []
    sequence = 0

    def add(depth, layer, kind, data, foot_anchor):
        nonlocal sequence
        items.append(RenderItem(depth, layer, kind, data, foot_anchor, sequence))
        sequence += 1

    for wx, wy, depth in render_map.visible_static(cam, 'walls'):
        sx, sy = projected_world(wx, wy, cam)
        if on_screen(sx, sy, margin=max(120, math.ceil(70 * cam.zoom))):
            add(depth, WALL_LAYER, "wall", (wx, wy, render_map.wall_styles.get((wx, wy), (0, False))),
                (sx, sy + cam.zoomed_half_height))

    for wx, wy, depth, kind in render_map.visible_static(cam, 'blocks'):
        if (wx,wy) in game.broken:
            continue
        sx, sy = projected_world(wx, wy, cam)
        if on_screen(sx, sy, margin=max(120, math.ceil(70 * cam.zoom))):
            tower = game.towers.get((round((wx/HALF_WIDTH+wy/HALF_HEIGHT)/2),
                                     round((wy/HALF_HEIGHT-wx/HALF_WIDTH)/2)))
            frame = tower.frame() if tower else None
            if steel and tower:
                frame = steel.mortar_frame(tower,frame)
            add(depth, PROP_LAYER, "prop", (wx, wy, kind, render_map.room_palettes.get((wx, wy), "cold"),
                                           frame),
                (sx, sy + cam.zoomed_half_height))

    for enemy in game.active_enemies:
        add(enemy.x + enemy.y, ACTOR_LAYER, "enemy", enemy,
            actor_foot_anchor(enemy, cam))

    for pose in render_map.enemy_animations.departed:
        add(pose.x + pose.y, ACTOR_LAYER, "enemy_ghost", pose,
            actor_foot_anchor(pose, cam))

    player = game.player
    add(player.x + player.y, ACTOR_LAYER, "player", player,
        actor_foot_anchor(player, cam))
    return sorted(items, key=lambda item: item.sort_key())


def draw_steel_scene(items, render, cam):
    from last_echo.steel_art import origin

    z = int(cam.zoom)
    wall_pixels = pygame.mask.Mask(screen.get_size())
    actor_pixels = pygame.mask.Mask(screen.get_size())
    silhouettes = []

    # Reverse depth order tells us which walls are in front of each actor.
    for item in reversed(items):
        pos = item.foot_anchor
        is_wall = (item.kind == "wall" or
                   item.kind == "prop" and item.data[2] == "wall")
        if is_wall:
            key = "world/bulkhead"
            index = render.steel_masks[item.data[:2]]
            top_left = origin(pos,steel.entries[key]["pivot"],z)
            wall_pixels.draw(steel.sprite_mask(key,z,0,index),top_left)
            continue
        if item.kind == "prop":
            kind,frame = item.data[2],item.data[4]
            if kind == "pillar" and isinstance(frame,tuple):
                key,index,_ = frame
                mask = steel.sprite_mask(key,z,0,index)
                top_left = origin(pos,steel.entries[key]["pivot"],z)
            else:
                mask = steel.prop_mask(kind,z)
                top_left = origin(pos,(24,36),z)
            wall_pixels.draw(mask,top_left)
            continue
        if item.kind == "player":
            key,index,row,_ = steel.player_frame(item.data)
            color = (72,222,228,255)
        elif item.kind == "enemy" and steel.has_enemy(item.data.kind):
            pose = render.enemy_animations.pose_for(item.data)
            if pose is None:
                continue
            key,index,row,_ = steel.enemy_frame(pose,item.data)
            color = (135,167,184,255)
        else:
            continue

        body = steel.sprite_mask(key,z,row,index)
        top_left = origin(pos,steel.entries[key]["pivot"],z)
        if not screen.get_rect().colliderect(pygame.Rect(top_left,body.get_size())):
            continue
        # Work in the actor-sized mask. Visible body pixels and foreground
        # actors must never be replaced by the silhouette.
        offset = (-top_left[0],-top_left[1])
        hidden = body.overlap_mask(wall_pixels,offset)
        hidden.erase(actor_pixels,offset)
        if hidden.count():
            overlay = pygame.Surface(body.get_size(),pygame.SRCALPHA)
            hidden.to_surface(surface=overlay,setcolor=color,unsetcolor=(0,0,0,0))
            silhouettes.append((overlay,top_left,item.kind=="player"))
        visible = body.copy()
        visible.erase(wall_pixels,offset)
        actor_pixels.draw(visible,top_left)

    for item in items:
        if item.kind == "wall" or (item.kind == "prop" and item.data[2] == "wall"):
            steel.blit(screen,"world/bulkhead",item.foot_anchor,z,
                       render.steel_masks[item.data[:2]])
        else:
            draw_render_item(item,cam,render.enemy_animations)
    # Paint the cyan player cue last so it stays identifiable in a crowd.
    for overlay,top_left,is_player in sorted(reversed(silhouettes),key=lambda cue: cue[2]):
        screen.blit(overlay,top_left)


def draw_legacy_scene(items, render, cam):
    from last_echo.character_sprites import enemy_render
    foreground = []
    obscured = set()
    for item in reversed(items):
        x,y = item.foot_anchor
        if item.kind in ("wall","prop"):
            height = 88 if item.kind=="wall" and len(item.data[2])>4 and item.data[2][4]!=None else 54 if item.kind=="prop" and item.data[2]=="pillar" else 31
            foreground.append(pygame.Rect(x-24*cam.zoom,y-height*cam.zoom,48*cam.zoom,(height+10)*cam.zoom))
        elif item.kind=="enemy":
            body = pygame.Rect(x-13*cam.zoom,y-39*cam.zoom,26*cam.zoom,40*cam.zoom)
            if body.collidelist(foreground)>=0:
                obscured.add(item.sequence)
    covered = []
    for item in items:
        draw_render_item(item,cam,render.enemy_animations)
        if item.sequence in obscured:
            pose = render.enemy_animations.pose_for(item.data)
            if pose is None:
                continue
            x,y = item.foot_anchor
            image,offset = enemy_render(pose,max(8,round(ACTORS[pose.skin or pose.kind][1]*cam.zoom)))
            box = image.get_rect(midbottom=(round(x),round(y)+offset))
            rect = box.clip(screen.get_rect())
            if rect:
                covered.append((rect,screen.subsurface(rect).convert_alpha(),
                                image.subsurface(rect.move(-box.x,-box.y))))
    for rect,original,mask in covered:
        overlay = pygame.Surface(rect.size,pygame.SRCALPHA)
        # Use the changed pixels and the sprite alpha as a binary intersection.
        tint = (191,205,234,130)
        pygame.transform.threshold(overlay,original,None,(0,0,0,255),
                                   tint,1,screen.subsurface(rect).convert_alpha())
        overlay.blit(mask,(0,0),special_flags=pygame.BLEND_RGBA_MIN)
        overlay.fill(tint[:3],special_flags=pygame.BLEND_RGB_MAX)
        screen.blit(overlay,rect)


def draw_scene(render, game, cam, debug=False, verify=False):
    items = build_render_queue(render, game, cam, debug)
    if steel:
        draw_steel_scene(items,render,cam)
    else:
        draw_legacy_scene(items,render,cam)
    if verify:
        x,y = actor_foot_anchor(game.player,cam)
        rect = pygame.Rect(x-12*cam.zoom,y-32*cam.zoom,24*cam.zoom,26*cam.zoom)
        assert screen.get_rect().contains(rect), "Unit outside camera"
    for a,b,t in game.beams:
        pts = [render_world_to_screen(*point,cam) for point in (a,b)]
        pygame.draw.line(screen,CYAN,*[(x,y+cam.zoomed_half_height-14*cam.zoom) for x,y in pts],max(1,round(cam.zoom)))


def draw_render_item(item, cam, animations=None):
    if item.kind == "wall":
        wx, wy = item.data[:2]
        sx, sy = projected_world(wx, wy, cam)
        if on_screen(sx, sy, margin=max(120, math.ceil(70 * cam.zoom))):
            draw_wall(sx, sy, cam, item.data[2] if len(item.data) > 2 else (0, False))
        return
    if item.kind == "prop":
        wx, wy, kind = item.data[:3]
        palette = item.data[3] if len(item.data) > 3 else "cold"
        sx, sy = projected_world(wx, wy, cam)
        if on_screen(sx, sy, margin=max(120, math.ceil(70 * cam.zoom))):
            if steel and kind=="pillar" and isinstance(item.data[4],tuple):
                key,index,flash = item.data[4]
                steel.blit(screen,key,item.foot_anchor,int(cam.zoom),index,flash=flash)
                return
            if steel:
                steel.draw_prop(screen,kind,item.foot_anchor,int(cam.zoom))
                return
            if kind == "pillar" and draw_tower(screen, round(sx), round(sy + cam.zoomed_half_height), cam.zoom, palette, item.data[4]):
                return
            if kind != "pillar" and draw_moon_prop(screen, kind, sx, sy + cam.zoomed_half_height, cam.zoom, palette):
                return
            draw_block(sx, sy, cam, DEBUG_BLOCK_COLORS[kind],
                       DEBUG_BLOCK_HEIGHT[kind])
        return
    if not on_screen(item.foot_anchor[0], item.foot_anchor[1], margin=max(120, math.ceil(70 * cam.zoom))):
        return
    if item.kind == "player":
        draw_player(item.data, cam)
    elif item.kind == "enemy":
        pose = animations.pose_for(item.data) if animations else None
        draw_enemy(item.data, cam, pose)
    elif item.kind == "enemy_ghost":
        if steel and steel.has_enemy(item.data.kind):
            z = int(cam.zoom)
            if item.data.state!="escape" or item.data.elapsed<.15:
                steel.blit(screen,"world/contact_shadow",item.foot_anchor,z,int(ACTORS[item.data.kind][2]>.27))
                if item.data.kind=="architect":
                    steel.track_shadows(screen,item.foot_anchor,z)
            steel.draw_enemy(screen,item.foot_anchor,z,item.data)
            if item.data.kind=="architect" and item.data.state=="die":
                steel.effect(screen,"fx/shutdown_core",(item.foot_anchor[0],item.foot_anchor[1]-25*z),
                             item.data.elapsed/DEATH_TIME["architect"],z)
        else:
            draw_enemy_pose(screen, item.data, *item.foot_anchor, cam.zoom)


class RenderMap:
    """Precomputed unscaled world-space render data for the generated map."""

    def __init__(self, generator, visual_seed=0):
        self.generator = generator
        self.enemy_animations = EnemyAnimations()
        self.biome = biome_for_wave(generator.config.wave)
        # This RNG is independent of generation and gameplay randomness.
        visual_rng = random.Random(visual_seed + 1001)
        self.floor_styles = {}
        grid = generator.grid
        room_map = {}
        for room in generator.rooms:
            for cell in room.cells():
                room_map[cell] = room
        self.floors = []
        self.walls = []
        self.floor_marks = {}
        self.wall_styles = {}
        self.wall_palettes = {}
        self.room_palettes = {}
        self.door_positions = []
        self.blocks = []  # (wx, wy, depth, kind) for F1 debug obstacle blocks
        self.content_cells = []  # non-EMPTY cells used by content-aware overview
        for y in range(grid.height):
            for x in range(grid.width):
                cell = grid.get(x, y)
                wx = (x - y) * HALF_WIDTH
                wy = (x + y) * HALF_HEIGHT
                if cell != EMPTY:
                    self.content_cells.append((x, y))
                if cell in WALKABLE:
                    tile = visual_rng.choices(range(7),REGIONS[self.biome][0])[0]
                    edge = any(grid.get(x+a,y+b) not in WALKABLE for a,b in ((1,0),(-1,0),(0,1),(0,-1)))
                    self.floor_styles[(wx, wy)] = (tile, visual_rng.randint(-3,3) - 8*edge)
                    room = room_map.get((x, y))
                    self.room_palettes[(wx, wy)] = self.biome
                    flag = grid.flag_at(x, y)
                    kind = flag.kind if flag is not None else None
                    door = (x, y) in generator.doors
                    self.floors.append((wx, wy, cell, room, door, kind))
                    if door:
                        self.door_positions.append((wx, wy))
                    if kind in DEBUG_BLOCK_COLORS:
                        self.blocks.append((wx, wy, x + y, kind))
                elif cell == EMPTY and any(
                        grid.get(x + dx, y + dy) in WALKABLE
                        for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                        if (dx, dy) != (0, 0)):
                    self.walls.append((wx, wy, x + y))
                    self.wall_palettes[(wx, wy)] = self.biome
        # Small marks occur mostly beside walls. Keep neighbouring marks apart.
        marked_cells = set()
        for y in range(grid.height):
            for x in range(grid.width):
                if grid.get(x, y) not in WALKABLE or (x, y) in generator.doors:
                    continue
                near_edge = any(grid.get(x + dx, y + dy) not in WALKABLE
                                for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                                if (dx, dy) != (0, 0))
                nearby_mark = any((x + dx, y + dy) in marked_cells
                                  for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                if near_edge and not nearby_mark and visual_rng.random() < 0.22:
                    marked_cells.add((x, y))
                    self.floor_marks[((x - y) * HALF_WIDTH, (x + y) * HALF_HEIGHT)] = visual_rng.randrange(3)
        self.walls.sort(key=lambda w: w[2])
        for wx, wy, _ in self.walls:
            x = round((wx/HALF_WIDTH+wy/HALF_HEIGHT)/2)
            y = round((wy/HALF_HEIGHT-wx/HALF_WIDTH)/2)
            self.wall_styles[(wx,wy)] = border_style(grid,x,y,self.biome,visual_rng)
        self.landmark_anchor = min(self.floors, key=lambda floor: floor[1])[:2] if self.floors else None
        if steel:
            from last_echo.steel_art import wall_mask
            positions = [(u,v) for u,v,_ in self.walls]
            positions.extend((u,v) for u,v,_,kind in self.blocks if kind=="wall")
            cells = {((u//HALF_WIDTH+v//HALF_HEIGHT)//2,
                      (v//HALF_HEIGHT-u//HALF_WIDTH)//2) for u,v in positions}
            self.steel_masks = {((c-r)*HALF_WIDTH,(c+r)*HALF_HEIGHT):wall_mask(cells,c,r)
                                for c,r in cells}
        # Index static objects in projected-world chunks for fast camera culling.
        self.static_chunks = {}
        for kind, objects in (("walls", self.walls), ("blocks", self.blocks)):
            chunks = {}
            for item in objects:
                wx, wy = item[:2]
                chunks.setdefault((wx // 256, wy // 256), []).append(item)
            self.static_chunks[kind] = chunks
        self.floor_cache = None
        self.floor_cache_key = None
        self.floor_cache_camera = (0, 0)
        self.chunk_key = None
        self.chunk_index = {}
        self.chunks = OrderedDict()

    prepared_zoom = None

    def prepare(self, enemies, zoom):
        if zoom == self.prepared_zoom:
            return
        if steel:
            # All Steel cells are already cached by the loader.
            self.prepared_zoom = zoom
            return
        from last_echo.character_sprites import warm_actors
        from last_echo.assets_config import PROPS, TOWER_IDLE
        from last_echo.asset_visuals import wall_tile, terrain_tile
        from last_echo.moon_visuals import tower_frame

        warm_actors({e.skin for e in enemies}, zoom)
        if self.biome == "dusk":
            for i in range(2):
                scenery(i,zoom)
        for kind in PROPS:
            if kind.startswith("destructible"):
                wood(kind,max(1,round(34*zoom)))
        for index in STAIRS:
            prop_sprite(index,max(1,round(30*zoom)),self.biome)
        width = max(1, round(48 * zoom))
        for tile, shade in set(self.floor_styles.values()) | {(2, -9)}:
            terrain_tile(tile, width, shade, self.biome)
        for shade, cracked, palette, piece, tree in set(self.wall_styles.values()):
            wall_tile(piece, width, shade, cracked, palette)
            if tree is not None:
                prop_sprite(tree, max(2, round(width * .78)), palette)
        for index in PROPS.values():
            prop_sprite(index, max(1, round((20 if index == 33 else 40) * zoom)), self.biome)
        for index in PAVING:
            prop_sprite(index, max(1, round(22 * zoom)), self.biome)
        for frame in (*TOWER_IDLE,*TOWER_ATTACK,TOWER_RUIN):
            tower_frame(max(2, round(38 * zoom)), frame, self.biome)
        self.prepared_zoom = zoom

    def visible_static(self, cam, kind):
        """Return nearby static objects, including their sprite margins."""
        margin = 70
        left = (cam.x - SCREEN_WIDTH / 2) / cam.zoom - margin
        right = (cam.x + SCREEN_WIDTH / 2) / cam.zoom + margin
        top = (cam.y - SCREEN_HEIGHT / 2) / cam.zoom - margin
        bottom = (cam.y + SCREEN_HEIGHT / 2) / cam.zoom + margin
        chunks = self.static_chunks[kind]
        for cy in range(math.floor(top / 256), math.floor(bottom / 256) + 1):
            for cx in range(math.floor(left / 256), math.floor(right / 256) + 1):
                yield from chunks.get((cx, cy), ())

    def draw_cached_floor(self, cam, debug):
        """Cache small world-space chunks so walking never rebuilds the whole view."""
        if self.biome=="dusk" and not debug and not steel:
            islands(screen,cam)
        chunk_size = 256
        key = (cam.zoom, debug)
        if key != self.chunk_key:
            self.chunk_key = key
            self.chunk_index = {}
            self.chunks.clear()
            # Sort the wall foundations with the floor, otherwise their lower faces
            # obscure the row of tread immediately in front of each rear wall.
            foundations = [] if debug else [(x,y,EMPTY,None,False,None) for x,y,_ in self.walls]
            for floor in sorted(self.floors+foundations,key=lambda f:f[1]):
                wx, wy = floor[:2]
                px, py = round(wx * cam.zoom), round(wy * cam.zoom)
                hw = math.ceil(cam.zoomed_half_width) + 2
                th = math.ceil(2*cam.zoomed_tile_height) + 2
                for cy in range((py - 2) // chunk_size, (py + th) // chunk_size + 1):
                    for cx in range((px - hw) // chunk_size, (px + hw) // chunk_size + 1):
                        self.chunk_index.setdefault((cx, cy), []).append(floor)

        ox = round(SCREEN_WIDTH * 0.5 - cam.x)
        oy = round(SCREEN_HEIGHT * 0.5 - cam.y)
        for cy in range((-oy) // chunk_size, (SCREEN_HEIGHT - oy) // chunk_size + 1):
            for cx in range((-ox) // chunk_size, (SCREEN_WIDTH - ox) // chunk_size + 1):
                pos = (cx, cy)
                if pos not in self.chunk_index:
                    continue
                chunk = self.chunks.get(pos)
                if chunk is None:
                    chunk = pygame.Surface((chunk_size, chunk_size)).convert()
                    chunk.fill((1, 2, 3))
                    for wx, wy, cell, room, door, kind in self.chunk_index[pos]:
                        x = round(wx * cam.zoom) - cx * chunk_size
                        y = round(wy * cam.zoom) - cy * chunk_size
                        color = self.floor_color(cell, room, debug)
                        if debug and kind == "hazard":
                            color = DEBUG_HAZARD_COLOR
                        if steel and not debug:
                            tile = 0 if cell==EMPTY else self.floor_styles[(wx,wy)][0]
                            steel.blit(chunk,"world/tread",(x,y+cam.zoomed_half_height),
                                       int(cam.zoom),(0,1,2,0,1,3,4)[tile])
                            if door:
                                steel.draw_threshold(chunk,(x,y+cam.zoomed_half_height),int(cam.zoom))
                            continue
                        elif cell==EMPTY:
                            draw_terrain(chunk,x,y,cam,2,-9,self.biome)
                            continue
                        tile, shade = self.floor_styles[(wx, wy)]
                        palette = self.room_palettes.get((wx, wy), "cold")
                        if not steel or debug:
                            draw_floor(x, y, color, False, 14, cam, None if debug else tile, chunk, shade, palette)
                        if door and not debug:
                            stairs = prop_sprite(STAIRS[(wx//HALF_WIDTH)%3],max(1,round(30*cam.zoom)),palette)
                            chunk.blit(stairs,stairs.get_rect(midbottom=(x,y+cam.zoomed_tile_height)))
                        if not debug and (door or cell == CORRIDOR and (wx//HALF_WIDTH)%3 == 0):
                            slab = prop_sprite(PAVING[(wy//HALF_HEIGHT)%2],max(1,round(22*cam.zoom)),palette)
                            chunk.blit(slab,slab.get_rect(center=(x,y+cam.zoomed_half_height)))
                        mark = self.floor_marks.get((wx, wy))
                        if mark is not None and not debug and not door:
                            width = max(1, round(48 * cam.zoom))
                            chunk.blit(floor_mark(width, mark),
                                       (round(x - width / 2), y))
                    chunk.set_colorkey((1, 2, 3), pygame.RLEACCEL)
                    self.chunks[pos] = chunk
                    if len(self.chunks) > 256:
                        self.chunks.popitem(last=False)
                else:
                    self.chunks.move_to_end(pos)
                screen.blit(chunk, (ox + cx * chunk_size, oy + cy * chunk_size))

    def floor_color(self, cell, room, debug):
        if debug:
            if cell == CORRIDOR:
                return DEBUG_CORRIDOR_COLOR
            if cell == ROOM and room is not None:
                return DEBUG_ROOM_PALETTE[room.id % len(DEBUG_ROOM_PALETTE)]
            if cell == SPECIAL:
                return (120, 110, 40)
        if cell == CORRIDOR:
            return BIOMES[self.biome]["corridor"]
        return BIOMES[self.biome]["floor"]



def label(text,x,y,color=TEXT,face=None):
    font_face = face or small_font
    if steel:
        font_face = steel.fonts[font_face.scale]
    image=text_image(font_face,str(text),color)
    screen.blit(image,image.get_rect(center=(x,y)))


def shop_buttons():
    return [pygame.Rect(61+174*i,119,170,95) for i in range(3)] + [
        pygame.Rect(61,235,257,61),pygame.Rect(322,235,257,61),
        pygame.Rect(61,306,169,30),pygame.Rect(234,306,345,30)]


def purchase(g,i,audio):
    if i==6:
        g.leave_shop()
        return
    if i<3:
        ok=g.buy_shop_option(i)
        if ok:
            g.sold=i
    elif i==3:
        ok=g.repair()
    elif i==4:
        price=g.shop_price(4)
        ok=not g.boost and g.rewards.coins>=price
        if ok:
            g.rewards.coins-=price
            g.boost=True
            if steel:
                g.shop_purchases+=1
    else:
        ok=g.reroll_shop()
    audio.play("pickup" if ok else "hit")
    if not ok:
        g.denied=(i,pygame.time.get_ticks())


def reward_cards(game):
    count = len(game.boss_reward)
    left = 320-(174*count-4)//2
    return [pygame.Rect(left+174*i,150,170,104) for i in range(count)]


def choose_reward(game,index,audio):
    audio.play("level" if game.take_boss_reward(index) else "hit")


def draw_boss_reward(game):
    """Steel only. Uses the existing revive icon until the Echo Core art lands."""
    steel.panel(screen,pygame.Rect(48,84,544,204))
    label("BOSS DOWN / CHOOSE ONE",320,110,CYAN,font)
    level = game.level
    for i,(rect,(kind,value)) in enumerate(zip(reward_cards(game),game.boss_reward)):
        locked = not game.can_take_boss_reward(i)
        steel.card(screen,rect,shop_card_state(False,locked,rect.collidepoint(pointer()),False),None)
        steel.keycap(screen,(rect.left+16,rect.top+16),str(i+1))
        x,y = rect.centerx,rect.top
        title,desc,status = {
            "core": ("ECHO CORE","Revive once at half HP",f"HELD {game.player.revive} / {level.max_cores}"),
            "upgrade": (str(value).upper(),PERKS[value][2] if kind=="upgrade" else "","FREE"),
            "coins": ("SALVAGE",f"+{value} coins","FREE")}[kind]
        if kind == "coins":
            steel.marker(screen,"ui/hud_symbols","coin",(x,y+22))
        else:
            steel.blit(screen,"icons/"+("phoenix" if kind=="core" else value.lower()),(x,y+22))
        ink = (135,167,184) if locked else TEXT
        label(title,x,y+45,ink if locked else CYAN)
        label(desc,x,y+63,ink)
        label("FULL" if locked else status,x,y+84,ink if locked else (255,213,121))
    label("PRESS 1-3 OR CLICK" if len(game.boss_reward)==3 else "PRESS 1-2 OR CLICK",320,271)


def shop_card_state(sold,locked,hover,denied):
    if denied:
        return "denied"
    if sold:
        return "sold"
    if locked:
        return "locked"
    return "hover" if hover else "idle"


def draw_shop(game):
    draw_panel = steel.panel if steel else panel
    draw_button = steel.button if steel else button
    face = steel.fonts[1] if steel else small_font
    draw_panel(screen,pygame.Rect(48,64,544,284))
    if steel:
        steel.blit(screen,"ui/menu_plates",(320,151),i=5,area=(0,0,320,36))
    label("CHOOSE ONE",320 if steel else 144,86,CYAN,font)
    label(f"{game.rewards.coins} COINS",520,85,(255,213,121) if steel else GOLD)
    label("SECTOR UPGRADES",111,106)
    label("SERVICE BAY",98,225)
    cards=game.shop_options+["Repair","Overclock"]
    for i,rect in enumerate(shop_buttons()):
        denied,when=getattr(game,"denied",(-1,0))
        age=pygame.time.get_ticks()-when
        rejecting = denied==i and age<250
        if rejecting:
            rect.x+=round(3*math.sin(age*.12))
        if i>=5:
            if steel:
                reroll_price = game.reroll_price()
                disabled = i==5 and (game.shop_bought or game.rewards.coins<reroll_price)
                draw_button(screen,rect,
                            f"R  REROLL / {reroll_price} COINS" if i==5 else "ENTER  CONTINUE",face,
                            command="reroll" if i==5 else "continue",disabled=disabled)
            else:
                draw_button(screen,rect,"R  REROLL / 5 COINS" if i==5 else "ENTER  CONTINUE >",face)
            continue
        key=cards[i]
        price = game.shop_price(i)
        sold=(i<3 and game.shop_bought and game.sold==i) or (i==4 and game.boost)
        spent = i==3 and game.repairs_left()==0
        locked=sold or spent or (i<3 and game.shop_bought) or game.rewards.coins<price or (i==3 and game.player.health>=game.player.max_health)
        accent=STEEL if locked else CYAN
        ink=STEEL if locked else TEXT
        if steel:
            state = shop_card_state(sold,locked,rect.collidepoint(pointer()),rejecting)
            rarity = RARITY[WEIGHTS[key]].lower() if i<3 else None
            steel.card(screen,rect,state,rarity)
            cap = (rect.left+16,rect.top+16) if i<3 else (rect.left+44,rect.top+29)
            steel.keycap(screen,cap,"123HB"[i])
            if rarity:
                label(rarity.upper(),rect.right-37,rect.top+18,(170,202,210))
            if locked:
                accent = ink = (135,167,184)
        else:
            draw_panel(screen,rect)
            if not locked and rect.collidepoint(pointer()):
                pygame.draw.rect(screen,CYAN,rect,1)
        x,y=rect.centerx,rect.top
        pos = (x if i<3 else rect.left+22, y+18 if i<3 else y+29)
        if steel:
            steel.blit(screen,"icons/"+key.lower(),pos)
        else:
            screen.blit(icon(key,accent),(pos[0]-8,pos[1]-8))
        label(key.upper() if steel else "123HB"[i]+" / "+key,x,y+(39 if i<3 else 14),accent)
        desc=PERKS[key][2] if i<3 else ("Heal 30 HP" if i==3 else "+6 damage next sector")
        label(desc,x,y+(57 if i<3 else 29),ink)
        status = f"{price} COINS"
        if sold:
            status = "SOLD"
        elif spent:
            status = "NO REPAIRS LEFT"
        elif i==3 and game.player.health>=game.player.max_health:
            status += " / FULL HP"
        elif game.rewards.coins<price:
            status += " / NEED "+str(price-game.rewards.coins)
        if steel:
            if locked and i<3 and not sold:
                status = "LOCKED"
            color = (104,214,161) if sold else (135,167,184) if locked else (255,213,121)
        else:
            color = STEEL if locked else GOLD
        label(status,x,y+(77 if i<3 else 46),color)


def pointer():
    return tuple(v//2 for v in pygame.mouse.get_pos())


def present():
    pygame.transform.scale(screen,window.get_size(),window)
    pygame.display.flip()


def draw_hitboxes(render_map, game, cam):
    """F1 shows the same boxes used by movement, projected onto the floor."""
    grid = render_map.generator.grid
    for wx, wy, _depth in render_map.walls + [b[:3] for b in render_map.blocks]:
        x = round((wx / HALF_WIDTH + wy / HALF_HEIGHT) / 2)
        y = round((wy / HALF_HEIGHT - wx / HALF_WIDTH) / 2)
        half = cell_half_size(grid, x, y)
        sx, sy = projected_world(wx, wy, cam)
        if not half or not on_screen(sx, sy, margin=120):
            continue
        points = []
        for dx, dy in ((-half, -half), (half, -half),
                       (half, half), (-half, half)):
            px, py = render_world_to_screen(x + dx, y + dy, cam)
            points.append((px, py + round(cam.zoomed_half_height)))
        pygame.draw.polygon(screen, (80, 255, 160), points, 2)

    player = game.player
    collider = []
    for step in range(25):
        angle = math.tau * step / 24
        sx, sy = render_world_to_screen(
            player.x + math.cos(angle) * player.radius,
            player.y + math.sin(angle) * player.radius, cam)
        collider.append((sx, sy + round(cam.zoomed_half_height)))
    pygame.draw.polygon(screen, (80, 255, 160), collider, 2)

    end = render_world_to_screen(player.x+player.aim_x*10*player.reach,
                                 player.y+player.aim_y*10*player.reach,cam)
    start = actor_foot_anchor(player,cam)
    pygame.draw.line(screen,CYAN,start,(end[0],end[1]+cam.zoomed_half_height),1)


def draw_instruments(game,render_map):
    p = game.player
    def symbol(name,x,y):
        steel.marker(screen,"ui/hud_symbols",name,(x,y))

    steel.bezel(screen,(8,8,194,58),"vitals")
    symbol("hp",22,21)
    symbol("dash",22,37)
    steel.meter(screen,"hp",(34,16,94,10),p.health/p.max_health)
    ready = 1-p.dash_cooldown/(DASH_COOLDOWN*game.rewards.dash_multiplier)
    steel.meter(screen,"dash",(34,32,94,10),ready)
    label(health_text(p.health,p.max_health),164,21)
    if 0 < p.health <= p.max_health*.2:
        pygame.draw.rect(screen,ALARM,(32,14,98,14),1)
    label("READY" if ready>=1 else f"{math.ceil(p.dash_cooldown*10)/10:.1f}s",164,37,CYAN)
    symbol("coin",22,53)
    label(game.rewards.coins,53,53,(255,213,121))
    symbol("threat",110,53)
    label(f"THREAT {game.threat}",152,53)

    steel.bezel(screen,(211,8,218,43),"wave")
    symbol("wave",224,22)
    label(f"WAVE {game.wave}",277,22,TEXT,font)
    symbol("remaining",330,22)
    count = len(game.enemies)
    label(f"{count} LEFT",381,22,TEXT,font if count<100 else small_font)
    if render_map:
        place = BIOMES[render_map.biome]["name"]
        if game.level.key != DEFAULT_DIFFICULTY:
            place += f" / {game.level.label}"
        label(place,320,41,TEXT)

    steel.bezel(screen,(438,8,194,43),"score")
    symbol("score",452,20)
    label(f"SCORE {game.score}",503,20)
    symbol("streak",563,20)
    label(f"X{1+max(0,game.streak-1)/10:.1f}",599,20)
    chips = [name for name,active in (("boost",game.boost),("revival",p.revive),
             ("shield",p.armor),("flawless",game.clean)) if active]
    if p.combo_step in (1,2) and (p.attack_time or p.combo_timer):
        chips.append(f"combo_{p.combo_step}")
    for i,name in enumerate(chips):
        steel.marker(screen,"ui/status_chips",name,(452+i*18,38))
    if p.revive>1:
        label(f"CORES X{p.revive}",596,38,CYAN)

    modifier = getattr(game,"wave_modifier",None)
    miniboss = next((e for e in game.enemies if getattr(e,"miniboss",False)),None)
    if miniboss:
        steel.bezel(screen,(8,352,180,40),"hint")
        label(f"MINIBOSS / {miniboss.kind.upper()}",98,372,ALARM)
    elif modifier:
        steel.bezel(screen,(8,352,180,40),"hint")
        label(STEEL_MODIFIER_LABELS[modifier],98,372,CYAN)
    boss = next((e for e in game.enemies if e.kind=="architect"),None)
    if boss:
        steel.bezel(screen,(197,352,246,40),"boss")
        symbol("boss",215,364)
        title = "ELITE ARCHITECT" if boss.elite else "ARCHITECT"
        label(f"{title} / PHASE {architect_phase(boss.health,boss.max_health)}",320,364)
        steel.meter(screen,"boss",(208,375,224,10),boss.health/boss.max_health)
    elif game.wave==1:
        steel.bezel(screen,(8,366,460,26),"hint")
        for cap,x in (("group",24),("mouse_l",115),("mouse_r",218)):
            steel.marker(screen,"ui/input_caps",cap,(x,379))
        label("WASD MOVE",65,379)
        label("HOLD TO FIRE" if LEGACY_PULSE_ENABLED else "HOLD TO SLASH",168,379)
        label("/ SPACE DASH",268,379)
        steel.marker(screen,"ui/commands","map",(325,379))
        label("M MAP",355,379)
        steel.marker(screen,"ui/commands","pause",(391,379))
        label("ESC PAUSE",431,379)
    if game.wave_break and game.state=="playing":
        label("WAVE CLEARED",320,60,CYAN)
    if p.revive_guard:
        label("ECHO CORE USED / PROTECTED",320,76,CYAN,font)


def draw_hud(game,render_map=None,cam=None):
    if steel:
        return draw_instruments(game,render_map)
    p=game.player
    draw_panel = panel
    draw_panel(screen,pygame.Rect(8,8,183,58))
    for i,(name,ratio,color) in enumerate((("HP",p.health/p.max_health,ALARM),
            ("DASH",1-p.dash_cooldown/(DASH_COOLDOWN*game.rewards.dash_multiplier),CYAN))):
        y=15+i*16
        label(name,29,y+5)
        screen.fill(INK,(49,y,134,10))
        screen.fill(color,(49,y,round(134*max(0,min(1,ratio))),10))
    label(health_text(p.health,p.max_health),115,20)
    label(f"{game.rewards.coins} COINS",49,55,GOLD)
    label(f"THREAT {game.threat}",147,55)
    draw_panel(screen,pygame.Rect(205,8,230,39))
    label(f"WAVE {game.wave} / {len(game.enemies)} LEFT",320,21,TEXT,font)
    if render_map:
        label(BIOMES[render_map.biome]["name"],320,37,CYAN)
    draw_panel(screen,pygame.Rect(482,8,150,29))
    label(f"SCORE {game.score}  X{1+max(0,game.streak-1)/10:.1f}",557,22)
    boss=next((e for e in game.enemies if e.kind=="architect"),None)
    if boss:
        draw_panel(screen,pygame.Rect(205,361,230,31))
        label(f"ARCHITECT / PHASE {architect_phase(boss.health,boss.max_health)}",320,371)
        screen.fill(ALARM,(212,380,round(216*boss.health/boss.max_health),5))
    elif game.wave==1:
        draw_panel(screen,pygame.Rect(8,370,381,22))
        label("WASD MOVE   HOLD LMB FIRE   SPACE DASH   M MAP   ESC PAUSE",198,381)
    if game.wave_break and game.state=="playing":
        label("WAVE CLEARED",320,60,CYAN)


def toggle_fullscreen():
    if sys.platform == "emscripten":
        from platform import window as web
        if web.document.fullscreenElement:
            web.document.exitFullscreen()
        else:
            web.document.documentElement.requestFullscreen()
    else:
        pygame.display.toggle_fullscreen()


def menu_buttons(kind):
    if kind == "title" and steel:
        return [(pygame.Rect(255, 186 + i * 19, 130, 18), n)
                for i, n in enumerate(("PLAY", "LEVEL", "FULLSCREEN", "QUIT"))]
    if kind == "title":
        return [(pygame.Rect(255, 190 + i * 24, 130, 21), n)
                for i, n in enumerate(("PLAY", "FULLSCREEN", "QUIT"))]
    labels = {"title": ("PLAY", "QUIT"), "pause": ("RESUME", "MAIN MENU"),
              "gameover": ("RETRY", "MAIN MENU"), "win": ("RESTART", "MAIN MENU")}[kind]
    return [(pygame.Rect(255, 178 + i * 29, 130, 23), label)
            for i, label in enumerate(labels)]


def draw_menu(kind, game, player_name="", level=DEFAULT_DIFFICULTY):
    if steel:
        steel.marker(screen,"ui/menu_plates",{"gameover":"defeat","win":"victory"}.get(kind,kind),(320,184))
    else:
        panel(screen, pygame.Rect(165, 102, 310, 161))
    title = {"title": "LAST ECHO", "pause": "PAUSED", "gameover": "GAME OVER",
             "win": "VICTORY"}[kind]
    if steel and kind=="title":
        steel.blit(screen,"ui/title_logo",(320,122))
    elif steel:
        label(title,320,123,TEXT,font)
    else:
        image = text_image(big_font, title, TEXT)
        screen.blit(image, image.get_rect(center=(320, 123)))
    detail = {"title": "ENTER  Random    F1  Daily    F2  Fixed 42", "pause": "PAUSED",
              "gameover": f"WAVE {game.wave}   SCORE {game.score}" + (
                  f"   {game.level.label}" if steel else ""),
              "win": f"WAVE {game.wave} COMPLETE   SCORE {game.score}   COINS {game.rewards.coins}"}[kind]
    image = text_image(small_font, detail, CYAN)
    screen.blit(image, image.get_rect(center=(320, 159 if steel else 149)))
    if kind in ("win","gameover"):
        for i,(name,value) in enumerate(game.breakdown.items()):
            screen.blit(text_image(small_font,f"{name.upper()}   {value}",GUARD),(6,110+i*17))
        # The local leaderboard stores scores only. Older score/seed records
        # are read compatibly, but seeds are never shown or saved anymore.
        screen.blit(text_image(small_font,"LOCAL LEADERBOARD",CYAN),(470,90))
        for i,entry in enumerate(game.board):
            row = f"{i+1:>2}. {entry['name']:<12} {entry['score']:>6}"
            if steel and entry.get("level") in DIFFICULTIES:
                row += {"easy":" E","normal":" N","hard":" H","hardcore":" HC"}[entry["level"]]
            screen.blit(text_image(small_font,row,TEXT),(470,110+i*15))
    if kind == "title":
        box = pygame.Rect(225, 166, 190, 18)
        pygame.draw.rect(screen, (13, 30, 46), box)
        pygame.draw.rect(screen, CYAN, box, 1)
        label(player_name + "_" if player_name else "ENTER YOUR NAME", box.centerx, box.centery)
    for rect, name in menu_buttons(kind):
        if steel:
            command = "menu" if name=="MAIN MENU" else name.lower()
            if name in ("FULLSCREEN","LEVEL"):
                command = None
            if name == "LEVEL":
                name = f"< {difficulty(level).label} >"
            steel.button(screen,rect,name,steel.fonts[1],command=command)
        else:
            button(screen,rect,name,font)


def draw_steel_options(volume,shake,quality,debug_metrics=False):
    steel.panel(screen,pygame.Rect(142,275,356,48))
    for x,command,text in ((158,"sound",f"V VOL {volume:.0%}"),
                           (264,"shake","S SHAKE "+("ON" if shake else "OFF")),
                           (374,"effects","F4 EFFECTS "+("ON" if quality else "OFF"))):
        steel.marker(screen,"ui/commands",command,(x,289))
        label(text,x+14+3*len(text),289)
    label(f"F3 Metrics {'ON' if debug_metrics else 'OFF'}    F1 Range    F2 State",320,309)


# ===========================================================================
# Main loop
# ===========================================================================

def next_wave_seed(seed, wave):
    """Derive a stable, independent layout seed for the next wave."""
    return seed + wave * 7919


class MapGenerationJob:
    """One cooperative generation step per call; no threads are used."""

    def __init__(self, seed, wave, template_override=None):
        self.generator = MapGenerator(
            make_generator_config(wave, template_override))
        self.steps = self.generator.iter_generation(seed)
        self.done = False

    def advance(self):
        if self.done:
            return True
        try:
            next(self.steps)
        except StopIteration:
            self.done = True
            return True
        return False


def draw_loading(wave):
    steel.marker(screen,"ui/menu_plates","loading",(320,200))
    steel.blit(screen,"ui/title_logo",(320,151))
    label("LOADING SECTOR",320,204,TEXT,font)
    label(f"WAVE {wave or 1}",320,230)
    steel.cursor(screen,pointer(),"pointer")


async def load_game_with_intro(seed, wave, template_override=None, level=DEFAULT_DIFFICULTY):
    """Paint a loading screen and generate cooperatively between steps."""
    if steel:
        background.draw(screen,biome=biome_for_wave(wave or 1))
    else:
        background.draw(screen)
    if steel:
        draw_loading(wave)
    else:
        loading = big_font.render("LOADING LAST ECHO", True, cyan)
        screen.blit(loading, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 30))
    present()
    await asyncio.sleep(0)
    generator = MapGenerator(make_generator_config(wave, template_override))
    for _step in generator.iter_generation(seed):
        await asyncio.sleep(0)
    game = Game(seed, wave, template_override, generator=generator, level=level)
    await asyncio.sleep(0)
    return game


def play_camera():
    return Camera(zoom=1) if steel else Camera()


def debug_overlay_lines(game, fps=0.0):
    stats = wave_scaling(game.wave)
    active = len(game.active_enemies)
    pending = max(0, len(game.enemies) - active)
    rewards = game.rewards
    return [
        f"FPS {fps:5.1f}  WAVE {game.wave}  ALIVE {active}  PENDING {pending}",
        (f"MULT  HP x{stats['health_multiplier']:.2f}  DMG x{stats['damage_multiplier']:.2f}"
         f"  SPD x{stats['speed_multiplier']:.2f}  SPAWN x{stats['spawn_delay_multiplier']:.2f}"),
        (f"ENEMY  HP {whole_hp(stats['health'])}  DMG {whole_hp(stats['damage'])}"
         f"  SPD {stats['speed']:.2f}  COUNT {stats['count']}  GAP {stats['spawn_delay']:.2f}s"),
        (f"PLAYER DPS {player_dps(game.player, game.boost):.1f}"
         f"  WAVE COINS +{rewards.wave_coins}  TOTAL {rewards.coins}"),
        (f"COIN MULT  DROP x{rewards.kill_drop_rate:.2f}"
         f"  BONUS x{rewards.bonus_multiplier:.2f}"),
    ]


def draw_debug_overlay(game, fps=0.0):
    rect = pygame.Rect(58, 70, 524, 86)
    if steel:
        steel.panel(screen, rect)
    else:
        panel(screen, rect)
    for index, line in enumerate(debug_overlay_lines(game, fps)):
        screen.blit(text_image(small_font, line, TEXT), (72, 78 + index * 15))


def draw_playfield(game,render_map,view,dt,menu,overview,quality,debug,seconds,
                   debug_metrics=False, fps=0.0):
    player = game.player
    if steel:
        steel.observe(game,dt)
    active = game.active_enemies
    render_map.prepare(active, view.zoom)
    render_map.enemy_animations.update(active, dt if menu is None else 0,steel=bool(steel))
    if steel:
        # The protected side follows the guard vector even while sidestepping.
        # Save it on the visual snapshot so a fatal hit preserves the facing.
        for enemy in active:
            if enemy.kind=="sentinel" and getattr(enemy,"attack_phase","ready") in ("ready","windup"):
                render_map.enemy_animations.pose_for(enemy).direction = screen_facing(*enemy.guard)
    if steel:
        background.draw(screen,view,seconds,render_map.biome)
    else:
        background.draw(screen, view, seconds)
    render_map.draw_cached_floor(view, debug)

    if steel:
        if quality:
            steel.ambient(screen,view,render_map.biome,player.clock,game.towers.values())
        steel.track_environment(game)
        steel.floor_fx(screen,game,view)
        for enemy in active:
            if hasattr(enemy,"deployed_at"):
                steel.transient(screen,"arrival",actor_foot_anchor(enemy,view),
                                player.clock-enemy.deployed_at,int(view.zoom))
    draw_traps(screen,game,view,render_map.biome,steel)
    if overview and not steel:
        for i,room in enumerate(game.rooms):
            u,v = render_world_to_screen(*room.center,view)
            pygame.draw.circle(screen,CYAN if i in game.explored else (75,72,92),(u,v),7)
    draw_scene(render_map, game, view, debug)

    for effect in game.effects:
        if steel and getattr(effect,"art_kind",None)=="phase_shock":
            continue
        if steel and hasattr(effect,"repair_pair"):
            ally = effect.repair_pair[1]
            x,y = actor_foot_anchor(ally,view)
            steel.transient(screen,"repair_cross",(x+16*view.zoom,y-32*view.zoom),
                            effect.max_life-effect.life,int(view.zoom))
            continue
        if steel and (effect.color==GUARD or (effect.color==DANGER and effect.max_life==.2)):
            at = steel.ricochets.get(effect) or render_world_to_screen(effect.x,effect.y,view)
            steel.impact(screen,at,int(view.zoom),effect.color==GUARD,effect.max_life-effect.life,
                         effect.x-player.x,effect.y-player.y)
        else:
            draw_effect(effect, view)

    for cx, cy in game.rewards.drops:
        sx, sy = render_world_to_screen(cx, cy, view)
        if steel:
            key = "loot/salvage_coin"
            steel.blit(screen,key,(sx,sy+view.zoomed_half_height-6*view.zoom),
                       int(view.zoom),steel.frame(key,player.clock))
            continue
        pygame.draw.circle(screen, GOLD, (sx, sy + round(view.zoomed_half_height)),
                           max(2, round(3 * view.zoom)))

    if steel:
        x,y = actor_foot_anchor(player,view)
        steel.transient(screen,"pickup_glint",(x+21*view.zoom,y-26*view.zoom),
                        player.clock-steel.last_glint,int(view.zoom))
        steel.transient(screen,"repair_cross",(x,y-38*view.zoom),
                        player.clock-steel.last_repair,int(view.zoom))
    if quality and not steel:
        atmosphere(game,view,render_map.biome)
    if debug:
        draw_hitboxes(render_map, game, view)

    for x,y,n,t in game.numbers:
        u,v = render_world_to_screen(x,y,view)
        screen.blit(text_image(font,str(n),GUARD),(u,v-95+round(t*90)))
        for i in range(6):
            d = 60*(.45-t)
            pygame.draw.circle(screen,GUARD,(u+d*math.cos(i),v+d*math.sin(i)),max(1,int(t*7)))
    if steel and overview and menu is None and game.state == "playing":
        steel.overview(screen,render_map,game)
    draw_hud(game, render_map, view)
    if debug_metrics:
        draw_debug_overlay(game, fps)
    if game.state == "shop" and menu is None:
        if game.boss_reward:
            draw_boss_reward(game)
        else:
            draw_shop(game)
    if steel and menu is None and game.state=="playing":
        steel.cursor(screen,pointer(),"busy" if player.attack_cooldown else "ready")


async def main():
    seed, wave = parse_args(sys.argv[1:])
    if wave is None:
        wave = env_start_wave()
    init_display(seed)
    template_override = parse_template_override(sys.argv[1:])
    level = parse_level(sys.argv[1:]) or profile().get("level")
    level = difficulty(level).key
    game = await load_game_with_intro(seed, wave, template_override, level)
    game.player.halo = profile().get("halo",False)
    render_map = RenderMap(game.generator, seed)

    cam = play_camera()
    view = cam
    player = game.player
    cam.center_on(player.x, player.y)
    focus = [player.x, player.y]
    overview = False
    menu = "title" if wave is None else None
    debug = False
    debug_metrics = False
    pending_load = None
    player_name = profile().get("name", "")
    generation_job = None

    def update_caption():
        suffix = f" template={template_override}" if template_override else ""
        pygame.display.set_caption(
            f"Last Echo - Wave {game.wave} (seed: {seed}){suffix}")

    update_caption()

    running = True
    smoothed_dt = 1 / 60
    audio = Audio()
    shake_enabled = quality = True
    camera_debug = False
    while running:
        dash_requested = False
        clicked = False
        raw_dt = clock.tick(60) / 1000
        smoothed_dt = smoothed_dt * 0.8 + raw_dt * 0.2
        dt = min(0.05, smoothed_dt)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif menu is not None and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, button_name in menu_buttons(menu):
                    if rect.collidepoint(tuple(v//2 for v in event.pos)):
                        if button_name == "QUIT":
                            running = False
                        elif button_name == "FULLSCREEN":
                            toggle_fullscreen()
                        elif button_name == "LEVEL":
                            level = cycle(level, -1 if event.pos[0]//2 < rect.centerx-30 else 1)
                            save(dict(profile(), level=level))
                        elif button_name == "MAIN MENU":
                            menu = "title"
                        elif button_name == "RESTART":
                            pending_load = (seed, 1, None)
                            menu = None
                        elif button_name == "RETRY":
                            pending_load = (seed, wave, template_override)
                            menu = None
                        elif button_name == "PLAY":
                            pending_load = (random.randrange(0, 2**31), None, None)
                            menu = None
                        else:
                            menu = None
            elif menu is not None and event.type == pygame.KEYDOWN:
                if menu == "pause" and event.key == pygame.K_v:
                    audio.volume = 0 if audio.volume >= .95 else min(1,audio.volume+.2)
                elif menu == "pause" and event.key == pygame.K_s:
                    shake_enabled = not shake_enabled
                elif menu == "pause" and event.key == pygame.K_F3:
                    debug_metrics = not debug_metrics
                elif menu == "pause" and event.key == pygame.K_F4:
                    quality = not quality
                elif steel and menu == "title" and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    level = cycle(level, 1 if event.key == pygame.K_RIGHT else -1)
                    save(dict(profile(), level=level))
                elif menu == "title" and event.key in (pygame.K_F1, pygame.K_F2):
                    challenge = int(date.today().strftime("%Y%m%d")) if event.key == pygame.K_F1 else 42
                    pending_load = (challenge,1,None)
                    menu = None
                elif event.key == pygame.K_RETURN:
                    if menu == "title":
                        pending_load = (random.randrange(0, 2**31), None, None)
                    elif menu == "gameover":
                        pending_load = (seed, wave, template_override)
                    elif menu == "win":
                        pending_load = (seed, 1, None)
                    menu = None
                elif menu == "title":
                    if event.key == pygame.K_BACKSPACE:
                        player_name = player_name[:-1]
                    elif len(player_name) < 12 and event.unicode.isprintable():
                        player_name += event.unicode
                elif event.key == pygame.K_ESCAPE and menu == "pause":
                    menu = None
                elif event.key == pygame.K_r and menu in ("gameover", "win"):
                    pending_load = (seed, 1, None) if menu == "win" else (seed, wave, template_override)
                    menu = None
            elif game.state == "shop" and game.boss_reward and (
                    event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
                # The shop opens once the boss reward has been chosen.
                for i,card in enumerate(reward_cards(game)):
                    if card.collidepoint(tuple(v//2 for v in event.pos)):
                        choose_reward(game,i,audio)
                        break
            elif game.state == "shop" and game.boss_reward and event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_1,pygame.K_2,pygame.K_3):
                    choose_reward(game,event.key-pygame.K_1,audio)
            elif game.state == "shop" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i,card in enumerate(shop_buttons()):
                    if card.collidepoint(tuple(v//2 for v in event.pos)):
                        purchase(game,i,audio)
                        break
            elif game.state=="shop" and event.type==pygame.KEYDOWN:
                keys=(pygame.K_1,pygame.K_2,pygame.K_3,pygame.K_h,pygame.K_b,pygame.K_r,pygame.K_RETURN,pygame.K_ESCAPE)
                if event.key in keys:
                    purchase(game,min(6,keys.index(event.key)),audio)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicked = True
            elif event.type == pygame.MOUSEWHEEL:
                if steel:
                    if event.y:
                        cam.set_zoom(2 if event.y>0 else 1)
                        cam.center_on(*focus)
                elif event.y > 0:
                    cam.set_zoom(round(cam.zoom * 2) / 2 + 0.5)
                elif event.y < 0 and cam.zoom > 0.5:
                    cam.set_zoom(max(0.5, round(cam.zoom * 2) / 2 - 0.5))
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                dash_requested = True
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    dash_requested = True
                elif event.key == pygame.K_ESCAPE:
                    menu = "pause"
                elif event.key == pygame.K_F1:
                    debug = not debug
                elif event.key == pygame.K_F3:
                    debug_metrics = not debug_metrics
                elif event.key == pygame.K_F4:
                    quality = not quality
                elif event.key == pygame.K_F2:
                    camera_debug = not camera_debug
                elif event.key == pygame.K_m:
                    overview = not overview
                    # Steel uses an independent schematic; legacy mode fits the world.
                    if not steel:
                        if overview:
                            cam.enter_overview(game.grid.width, game.grid.height,
                                               render_map.content_cells)
                        else:
                            cam.exit_overview(player.x, player.y)
                            focus[:] = [player.x, player.y]
                elif event.key == pygame.K_F9:
                    # Dev reload: regenerate the current seed/wave through
                    # the loading path instead of blocking an input frame.
                    pending_load = (seed, wave, template_override)
                elif event.key == pygame.K_t:
                    # Dev inspection: cycle template presets. Each preset
                    # uses its representative wave so the map is comparable.
                    template_override, template_wave = next_template_preset(
                        template_override)
                    pending_load = (seed, template_wave, template_override)
                elif event.key == pygame.K_r and game.state == "gameover":
                    pending_load = (random.randrange(0, 2**31), wave,
                                    template_override)

        if pending_load is not None:
            seed, wave, template_override = pending_load
            pending_load = None
            generation_job = None
            set_background(seed)
            game = await load_game_with_intro(seed, wave, template_override, level)
            game.player.halo = profile().get("halo",False)
            render_map = RenderMap(game.generator, seed)
            player = game.player
            overview = False
            cam.center_on(player.x, player.y)
            focus[:] = [player.x, player.y]
            update_caption()

        keys = pygame.key.get_pressed()
        # WASD describes screen directions. Convert them to the isometric grid.
        screen_dx = int(keys[pygame.K_d]) - int(keys[pygame.K_a])
        screen_dy = int(keys[pygame.K_s]) - int(keys[pygame.K_w])
        length = math.hypot(screen_dx, screen_dy)
        if length:
            screen_dx /= length
            screen_dy /= length
        mc = (screen_dx + 2 * screen_dy) / 2
        mr = (2 * screen_dy - screen_dx) / 2
        mouse_x, mouse_y = pointer()
        # Aim from the arm pivot using the last presented camera (including shake).
        aim_view = view if view.zoom==cam.zoom else cam
        aim = aim_view.screen_to_map(mouse_x,mouse_y-aim_view.zoomed_half_height+14*aim_view.zoom)
        game.player.visual_running = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]

        if menu is None:
            before = (player.attack_cooldown, player.dash_cooldown, game.rewards.coins,player.health)
            game.update(dt, (mc, mr), clicked or pygame.mouse.get_pressed()[0], aim, dash_requested)
            if player.attack_cooldown > before[0]:
                audio.play("slash")
            if player.dash_cooldown > before[1]:
                audio.play("dash")
            if game.rewards.coins > before[2]:
                audio.play("pickup")
            if game.freeze == .035 or player.health < before[3]:
                audio.play("hit")
            if game.state == "shop" and not getattr(game,"announced",False):
                audio.play("level")
                game.announced = True
            if game.state == "playing":
                game.announced = False
            if game.state == "gameover":
                menu = "gameover"
            elif game.state == "won":
                menu = "win"
            if menu in ("gameover","win"):
                data = profile()
                result = {"name": player_name.strip() or "Player", "score": game.score}
                if steel:
                    result["level"] = game.level.key
                game.board = sorted(data["scores"] + [result],
                                    key=lambda e: e["score"], reverse=True)[:10]
                save(dict(data, name=player_name.strip(), scores=game.board,
                          halo=menu=="win" or data.get("halo",False)))

        if (game.state == "playing" and game.wave_break > 0
                and not game.next_wave_pending and not game.next_wave_error
                and generation_job is None):
            next_wave = game.wave + 1
            generation_job = MapGenerationJob(
                next_wave_seed(seed, next_wave), next_wave, template_override)
            game.next_wave_pending = True

        if generation_job is not None:
            try:
                if generation_job.advance():
                    game.next_wave_generator = generation_job.generator
                    generation_job = None
            except Exception as exc:
                # If preparation fails, keep the existing playable map rather
                # than blocking the wave transition or crashing the browser.
                generation_job = None
                game.next_wave_pending = False
                game.next_wave_error = str(exc)
            await asyncio.sleep(0)

        if render_map.generator is not game.generator:
            render_map = RenderMap(game.generator, next_wave_seed(seed, game.wave))
            player = game.player
            if overview and not steel:
                saved_zoom = cam.saved_zoom
                cam.enter_overview(game.grid.width, game.grid.height,
                                   render_map.content_cells)
                cam.saved_zoom = saved_zoom
            else:
                cam.center_on(player.x, player.y)
                focus[:] = [player.x, player.y]

        if (steel or not overview) and game.state == "playing":
            player = game.player
            k = min(1.0, 8 * dt)
            focus[0] += (player.x - focus[0]) * k
            focus[1] += (player.y - focus[1]) * k
            cam.center_on(focus[0], focus[1])

        # Round the camera once, after the player and camera have moved.
        audio.play(render_map.biome,True)
        view = copy.copy(cam)
        view.x, view.y = round(cam.x + shake_enabled*game.shake*35*math.sin(player.clock*130)), round(cam.y)
        fps = clock.get_fps()
        draw_playfield(game,render_map,view,dt,menu,overview,quality,debug,
                       pygame.time.get_ticks()/1000,debug_metrics,fps)
        if menu is not None:
            death_start = (steel.death_start or 0) if steel else getattr(player,"sprite_death_start",0)
            if menu != "gameover" or pygame.time.get_ticks()/1000-death_start >= .8:
                draw_menu(menu, game, player_name, level)
            if menu == "pause" and steel:
                draw_steel_options(audio.volume,shake_enabled,quality,debug_metrics)
            elif menu == "pause":
                panel(screen,pygame.Rect(164,275,312,48))
                options = f"V  Volume {audio.volume:.0%}    S  Shake {shake_enabled}    F4  Atmosphere {quality}"
                screen.blit(text_image(small_font,options,CYAN),(175,283))
                screen.blit(text_image(small_font,f"LMB Slash    RMB Dash    M Map    F3 Metrics {debug_metrics}    F1 Range    F2 State",TEXT),(175,302))
        if camera_debug:
            text = f"UNIT   COOLDOWN {player.attack_cooldown:.2f}   BURST {player.combo_step}"
            text_surface = small_font.render(text, True, (213, 242, 248), (13, 30, 46))
            screen.blit(text_surface, (22, SCREEN_HEIGHT - 82))
        if steel and (menu is not None or game.state!="playing"):
            steel.cursor(screen,pointer(),"pointer")
        present()
        # Yield to the event loop every frame so the loop stays
        # async-compatible (needed for web builds such as Pygbag).
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
