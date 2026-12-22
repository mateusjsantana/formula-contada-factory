# Cinetic-VOX Motion Kit (V6.0)

Reusable Remotion motion-design primitives adapted from `Leonxlnx/cinetic` (MIT license) for **Sob a Viseira** (`VoxEpisodeEngine.tsx`). Zero per-episode `.tsx` files, zero extra npm deps, zero `feGaussianBlur`/canvas loops (CPU headless Chrome friendly).

## Modules
- `motion.ts` — `ease` (`expoOut`, `expoIn`, `snap`, `glide`), `at`, `mix`, `logScale`, `settle` (critically damped, zero cheap bounce), `follow` (smooth mid-move re-aiming), `onTwos`, `fmtPtBr`.
- `camera.tsx` — 3D `<Camera>` (`preserve-3d`, `logScale` zoom), `<At>`, `camAt`, `drift` (continuous living camera motion; zero screen shake).
- `type.tsx` — `<RiseWords>` (overflow-clip baseline rise), `<BarReveal>` (BarStack sweep), `<Odometer>` (stepped PT-BR counter), `<Marker>`, `<Scramble>`, `<TextWindow>`.
- `grounds.tsx` — `<TelemetryGrid>` (dark 3D floor grid + GhostWord), `<CuttingMat>` (drifting tilted mat + blind bands), `<PaperGrid>`, `<ProgressRail>`.
- `fx.tsx` — `<PenMarks>` (hand-drawn SVG on twos: `loop`/`ring`/`arrow`/`underline`/`zigzag`), `<LightSweep>`, `<PhotoDevelop>` (monochrome-to-color + Ken Burns), `<SceneTransitionWrapper>` (`whip_left`, `whip_right`, `whip_up`, `iris_circle`, `shutter_wipe`, `zoom_punch`).
- `charts.tsx` — `<AnimatedBarRace>` (horizontal & diverging `+/-`), `<DonutSplit>`, `<ValuationCurve>`, `<StatTelemetryGrid>`.

## 10 Templates in `VoxEpisodeEngine`
1. `titlestack` — hook/title with optional `bg_image`, `odometer`, `ghost_word`, `pen_marks`.
2. `bar_compare` — animated horizontal or diverging `+/-` bar race (`bars`, `diverging`, `top_badge`).
3. `donut_split` — animated SVG ring chart (`segments`, `center_value`, `cards`).
4. `growth_curve` — animated area/line valuation curve (`curve_points`, `odometer`, `insights`).
5. `printcutaway` — drifting `CuttingMat` dossier + `PhotoDevelop` + `Marker` + `Odometer` + `PenMarks`.
6. `topimages` — multi-beat spotlight (`beat_times_sec` / `images[].at_sec`) + `follow` camera pan + high-contrast scrim.
7. `photo_sequence` — action montage with shutter cuts + optional `stats` telemetry HUD grid.
8. `card_financeiro` — 3D tilted card + `Odometer` + animated `sub_metrics` bars.
9. `timeline` — live drawing track rail + traveling dot + camera pan + active card lift.
10. `bigwords` — kinetic `BarReveal` or `cta_duel` split debate (`GÊNIO` vs `INJUSTO?`).

**Cache note:** `scripts/assemble_vox_episode.py` hashes only `props` + `frames`. Whenever editing files under `src/cinetic/` or `VoxEpisodeEngine.tsx`, delete the bundle/cache dir (`--cache-dir`) before re-rendering.
