# Last Echo audit

The desktop and staged web builds enter through main.py. The async loop in last_echo_game.py still owns simulation, rendering, input and shop transitions. The last Hunter pass is in the working tree. Preserve it as the starting point. The legacy demos, old leaderboard and network code are independent.

Strong foundations include seeded map generation, validation, circle versus box movement, depth sorting, cooperative map preparation and separate visual randomness. The 17 test modules cover maps, projection, combat, animation assets, rewards and victory. The tools include headless capture, profiling and forced progression. Forced clears tell us little about survival.

The Hunter pack has 15 full sheets alongside older small sheets and an identical second directory. Knight and mage art still exist. Choose one explicit pack and one state table. Previously the first successful sprite loader won. Now vertical aim overrides combo selection, dash counts choose a different attack, and the renderer independently inserts aerial frames. Rendering also reads wall time. The apparent randomness comes from competing rules. The F1 arc has a curved edge while damage uses a flat end. Click polling loses short presses.

Keep simulation time authoritative, lock aim at attack start, express priorities explicitly and test repeated inputs. Reuse the existing enemy warning geometry, map validator and biome palettes. Keep save data out of git, update web staging with new modules and measure real frames separately from simulation speed. Historical logs describe older builds.
