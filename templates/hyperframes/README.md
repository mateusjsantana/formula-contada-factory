# Fórmula Contada — HyperFrames Editorial Blocks

Reusable Canvas-2D HyperFrames (`hyperframes@0.10.7`) motion graphics blocks built strictly to `brand/style-guide.json`:
- **Palette**: `#0B0D10` (carbon), `#E10600` (F1 red), `#F4F5F7` (primary white), `#D4AF37` (financial gold), `#14181F` (elevated surface), `#A8B0BC` (muted text), `#262C36` (subtle border)
- **Safe Zone (16:9 1080p)**: `96..1824`, `54..1026`, all text `>= 32px`
- **Determinism**: Pure Canvas 2D via `window.__timelines[id]` + `hf-seek`, seeded `mulberry32`, zero `requestAnimationFrame` / `Date.now()` / `Math.random()`.

## Blocks
1. `mapa/` — Circuit / Motorsport Valley route map with progressive F1-red track, racing progress dot, waypoint pins, and telemetry sidebar.
2. `card_financeiro/` — Animated gold financial counter, delta/verdict badge, and animated comparison breakdown bars.
3. `timeline/` — Progressive chronological track with active milestone nodes, dates, and detail card.
4. `foto_paralaxe/` — Editorial photo Ken Burns / parallax frame supporting local `photo_path` (or `image_path`) with procedural F1 wind-tunnel fallback.
5. `manchete/` — Investigative document / headline card with animated gold highlight sweep, metadata, and verification stamp.
6. `capitulo/` — Bold chapter act divider with giant chapter numeral, animated red accent bar, kinetic title, subtitle, and chapter progress track.

## Usage
```bash
# Lint & check all 6 blocks
npm run lint:all
npm run check:all

# Render any block with custom props & duration
node render_block.mjs \
  --block card_financeiro \
  --props '{"title":"RESCISÃO DE CHRISTIAN HORNER","target_value":76.03}' \
  --duration 12 \
  --fps 30 \
  --quality looks \
  --out /tmp/out_card.mp4
```
