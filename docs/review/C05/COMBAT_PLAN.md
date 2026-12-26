# Combat test environment and system costs

Proposal for the next sprint. Nothing here is built into the game.

## 1. Test environment

`tools/combat_bench.py` is a small working start, using today's weapons and rules. Each fight is one line in a list.

| Fight | Question | Now | Next step |
|---|---|---|---|
| Ring, 8 enemies | Which weapon frees a surrounded player? | Works | Enemies close in |
| Column, 6 enemies | Does piercing pay off? | Works | Column walks toward the player |
| Armored corridor, 1 shield + 4 | Can you get past a shield? | Works, the shield opens on a fixed clock | Use the shield carrier's own attack |
| Single priority target | Which weapon wins a duel? | Works | Specialist with a real warned attack |

Next steps, in this order: moving enemies, damage taken, then a person playing the same four fights in the lab with the weapon name hidden. Only the last one can tell whether a weapon is fun.

## 2. Measuring kill chains

- **Log per kill:** time, weapon, enemy type, position, cause (direct hit, pierce, chain, explosion) and the swing or cast that started it.
- **Chain:** kills at most 1 second apart. Report the longest chain, kills per press and time to the first chain of 5.
- **Limit:** give every press a number and pass it to everything it triggers. An effect may trigger others once, so endless loops show up as a count above 1.
- **Density:** repeat with 30, 60 and 100 enemies and record frame time beside the chain.
- The bench already reports the longest chain and hits per swing.

## 3. Costs, separately

Sizes are my estimates. Check times are measured on this Linux machine with a simplified hit check, without drawing: median milliseconds per frame. A frame at 60 FPS has 16.7 ms. Python in the browser is slower, how much is NOT VERIFIED.

| System | New code (estimate) | Main work | 30 enemies | 60 | 100 |
|---|---|---|---:|---:|---:|
| Projectiles, 60 in the air | 250 lines, 150 of tests | Pool, walls, pierce, knockback, limits | 0.3 ms | 0.6 ms | 0.9 ms |
| Projectiles, 200 in the air | the same | Needs a grid lookup above 60 enemies | 1.0 ms | 1.9 ms | 3.0 ms |
| Beam, one | 150 lines, 100 of tests | Damage ticks, stopping at walls, drawing at any length | under 0.1 ms | under 0.1 ms | under 0.1 ms |
| Spells: anchors, chain of 8 | 350 lines, 200 of tests | Energy, placing, links, trigger limits, save data | 0.1 ms | 0.1 ms | 0.1 ms |

- **Projectiles** cost the most time per frame and come first, because the shotgun needs them.
- **Beam** is cheapest to run. The lane test of the lance already does most of it. Its art is the hard part, because a sprite per direction would show the same gaps as today's effects.
- **Spells** cost the most code and design, mainly the rules against endless chains.
- Drawing 100 enemies plus effects is probably the larger cost. It needs its own test in a real window on Windows.
- **Order I recommend:** projectiles with the shotgun, then the Storm Coil, then the beam.
