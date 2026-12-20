"""
LAST ECHO - Test suite (standard library unittest, no extra dependencies).

Run:  python -m unittest test_last_echo -v

Categories:
- MapGenerationTests : unit tests for the generator (determinism,
  connectivity, wave formula). Fast: only a few seeds.
- CombatTests        : integration tests for gameplay logic (shooting,
  enemy attacks, waves, game over, A* pathfinding).
- StabilityTest      : short randomized simulation checking invariants
  (no projectile or enemy inside a wall).
- ProjectionTests    : regression tests for the isometric projection and
  camera (added in Phase 1A).

Headless note: if pygame is not installed (CI/server), a mock module is
injected so the game LOGIC can be imported. No drawing happens in tests.
"""

import asyncio
import random
import sys
import unittest

try:
    import pygame  # noqa: F401
except ImportError:
    import unittest.mock
    sys.modules["pygame"] = unittest.mock.MagicMock()

import last_echo_game as lg
from camera import Camera, DEFAULT_ZOOM
from iso_projection import (
    HALF_HEIGHT, HALF_WIDTH, SCREEN_HEIGHT, SCREEN_WIDTH, TILE_HEIGHT,
    screen_to_map, world_to_screen,
)
from mapgen import (
    GeneratorConfig, MapGenerator, MapGrid, MapValidator, Room, astar_path,
    bfs_path, rooms_for_wave,
)
from grid_flags import (
    LARGE_LANE, OBSTACLE_FLAGS, CellFlags, can_move, flags_signature,
    large_region_components, obstacle_cells, reachable_cells, standable_cells,
    validate_clearance, validate_large_region,
)
from templates import TEMPLATES, template_for_wave


class MapGenerationTests(unittest.TestCase):
    def test_same_seed_same_layout(self):
        first = MapGenerator(GeneratorConfig())
        first.generate(42)
        second = MapGenerator(GeneratorConfig())
        second.generate(42)
        self.assertEqual(first.grid.cells, second.grid.cells)
        self.assertEqual(flags_signature(first.grid), flags_signature(second.grid))

    def test_maps_are_connected_and_valid(self):
        for seed in range(5):
            generator = MapGenerator(GeneratorConfig())
            generator.generate(seed)
            errors = MapValidator(
                generator.grid, generator.rooms, generator.spawn).validate()
            self.assertEqual(errors, [], f"seed {seed}: {errors}")

    def test_wave_room_formula(self):
        expected = {1: 1, 2: 2, 5: 3, 10: 5, 15: 7, 20: 10, 25: 12, 40: 15}
        for wave, want in expected.items():
            self.assertEqual(rooms_for_wave(wave), want)

    def test_wave_generates_expected_rooms(self):
        generator = MapGenerator(GeneratorConfig(room_count=rooms_for_wave(10)))
        generator.generate(3)
        self.assertEqual(len(generator.rooms), 5)


class CombatTests(unittest.TestCase):
    def test_shooting_damages_enemy(self):
        game = lg.Game(42)
        px, py = round(game.player.x), round(game.player.y)
        target = None
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            cells = [(px + dx * i, py + dy * i) for i in range(1, 4)]
            if all(game.grid.is_walkable(*c) for c in cells):
                target = cells[-1]
                break
        self.assertIsNotNone(target, "no firing line in start room")
        game.enemies = [lg.Enemy(target[0], target[1], 1)]
        enemy = game.enemies[0]
        for _ in range(120):
            game.update(1 / 60, (0, 0), True, target)
        self.assertTrue(enemy.health < enemy.max_health
                        or enemy not in game.enemies)

    def test_enemy_attacks_player(self):
        game = lg.Game(42)
        px, py = round(game.player.x), round(game.player.y)
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            if game.grid.is_walkable(px + dx, py + dy):
                game.enemies = [lg.Enemy(px + dx, py + dy, 1)]
                break
        for _ in range(180):
            game.update(1 / 60, (0, 0), False, (px, py))
        self.assertLess(game.player.health, 100)

    def test_wave_progression(self):
        game = lg.Game(42)
        game.enemies = []
        for _ in range(240):
            game.update(1 / 60, (0, 0), False, (0, 0))
        self.assertEqual(game.wave, 2)
        self.assertTrue(game.enemies)

    def test_player_death_game_over(self):
        game = lg.Game(42)
        game.player.health = 5
        px, py = round(game.player.x), round(game.player.y)
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            if game.grid.is_walkable(px + dx, py + dy):
                game.enemies = [lg.Enemy(px + dx, py + dy, 1)]
                break
        for _ in range(180):
            game.update(1 / 60, (0, 0), False, (px, py))
        self.assertEqual(game.state, "gameover")

    def test_astar_matches_bfs_shortest_path(self):
        generator = MapGenerator(GeneratorConfig(room_count=8))
        generator.generate(7)
        start = generator.spawn
        boss = next(r for r in generator.rooms if r.room_type == "boss")
        astar = astar_path(generator.grid, start, boss.center)
        bfs = bfs_path(generator.grid, start, boss.center)
        self.assertIsNotNone(astar)
        self.assertEqual(len(astar), len(bfs))


class TemplateTests(unittest.TestCase):
    """Legacy map templates: fractions, flags, stamping and validation."""

    def test_fractions_match_legacy_conversion(self):
        wall = TEMPLATES["foundry"]["obstacles"][0]
        self.assertEqual(wall["kind"], "wall")
        self.assertAlmostEqual(wall["fx"], (380 - 50) / 860, places=5)
        self.assertAlmostEqual(wall["fy"], (250 - 112) / 492, places=5)
        self.assertAlmostEqual(wall["fw"], 26 / 860, places=5)
        self.assertAlmostEqual(wall["fh"], 110 / 492, places=5)
        # Legacy pillar (250,310,r28) is center+radius -> bounding square.
        pillar = next(o for o in TEMPLATES["foundry"]["obstacles"]
                      if o["kind"] == "pillar")
        self.assertAlmostEqual(pillar["fx"], (250 - 28 - 50) / 860, places=5)
        self.assertAlmostEqual(pillar["fy"], (310 - 28 - 112) / 492, places=5)
        self.assertAlmostEqual(pillar["fw"], 56 / 860, places=5)
        self.assertAlmostEqual(pillar["fh"], 56 / 492, places=5)

    def test_kind_flags(self):
        used = {o["kind"] for t in TEMPLATES.values() for o in t["obstacles"]}
        self.assertEqual(used, set(OBSTACLE_FLAGS))
        cover = OBSTACLE_FLAGS["cover"]
        self.assertTrue(cover["blocks_move"] and cover["blocks_shots"])
        self.assertFalse(cover["blocks_sight"])  # low cover does not block sight
        self.assertFalse(OBSTACLE_FLAGS["hazard"]["blocks_move"])  # walkable
        self.assertTrue(OBSTACLE_FLAGS["destructible_crate"]["destructible"])
        self.assertEqual(OBSTACLE_FLAGS["destructible_crate"]["hp"], 30.0)
        self.assertEqual(OBSTACLE_FLAGS["destructible_barrel"]["hp"], 12.0)
        self.assertTrue(OBSTACLE_FLAGS["destructible_barrel"]["explosive"])

    def test_template_for_wave(self):
        self.assertEqual(template_for_wave(1, "arena"), "foundry")
        self.assertEqual(template_for_wave(5, "boss"), "foundry")
        self.assertEqual(template_for_wave(7, "arena"), "reactor")
        self.assertEqual(template_for_wave(13, "arena"), "depot")
        self.assertEqual(template_for_wave(17, "boss"), "killbox")
        self.assertEqual(template_for_wave(10, "boss"), "boss")
        self.assertEqual(template_for_wave(20, "boss"), "boss")
        self.assertIsNone(template_for_wave(10, "arena"))  # boss wave: arena empty
        self.assertIsNone(template_for_wave(3, "treasure"))
        self.assertIsNone(template_for_wave(3, "start"))

    def test_generated_maps_pass_clearance_and_keepouts_clear(self):
        for wave in (3, 7, 13, 17, 10):
            for seed in range(3):
                gen = MapGenerator(GeneratorConfig(
                    room_count=rooms_for_wave(wave), wave=wave))
                gen.generate(seed)
                self.assertEqual(validate_clearance(gen.grid, gen.spawn), [],
                                 f"wave {wave} seed {seed}")
                for room in gen.rooms:
                    if room.room_type not in ("arena", "boss"):
                        continue
                    for (x, y) in gen._keepout_cells(room):
                        flag = gen.grid.flag_at(x, y)
                        self.assertFalse(flag is not None and flag.blocks_move,
                                         f"keepout blocked at {(x, y)} "
                                         f"wave {wave} seed {seed}")
                for (_rid, _key, _ori, placed) in gen.stamped:
                    self.assertLessEqual(placed, 18)  # MAX_OBSTACLES

    def test_each_template_stamps_in_sample_seeds(self):
        template_waves = {"foundry": 3, "reactor": 7, "depot": 13,
                          "killbox": 17, "boss": 10}
        seen = set()
        for key, wave in template_waves.items():
            for seed in range(5):
                gen = MapGenerator(GeneratorConfig(
                    room_count=rooms_for_wave(wave), wave=wave))
                gen.generate(seed)
                for (_rid, stamped_key, _ori, _placed) in gen.stamped:
                    if stamped_key == key:
                        seen.add(key)
        self.assertEqual(seen, set(template_waves))

    def test_corridor_width_supports_large_lane(self):
        # Default corridor width is 2 cells: every corridor step must allow
        # the large (brute/boss) lane class, including at turns.
        for seed in range(3):
            gen = MapGenerator(GeneratorConfig(stamp_templates=False,
                                               corridor_width=2))
            gen.generate(seed)
            for path in gen.corridors:
                for a, b in zip(path, path[1:]):
                    self.assertTrue(can_move(gen.grid, a, b, LARGE_LANE),
                                    f"corridor step {a}->{b} too narrow "
                                    f"seed {seed}")

    def test_same_seed_same_flags(self):
        first = MapGenerator(GeneratorConfig(wave=7))
        first.generate(42)
        second = MapGenerator(GeneratorConfig(wave=7))
        second.generate(42)
        self.assertEqual(first.grid.cells, second.grid.cells)
        self.assertEqual(flags_signature(first.grid), flags_signature(second.grid))


    def test_native_room_minimum_and_iterable_generation(self):
        for wave in (3, 7, 13, 17, 10):
            gen = MapGenerator(GeneratorConfig(
                room_count=rooms_for_wave(wave), wave=wave))
            gen.generate(42)
            for room in gen.rooms:
                if room.room_type in ("arena", "boss"):
                    self.assertGreaterEqual(room.w, 18)
                    self.assertGreaterEqual(room.h, 10)

        synchronous = MapGenerator(GeneratorConfig(
            room_count=rooms_for_wave(17), wave=17))
        synchronous.generate(42)
        stepped = MapGenerator(GeneratorConfig(
            room_count=rooms_for_wave(17), wave=17))
        list(stepped.iter_generation(42))
        self.assertEqual(synchronous.grid.cells, stepped.grid.cells)
        self.assertEqual(flags_signature(synchronous.grid),
                         flags_signature(stepped.grid))

    def test_next_wave_adoption_preserves_progress(self):
        game = lg.Game(42, wave=1)
        prepared = MapGenerator(GeneratorConfig(
            room_count=rooms_for_wave(2), wave=2))
        prepared.generate(lg.next_wave_seed(42, 2))
        game.player.health = 73
        game.score = 500
        game.enemies = []
        game.wave_break = 0.01
        game.next_wave_pending = True
        game.next_wave_generator = prepared
        game.check_wave(0.1)
        self.assertEqual(game.wave, 2)
        self.assertEqual(game.player.health, 73)
        self.assertEqual(game.score, 500)
        self.assertIs(game.grid, prepared.grid)
        self.assertEqual((game.player.x, game.player.y), prepared.spawn)
        self.assertTrue(game.enemies)


    def test_large_region_is_one_and_contains_required_cells(self):
        for wave in (1, 3, 7, 10, 13, 17):
            for seed in range(3):
                gen = MapGenerator(GeneratorConfig(
                    room_count=rooms_for_wave(wave), wave=wave))
                gen.generate(seed)
                components = large_region_components(gen.grid)
                self.assertEqual(len(components), 1,
                                 f"wave {wave} seed {seed}")
                required = gen.required_large_cells()
                self.assertTrue(required <= components[0],
                                f"wave {wave} seed {seed}: missing "
                                f"{sorted(required - components[0])[:5]}")
                self.assertIn(gen.spawn, components[0])
                self.assertTrue(gen.spawn_gates <= components[0])
                self.assertEqual(gen._spawn_gate_errors(), [])
                self.assertEqual(validate_large_region(
                    gen.grid, gen.spawn, required), [])

    def test_large_region_rejects_disconnected_island(self):
        grid = MapGrid(9, 5, fill=0)
        for y in range(1, 4):
            for x in (1, 2, 3, 5, 6, 7):
                grid.set(x, y, 2)  # ROOM
        errors = validate_large_region(grid, (2, 2), {(6, 2)})
        self.assertTrue(any("disconnected" in error for error in errors),
                        errors)

    def test_defining_obstacles_are_not_dropped_from_accepted_stamps(self):
        for wave in (3, 7, 13, 17, 10):
            for seed in range(3):
                gen = MapGenerator(GeneratorConfig(
                    room_count=rooms_for_wave(wave), wave=wave))
                gen.generate(seed)
                accepted = set(gen.accepted_stamps)
                for item in gen.drop_log:
                    if not item["defining"]:
                        continue
                    identity = (item["room"], item["template"],
                                item["orientation"], item["keepout_mode"])
                    self.assertNotIn(identity, accepted,
                                     f"accepted gutted template: {item}")

    def test_drop_log_contains_specific_reasons(self):
        # Exercise the legacy small-room path deliberately: native sizing
        # now prevents these validation failures in normal wave-7 maps.
        gen = MapGenerator(GeneratorConfig(
            room_count=rooms_for_wave(7), wave=7, grow_combat_rooms=False))
        gen.generate(0)
        self.assertTrue(gen.drop_log)
        self.assertTrue(all(item["reason"] for item in gen.drop_log))
        self.assertTrue(any(item["reason"] == "validation_failed"
                            for item in gen.drop_log))
        self.assertTrue(any(item["reason"] == "keepout"
                            for item in gen.drop_log))

    def test_thin_obstacles_occupy_at_least_one_cell_and_cache_invalidates(self):
        grid = MapGrid(20, 12, fill=2)
        room = Room(0, 0, 0, 20, 12)
        thin = {"kind": "cover", "fx": 0.5, "fy": 0.5,
                "fw": 0.001, "fh": 0.001}
        self.assertEqual(len(obstacle_cells(grid, room, thin)), 1)
        before = standable_cells(grid, LARGE_LANE)
        self.assertIn((10, 6), before)
        grid.set_flag(10, 6, CellFlags(
            kind="wall", blocks_move=True, blocks_shots=True, blocks_sight=True))
        after = standable_cells(grid, LARGE_LANE)
        self.assertNotIn((10, 6), after)

    def test_template_override_and_dev_cycle(self):
        game = lg.Game(42, wave=7, template_override="depot")
        self.assertTrue(game.generator.stamped)
        self.assertEqual({key for _rid, key, _orientation, _placed
                          in game.generator.stamped}, {"depot"})
        self.assertEqual(lg.parse_args(["--seed", "123", "--wave", "7"]),
                         (123, 7))
        self.assertEqual(lg.parse_template_override(
            ["--template", "reactor"]), "reactor")
        self.assertIsNone(lg.parse_template_override(["--template", "bad"]))
        keys = [lg.next_template_preset(None)[0]]
        for _ in range(4):
            keys.append(lg.next_template_preset(keys[-1])[0])
        self.assertEqual(keys, ["foundry", "reactor", "depot", "killbox", "boss"])
        self.assertEqual(lg.next_template_preset("boss")[0], "foundry")


class ProjectionTests(unittest.TestCase):
    """Regression tests for Phase 1A: projection must stay identical."""

    def test_world_to_screen_known_values(self):
        cam = Camera(0, 0, zoom=1.0)
        # World (0,0) with camera at origin -> center of the screen.
        self.assertEqual(world_to_screen(0, 0, cam),
                         (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2))
        # One tile east: +24 px x, +12 px y at zoom 1 (2:1 diamond).
        self.assertEqual(world_to_screen(1, 0, cam),
                         (SCREEN_WIDTH / 2 + 24, SCREEN_HEIGHT / 2 + 12))

    def test_screen_to_map_roundtrip(self):
        # world -> screen -> world must give the original position back,
        # at every zoom level and camera position (mouse aiming depends on it).
        for zoom in [0.5, 1.0, 2.6, 4.0]:
            cam = Camera(123.0, -45.0, zoom=zoom)
            for column, row in [(0, 0), (3, 7), (10.5, 2.25)]:
                sx, sy = world_to_screen(column, row, cam)
                c2, r2 = screen_to_map(sx, sy, cam)
                self.assertAlmostEqual(column, c2, places=6)
                self.assertAlmostEqual(row, r2, places=6)

    def test_camera_zoom_clamped(self):
        cam = Camera()
        cam.set_zoom(100)
        self.assertEqual(cam.zoom, 5.0)
        cam.set_zoom(0.001)
        self.assertEqual(cam.zoom, 0.15)

    def test_camera_follow_snaps_with_large_dt(self):
        cam = Camera(0, 0)
        cam.follow(10, 10, 1.0)  # dt=1s -> factor 1 -> exact target
        self.assertAlmostEqual(cam.x, 0.0)  # (10-10) * half_width = 0
        self.assertGreater(cam.y, 0.0)

    def test_camera_follow_gradual(self):
        # Small dt -> lerp moves only part of the distance (smooth follow).
        cam = Camera(0, 0)
        target_x = 10 * cam.zoomed_half_width
        cam.follow(10, 0, 0.01)
        self.assertGreater(cam.x, 0.0)
        self.assertLess(cam.x, target_x)

    def test_camera_methods_roundtrip(self):
        # Same roundtrip but through the Camera class interface.
        for zoom in [0.5, 2.6, 4.0]:
            cam = Camera(50.0, -20.0, zoom=zoom)
            for column, row in [(2, 5), (7.5, 1.25)]:
                sx, sy = cam.world_to_screen(column, row)
                c2, r2 = cam.screen_to_map(sx, sy)
                self.assertAlmostEqual(column, c2, places=6)
                self.assertAlmostEqual(row, r2, places=6)

    def test_overview_zooms_out_and_restores(self):
        cam = Camera()
        cam.enter_overview(96, 72)
        self.assertLess(cam.zoom, DEFAULT_ZOOM)
        cam.exit_overview(3, 4)
        self.assertEqual(cam.zoom, DEFAULT_ZOOM)


    def test_overview_content_is_centered_not_full_empty_grid(self):
        # Content in one corner must be centered even though the logical
        # grid is much larger. This guards the pre-1A framing bug as well.
        cells = [(2, 3), (3, 3), (2, 4), (3, 4)]
        cam = Camera()
        cam.enter_overview(96, 72, cells)
        points = []
        for column, row in cells:
            sx, sy = cam.world_to_screen(column, row)
            hw = HALF_WIDTH * cam.zoom
            hh = HALF_HEIGHT * cam.zoom
            th = TILE_HEIGHT * cam.zoom
            points.extend([
                (sx, sy), (sx + hw, sy + hh), (sx, sy + th),
                (sx - hw, sy + hh), (sx, sy - cam.wall_height),
            ])
        xs = [point[0] for point in points]
        ys = [point[1] for point in points]
        self.assertAlmostEqual((min(xs) + max(xs)) / 2,
                               SCREEN_WIDTH / 2, delta=1.0)
        self.assertAlmostEqual((min(ys) + max(ys)) / 2,
                               SCREEN_HEIGHT / 2, delta=1.0)
        self.assertGreaterEqual(min(xs), 0)
        self.assertLessEqual(max(xs), SCREEN_WIDTH)
        self.assertGreaterEqual(min(ys), 0)
        self.assertLessEqual(max(ys), SCREEN_HEIGHT)


class MainLoopTest(unittest.TestCase):
    """Phase 1B: desktop main() must still work with CLI options."""

    def test_main_runs_with_cli_args(self):
        # Desktop smoke test with a mocked pygame: main() must create the
        # display, parse "--wave 5 12345", run frames and exit on QUIT.
        import importlib
        from unittest.mock import MagicMock
        saved_argv = sys.argv
        saved_pygame = sys.modules["pygame"]
        fake = MagicMock()
        quit_event = MagicMock()
        quit_event.type = fake.QUIT
        fake.event.get.side_effect = [[], [], [quit_event]]  # 3 frames then QUIT
        fake.mouse.get_pos.return_value = (640, 400)
        fake.mouse.get_pressed.return_value = (False, False, False)
        fake.time.Clock.return_value.tick.return_value = 16
        sys.modules["pygame"] = fake
        sys.argv = ["last_echo_game.py", "--wave", "5", "12345"]
        try:
            module = importlib.reload(lg)
            self.assertTrue(asyncio.iscoroutinefunction(module.main))
            asyncio.run(module.main())  # runs frames then exits on QUIT
            fake.display.set_mode.assert_called_once()
            fake.display.set_caption.assert_called_once_with(
                "Last Echo - Wave 5 (seed: 12345)")
            self.assertIsNotNone(module.screen)
        finally:
            sys.modules["pygame"] = saved_pygame
            sys.argv = saved_argv
            importlib.reload(lg)


    def test_dev_hotkeys_reload_and_cycle_templates(self):
        import importlib
        from unittest.mock import MagicMock
        saved_argv = sys.argv
        saved_pygame = sys.modules["pygame"]
        fake = MagicMock()

        def key_event(key):
            event = MagicMock()
            event.type = fake.KEYDOWN
            event.key = key
            return event

        quit_event = MagicMock()
        quit_event.type = fake.QUIT
        fake.event.get.side_effect = [
            [key_event(fake.K_F9)], [key_event(fake.K_t)], [quit_event]]
        fake.mouse.get_pos.return_value = (640, 400)
        fake.mouse.get_pressed.return_value = (False, False, False)
        fake.time.Clock.return_value.tick.return_value = 16
        sys.modules["pygame"] = fake
        sys.argv = ["last_echo_game.py", "--seed", "123", "--wave", "3"]
        try:
            module = importlib.reload(lg)
            asyncio.run(module.main())
            captions = [call.args[0]
                        for call in fake.display.set_caption.call_args_list]
            self.assertTrue(any("template=foundry" in caption
                                for caption in captions), captions)
        finally:
            sys.modules["pygame"] = saved_pygame
            sys.argv = saved_argv
            importlib.reload(lg)


class NoSideEffectsTest(unittest.TestCase):
    """Phase 1B: importing last_echo_game must have no side effects."""

    def test_import_has_no_side_effects(self):
        # Reload the module with a fresh pygame mock and verify that
        # pygame.init() and display.set_mode() were NOT called at import
        # time, and that no screen/background surfaces exist yet.
        import importlib
        from unittest.mock import MagicMock
        saved_pygame = sys.modules["pygame"]
        fake_pygame = MagicMock()
        sys.modules["pygame"] = fake_pygame
        try:
            fresh = importlib.reload(lg)
            fake_pygame.init.assert_not_called()
            fake_pygame.display.set_mode.assert_not_called()
            self.assertIsNone(fresh.screen)
            self.assertIsNone(fresh.background)
        finally:
            sys.modules["pygame"] = saved_pygame
            importlib.reload(lg)  # restore module globals to import state


class PlayerSpriteTests(unittest.TestCase):
    def test_draw_player_blits_hunter_at_foot_position(self):
        from unittest.mock import MagicMock
        old_screen = lg.screen
        old_get_sprite = lg.get_player_sprite
        old_pygame = lg.pygame
        try:
            lg.screen = MagicMock()
            lg.pygame = MagicMock()
            sprite = MagicMock()
            lg.get_player_sprite = lambda player, zoom: (sprite, 64, 96)
            player = lg.Player(1, 1)
            cam = Camera(zoom=2.6)
            lg.draw_player(player, cam)
            sx, sy = cam.world_to_screen(player.x, player.y)
            expected = (
                round(sx) - 32,
                round(sy + cam.zoomed_half_height) - 96,
            )
            lg.screen.blit.assert_called_once_with(sprite, expected)
        finally:
            lg.screen = old_screen
            lg.get_player_sprite = old_get_sprite
            lg.pygame = old_pygame

    def test_sprite_state_and_death_frame(self):
        player = lg.Player(1, 1)
        player.moving = True
        self.assertEqual(lg.player_sprite_state(player), "walk")
        player.health = 0
        player.death_time = 100
        self.assertEqual(lg.player_sprite_state(player), "death")
        self.assertEqual(
            lg.player_sprite_frame_index(player, "death"), 9)

    def test_sprite_scale_preserves_visible_hunter_height(self):
        from unittest.mock import MagicMock
        old_frames = lg.player_sprite_frames
        old_cache = lg.player_sprite_cache
        old_pygame = lg.pygame
        try:
            frame = MagicMock()
            lg.player_sprite_frames = {"idle": [frame]}
            lg.player_sprite_cache = {}
            lg.pygame = MagicMock()
            player = lg.Player(1, 1)
            zoom = 2.6
            lg.get_player_sprite(player, zoom)
            scale = (
                lg.PLAYER_SPRITE_HEIGHT_TILES * lg.TILE_HEIGHT * zoom
                / lg.PLAYER_SPRITE_SOURCE_HEIGHT
            )
            expected_size = (
                round(lg.PLAYER_SPRITE_CELL_SIZE * scale),
                round(lg.PLAYER_SPRITE_CELL_SIZE * scale),
            )
            lg.pygame.transform.scale.assert_called_once_with(
                frame, expected_size)
        finally:
            lg.player_sprite_frames = old_frames
            lg.player_sprite_cache = old_cache
            lg.pygame = old_pygame

    def test_load_player_sprite_extracts_all_animation_frames(self):
        from unittest.mock import MagicMock
        old_sheet = lg.player_sprite_sheet
        old_frames = lg.player_sprite_frames
        old_cache = lg.player_sprite_cache
        old_pygame = lg.pygame
        try:
            sheet = MagicMock()
            lg.pygame = MagicMock()
            lg.pygame.image.load.return_value.convert_alpha.return_value = sheet
            lg.load_player_sprite()
            self.assertEqual(
                {state: len(frames)
                 for state, frames in lg.player_sprite_frames.items()},
                {"idle": 12, "walk": 8, "death": 10},
            )
            lg.pygame.image.load.assert_called_once_with(lg.PLAYER_SPRITE_PATH)
        finally:
            lg.player_sprite_sheet = old_sheet
            lg.player_sprite_frames = old_frames
            lg.player_sprite_cache = old_cache
            lg.pygame = old_pygame


class RenderSmokeTest(unittest.TestCase):
    """Gameplay + render smoke test, saved as a real test.

    Runs the game logic for a few frames and executes every draw
    function with a Camera. With real pygame it uses a dummy video
    driver so no window appears; with pygame mocked (headless) it only
    checks that the calls do not crash. It does NOT check pixels.
    """

    def test_gameplay_and_render_smoke(self):
        import os
        if hasattr(lg, "init_display"):
            # Phase 1B+: display is created by init_display(), not import.
            old_driver = os.environ.get("SDL_VIDEODRIVER")
            os.environ["SDL_VIDEODRIVER"] = "dummy"  # no visible window
            lg.init_display()
        else:
            old_driver = None
        try:
            game = lg.Game(42)
            render_map = lg.RenderMap(game.generator)
            cam = Camera()
            cam.center_on(game.player.x, game.player.y)
            for i in range(30):
                move = (1.0 if i % 2 else 0.0, 0.0)
                game.update(1 / 60, move, True,
                            (game.player.x + 1, game.player.y))
                cam.follow(game.player.x, game.player.y, 1 / 60)
            for (wx, wy, cell, room, is_door, kind) in render_map.floors[:20]:
                sx = wx * cam.zoom - cam.x + SCREEN_WIDTH * 0.5
                sy = wy * cam.zoom - cam.y + SCREEN_HEIGHT * 0.5
                lg.draw_floor(sx, sy, render_map.floor_color(cell, room, False),
                              is_door, 0, cam)
            for (wx, wy, depth) in render_map.walls[:10]:
                lg.draw_wall(wx * cam.zoom - cam.x + SCREEN_WIDTH * 0.5,
                             wy * cam.zoom - cam.y + SCREEN_HEIGHT * 0.5, cam)
            for (wx, wy, depth, kind) in render_map.blocks[:5]:
                lg.draw_block(wx * cam.zoom - cam.x + SCREEN_WIDTH * 0.5,
                              wy * cam.zoom - cam.y + SCREEN_HEIGHT * 0.5, cam,
                              lg.DEBUG_BLOCK_COLORS[kind],
                              lg.DEBUG_BLOCK_HEIGHT[kind])
            lg.draw_player(game.player, cam)
            for enemy in game.enemies[:2]:
                lg.draw_enemy(enemy, cam)
            for proj in game.projectiles[:2]:
                lg.draw_projectile(proj, cam)
            for effect in game.effects[:2]:
                lg.draw_effect(effect, cam)
            lg.draw_hud(game)
            cam.enter_overview(game.grid.width, game.grid.height)
            cam.exit_overview(game.player.x, game.player.y)
        finally:
            if old_driver is None:
                os.environ.pop("SDL_VIDEODRIVER", None)
            else:
                os.environ["SDL_VIDEODRIVER"] = old_driver


class StabilityTest(unittest.TestCase):
    def test_no_entity_inside_walls(self):
        rng = random.Random(7)
        game = lg.Game(1)
        for _ in range(600):
            if game.state == "gameover":
                break
            move = (rng.choice([-1.0, 0.0, 1.0]), rng.choice([-1.0, 0.0, 1.0]))
            aim = (game.player.x + rng.uniform(-5, 5),
                   game.player.y + rng.uniform(-5, 5))
            game.update(1 / 60, move, rng.random() < 0.7, aim)
            for proj in game.projectiles:
                self.assertTrue(game.grid.is_walkable(round(proj.x), round(proj.y)))
            for enemy in game.enemies:
                self.assertTrue(
                    game.grid.is_walkable(round(enemy.x), round(enemy.y)))


if __name__ == "__main__":
    unittest.main()
