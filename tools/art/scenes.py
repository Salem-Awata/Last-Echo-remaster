"""Review recipes. Add a task here before running gate.py. No gameplay imports."""
from dataclasses import dataclass, replace
from typing import Callable


@dataclass(frozen=True)
class Scene:
    name: str
    wave: int = 1
    seed: int = 42
    ticks: int = 10
    attack: bool = False
    dash: bool = False
    angle: float = 0  # world degrees
    setup: Callable | None = None  # (game module, game, camera) after centering
    prime: Callable | None = None  # (game, enemy animations) before the captured tick
    overview: bool = False
    cursor: tuple[int,int] | None = None
    menu: str | None = None


@dataclass(frozen=True)
class Task:
    scenes: tuple[Scene, ...]
    sheets: tuple[str, ...] = ()  # manifest keys, including optional and reserved sheets
    base: str | None = None  # optional pre-task commit for a multi-commit task


def open_shop(module, game, camera):
    game.state = "shop"
    game.shop_options = module.shop_choices(game.seed, game.wave)


def coin(module, game, camera):
    game.rewards.drop(game.player.x + 2, game.player.y)


def architect(module, game, camera):
    boss = next(e for e in game.enemies if e.kind == "architect")
    camera.center_on(boss.x, boss.y)


def traps(module, game, camera):
    camera.center_on(*sorted(game.traps)[0])
    game.player.clock = game.started + 0.68 * 3  # Wave 2 warning


# Frozen cases for the independent, default-camera flag-off comparison.
REFERENCE = (
    Scene("idle", ticks=40),
    Scene("swing", attack=True),
    Scene("dash", ticks=4, dash=True),
    Scene("shop", setup=open_shop),
    Scene("warning", wave=2, setup=traps),
    Scene("boss", wave=5),
)

def machine_scene(kind, state, elapsed=0, direction=0, name=None):
    """Stage a real controller transition, including the departed snapshot."""
    def stage(module, game, camera):
        x,y = game.player.x,game.player.y
        game.enemies.clear()
        spots = [(0,0,direction)]
        if state=="surround":
            spots = [(-1.5,.75,0),(.75,-1.5,1),(1.25,1.25,2)]
        elif state in ("strike","warning"):
            spots = [(-3.24,1.32,0)] if kind=="ranger" else [(-.91,.37,0)]
        else:
            game.player.x += 24
        for dx,dy,view in spots:
            e = module.Enemy(x+dx,y+dy,1)
            e.kind = e.skin = kind
            e.radius = module.ACTORS[kind][2]
            e.sprite_direction = view
            e.elite = state in ("elite","warning")
            e.visual_direction = (1,0) if state in ("walk","surround") else (0,0)
            phases = {"strike":"attack","warning":"windup","attack":"attack","recover":"recover","windup":"windup"}
            e.attack_phase = phases.get(state,"ready")
            e.attack_facing = ((.926,-.378),(-.378,.926),(.378,-.926),(-.926,.378))[view]
            if kind=="borer":
                e.target = (e.x+2*e.attack_facing[0],e.y+2*e.attack_facing[1])
            e.guard = e.attack_facing
            e.phase_time = elapsed
            e.hit_flash = .15-elapsed if state=="hurt" else 0
            game.enemies.append(e)

    def prime(game, controller):
        controller.update(game.enemies,0)
        if state=="die":
            game.enemies.clear()
            controller.update([],0)
        controller.update(game.enemies,max(0,elapsed-1/60))
    return Scene(name or state, ticks=40, setup=stage, prime=prime)


def machine_states(kind,wind,attack,recovery):
    return tuple(machine_scene(kind,*args) for args in (
        ("idle",.25),("walk",.16,3),("windup",wind*.94),("attack",attack*.1),
        ("recover",recovery*.2,1),("hurt",0,1,"flash"),("hurt",.052),
        ("hurt",.11,2,"settle"),("die",.19,1,"collapse"),("die",.37)))


def mortar_scene(state, elapsed=0, name=None):
    def stage(module, game, camera):
        tower, = game.towers.values()
        camera.center_on(tower.x,tower.y)
        game.player.x,game.player.y = tower.x+2,tower.y-1
        art = module.steel
        art.observe(game,0)
        if state in ("lock","fire"):
            tower.timer = 0
            tower.update(game,0)
            art.observe(game,0)
            game.player.y += 1
            tower.update(game,1 if state=="fire" else elapsed)
        if state in ("hurt","break","ruin"):
            tower.hp = int(state=="hurt")
            tower.timer = 1.5
        art.observe(game,0)
        game.player.clock += elapsed
        game.enemies.clear()
    return Scene("mortar_"+(name or state),wave=2,ticks=40,setup=stage)


def guard_contact(name,view,elapsed,behind=False):
    def stage(module, game, camera):
        p = game.player
        e = module.Enemy(p.x,p.y,game.wave)
        game.enemies = [e]
        e.kind = e.skin = "sentinel"
        e.radius = module.ACTORS[e.kind][2]
        e.guard = ((.926,-.378),(-.378,.926),(.378,-.926),(-.926,.378))[view]
        e.sprite_direction = (view+1)%4  # deliberately different from guard
        e.attack_phase = "ready"
        e.health = e.max_health = 100
        dx,dy = e.guard
        distance = -1.19 if behind else 1.19
        p.x,p.y = e.x+dx*distance,e.y+dy*distance
        p.attack_direction = (dx,dy) if behind else (-dx,-dy)
        p.attack_time = .17
        p.attack_elapsed = .13
        game.apply_player_slash()
        if e not in p.slash_hits or (e.health<100)!=behind:
            raise ValueError("Guard fixture did not produce the requested slash result")
        e.hit_flash = max(0,e.hit_flash-elapsed)
        game.update_effects(elapsed)
    return Scene(name,ticks=40,setup=stage)


def flight_scene(name,kind,ticks):
    """Cross the simulation's windup boundary, including the actual spawn or skid."""
    def stage(module, game, camera):
        p = game.player
        e = module.Enemy(p.x,p.y,game.wave)
        game.enemies = [e]
        e.kind = e.skin = kind
        e.radius = module.ACTORS[kind][2]
        e.attack_phase = "windup"
        e.phase_time = module.ATTACK_PROFILES[kind][0]-.01
        e.attack_count = 0
        e.attack_facing = (0,1) if kind=="drone" else (1,0)
        # Player has sidestepped since target lock.
        p.x -= 2
        p.y += 1
        for _ in range(ticks):
            game.update_enemies(1/60)
        if kind=="drone" and len(game.enemies)!=(2 if ticks else 1):
            raise ValueError("Expected one successful Indexer replication")
        if kind=="phantom" and not e.trail:
            raise ValueError("Expected Phase skid motion history")
    return Scene(name,ticks=40,setup=stage)


def swarm(module,game,camera):
    game.enemies.clear()
    for dx,dy in ((-3,0),(0,-3),(3,0),(0,3),(-2,-2),(2,2)):
        e = module.Enemy(game.player.x+dx,game.player.y+dy,1)
        e.kind = e.skin = "drone"
        e.radius = module.ACTORS["drone"][2]
        e.sprite_direction = module.screen_facing(-dx,-dy)
        e.visual_direction = (-dx,-dy)
        game.enemies.append(e)


def swarm_clocks(game,controller):
    for i in range(1,len(game.enemies)+1):
        controller.update(game.enemies[:i],.047)


def named_states(kind,label,clocks):
    states = machine_states(kind,*clocks)
    return tuple(replace(s,name=label+"_"+s.name) for s in states)


def excavation(name,kind,ticks):
    """Begin with a locked target and sample real enemy movement at 60 Hz."""
    def stage(module, game, camera):
        p = game.player
        e = module.Enemy(p.x-1.4,p.y+.7,game.wave)
        game.enemies = [e]
        e.kind = e.skin = kind
        e.radius = module.ACTORS[kind][2]
        e.attack_phase,e.phase_time,e.attack_count = "windup",0,0
        e.origin = e.x,e.y
        e.target = e.x+2,e.y-1
        e.attack_facing = (2/5**.5,-1/5**.5)
        p.x,p.y = e.target
        for i in range(ticks):
            if i==30:
                # Dodge perpendicular to the locked lane, leaving impact visible.
                p.x -= 1.2
                p.y -= 2.4
            game.update_enemies(1/60)
        expected = "attack" if ticks/60 > module.ATTACK_PROFILES[kind][0] else "windup"
        if e.attack_phase!=expected:
            raise ValueError(f"{name} expected {expected}, got {e.attack_phase}")
    return Scene(name,ticks=40,setup=stage)


def support_scene(name,elapsed):
    def stage(module, game, camera):
        p = game.player
        x,y = p.x,p.y
        game.effects.clear()
        if name=="support_cover":
            game.enemies.clear()
            for kind,offset in (("courier",-1),("ravager",1)):
                a,b = round(x)+offset,round(y)-offset
                while game.grid.is_traversable(a+1,b+1):
                    a,b = a+1,b+1
                e = module.Enemy(a+.2,b+.2,1)
                e.kind = e.skin = kind
                game.enemies.append(e)
        elif name.startswith("heal"):
            e = module.Enemy(x-1,y+.8,1)
            e.kind = e.skin = "ravager"
            ally = module.Enemy(x+1.2,y-.7,1)
            ally.skin = "stalker"
            ally.health -= 8
            e.aura = .001 if elapsed>=0 else .5
            game.enemies = [e,ally]
            if name=="heal_group":
                second = module.Enemy(x-2,y+2.4,1)
                second.kind = second.skin = "drone"
                second.health -= 8
                game.enemies.append(second)
            p.x,p.y = x+3,y-2
            game.update_enemies(1/60)
            if elapsed>=0:
                assert ally.health==ally.max_health-3
                game.update_effects(elapsed)
        else:
            e = module.Enemy(x,y,1)
            e.kind = e.skin = "courier"
            e.radius = module.ACTORS[e.kind][2]
            game.enemies = [e]
            p.x,p.y = x-1,y+.6
            if name.startswith("flee"):
                e.attack_phase,e.phase_time,e.attack_count = "windup",0,0
                e.attack_facing = (-.8,.6)
                for _ in range(elapsed):
                    game.update_enemies(1/60)
            else:
                e.escape = .001

    def prime(game,controller):
        if name.startswith("depart"):
            controller.update(game.enemies,0,steel=True)
            game.update_enemies(1/60)
            assert not game.enemies
            controller.update([],0,steel=True)
            assert controller.departed[0].state=="escape"
            controller.update([],elapsed-1/60,steel=True)
    return Scene(name,ticks=40,setup=stage,prime=prime)


TRAP_SHEETS = ("spike_cassette","steam_vent","pressure_plate","electric_panel","laser_pair")
TRAP_PHASES = (("inactive",0,.56),("warning",.56,.30),("active",.86,.14))


def trap_scene(state,start,length,i,corridor=False):
    """Same five machines at the midpoint of each real exposure."""
    def stage(module, game, camera):
        from last_echo.traps import KINDS
        from last_echo.mapgen import CORRIDOR
        game.enemies.clear()
        game.effects.clear()
        if corridor:
            x,y = 22,58
            cells = [(x+n,y) for n in range(-2,3)]
            assert all(game.grid.get(*c)==CORRIDOR for c in cells)
            game.player.x,game.player.y = x-3,y
        else:
            x,y = game.generator.spawn
            cells = [(x+n,y-n) for n in range(-2,3)]
            game.player.x,game.player.y = x+2,y+2
        assert all(game.grid.is_traversable(*c) for c in cells)
        game.traps = cells
        game.trap_types = dict(zip(cells,KINDS,strict=True))
        camera.center_on(x,y)
        game.player.clock = game.started+3*(start+length*(i+.5)/4)
        for kind in KINDS:
            key,index = module.steel.trap_frame(kind,game.trap_time()%1)
            assert key.endswith("_"+state) and index==i
    name = "corridor_"+state if corridor else f"{state}_{i+1}"
    return Scene(name,seed=45 if corridor else 42,wave=2 if corridor else 1,setup=stage)


def boss_stage(game,camera,phase):
    boss = next(e for e in game.enemies if e.kind=="architect")
    game.enemies = [boss]
    game.effects.clear()
    game.traps.clear()
    boss.x,boss.y = game.generator.spawn
    boss.health = (boss.max_health,boss.max_health//2,boss.max_health//4)[phase-1]
    boss.sprite_direction = 0
    camera.center_on(boss.x,boss.y)
    game.player.x,game.player.y = boss.x+2.4,boss.y-1.6
    return boss


def chassis_scene(name,phase=1,elapsed=None):
    def stage(module, game, camera):
        boss = boss_stage(game,camera,phase)
        if elapsed is not None:
            boss.last_phase = phase-1
            game.update_enemies(.001)
            assert boss.last_phase==phase and len(game.enemies)==3
            game.update_effects(elapsed)
            if name in ("shock","deployment"):
                game.player.clock += elapsed
            boss.sprite_direction = 0
        if name=="rear":
            boss.sprite_direction = 2
    return Scene(name,wave=5,setup=stage)


ATTACKS = ("clamp","piston","overload")
STAGES = ("wind","active","recover")


def attack_scene(pattern,slot,i,rear=False):
    """Sample the midpoint of each exposure on the AI's locked action."""
    name = f"{ATTACKS[pattern-1]}_{STAGES[slot]}"
    def stage(module, game, camera):
        boss = boss_stage(game,camera,pattern)
        key = "boss/"+name
        times = module.steel.entries[key]["durations_ms"]
        boss.pattern = boss.last_phase = pattern
        boss.attack_phase = ("windup","attack","recover")[slot]
        boss.phase_time = (sum(times[:i])+times[i]/2)/sum(times)*module.ATTACK_PROFILES["architect"][slot]
        boss.attack_facing = (-.8,-.6) if rear else (3/10**.5,-1/10**.5)
        boss.sprite_direction = module.screen_facing(*boss.attack_facing)
        game.player.x,game.player.y = boss.x+3.1,boss.y-.8
    return Scene(f"{name}_{i+1}"+("_rear" if rear else ""),wave=5,setup=stage)


CARDS = ("Edge Reach Sweep Fang Crush Cull Refrain Heart Guard Phoenix Stride Lunge "
         "Reflex Afterimage Rhythm Tempo Mend Toll").split()


def shop_page(page):
    def setup(module, game, camera):
        game.state = "shop"
        game.shop_options = CARDS[3*page:3*page+3]
        if page:
            game.rewards.coins = 45
            game.player.health -= 35
    return Scene(f"shop_{page+1}",setup=setup)


def hud_boss(module, game, camera):
    boss = next(e for e in game.enemies if e.kind=="architect")
    boss.health = int(.58*boss.max_health)
    game.player.x,game.player.y = boss.x+2,boss.y+3
    camera.center_on(boss.x+1,boss.y+1)
    game.rewards.coins,game.score,game.streak = 124,13750,8
    game.boost = True
    game.player.armor = game.player.revive = 1
    game.player.combo_step = 1
    game.player.combo_timer = .15


def hud_low(module, game, camera):
    game.clean = False
    game.player.health = 7
    game.player.dash_cooldown = .6*module.DASH_COOLDOWN
    game.enemies[0].x,game.enemies[0].y = game.player.x+2,game.player.y-2
    game.enemies[0].health = max(1,game.enemies[0].max_health//3)
    game.player.swing = "Attack3"
    game.player.combo_step = 2


def hud_map(module, game, camera):
    game.explored.update((0,1))


def card_scene(name):
    def setup(module,game,camera):
        game.state = "shop"
        game.shop_options = ["Edge","Guard","Phoenix"]
        game.rewards.coins = 8 if name in ("locked","denied") else 45
        game.player.health -= 30
        if name=="sold":
            assert game.buy_shop_option(1)
        if name=="denied":
            game.denied = (4,960)  # 40ms into the live 250ms shake
    return Scene(name,setup=setup,cursor=(320,154) if name=="hover" else (0,0))


def fx_scene(name):
    def stage(module,game,camera):
        p = game.player
        if name=="mortar_impact":
            fx = module.Effect(p.x+1,p.y-1,module.DANGER,.72)
            fx.art_kind = "mortar_impact"
            fx.life = fx.max_life*.66
            game.effects.append(fx)
        elif name=="kill_burst":
            fx = module.Effect(p.x+1,p.y-1,module.DANGER,.5,.4,2.5)
            fx.art_kind = "shutdown_small"
            fx.life = .18
            game.effects.append(fx)
        elif name=="dash_wake":
            p.dash_trail = [(p.x-.5*i,p.y,.13-.035*i) for i in range(4)]
    return Scene(name,setup=stage)


def footfall(module,game,camera):
    module.steel.track_environment(game)
    for i in range(16):
        game.update(1/60,(1,0),False,(game.player.x+1,game.player.y),False)
        module.steel.track_environment(game)


def salvage(module,game,camera):
    p = game.player
    game.rewards.drop(p.x,p.y)
    game.update(1/60,(0,0),False,(p.x+1,p.y),False)
    p.clock += .1


def weld(module,game,camera):
    tower, = game.towers.values()
    tower.hp = 0
    camera.center_on(tower.x,tower.y)
    game.player.clock += (.085-game.player.clock-tower.x*.17-tower.y*.31)%1.6


TASKS = {
    "T18": Task((Scene("title",menu="title"),Scene("play",ticks=42),
                 Scene("boss",wave=5,setup=hud_boss),card_scene("hover")),
                ("ui/title_logo","player/service_unit_idle","boss/architect_idle","ui/card")),
    "T17": Task((Scene("dust",ticks=55),Scene("cinder",wave=6),Scene("droplet",wave=11),
                 Scene("footfall",ticks=50,setup=footfall),Scene("glint",ticks=45,setup=salvage),
                 Scene("weld",wave=2,setup=weld),support_scene("heal_cross",.11),
                 chassis_scene("shock",2,.34),chassis_scene("deployment",2,.22),trap_scene("active",.86,.14,1),
                 machine_scene("ranger","warning",.78,name="atmosphere_warning")),
                tuple("fx/"+k for k in ("electrical_arc","oil_dust","hot_sparks","steam",
                      "pickup_glint","repair_cross","ambient_motes","phase_shock","arrival"))),
    "T16": Task((machine_scene("brute","warning",.77,name="arc_warning"),
                 machine_scene("ranger","warning",.81,name="lane_warning"),
                 machine_scene("sentinel","warning",.84,name="circle_warning"),
                 machine_scene("ranger","strike",.05,name="sentry_lane"),
                 mortar_scene("fire",.07,"mortar_fire"),
                 machine_scene("architect","die",1.3,name="boss_death"),
                 *(fx_scene(name) for name in ("mortar_impact","kill_burst","dash_wake"))),
                tuple("fx/"+k for k in ("warning_patterns","sentry_beam","mortar_impact",
                                        "shutdown_small","shutdown_core","dash_wake"))),
    "T15": Task(tuple(Scene(name,menu=name,cursor=(250,170)) for name in ("title","pause","gameover","win","loading"))+(card_scene("sold"),Scene("cursor_ready"),Scene("cursor_busy",attack=True)),("ui/title_logo","ui/menu_plates","ui/reticle","ui/button")),
    "T14": Task(tuple(card_scene(name) for name in ("rarities","sold","locked","hover","denied"))+
                (Scene("controls",ticks=42),)+tuple(Scene(name,menu=name) for name in
                                                    ("title","pause","gameover","win")),
                ("ui/card","ui/rarity_trim","ui/commands","ui/input_caps")),
    "T13": Task((Scene("wave_1",ticks=42),Scene("boss_hud",wave=5,setup=hud_boss),
                 Scene("low_hp",attack=True,setup=hud_low),
                 Scene("overview",wave=10,setup=hud_map,overview=True)),
                tuple("ui/"+name for name in ("instrument_bezels","meter_strips","hud_symbols",
                                               "status_chips","map_pins"))),
    "T12": Task(tuple(shop_page(i) for i in range(6)),
                tuple("icons/"+name.lower() for name in CARDS+["Repair","Overclock"])),
    "T11": Task((Scene("archive",wave=1), Scene("furnace",wave=6), Scene("coolant",wave=11)),
                tuple("sky/"+k for k in ("archive_shaft","gantry","cables","furnace_well",
                                        "coolant_well","vignette"))),
    "T10": Task(tuple(attack_scene(p,s,i) for p in (1,2,3)
                      for s,n in enumerate((8,6 if p==3 else 5,5)) for i in range(n))+
                tuple(attack_scene(p,s,i,True) for p in (1,2) for s,i in ((0,7),(1,2))),
                tuple(f"boss/{name}_{stage}" for name in ATTACKS for stage in STAGES)),
    "T09": Task((machine_scene("architect","idle",.2),machine_scene("architect","walk",.25,3),
                 machine_scene("architect","hurt",0,1,"flash"),machine_scene("architect","hurt",.065),
                 machine_scene("architect","hurt",.125,2,"settle"),chassis_scene("rear",3),
                 *(chassis_scene(f"phase_{p}",p) for p in (1,2,3)),
                 *(chassis_scene(f"shift_{p}_{j}",p,t) for p in (2,3)
                   for j,t in enumerate((.03,.095,.16,.24,.33,.41,.49,.56))),
                 *(machine_scene("architect","die",t,0,f"shutdown_{j}") for j,t in enumerate(
                   (.05,.15,.25,.4,.52,.7,.8,1,1.2,1.36,1.55,1.8,2,2.25,2.55,3.2)))),
                tuple("boss/"+k for k in ("architect_idle","architect_move","architect_hurt",
                      "architect_death","core_plates","core_open_2","core_open_3")),base="6d00cf7"),
    "T08": Task(tuple(trap_scene(*phase,i) for phase in TRAP_PHASES for i in range(4))+
                tuple(trap_scene(*phase,2,True) for phase in TRAP_PHASES),
                tuple(f"traps/{name}_{phase}" for name in TRAP_SHEETS for phase,_,_ in TRAP_PHASES)),
    "T07": Task(named_states("ravager","relay",(.60,.20,.95))+
                named_states("courier","dispatch",(.38,.28,.45)) + (
        support_scene("heal_ready",-1),
        support_scene("heal_group",.17),
        support_scene("support_cover",0),
        *(support_scene("heal_"+str(i),t) for i,t in enumerate((.01,.06,.11,.16,.21),1)),
        *(support_scene("flee_"+str(i),t) for i,t in enumerate((21,24,28,32,37),1)),
        *(support_scene("depart_"+str(i),t) for i,t in enumerate((.03,.10,.18,.27,.36),1))),
        tuple("enemies/"+unit+"_"+clip for unit,extra in (("relay","heal"),("dispatch_unit","escape"))
              for clip in ("idle","move","windup","attack","hurt","death",extra))),
    "T06": Task(named_states("ram","plow",(.88,.43,1.1))+
                named_states("borer","drill",(1.25,.32,.88)) + (
        *(excavation(name,"ram",t) for name,t in zip(
            ("brake_1","brake_2","rush_lane","brake_4","brake_locked","rush_1","rush_2","rush_3","rush_4"),
            (4,12,24,32,49,55,62,69,76))),
        *(excavation("sink_"+str(i),"borer",t) for i,t in enumerate((5,16,28,40,52,68),1)),
        *(excavation("resurface_"+str(i),"borer",t) for i,t in enumerate((76,80,83,87,92),1))),
        tuple("enemies/"+unit+"_"+clip for unit in ("rail_plow","core_drill")
              for clip in ("idle","move","windup","attack","hurt","death"))),
    "T05": Task(named_states("drone","indexer",(.65,.27,.68))+named_states("phantom","skid",(.48,.16,.65)) + (
        machine_scene("drone","die",.56,name="indexer_wreck"),
        Scene("swarm",ticks=40,setup=swarm,prime=swarm_clocks),
        flight_scene("skid_dash","phantom",9),
        *(flight_scene("split_"+str(i),"drone",tick) for i,tick in enumerate((0,1,5,10,15,19)))),
        tuple("enemies/indexer_"+clip for clip in ("idle","move","windup","attack","hurt","death","split"))+
        tuple("enemies/phase_skid_"+clip for clip in ("idle","move","windup","attack","hurt","death"))),
    "T04": Task(machine_states("sentinel",.88,.32,1.15) +
                tuple(machine_scene("sentinel","idle",.24,i,name) for i,name in enumerate(
                    ("front_right","front_left","rear_right","rear_left"))) + (
                guard_contact("block",0,.015),guard_contact("block_left",1,.095),
                guard_contact("block_rear",3,.025),guard_contact("block_settle",2,.17),
                guard_contact("back_hit",2,.075,True),
                machine_scene("sentinel","warning",.78,name="circle")),
                tuple("enemies/gate_guard_"+clip for clip in ("idle","move","windup","attack","hurt","death","block"))),
    "T03": Task(machine_states("ranger",.85,.18,1.2) + (
        machine_scene("ranger","warning",.78,name="lane"),
        machine_scene("ranger","strike",.02,name="line_shot"),
        machine_scene("ranger","windup",.77,3,"rear_lock"),
        mortar_scene("idle"),mortar_scene("lock",.87),mortar_scene("fire"),
        mortar_scene("fire",.07,"recoil"),mortar_scene("hurt",.05),
        mortar_scene("break",.21),mortar_scene("ruin",.6)),
        tuple("enemies/optic_sentry_"+clip for clip in ("idle","move","windup","attack","hurt","death")) +
        tuple("enemies/mortar_column_"+clip for clip in ("idle","lock","fire","hurt","break","ruin"))),
    "T02": Task(machine_states("brute",.80,.20,.85) +
                (machine_scene("brute","warning",.72),machine_scene("brute","strike",.02),
                 machine_scene("brute","strike",.075,name="sweep"),
                 machine_scene("brute","attack",.055,3,"rear_attack")),
                tuple("enemies/stack_press_"+clip for clip in ("idle","move","windup","attack","hurt","death"))),
    "T01": Task(machine_states("stalker",.32,.12,.48) +
                (machine_scene("stalker","surround",.10),machine_scene("stalker","elite")),
                ("enemies/fork_scout_idle","enemies/fork_scout_windup")),
    # Existing clips exercise the review pipeline without adding any art.
    "T00": Task(REFERENCE + (Scene("coin", setup=coin), Scene("architect", wave=5, setup=architect)),
                ("player/service_unit_run", "enemies/fork_scout_windup",
                 "weapons/cut_1", "loot/salvage_coin"),
                base="e8d50ccc46abaebbefdac7961bcb247b62239053"),
}
