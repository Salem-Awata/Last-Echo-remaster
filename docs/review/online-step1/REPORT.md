# Step 1 — visual fixes

- Player silhouettes show in cyan on covered pixels, enemies use pale steel. Actual wall and prop masks determine occlusion, and visible foreground actors retain their original pixels.
- Floor trap plates and effects draw before walls and actors. Removed the old wall-cut stencil. Trap generation already checks traversability and doors. Tested 30 seeds at waves 2, 5 and 11.
- Changed the former wall-stencil regression to assert correct wall coverage. The old test explicitly required preserving trap pixels over walls, which conflicted with the new requirement.
- Pytest OFF and Steel each returned 133 passed, 9 pre-existing failures and 114 passed subtests. The nine failures match tests/baseline_failures.txt and are reserved for step 2.
- Focused occlusion and trap tests passed (5 tests). Asset lint passed. Six legacy reference frames matched byte for byte.
- Reviewed seeded screenshots at zoom 1 and 2, with a player, enemy and trap positioned near a wall. Screenshots are diagnostic scenes.

[Wave 2, 1×](wave_2_zoom_1.png) · [Wave 2, 2×](wave_2_zoom_2.png)

[Wave 5, 1×](wave_5_zoom_1.png) · [Wave 5, 2×](wave_5_zoom_2.png)
