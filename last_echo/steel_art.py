"""Opt-in desktop art sampler. No imports from simulation or generator."""
import json
import math
from functools import lru_cache
from pathlib import Path
from weakref import WeakKeyDictionary
import pygame as pg

from .iso_projection import HALF_WIDTH, HALF_HEIGHT
from .viewport import pointer

ROOT = Path(__file__).resolve().parents[1]/"assets/steel_archive"
BLADE = "weapons/capacitor_blade"
SLASH = "weapons/cut_1"
ENEMY_KITS = {"stalker": "enemies/fork_scout_", "brute": "enemies/stack_press_",
              "drone": "enemies/indexer_", "phantom": "enemies/phase_skid_",
              "ram": "enemies/rail_plow_", "borer": "enemies/core_drill_",
              "ravager":"enemies/relay_", "courier":"enemies/dispatch_unit_",
              "ranger": "enemies/optic_sentry_", "sentinel":"enemies/gate_guard_"}
MORTAR = "enemies/mortar_column_"
ENEMY_CLIPS = {"idle":"idle", "walk":"move", "windup":"windup", "attack":"attack",
               "recover":"attack", "hurt":"hurt", "die":"death", "escape":"escape"}
BADGE = "enemies/elite_badge"
ARCHITECT = "boss/architect_"
CORE = "boss/core_"
ATTACK_KITS = ("clamp","piston","overload")
TRAP_KITS = {"spikes":"spike_cassette","steam":"steam_vent","plate":"pressure_plate",
             "electric":"electric_panel","laser":"laser_pair"}


def hit_variant(cell):
    """Keep alpha and separate light panels from the recessed metal."""
    variant = cell.copy()
    with pg.PixelArray(variant) as pixels:
        for y in range(cell.get_height()):
            for x in range(cell.get_width()):
                r,g,b,a = cell.get_at((x,y))
                if a:
                    pixels[x,y] = (244,255,255) if 3*r+6*g+b >= 850 else (166,245,241)
    return variant


def wall_mask(cells, col, row):
    # Same direction order as border_style, but bits mean adjoining WALLS.
    return sum(1 << i for i,(dc,dr) in enumerate(((1,0),(0,1),(-1,0),(0,-1)))
               if (col+dc,row+dr) in cells)


def origin(anchor,pivot,z):
    return round(anchor[0])-z*pivot[0],round(anchor[1])-z*pivot[1]


def validate(a,size,z):
    w,h = a["cell"]
    n,m = a["frames"],len(a["rows"])
    x,y = a["pivot"]
    if min(w,h,n,m)<=0 or size!=(w*n*z,h*m*z):
        raise ValueError(f"Bad sheet dimensions: {a['path']}")
    if not (0<=x<w and 0<=y<h):
        raise ValueError("Invalid pivot")
    if len(a["durations_ms"])!=n or any(t<0 for t in a["durations_ms"]):
        raise ValueError("Invalid timing")
    if len(a["sockets"])!=m or any(len(row)!=n for row in a["sockets"]):
        raise ValueError("Invalid socket layout")
    for row in a["sockets"]:
        for frame in row:
            if any(not (0<=u<w and 0<=v<h) for u,v in frame.values()):
                raise ValueError("Invalid socket")


class SteelArt:
    def __init__(self,root=ROOT):
        data = json.loads((root/"manifest.json").read_bytes())
        self.entries = data["assets"]
        self.cells = {}
        self.flashes = {}
        self.blocks = WeakKeyDictionary()
        self.split_attacks = WeakKeyDictionary()
        self.shifts = WeakKeyDictionary()
        self.ricochets = {}
        self.fonts = {z:Bitmap(self,z) for z in (1,2)}
        for key,a in self.entries.items():
            for z,field in ((1,"path"),(2,"double")):
                if field not in a:
                    continue
                sheet = pg.image.load(str(root/a[field])).convert_alpha()
                validate(a,sheet.get_size(),z)
                w,h = (v*z for v in a["cell"])
                for r in range(len(a["rows"])):
                    for i in range(a["frames"]):
                        self.cells[key,z,r,i] = sheet.subsurface(i*w,r*h,w,h)
                        if key.startswith(CORE) or (a.get("state")=="hurt" and
                                key.startswith(("enemies/",ARCHITECT)) and i==0):
                            self.flashes[key,z,r,i] = hit_variant(self.cells[key,z,r,i])

    def frame(self,key,seconds=0,progress=None):
        a = self.entries[key]
        total = sum(a["durations_ms"])
        if not total:
            return 0
        t = seconds*1000 if progress is None else progress*total
        if progress is None and a.get("loop"):
            t %= total
        for i,d in enumerate(a["durations_ms"]):
            t -= d
            if t<0:
                return i
        return a["frames"]-1

    def blit(self,dst,key,pos,z=1,i=0,r=0,*,flash=False,area=None):
        at = origin(pos,self.entries[key]["pivot"],z)
        if key.startswith("sky/"):
            image = self.sky_plane(key)
        else:
            image = (self.flashes if flash else self.cells)[key,z,r,i]
        dst.blit(image,at,area)
        return at

    @lru_cache(6)
    def sky_plane(self,key):
        # Keep the original RGBA cells for validation. Use opaque copies for
        # the wells and run-length encoded spans for sparse, binary masks.
        src = self.cells[key,1,0,0]
        plane = pg.Surface(src.get_size(),depth=32)
        if self.entries[key]["loop"] or key=="sky/vignette":
            transparent = (12,20,33)
            if key=="sky/vignette":
                transparent = (53,76,99)
            plane.fill(transparent)
            plane.blit(src,(0,0))
            plane.set_colorkey(transparent,pg.RLEACCEL)
        else:
            plane.blit(src,(0,0))
        return plane

    def trap_tile(self,dst,pos,z,key,i):
        # Traps are floor objects. Later wall and actor blits cover them.
        self.blit(dst,key,pos,z,i)

    @lru_cache(maxsize=256)
    def sprite_mask(self,key,z,row,index):
        return pg.mask.from_surface(self.cells[key,z,row,index])

    def angle(self,key,dx,dy):
        bearing = math.degrees(math.atan2(dy,dx))
        rows = self.entries[key]["rows"]
        return min(range(len(rows)),key=lambda i:abs((bearing-rows[i]+180)%360-180))

    def ambient(self,dst,cam,biome,clock,towers):
        from last_echo.iso_projection import render_world_to_screen
        index,speed = {"cold":(0,7),"ash":(1,-16),"dusk":(2,26)}[biome]
        for i in range(24):
            drift = 0 if index==2 else 6*math.sin(clock*.6+i)
            x = round(137*i+drift-cam.x*.25)%640
            y = round(71*i+clock*speed-cam.y*.25)%400
            self.blit(dst,"fx/ambient_motes",(x,y),i=index)
        for tower in towers:
            if tower.hp:
                continue
            t = (clock+tower.x*.17+tower.y*.31)%1.6
            x,y = render_world_to_screen(tower.x,tower.y,cam)
            self.transient(dst,"hot_sparks",(x+19*cam.zoom,y-3*cam.zoom),t,int(cam.zoom))

    def transient(self,dst,name,pos,elapsed,z):
        key = "fx/"+name
        if 0 <= elapsed*1000 < sum(self.entries[key]["durations_ms"]):
            self.blit(dst,key,pos,z,self.frame(key,elapsed))

    def track_environment(self,game):
        p = game.player
        if getattr(self,"sector",None) is not game.generator:
            self.sector = game.generator
            self.floor_events = []
            self.last_step = p.clock
            self.last_hp = p.health
            self.last_glint = self.last_repair = -100
        self.floor_events = [event for event in self.floor_events if p.clock-event[3]<.42]
        if getattr(p,"visual_move_requested",True) and any(p.visual_motion) and not p.dash_time and p.clock-self.last_step>=.16:
            self.floor_events.append(("oil_dust",p.x-3*p.visual_motion[0],p.y-3*p.visual_motion[1],p.clock))
            self.last_step = p.clock
        if p.health>self.last_hp:
            self.last_repair = p.clock
        self.last_hp = p.health
        self.last_glint = getattr(p,"salvage_time",-100)

    def floor_fx(self,dst,game,cam):
        from last_echo.iso_projection import render_world_to_screen
        p = game.player
        z = int(cam.zoom)
        for name,x,y,start in self.floor_events:
            u,v = render_world_to_screen(x,y,cam)
            self.transient(dst,name,(u,v+12*z),p.clock-start,z)
        for fx in game.effects:
            if getattr(fx,"art_kind",None)=="phase_shock":
                u,v = render_world_to_screen(fx.x,fx.y,cam)
                self.effect(dst,"fx/phase_shock",(u,v+12*z),1-fx.life/fx.max_life,z)

    def observe(self,game,dt):
        """Track visual transitions even when game over freezes the simulation."""
        p = game.player
        if getattr(self,"subject",None) is not p:
            self.subject = p
            self.charges = p.revive
            self.reboot = -100
            self.dead = 0
            self.death_start = None
        if p.revive < self.charges:
            self.reboot = p.clock
        self.charges = p.revive
        if p.health <= 0:
            if self.death_start is None:
                self.death_start = pg.time.get_ticks()/1000
            self.dead += dt
        self.age = p.clock-game.started
        self.repairs = {}
        for fx in getattr(game,"effects",()):
            if hasattr(fx,"repair_pair") and fx.life>0:
                source,ally = fx.repair_pair
                if ally in game.enemies:
                    self.repairs.setdefault(source,[]).append((ally,fx.max_life-fx.life))
        self.ricochets = {}
        # Track all pillars, even off camera. Keep the simulation and Tower.frame
        # untouched. A cancelled lock has no cooldown reset and never fires.
        previous = getattr(self,"pillars",{})
        self.pillars = {}
        for tower in getattr(game,"towers",{}).values():
            hp,timer,clip,start = previous.get(tower,(tower.hp,tower.timer,None,0))
            if tower.hp < hp:
                clip,start = ("hurt" if tower.hp else "break"),p.clock
            elif tower.timer>3 and timer<=1 and not tower.target:
                clip,start = "fire",p.clock
            self.pillars[tower] = tower.hp,tower.timer,clip,start

    def mortar_frame(self,tower,slot):
        from last_echo.assets_config import TOWER_RUIN
        _,_,clip,start = getattr(self,"pillars",{}).get(tower,(0,0,None,0))
        elapsed = self.subject.clock-start if clip else 0
        if clip and elapsed*1000 < sum(self.entries[MORTAR+clip]["durations_ms"]):
            return MORTAR+clip,self.frame(MORTAR+clip,elapsed),clip=="hurt" and elapsed<.034
        if slot==TOWER_RUIN:
            return MORTAR+"ruin",0,False
        if slot is not None:
            return MORTAR+"lock",self.frame(MORTAR+"lock",progress=1-tower.timer),False
        return MORTAR+"idle",self.frame(MORTAR+"idle",pg.time.get_ticks()/1000),False

    def pose(self,p):
        if p.health<=0:
            return "death",getattr(self,"dead",0),None
        if p.attack_time:
            action = {"Attack1":"cut_1","Attack3":"cut_2","DashAttack":"dash_strike"}[p.swing]
            return action,0,p.attack_elapsed/p.attack_duration
        if p.dash_time:
            return "dash",0,1-p.dash_time/p.dash_duration
        elapsed = p.clock-getattr(self,"reboot",-100)
        if elapsed*1000 < sum(self.entries["player/service_unit_revive"]["durations_ms"]):
            return "revive",elapsed,None
        if p.visual_hurt:
            return "hurt",0,1-p.visual_hurt/.15
        if getattr(p,"visual_move_requested",True) and math.hypot(*p.visual_motion)>1e-5:
            return "run",p.clock,None
        age = getattr(self,"age",1)
        if age*1000 < sum(self.entries["player/service_unit_spawn"]["durations_ms"]):
            return "spawn",age,None
        return "idle",p.clock,None

    def player_frame(self,p):
        """The exact body cell used for rendering and wall silhouettes."""
        dx,dy = p.attack_direction if p.attack_time else (p.aim_x,p.aim_y)
        action,t,phase = self.pose(p)
        key = "player/service_unit_"+action
        name = ("rear" if dx+dy < -1e-7 else "front")+("_left" if dx-dy < -1e-7 else "_right")
        row = self.entries[key]["rows"].index(name)
        return key,self.frame(key,t,phase),row,phase

    def player(self,dst,p,pos,z,active):
        dx,dy = p.attack_direction if p.attack_time else (p.aim_x,p.aim_y)
        key,i,row,phase = self.player_frame(p)
        action = key.removeprefix("player/service_unit_")
        a = self.entries[key]
        left = dx-dy < -1e-7
        x,y = origin(pos,a["pivot"],z)
        def joint(name):
            u,v = a["sockets"][row][i][name]
            return x+z*u,y+z*v
        behind = a["blade_layer"][row]=="behind"
        self.blit(dst,"world/contact_shadow",pos,z,1)
        if getattr(p,"halo",False):
            self.blit(dst,"player/halo",pos,z,self.frame("player/halo",p.clock))
        if not behind:
            self.blit(dst,key,pos,z,i,row)
        if action!="death":
            arm = "weapons/forearm"
            j = self.frame(arm,progress=phase if p.attack_time else 0)
            u,v = self.entries[arm]["sockets"][int(left)][j]["joint"]
            ax,ay = self.entries[arm]["pivot"]
            sx,sy = joint("shoulder")
            self.blit(dst,arm,(sx+(ax-u)*z,sy+(ay-v)*z),z,j,int(left))
            blade = BLADE if active is None else "weapons/energized"
            self.blit(dst,blade,joint("hand"),z,self.frame(blade,progress=active),self.angle(blade,dx,dy))
            if active is not None:
                slash = "weapons/"+("dash" if action=="dash_strike" else action)
                self.blit(dst,slash,(pos[0],pos[1]-14*z),z,self.frame(slash,progress=active),
                          self.angle(slash,dx,dy))
        if behind:
            self.blit(dst,key,pos,z,i,row)

    def impact(self,dst,pos,z,guard,elapsed,dx,dy):
        for key in (("weapons/guard",) if guard else ("weapons/flash","weapons/spark")):
            if elapsed*1000 < sum(self.entries[key]["durations_ms"]):
                self.blit(dst,key,pos,z,self.frame(key,elapsed),self.angle(key,dx,dy))

    def trap_frame(self,kind,phase):
        # Game.update_floor uses strict > .86. Hold warning 4 on the boundary.
        if phase<.56:
            state,t = "inactive",phase/.56
        elif phase<=.86:
            state,t = "warning",(phase-.56)/.30
        else:
            state,t = "active",(phase-.86)/.14
        key = "traps/"+TRAP_KITS[kind]+"_"+state
        return key,self.frame(key,progress=t)

    def has_enemy(self,kind):
        return kind=="architect" or kind in ENEMY_KITS

    def skid_trail(self,dst,points,z):
        """Two stepped runner traces along the existing motion history."""
        for (x,y,t),(u,v,_) in zip(points,points[1:]):
            color = (170,202,210) if t>.095 else (137,126,182) if t>.045 else (56,54,80)
            for offset in (-2,-6):
                pg.draw.line(dst,color,(x,y+offset*z),(u,v+offset*z),z)

    @lru_cache(32)
    def enemy_height(self,kind):
        key = "boss/overload_wind" if kind=="architect" else ENEMY_KITS[kind]+"windup"
        a = self.entries[key]
        top = min(self.cells[key,1,r,i].get_bounding_rect().top
                  for r in range(len(a["rows"])) for i in range(a["frames"]))
        return a["pivot"][1]-top

    def enemy_frame(self,pose,enemy=None):
        from last_echo.assets_config import DEATH_TIME
        from last_echo.npc_states import ATTACK_PROFILES
        boss = pose.kind=="architect"
        prefix = ARCHITECT if boss else ENEMY_KITS[pose.kind]
        state,t = pose.state,pose.elapsed
        clip = ENEMY_CLIPS[state]
        phase = None
        if boss and state in ("windup","attack","recover"):
            # The AI snapshots the phase at lock. HP may cross a threshold
            # before impact, so only the shutters consult current health.
            slot = ("windup","attack","recover").index(state)
            prefix = "boss/"+ATTACK_KITS[pose.phase-1]+"_"
            clip = ("wind","active","recover")[slot]
            phase = t/ATTACK_PROFILES["architect"][slot]
        elif state in ("windup","attack","recover"):
            wind,active,recovery,_ = ATTACK_PROFILES[pose.kind]
            if state=="recover":
                # Settle on the last follow-through, then the low idle and neutral.
                if t < recovery*.38:
                    phase = 1
                else:
                    clip = "idle"
                    phase = .99 if t < recovery*.68 else 0
            else:
                phase = t / (wind if state=="windup" else active)
        elif state=="die":
            phase = t / DEATH_TIME.get(pose.skin or pose.kind,.4)
        elif state=="hurt" and enemy is not None:
            t = max(0,.15-enemy.hit_flash)
        if pose.kind=="sentinel" and enemy is not None and state in ("idle","walk","windup"):
            effect = self.blocks.get(enemy)
            if effect and effect.life>0:
                clip,t,phase = "block",effect.max_life-effect.life,None
        key = prefix+clip
        if (pose.kind=="drone" and enemy is not None and clip=="attack"
                and self.split_attacks.get(enemy)==getattr(enemy,"attack_count",0)):
            key = prefix+"split"
        direction = pose.direction
        if pose.kind=="courier" and clip in ("windup","attack"):
            # The simulation locks onto the threat but slides away from it.
            if enemy is not None and hasattr(enemy,"attack_facing"):
                vx,vy = enemy.attack_facing
                direction = 2*int(vx+vy>0)+int(vx>vy)
            else:
                direction ^= 3
        if pose.kind=="ravager" and state in ("idle","walk","recover"):
            targets = getattr(self,"repairs",{}).get(enemy)
            if targets:
                ally,t = targets[0]
                dx,dy = ally.x-enemy.x,ally.y-enemy.y
                direction = 2*int(dx+dy<0)+int(dx<dy)
                key,phase = prefix+"heal",None
        name = ("front_right","front_left","rear_right","rear_left")[direction]
        return key,self.frame(key,t,phase),self.entries[key]["rows"].index(name),state=="hurt" and t<.034

    def repair_pulse(self,dst,pos,z,pose,enemy,anchor):
        green,frost = (104,214,161),(244,255,255)
        def cross(x,y):
            pg.draw.rect(dst,green,(x-3*z,y-z,7*z,3*z))
            pg.draw.rect(dst,green,(x-z,y-3*z,3*z,7*z))
            pg.draw.rect(dst,frost,(x,y,z,z))
        if enemy.aura<.8:
            pg.draw.ellipse(dst,green,(pos[0]-102*z,pos[1]-51*z,204*z,102*z),z)
            cross(pos[0],pos[1]-45*z)
        targets = self.repairs.get(enemy)
        if not targets:
            return
        key,i,row,_ = self.enemy_frame(pose,enemy)
        entry = self.entries[key]
        x,y = origin(pos,entry["pivot"],z)
        u,v = entry["sockets"][row][i]["antenna"]
        x,y = x+u*z,y+v*z
        for ally,t in targets:
            a,b = anchor(ally)
            # Keep the cross above the recipient's health bar and elite badge.
            height = self.enemy_height(ally.kind) if self.has_enemy(ally.kind) else 32
            dx,dy = (a-x)/z,(b-y)/z-height-(28 if ally.elite else 15)
            step = self.frame("enemies/relay_heal",t)+1
            for j in range(1,step*2):
                pg.draw.rect(dst,green,(x+round(dx*j/10)*z,y+round(dy*j/10)*z,2*z,2*z))
            cross(x+round(dx*step/5)*z,y+round(dy*step/5)*z)

    def boss_impact(self,dst,pos,pose,points,z):
        """Ground trace on the existing projected attack outline, keyed by cel."""
        key,i,row,_ = self.enemy_frame(pose)
        entry = self.entries[key]
        n = entry["frames"]
        u,v = entry["sockets"][row][i]["emitter"]
        x,y = origin(pos,entry["pivot"],z)
        start = x+u*z,y+v*z
        if pose.phase==1:
            # The first point is the sector origin, followed by its curved rim.
            rim = points[1:]
            if pose.direction in (1,2):
                rim = rim[::-1]
            lo,hi = i*(len(rim)-1)//n,(i+1)*(len(rim)-1)//n
            trace = rim[lo:hi+1]
            for point in (trace[0],trace[-1]):
                pg.draw.line(dst,(144,45,66),start,point,3*z)
                pg.draw.line(dst,(231,66,74),start,point,z)
        elif pose.phase==2:
            # Parallel sled edges terminate at the same cap as the telegraph.
            a,b,c,d = points
            trace = (a,b,c,d) if i<3 else (b,c)
            cap = ((b[0]+c[0])//2,(b[1]+c[1])//2)
            for width,color in ((7,(12,20,33)),(5,(103,137,160)),(2,(204,228,232))):
                pg.draw.line(dst,color,start,cap,width*z)
        else:
            trace = points
        pg.draw.lines(dst,(144,45,66),False,trace,4*z)
        pg.draw.lines(dst,(231,66,74),False,trace,3*z)
        if i<n-1:
            pg.draw.lines(dst,(204,228,232),False,trace,z)
        return trace

    def track_shadows(self,dst,pos,z):
        for offset in (-20,19):
            self.blit(dst,"world/contact_shadow",(pos[0]+offset*z,pos[1]),z,1)

    def core_frame(self,enemy,fallback):
        from last_echo.constants import architect_phase
        if enemy is None:
            return CORE+"plates",fallback-1
        phase = architect_phase(enemy.health,enemy.max_health)
        change = self.shifts.get(enemy)
        if change:
            target,fx = change
            key = CORE+"open_"+str(target)
            if target==phase and fx.life>0 and key in self.entries:
                return key,self.frame(key,progress=1-fx.life/fx.max_life)
        return CORE+"plates",phase-1

    def draw_enemy(self,dst,pos,z,pose,enemy=None):
        key,i,row,flash = self.enemy_frame(pose,enemy)
        self.blit(dst,key,pos,z,i,row,flash=flash)
        if pose.kind=="architect" and pose.state!="die":
            overlay,j = self.core_frame(enemy,pose.phase)
            a,b = self.entries[key],self.entries[overlay]
            sx,sy = a["sockets"][row][i]["core"]
            u,v = b["sockets"][row][j]["core"]
            anchor = pos[0]+(sx-u)*z,pos[1]+(sy-v)*z
            self.blit(dst,overlay,anchor,z,j,row,flash=flash)
        if pose.kind=="ranger" or key.endswith("_block"):
            a = self.entries[key]
            x,y = origin(pos,a["pivot"],z)
            sockets = a["sockets"][row][i]
            if "shield" in sockets:
                u,v = sockets["shield"]
                self.ricochets[self.blocks[enemy]] = (x+u*z,y+v*z)
                return
            u,v = sockets["lens"]
            return x+u*z,y+v*z

    def elite_badge(self,dst,pos,z):
        self.blit(dst,BADGE,pos,z,self.frame(BADGE,getattr(self,"age",0)))

    @lru_cache(64)
    def nine(self,key,size,state):
        src = self.cells[key,1,0,state]
        b = self.entries[key]["inset"]
        dst = pg.Surface(size,pg.SRCALPHA)
        def strips(n,w):
            yield 0,0,b
            for x in range(b,n-b,w-2*b):
                yield x,b,min(n-b-x,w-2*b)
            yield n-b,w-b,b
        for x,u,w in strips(size[0],src.get_width()):
            for y,v,h in strips(size[1],src.get_height()):
                dst.blit(src,(x,y),(u,v,w,h))
        return dst

    def bezel(self,dst,rect,name):
        key = "ui/instrument_bezels"
        dst.blit(self.nine(key,rect[2:],self.entries[key]["states"].index(name)),rect[:2])

    @lru_cache(32)
    def meter_stock(self,name,width):
        key = "ui/meter_strips"
        idx = self.entries[key]["states"].index(name)
        tile = self.cells[key,1,0,idx]
        stock = pg.Surface((width,10),depth=32)
        for x in range(0,width,tile.get_width()):
            stock.blit(tile,(x,0))
        return stock

    def meter(self,dst,name,rect,ratio):
        x,y,w,h = rect
        dst.fill((12,20,33),(x-1,y-1,w+2,h+2))
        filled = round(w*min(1,max(0,ratio)))
        if filled:
            dst.blit(self.meter_stock(name,w),(x,y),(0,(10-h)//2,filled,h))

    def marker(self,dst,sheet,name,pos):
        self.blit(dst,sheet,pos,i=self.entries[sheet]["states"].index(name))

    @lru_cache(maxsize=12)
    def prop_surface(self, kind, z):
        """Draw compact industrial cover using the same palette as bulkheads."""
        surface = pg.Surface((48*z,48*z),pg.SRCALPHA)
        if z == 2:
            # Rasterize each native pixel as a whole 2x2 block once, then cache.
            native = self.prop_surface(kind,1)
            for y in range(48):
                for x in range(48):
                    color = native.get_at((x,y))
                    if color.a:
                        surface.fill(color,(2*x,2*y,2,2))
            return surface
        ink, dark, mid, light = (12,20,33),(28,43,61),(53,76,99),(103,137,160)
        rust, oxide, lip = (96,59,54),(146,80,56),(135,167,184)

        def polygon(color, points):
            pg.draw.polygon(surface,color,[(x*z,y*z) for x,y in points])

        def line(color, a, b):
            pg.draw.line(surface,color,tuple(v*z for v in a),tuple(v*z for v in b),z)

        if kind == "destructible_barrel":
            # Banded coolant drum, with an inset lid and dark contact edge.
            for y,h,color in ((14,23,ink),(15,21,rust)):
                pg.draw.rect(surface,color,pg.Rect(13*z,y*z,22*z,h*z))
            pg.draw.ellipse(surface,ink,(12*z,29*z,24*z,11*z))
            pg.draw.ellipse(surface,oxide,(13*z,28*z,22*z,10*z))
            pg.draw.rect(surface,oxide,(13*z,16*z,22*z,17*z))
            pg.draw.rect(surface,rust,(13*z,21*z,22*z,3*z))
            pg.draw.rect(surface,rust,(13*z,29*z,22*z,3*z))
            pg.draw.ellipse(surface,ink,(12*z,10*z,24*z,12*z))
            pg.draw.ellipse(surface,lip,(13*z,11*z,22*z,10*z))
            pg.draw.ellipse(surface,oxide,(17*z,13*z,14*z,6*z))
            line(lip,(15,25),(15,28))
        else:
            crate = kind == "destructible_crate"
            height = 15 if crate else 9 if kind == "cover" else 16
            half = 17 if crate else 21
            rise = half//2
            top = 36-height
            polygon(ink,[(24-half-1,36-rise),(24,37),(24+half+1,36-rise),
                         (24+half+1,top-rise),(24,top-2*rise-1),(24-half-1,top-rise)])
            polygon(rust if crate else dark,[(24-half,top-rise),(24,top),(24,36),(24-half,36-rise)])
            polygon(oxide if crate else mid,[(24,top),(24+half,top-rise),(24+half,36-rise),(24,36)])
            polygon(lip if crate else light,[(24-half,top-rise),(24,top-2*rise),(24+half,top-rise),(24,top)])
            polygon(oxide if crate else mid,[(24-half+3,top-rise),(24,top-2*rise+2),
                                              (24+half-3,top-rise),(24,top-2)])
            for offset in (4,8):
                if offset < height:
                    line(dark if not crate else rust,(24-half+2,top-rise+offset),(22,top+offset))
                    line(ink,(26,top+offset),(24+half-2,top-rise+offset))
            line(light if not crate else lip,(24-half,top-rise),(24,top))
        return surface

    @lru_cache(maxsize=12)
    def prop_mask(self,kind,z):
        return pg.mask.from_surface(self.prop_surface(kind,z))

    def draw_prop(self,dst,kind,pos,z):
        dst.blit(self.prop_surface(kind,z),origin(pos,(24,36),z))

    def draw_threshold(self,dst,pos,z):
        # A flush steel inlay, no legacy stair or stone decal.
        x,y = map(round,pos)
        for offset in (-4,0,4):
            pg.draw.line(dst,(103,137,160),(x-10*z,y+(offset-5)*z),
                         (x+10*z,y+(offset+5)*z),z)

    def overview(self,dst,render_map,game):
        """A fitted schematic independent of gameplay zoom and camera position."""
        if not hasattr(render_map,"instrument_map"):
            floor = [(x,y) for x,y,*_ in render_map.floors]
            if not floor:
                return
            xs,ys = zip(*floor)
            cx,cy = (min(xs)+max(xs))/2,(min(ys)+max(ys))/2
            factor = min(556/(max(xs)-min(xs)+2*HALF_WIDTH),
                         210/(max(ys)-min(ys)+2*HALF_HEIGHT))
            chart = self.nine("ui/instrument_bezels",(616,280),2).copy()
            chart.blit(self.fonts[1].render("SECTOR MAP / M CLOSE",False,(204,228,232)),(18,12))
            chart.blit(self.fonts[1].render("CYAN YOU   RED HOSTILES   GOLD SALVAGE",False,(204,228,232)),(18,260))
            render_map.instrument_map = chart,cx,cy,factor
        base,cx,cy,factor = render_map.instrument_map
        chart = base.copy()
        rx,ry = max(1,round(HALF_WIDTH*factor)),max(1,round(HALF_HEIGHT*factor))

        def point(x,y):
            return round(308+(x-cx)*factor),round(143+(y-cy)*factor)

        def diamond(x,y,color):
            u,v = point(x,y)
            pg.draw.polygon(chart,color,((u-rx,v),(u,v-ry),(u+rx,v),(u,v+ry)))

        for x,y,_,_,door,kind in render_map.floors:
            color = (80,109,131)
            if kind and kind != "hazard" and (x,y) not in game.broken:
                color = (28,43,61)
            if door:
                color = (135,167,184)
            diamond(x,y,color)
        for x,y,_ in render_map.walls:
            diamond(x,y,(28,43,61))
        for col,row in game.traps:
            diamond((col-row)*HALF_WIDTH,(col+row)*HALF_HEIGHT,(144,45,66))

        def map_pos(col,row):
            return point((col-row)*HALF_WIDTH,(col+row)*HALF_HEIGHT)

        for i,room in enumerate(game.rooms):
            self.marker(chart,"ui/map_pins","explored" if i in game.explored else "unknown",map_pos(*room.center))
        for x,y in game.rewards.drops:
            pg.draw.circle(chart,(255,213,121),map_pos(x,y),2)
        for enemy in game.active_enemies:
            pos = map_pos(enemy.x,enemy.y)
            if enemy.kind=="architect":
                self.marker(chart,"ui/map_pins","boss",pos)
            else:
                pg.draw.circle(chart,(231,66,74),pos,2)
        self.marker(chart,"ui/map_pins","player",map_pos(game.player.x,game.player.y))
        dst.blit(chart,(12,74))

    def panel(self,dst,rect):
        dst.blit(self.nine("ui/panel",rect.size,0),rect)

    def fx_index(self,key,progress):
        return self.frame(key,progress=max(0,min(1,progress)))

    def effect(self,dst,key,pos,progress,z=1):
        self.blit(dst,key,pos,z,self.fx_index(key,progress))

    @lru_cache(8)
    def pattern_plane(self,key,index):
        tile = self.cells[key,1,0,index]
        w,h = tile.get_size()
        plane = pg.Surface((640,400),pg.SRCALPHA)
        plane.blits([(tile,(x,y)) for y in range(0,400,h) for x in range(0,640,w)])
        return plane

    def patterned_shape(self,dst,key,points,progress,outline=None):
        # A binary polygon mask clips the native repeating pattern exactly.
        if len(points)<3:
            return
        left = math.floor(min(x for x,y in points))
        top = math.floor(min(y for x,y in points))
        right = math.ceil(max(x for x,y in points))
        bottom = math.ceil(max(y for x,y in points))
        bounds = pg.Rect(left,top,right-left+1,bottom-top+1).clip(dst.get_rect())
        if not bounds.width or not bounds.height:
            return
        surface = self.pattern_plane(key,self.fx_index(key,progress)).subsurface(bounds).copy()
        mask = pg.Surface(bounds.size,pg.SRCALPHA)
        pg.draw.polygon(mask,(255,255,255,255),[(round(x-bounds.x),round(y-bounds.y)) for x,y in points])
        surface.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        dst.blit(surface,bounds)
        if outline:
            pg.draw.lines(dst,outline,True,points,1)

    def warning(self,dst,points,progress,color=None):
        x,y = (sum(c)/len(points) for c in zip(*points))
        f = max(0,min(1,progress))
        fill = [(x+(u-x)*f,y+(v-y)*f) for u,v in points]
        self.patterned_shape(dst,"fx/warning_patterns",fill,f)
        pg.draw.lines(dst,color or (144,45,66),True,points,3)
        pg.draw.lines(dst,(204,228,232),True,points,1)
        for (u,v),(x,y) in zip(points,points[1:]+points[:1]):
            length = math.hypot(x-u,y-v)
            if length>=12:
                for d in range(6,int(length),12):
                    t=d/length
                    pg.draw.rect(dst,(244,255,255),(round(u+(x-u)*t),round(v+(y-v)*t),2,2))

    def sentry_beam(self,dst,start,end,progress):
        dx,dy = end[0]-start[0],end[1]-start[1]
        length = max(1,math.hypot(dx,dy))
        nx,ny = -dy*2/length,dx*2/length
        points = [(start[0]+nx,start[1]+ny),(end[0]+nx,end[1]+ny),
                  (end[0]-nx,end[1]-ny),(start[0]-nx,start[1]-ny)]
        self.patterned_shape(dst,"fx/sentry_beam",points,progress,(231,66,74))
        pg.draw.line(dst,(244,255,255),start,end,1)

    @lru_cache(64)
    def enlarged(self,key,scale,row=0,index=0):
        return pg.transform.scale_by(self.cells[key,1,row,index],scale)

    def icon(self,dst,name,center,scale=1,faded=False):
        """An upgrade icon by name. Unknown names show the generic chip."""
        key = "icons/"+name
        if key not in self.entries:
            key = "icons/overclock"
        image = self.enlarged(key,scale)
        if faded:
            image = image.copy()
            image.set_alpha(110)
        dst.blit(image,(center[0]-8*scale,center[1]-8*scale))

    def cursor(self,dst,pos,state):
        key = "ui/reticle"
        entry = self.entries[key]
        i = entry["states"].index(state)
        px,py = entry["pivot"]
        hx,hy = entry["hotspots"][i]
        self.blit(dst,key,(pos[0]+px-hx,pos[1]+py-hy),i=i)

    def card(self,dst,rect,state,rarity=None):
        for key,name in (("ui/card",state),("ui/rarity_trim",rarity)):
            if name:
                index = self.entries[key]["states"].index(name)
                dst.blit(self.nine(key,rect.size,index),rect)

    def keycap(self,dst,pos,char):
        self.marker(dst,"ui/input_caps","blank",pos)
        glyph = self.fonts[1].render(char,False,(244,255,255))
        dst.blit(glyph,glyph.get_rect(center=(pos[0],pos[1]-1)))

    def button(self,dst,rect,label,font,selected=False,*,command=None,disabled=False):
        hot = selected or rect.collidepoint(pointer())
        state = 3 if disabled else 2 if hot and pg.mouse.get_pressed()[0] else int(hot)
        dst.blit(self.nine("ui/button",rect.size,state),rect)
        pic = font.render(label,False,(135,167,184) if disabled else (204,228,232))
        center = rect.center
        if command:
            self.marker(dst,"ui/commands",command,(rect.left+16,rect.centery))
            center = rect.centerx+8,rect.centery
        dst.blit(pic,pic.get_rect(center=center))


class ArchiveBackground:
    BASES = {"cold":"sky/archive_shaft","ash":"sky/furnace_well","dusk":"sky/coolant_well"}
    LAYERS = ("sky/gantry","sky/cables")

    def __init__(self,art):
        self.art = art

    def draw(self,dst,cam=None,seconds=0,biome="cold"):
        # Camera offsets are projected pixels. Remove camera zoom before
        # applying the two depth ratios so zooming does not move the shaft.
        self.art.blit(dst,self.BASES[biome],(0,0))
        for key in self.LAYERS:
            entry = self.art.entries[key]
            w,h = entry["cell"]
            x,y = 0,0
            if cam is not None:
                divisor = cam.zoom*entry["parallax_divisor"]
                x,y = -round(cam.x/divisor),-round(cam.y/divisor)
            for v in range(y%h-h,dst.get_height(),h):
                for u in range(x%w-w,dst.get_width(),w):
                    self.art.blit(dst,key,(u,v))
        # A corner slice stays at native pitch even as the world zooms.
        w,h = self.art.entries["sky/vignette"]["corner"]
        for sx,x in ((0,0),(w,dst.get_width()-w)):
            for sy,y in ((0,0),(h,dst.get_height()-h)):
                self.art.blit(dst,"sky/vignette",(x,y),area=(sx,sy,w,h))


class Bitmap:
    def __init__(self,art,z):
        self.art,self.z = art,z

    @lru_cache(384)
    def render(self,text,aa,color,bg=None):
        a = self.art.entries["ui/font"]
        w,h = (n*self.z for n in a["cell"])
        out = pg.Surface((max(1,len(text)*w),h),pg.SRCALPHA)
        for i,ch in enumerate(text):
            idx = ord(ch)-a["ascii_start"]
            if not 0<=idx<a["fallback_index"]:
                idx = a["fallback_index"]
            row,col = divmod(idx,a["frames"])
            out.blit(self.art.cells["ui/font",self.z,row,col],(i*w,0))
        out.fill(color,special_flags=pg.BLEND_RGB_MAX)
        out.fill(color,special_flags=pg.BLEND_RGB_MIN)
        return out
