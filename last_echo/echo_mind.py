"""Lightweight, deterministic tactics. No input events or future player positions."""
import math
import random
from collections import Counter, deque
from dataclasses import dataclass

from last_echo.collision import slide_move
from last_echo.enemy_navigation import nearest_open, next_step
from last_echo.npc_states import clear_view


@dataclass
class Profile:
    seconds: float = 0
    stationary: float = 0
    distance: float = 0
    dodges: int = 0
    damage: int = 0

    def observe(self, player, enemies, dt, dodged, damage):
        self.seconds += dt
        self.dodges += int(dodged)
        self.damage += max(0, damage)
        self.stationary += dt * (math.hypot(*player.visual_motion)<.00001)
        if enemies:
            self.distance += dt * sum(math.hypot(e.x-player.x,e.y-player.y) for e in enemies)/len(enemies)

    def preference(self, pool):
        return next(iter(self.preferences(pool)),None)

    def preferences(self, pool):
        """Every counter to the player's habit that this pool offers, best first."""
        if self.seconds < 2:
            return []
        if self.damage > 28:
            choices = ("courier","brute","stalker")
        elif self.stationary/self.seconds > .55:
            choices = ("borer","ram","ranger")
        elif self.dodges/self.seconds > .25:
            choices = ("sentinel","drone","brute")
        elif self.distance/self.seconds > 5:
            choices = ("phantom","drone","ranger")
        else:
            return []
        return [k for k in choices if k in pool]


class Blackboard:
    """One connectivity field across rooms and corridors. Rebuild only on tile changes."""
    def __init__(self, grid, wave, seed):
        self.grid = grid
        self.wave = wave
        self.rng = random.Random(seed+wave*2017)
        self.key = None
        self.serial = 0
        self.claims = Counter()

    def begin(self, p, enemies):
        goal = round(p.x),round(p.y)
        key = goal,len(self.grid.blocked)
        self.claims = Counter(getattr(e,"goal",None) for e in enemies)
        if key == self.key:
            return
        self.key = key
        self.field = {goal:0}
        open_cells = self.grid.lookup.open
        queue = deque([goal])
        while queue:
            x,y = queue.popleft()
            for cell in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if cell not in self.field and cell in open_cells:
                    self.field[cell] = self.field[x,y]+1
                    queue.append(cell)

    def think(self,e,p,distance,reach,visible,dt):
        if not hasattr(e,"reaction"):
            self.serial += 1
            e.side = (0,1,-1)[self.serial%3]
            e.aggression,e.patience,e.reaction = (.5,.5,.15)
            if self.wave>=6:
                e.aggression,e.patience = self.rng.random(),self.rng.random()
                e.reaction = self.rng.uniform(.105,.19)
            e.think_in = (self.serial%7)*.014
            e.goal = (round(e.x),round(e.y))
            e.action = "approach"
        e.think_in -= dt
        if e.think_in>0:
            return
        e.think_in += e.reaction
        x,y = round(e.x),round(e.y)
        start = x,y
        target = self.key[0]
        ranged = e.kind in ("ranger","ravager")
        flee = e.kind=="courier" and distance<6
        scores = {"approach": 1., "attack": 4. if visible else -1.,
                  "wait": 2. if distance>15 else 0.}
        if self.wave>=11 and distance<7:
            scores["attack"] += e.aggression
            scores["retreat"] = 4.4+e.patience if ranged and distance<reach*.55 else 0
            scores["reposition"] = 1.4 if e.kind=="phantom" and distance>2 else .5
            scores["regroup"] = 1.25 if self.wave>=13 and self.claims[start]>1 else 0
        if flee:
            scores["retreat"] = 6.
        if e.kind=="courier" and distance<=reach:
            scores["attack"] = 7.
        e.action = max(scores,key=scores.get)
        if e.action in ("attack","wait"):
            e.goal = start
            return
        direct = distance<7 and clear_view(self.grid,e.x,e.y,p.x,p.y)
        if direct and e.action=="approach" and (self.wave<13 or distance<1.6 or not e.side):
            e.goal = (p.x,p.y)
            return
        options = [c for c in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if c in self.field]
        if not options:
            if start not in self.field:
                escape = nearest_open(self.grid, e.x, e.y)
                if escape and escape != start:
                    e.goal = escape
                    return
            step = next_step(start, target, self.grid)
            e.goal = step or target
            return
        def cost(c):
            d = self.field[c]
            if e.action=="retreat":
                return -math.dist(c,target)
            if self.wave>=13 and direct and distance>1.6:
                cross = ((c[0]-x)*(p.y-y)-(c[1]-y)*(p.x-x))/max(distance,1)
                d += .7*self.claims[c]+e.side*.75*cross
            return d
        e.goal = min(options,key=cost)
        self.claims[e.goal] += 1


def separate(grid,enemies,dt):
    """Yield to a committed warning. Never shift its origin or push through cover."""
    if len(enemies)<2:
        return
    # Tiles as wide as the largest gap, so a pair that touches is always in neighbouring
    # tiles. Pairs still run in list order, because every push changes the next one.
    size = (2*max(e.radius for e in enemies)+.055)*1.001
    tiles,places = {},[]
    for i,e in enumerate(enemies):
        place = math.floor(e.x/size),math.floor(e.y/size)
        places.append(place)
        tiles.setdefault(place,set()).add(i)

    def later_neighbours(place,after):
        u,v = place
        return sorted(j for cell in ((u-1,v-1),(u,v-1),(u+1,v-1),(u-1,v),(u,v),(u+1,v),
                                     (u-1,v+1),(u,v+1),(u+1,v+1)) if cell in tiles
                      for j in tiles[cell] if j>after)

    def track(i):
        """File a pushed enemy under its new tile. True if the tile changed."""
        e = enemies[i]
        place = math.floor(e.x/size),math.floor(e.y/size)
        if place==places[i]:
            return False
        tiles[places[i]].discard(i)
        tiles.setdefault(place,set()).add(i)
        places[i] = place
        return True

    for i,a in enumerate(enemies):
        waiting = later_neighbours(places[i],i)[::-1]
        while waiting:
            j = waiting.pop()
            b = enemies[j]
            dx,dy = a.x-b.x,a.y-b.y
            gap = a.radius+b.radius+.055
            if abs(dx)>=gap or abs(dy)>=gap:
                continue
            d = math.hypot(dx,dy)
            if d>=gap:
                continue
            ux,uy = (dx/d,dy/d) if d else (1,0)
            step = min(2*dt,(gap-d)*.5)
            for e,sign in ((a,1),(b,-1)):
                if getattr(e,"attack_phase","ready") in ("ready","recover","attack"):
                    e.x,e.y = slide_move(grid,e.x,e.y,sign*step*ux,sign*step*uy,e.radius)
            track(j)
            if track(i):
                waiting = later_neighbours(places[i],j)[::-1]

