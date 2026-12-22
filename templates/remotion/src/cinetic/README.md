# Cinetic-VOX Motion Kit (V6.0 — Padrão Oficial EP09+)

Reusable Remotion motion-design primitives adapted from `Leonxlnx/cinetic` (MIT license) for **Sob a Viseira** (`VoxEpisodeEngine.tsx`). Zero per-episode `.tsx` files, zero extra npm deps, zero `feGaussianBlur`/canvas loops (CPU headless Chrome friendly).

**Episódio-referência aprovado:** `videos/V011_EP08_Mercedes_Antonelli_Wolff_9B/02_roteiro_e_audio/scene_plan.json` (`23/23` cenas ativas, `116MB`, `drift=0.0113s`, QA `PASS`).

## Módulos
- `motion.ts` — `ease` (`expoOut`, `expoIn`, `snap`, `glide`), `at`, `mix`, `logScale`, `settle` (amortecimento crítico sem quique barato), `follow` (re-enquadramento suave entre beats), `onTwos` (`15 fps` editorial), `fmtPtBr`.
- `camera.tsx` — palco 3D `<Camera>` (`preserve-3d`, `logScale` zoom), `<At>`, `camAt`, `drift` (movimento contínuo; zero `shake()`).
- `type.tsx` — `<RiseWords>` (máscara `overflow: hidden`), `<BarReveal>` (varredura estilo `BarStack`), `<Odometer>` (contador stepped PT-BR), `<Marker>`, `<Scramble>`, `<TextWindow>`.
- `grounds.tsx` — `<TelemetryGrid>` (piso 3D + `GhostWord`), `<CuttingMat>` (mesa inclinada em movimento + faixas diagonais sem blur), `<PaperGrid>`, `<ProgressRail>`.
- `fx.tsx` — `<PenMarks>` (SVG `onTwos`: `loop`/`ring`/`arrow`/`underline`/`zigzag`), `<LightSweep>`, `<PhotoDevelop>` (P&B → cor + Ken Burns), `<SceneTransitionWrapper>` (`whip_left`, `whip_right`, `whip_up`, `iris_circle`, `shutter_wipe`, `zoom_punch`).
- `charts.tsx` — `<AnimatedBarRace>` (horizontal e divergente `+/-` com avatares), `<DonutSplit>`, `<ValuationCurve>`, `<StatTelemetryGrid>`.

## 10 Templates em `VoxEpisodeEngine`
1. `titlestack` — abertura/gancho (`bg_image`, `odometer`, `ghost_word`, `pen_marks`, `beat_times_sec`).
2. `bar_compare` — corrida de barras horizontal ou divergente `+/-` (`bars`, `bar_max`, `diverging`, `top_badge`, `top_badge_at_sec`).
3. `donut_split` — gráfico de anel SVG + odômetro central (`segments`, `center_value`, `center_decimals`, `center_suffix`, `cards`).
4. `growth_curve` — curva de área/linha com marcador viajante (`curve_points`, `odometer`, `insights`).
5. `printcutaway` — dossiê em `CuttingMat` (`images[0]`, `odometer`/`metric_value`, `marker_phrase`, `secondary_badge`, `pen_marks`).
6. `topimages` — 2–3 cards com spotlight por beat + câmera `follow` + scrim escuro alto (`images[].at_sec`, `beat_times_sec`).
7. `photo_sequence` — montagem em tela cheia com cortes shutter + HUD opcional (`images[].at_sec`, `stats`).
8. `card_financeiro` — card 3D inclinado + `Odometer` + barras `sub_metrics`.
9. `timeline` — trilho SVG desenhando ao vivo + dot viajante + elevação do nó ativo (`timeline[].at_sec`).
10. `bigwords` — `BarReveal` cinético ou debate dividido (`cta_duel: true`, `cta_prompt`, `cta_at_sec`).

## Lições Obrigatórias de Layout & QA (Aprendidas no EP08)
- **Zero `PenMarks` atravessando texto/gráficos:** sempre prefira setas vindas da área vazia ou sublinhados com folga (`+16–20px` abaixo de pills). Para `donut_split`, deixe o anel SVG limpo (sem oval achatado sobreposto). Meça bboxes com OpenCV antes de ajustar coordenadas `1920×1080`.
- **Nomes curtos em `bar_compare`:** coluna esquerda tem `340px`; use sobrenomes/rótulos diretos (`Russell`, `Antonelli`) e `sublabel` conciso (`<= 18` chars) para zero truncamento (`...`).
- **Sincronia semântica de badges:** `top_badge_at_sec` e `secondary_badge_at_sec` devem entrar junto com o dado que resumem (nunca antecipar o punchline antes da barra/frase ser falada).
- **Retratos com boné em `topimages`:** usar `focusY: 0.04` (preserva o topo do boné); o scrim escuro alto já é nativo no template.
- **Contraste em `photo_sequence` com `stats`:** se a foto ao fundo for clara, prefira fundo/ângulo mais escuro ou horário crepuscular para os cards KPI não perderem leitura.
- **Render & Cache:**
  - `assemble_vox_episode.py` faz hash apenas de `props + frames`. Sempre que editar `src/cinetic/` ou `VoxEpisodeEngine.tsx`, apague `bundle/` e os `.mp4` afetados no `--cache-dir`.
  - Em VM CPU (4 cores), gere o `bundle` uma única vez, faça smoke-test de 1 cena complexa (`18%/55%/88%`), depois renderize em lotes curtos de **2 cenas por worker** (`--concurrency=1`, máx. 4 workers paralelos).
  - QA final obrigatório: `pre_qa_gate.py`, checagem quantitativa **`mean_diff > 0.25`** em 100% das cenas, e subagente visual sobre: (1) grade completa das cenas, (2) sheet **`15%/50%/85%`** de 6 cenas hero e (3) Shorts `9:16`.
