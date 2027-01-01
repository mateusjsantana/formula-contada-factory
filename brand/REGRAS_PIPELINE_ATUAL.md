# REGRAS DO PIPELINE ATUAL — SOB A VISEIRA (`@sobaviseira`)

Documento-mestre consolidado no **EP08 (V6.0 Cinetic-VOX — 22 Dez 2026)**. Todo chat novo deve seguir estas regras à risca para replicar o padrão de motion design aprovado no EP08 (e manter as travas V5.3+).

---

## 1. Travas Inegociáveis (V5.3+ / V6.0)
- **Legendas em vídeos longos (`16:9`):** **PROIBIDO** queimar legendas contínuas ou lower-thirds em vídeos longos (decisão explícita do usuário).
- **Legendas em Shorts (`9:16`):** Obrigatórias em estilo cinético, sempre na safe zone elevada **`y=1260`** (660px acima da base) + pílula dourada de CTA polarizador nos últimos `~3,8s` sobre **paisagem pura (zero rosto atrás da pílula)**.
- **Fotos reais obrigatórias:** Toda personalidade citada na narração **DEVE** aparecer com foto real (nunca genérica, nunca omitida — buscar via Wikimedia/imprensa em lote e conferir visualmente via subagente).
- **Zero PowerPoint estático / zero Polaroids em Python:** 100% dos gráficos, timelines, dossiês e aberturas rodam na engine **`VoxEpisodeEngine` V6.0 (Cinetic-VOX)** com movimento contínuo em todas as cenas (zero cenas congeladas).
- **Zero equipe rival no B-roll:** Nunca inserir imagens de outra equipe fora de comparativo explícito do roteiro (ex.: zero Red Bull em vídeo da Ferrari; McLaren apenas como comparador financeiro no EP08).
- **Zero lixo visual / direitos autorais:** Proibido usar clipes com legendas embutidas, marcas d'água, SVGs/mapas quebrados ou recortes amadores. Todo clipe de vídeo passa por auditoria de 5 pontos (`*_5pt_audit.jpg`).
- **Incidentes e batidas de pista:** Usar sequência editorial de **3 fotos reais de imprensa** sobre fundo escuro com **crédito visível no canto superior direito** (`photo_sequence`).
- **Tipografia sem sobreposição nem `PenMarks` cruzando texto:** Zero truncamento (`...`), zero texto fora da margem, `topimages` sempre com scrim escuro alto (`rgba(10,12,16,0.96 → 0.88 → 0)`) e `focusY` baixo (`~0.04`) em retratos com boné. Validar **100% das cenas** via subagente descartável antes de entregar.
- **Publicação controlada:** **NUNCA** subir ou agendar no YouTube sem ordem explícita do usuário. O chat de produção apenas sobe no Drive e gera `04_entregaveis_16x9/publish_manifest.json` para o chat fixo de Operações.

---

## 2. Pesquisa e Roteiro
- **Descoberta de pauta:** Usar `scripts/yt_research.py` (`yt-dlp`, gratuito) para mapear assuntos quentes na F1 e **outliers reais `>= 2.0x`**, criando ângulo investigativo próprio (superestrela/equipe de topo + cifra/bastidor).
- **Duração-alvo:** Longos de **6m00s a 7m40s** (ritmo denso, zero enrolação); Shorts V3 de **25s a 35s** (8–10 cortes únicos ~3s cada, gancho polarizador).
- **Abertura visual rotativa (`0–14s`, proibido repetir 2 EPs seguidos):** Nunca segurar um único `titlestack` escuro por 10–14s. Alternar entre **5 arquétipos** (cortes a cada `2–5s`, zero tela esmagada em preto): **(A)** Montagem de cortes rápidos (`photo_sequence` claro → `printcutaway` creme → reveal dramático — *estreia EP12*); **(B)** Editorial em papel creme (`printcutaway` `CuttingMat`); **(C)** `textbehind`/`photobehind`; **(D)** Prova financeira direta (`bar_compare`/`card_financeiro`); **(E)** `titlestack` luminoso curto (`<= 3,5s` + cortes).
- **Estrutura do roteiro:** Gancho imediato nos primeiros 10–15s (`hookscore.py >= 72`, sem sumário) → contexto factual com datas/números → virada/conflito principal → bastidores financeiros → fechamento com pergunta polarizadora (`GÊNIO OU INJUSTO?`).
- **Fontes aceitas:** UK Companies House, F1/FIA oficial, Forbes, Sportico, Motorsport.com, Reuters, BBC/Sky Sports. Nunca inventar números ou declarações.
- **Escrita limpa para TTS:** Texto **100% PT-BR puro**, sem rubricas nem colchetes (evita vazamento de prompt no áudio).

---

## 3. Voz, Áudio e Ritmo
- **TTS oficial:** **Gemini 3.8 Flash TTS** (`gemini-3.8-flash-tts`, voz `Algenib`), gerado via runner genérico **`scripts/build_episode_audio.py`** (`--blocks 4`).
- **Alinhamento word-level:** Rodar `faster-whisper` (`pt`, `word_timestamps=True`) gerando `whisper_*_segments.json` e `whisper_*_words.json`, higienizando erros de ASR em nomes próprios antes de montar legendas/cenas. **Sincronizar beats, barras, donuts, curvas e `PenMarks` aos timestamps exatos falados (`beat_times_sec` / `at_sec`).**
- **BGM & Mixagem:** Cama sonora `ep01_bgm_bed.wav` (`bgm_offset` variado por Short) + `sidechaincompress` sob a voz `Algenib`, normalizada em **`-14 LUFS`** (`TP <= -1.5`).
- **Sincronia de master:** Drift áudio/vídeo `<= 0.05s` e `30fps CFR` limpo (EP08 V6.0: `0.0113s`).

---

## 4. Visual, Cinetic-VOX V6.0 (`VoxEpisodeEngine`) e Montagem
- **Padrão obrigatório (EP08+): zero `.tsx` novo e zero `.py` novo por episódio.**
  - **Engine permanente:** **`VoxEpisodeEngine`** (`templates/remotion/src/compositions/VoxEpisodeEngine.tsx`) + kit **`templates/remotion/src/cinetic/`** (adaptado de `Leonxlnx/cinetic`, MIT — ver `templates/remotion/src/cinetic/README.md`).
  - **10 templates data-driven via `scene_plan.json`:** `titlestack`, `bar_compare` (horizontal e divergente `+/-` com avatares), `donut_split` (anel SVG + odômetro), `growth_curve` (curva animada + insights), `printcutaway` (`CuttingMat` + `PhotoDevelop` + `Marker`), `topimages` (spotlight por beat + câmera `follow` + scrim alto), `photo_sequence` (cortes com shutter + `stats` HUD de telemetria), `card_financeiro` (card 3D + `sub_metrics`), `timeline` (trilho SVG ao vivo + dot viajante) e `bigwords` (`BarReveal` ou `cta_duel`).
  - **Princípios de motion design obrigatórios:** palco `<Camera>` `preserve-3d` com `drift` contínuo (zero tela parada e zero `shake()`), `RiseWords` (máscara `overflow: hidden` no lugar de fade genérico), `Odometer` stepped em PT-BR, `settle` amortecido sem quique barato, `PenMarks` SVG `onTwos` (ancorados fora de textos) e transições alternadas (`whip_left/right/up`, `iris_circle`, `shutter_wipe`, `zoom_punch`) sem repetir a mesma consecutivamente.
  - **Episódio-referência V6.0 aprovado:** `videos/V011_EP08_Mercedes_Antonelli_Wolff_9B/02_roteiro_e_audio/scene_plan.json` (23/23 cenas com movimento contínuo).
- **Runners genéricos obrigatórios (em `scripts/`):**
  - Áudio: `scripts/build_episode_audio.py`
  - Montagem `16:9`: `scripts/assemble_vox_episode.py --scene-plan ... --audio ... --photos-dir ... --stage-name vox_epXX --concurrency 1 --cache-dir /tmp/epXX_vox_cache --out ...`
  - Shorts V3 `9:16`: `scripts/build_episode_shorts.py --plan <shorts_plan.json>`
  - Validação pré-QA: `scripts/pre_qa_gate.py`
  - Agendamento YouTube (apenas no chat de Operações): `scripts/publish_episode_batch.py --manifest <publish_manifest.json>`
- **Render paralelo em CPU (4 cores VM) & Cache:**
  - Construir o bundle **1 única vez** antes de paralelizar (`ensure_bundle`).
  - Rodar **smoke-test de 1 cena complexa** (ex.: `bar_compare` / `donut_split`) e auditar `18%/55%/88%` antes de disparar o lote completo.
  - Renderizar em lotes curtos de **2 cenas por worker** (`--concurrency=1`, máx. 4 workers simultâneos) para evitar timeout de 10 min do wrapper bash.
  - **Regra crítica de cache:** `assemble_vox_episode.py` faz hash apenas de `props + frames`. Se alterar qualquer arquivo em `src/cinetic/` ou `VoxEpisodeEngine.tsx`, **deletar `bundle/` e os `.mp4` das cenas afetadas** antes de re-renderizar.
- **Anti-tremor obrigatório:** Proibido Ken Burns por slice inteiro ou `wiggle1D` em retratos/cards. Usar `transform` sub-pixel `float64` (`Camera` / `PhotoDevelop` no Remotion e `cv2.warpAffine` nos Shorts). Em cortes secos de Shorts/montagens, validar `intra_slide_dx_rev == 0`.

---

## 5. Thumbnail, SEO e Shorts
- **Thumbnails (`1280x720`):** Seguir `brand/THUMBNAIL_PLAYBOOK_F1.md` + `thumbnail-concepts` via `generate_image` (referências reais), gerando variantes A/B (`Thumb B` primária de contraste numérico forte), texto curto (2–4 palavras) sem repetir o título (`title.py` `>= 90/100`).
- **Pacote obrigatório por episódio:** **1 longo `16:9` + 3 Shorts V3 `9:16`** (8–10 cortes ~3s, `caption_y=1260`, pílula dourada `cta_prompt` sobre paisagem pura sem rostos, `shorts_epXX_metadata.md` com comentários polarizadores fixados).
- **SEO (`seo_and_chapters.md`):** Título curto (`< 55` chars), capítulos travados **pós-Whisper** começando em `00:00` (`chapters.py` válido), 12–15 tags PT-BR e comentário fixado.
- **Vínculo Shorts → Longo (manual no YouTube Studio):** Orientar sempre o chat de Operações/usuário a vincular **"Vídeo relacionado"** nos 3 Shorts ao longo e fixar os comentários polarizadores.

---

## 6. QA Visual, Drive e Entrega
- **Checklist pré-entrega obrigatório:**
  1. `pre_qa_gate.py` → `[PRE-QA PASS]` (`scene_plan: OK`, `av_drift <= 0.05s`, `caption_y=1260` nos Shorts).
  2. Prova quantitativa de movimento no Master `16:9`: **`23/23` cenas ativas (`mean_diff > 0.25`)** (zero cenas congeladas).
  3. **3 contact sheets (`<= 1280px`)** auditados via subagente descartável (`invoke_subagent`, nunca `view_file` em lote no chat principal): grade completa de todas as cenas, **sheet de movimento (`15% / 50% / 85%`) de 6 cenas hero** (provando progressão de gráficos/odômetros/câmeras) e sheet dos 3 Shorts (`dur - 1.5s` com pílula dourada).
  4. Medir bboxes exatos antes de posicionar setas/loops `PenMarks` (nunca cruzar título, parágrafo, barra ou donut) e garantir zero truncamento de rótulos.
- **Google Drive:** Subir com `gdrive mutate upload <arq> --parent <FOLDER_ID>`. Em revisões de arquivo já enviado, usar **`gdrive mutate update <FILE_ID> <arq>`** (in-place, preserva ID e link). Limpar `templates/remotion/public/vox_epXX` antes de commitar.
- **Publicação YouTube (somente no chat de Operações após aprovação explícita):** Usar `scripts/publish_episode_batch.py --manifest <publish_manifest.json>` (`PLZbkwsVUF_38` pos. 0, `48–72h` entre longos, `>= 6h` entre Shorts, máx. 2 Shorts/dia).

