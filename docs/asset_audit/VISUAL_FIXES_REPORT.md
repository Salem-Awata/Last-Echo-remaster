# Last Echo visual fixes

## Findings and decisions

1. [Player comparison](after/fixes/change1.png) · [Live before](after/fixes/live_before.png) · [Live after](after/fixes/live.png). The live camera followed the Hunter correctly. The old preview followed a crowded room while the Hunter stayed at spawn. Both preview scripts now place her in view. They assert that the body rectangle is on screen and that drawing changes pixels above the shadow. The Hunter draws last to stay readable even beside tall scenery. This favors visibility over strict depth at overlaps. At 2.5× her standing target height is 80 pixels.
2. [Warning and wood comparison](after/fixes/change2.png). Warm paint and sparks competed with danger cues. CUES in assets_config.py defines red damage with white borders, blue protection, green healing, brown wood and gold currency. Enemy areas, mortars and traps fill toward impact. Elite and combat accents use pale blue. The orange edge spot matched Hallokin at (1072,472) in the original preview. Its flame pixels now use the damage color. [Ranger detail](after/fixes/ranger.png).
3. [Floor comparison](after/fixes/change3.png). The earlier 32% mix left beige dominant. STONE now mixes steel blue at 72%, ember at 62% and violet at 72% while preserving luminance. Side faces darken independently, and the vignette falls off gently. [Same camera across all biomes](after/fixes/biomes.png).
4. [Cliff comparison](after/fixes/change4.png). Opaque navy pixels at RGB 24,25,35 fell to 0,0,4 after grading and subtraction. The new pass retains atlas variation, adds staggered joints and fades the lower rows along each face. I checked the perimeter and corner joins in the captures. The isometric camera exposes the two near faces most clearly.
5. [Enemy comparison](after/fixes/change5.png). Small bodies blended with detailed stone. Raised smaller role targets to 27–40 world pixels, kept the source pivots, enlarged contact shadows and added a one-pixel dark rim. Nearest-neighbor scaling preserves hard edges. Fractional zoom can produce uneven pixel widths. Enemy pixels covered by later draws receive a faint silhouette when foreground scenery intersects the body. Projecting weapons can extend outside the overlap check.

## Verification

[Steel Archive](after/fixes/cold.png) · [Ember Wilds](after/fixes/ash.png) · [Void Marsh](after/fixes/dusk.png) · [Grayscale](after/fixes/gray.png)

The three controlled scenes use the same seed-42 layout, camera, actors, tower, crate, barrel and attack timing for comparison. The first pair changes framing to demonstrate the preview fix. Subsequent pairs use the controlled fixture. The live images came from the Windows display surface immediately after a flip in the real game loop at wave 3. In grayscale the thin white warning boundaries and solid growing areas stand out from the crate braces and dark barrel hoops. This is a grayscale check only.

Run `python -m tools.visual_fixes 5` for current previews and `python -m tests.test_cues` for the palette listing. The test requires more than nine degrees between chromatic categories. White and neutral iron have no hue. The full suite passed 91 tests including 500 generated seeds.

The first crowded run averaged 50.51 FPS. Limiting pixel checks to possible scenery overlaps brought the Windows benchmark to **59.98 FPS** with all 17 enemies, 17.50 ms p95 and 24.11 ms worst. This measured 720 frames after 20 warm-up frames at 1280×800 and 2.5× zoom with display flips, HUD, AI, atmosphere and all three boss patterns. The benchmark restores health to sustain combat. Zoom changes and loading fall outside the sample.

## Playtest questions

- Does drawing the Hunter above nearby pillars make their collision boundary clear?
- Should dormant traps have a quieter outline before the warning starts?
- Does the red Ranger flame need a separate shape cue to distinguish it from danger?
- Is the translucent enemy silhouette bright enough against pale wall caps?

## Claude summary

Last Echo now keeps the Hunter in room previews and above foreground scenery. Damage warnings fill red inside white outlines, wood is brown and gold identifies currency. The biomes have distinct stone tints and textured cliff faces. Larger enemies have dark rims and a silhouette through cover. All 91 tests passed including 500 map seeds. The 17-enemy Windows benchmark averaged 59.98 FPS. Review the grayscale capture, Ranger visibility and pillar overlaps during playtesting.
