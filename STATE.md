# STATE.md — Sob a Viseira (`@sobaviseira`)

## 1. Objetivo & Stack Principal
- **Canal:** Sob a Viseira (`UC8VZO0fmT3mJ-h6DmShSL7A`, PT-BR) — documentários investigativos e financeiros de Fórmula 1 (`16:9`, 6–8 min) + **3 Shorts V3 Full-Screen** (`9:16`, 25–32s) por episódio.
- **Repo:** `/home/antigravity/f1-channel-factory` (`origin/main` = `mateusjsantana/formula-contada-factory`).
- **Stack:** Remotion (VOX Editorial + Naomi Cookbook em `templates/remotion/`), Python `.venv` (`/home/antigravity/f1-channel-factory/.venv/bin/python3`), FFmpeg, Whisper word-level sync, Gemini 3.8 Flash TTS (`Algenib`), Nano Banana Pro (thumbnails `1280x720`), YouTube Data/Analytics API (`secrets/yt_sob_a_viseira_token.json`), Google Drive (`gdrive` CLI) e Google Colab (offload de B-roll real 1080p de corridas).

## 2. Regras, Preferências & Decisões Técnicas (V5.3 — Inegociáveis)
- **Narração:** Gemini 3.8 Flash TTS (voz `Algenib`, texto PT-BR puro sem vazar prompt).
- **Legendas:** **PROIBIDO** em vídeos longos `16:9`. Nos Shorts `9:16`, usar safe zone elevada (`y=1260`) para não cortar na UI do YouTube.
- **Estilo Visual VOX:** 100% cenas animadas em Remotion sincronizadas aos timestamps exatos do Whisper (`EP05VoxSyncV3.tsx`); **ZERO** Polaroids estáticas em Python. Sempre incluir **foto real** de toda personalidade citada.
- **B-Roll & Incidentes:** Usar B-roll real de pista/onboard via Colab; **ZERO** imagens de equipes rivais (ex.: zero Red Bull em vídeo da Ferrari) e zero frames com legendas/marcas d'água de terceiros. Para batidas/incidentes, usar sequência editorial de **3 fotos reais de imprensa** em fundo escuro VOX com crédito no canto superior direito (`PhotoSequenceScene`).
- **Tipografia:** Nunca estourar margens nem sobrepor carimbos/legendas; fazer QA visual frame a frame (`view_file`) antes de entregar.
- **Thumbnails:** Seguir `brand/THUMBNAIL_PLAYBOOK_F1.md` (12 formatos filtrados do playbook `@Richard_YTS` 2026) via Nano Banana Pro.
- **Publicação:** **NUNCA** subir/publicar no YouTube sem aprovação explícita do usuário. Sempre adicionar longos na Playlist Oficial `PLZbkwsVUF_38` (posição 0).

## 3. O Que Já Está Pronto / Funcionando
- **Manuais & Playbooks (Padrão Oficial V6.0 Cinetic-VOX):**
  - `brand/REGRAS_PIPELINE_ATUAL.md` (regras **V6.0 Cinetic-VOX** + travas V5.3+ consolidadas no EP08)
  - `brand/MANUAL_PRODUCAO_ESTILO_C.md` (seção 14 = V6.0), `brand/THUMBNAIL_PLAYBOOK_F1.md`, `templates/remotion/src/cinetic/README.md`
- **Templates Remotion VOX:** **`VoxEpisodeEngine` V6.0 (Cinetic-VOX)** (`templates/remotion/src/cinetic/` + `src/compositions/VoxEpisodeEngine.tsx`, adaptado de `Leonxlnx/cinetic` MIT: `Camera` 3D, `RiseWords`, `BarReveal`, `Odometer`, `PenMarks`, `CuttingMat`, `TelemetryGrid`, `AnimatedBarRace`, `DonutSplit`, `ValuationCurve`, `StatTelemetryGrid`, `SceneTransitionWrapper` — 10 templates data-driven) + legados `EP05*`/`EP06*`.
- **Runners Genéricos (`scripts/`):** `build_episode_audio.py`, `assemble_vox_episode.py`, `build_episode_shorts.py`, `pre_qa_gate.py`, `publish_episode_batch.py` (zero `.py`/`.tsx` exclusivo por episódio).
- **Episódios Publicados / Agendados (BRT — Zero Colisões):**
  - **EP01–EP03:** Publicados (`BvkkoIGXLZQ` Brawn GP, `uzp-n11jz0A` Stroll, `VXr5RRyiPlM` Verstappen).
  - **EP05** (`videos/V008_EP05_Ferrari_Queda_Vasseur_Horner`, *Ferrari: 6 Chefes Demitidos em 18 Anos*): **PUBLICADO** (`6a6Gy6MLiCo`, 543v) + Shorts `px-MGqQKks8`, `933AnLY4S6Q`, `Tsob1OT4Otk`. *Repackage v2 aprovado:* `ep05_thumb_v2_1280x720.jpg` (`MALDIÇÃO`, Drive `1Qg0dGN8ANOeZxGKei3E9G_A5eB9jyVeb`).
  - **EP04** (`videos/V007_EP04_Hamilton_Ferrari_100M`, *Hamilton na Ferrari: O Golpe de US$ 100M*): **PUBLICADO** (`bpsfyIGAVbQ`, 4,6k v) + Shorts `0uI5kdP5HyM`, `UBWVMFaN6Zs`, `edNlpCbcbMg`. *Repackage aprovado:* título 40c (mantém thumb `+US$ 7 BILHÕES`).
  - **EP06** (`videos/V009_EP06_Cadillac_F1_450M_Colapso_2026`, *Cadillac na F1: O Fiasco de US$ 450M*): **AGENDADO** — longo `8H_KQST4-Ek` + Shorts `kKunEqtBEqQ`, `fRg4a9tNmQA`, `e5jV1gUl9yw`. *Repackage v2 aprovado:* `ep06_thumb_v2_1280x720.jpg` (`0 PONTOS`, Drive `19sswBanCXH_9-vlmEHTuuNkrLQ1CfJxi`).
  - **EP07** (`videos/V010_EP07_Fim_De_Ano_Pilotos_F1_2026`, *Onde Pilotos da F1 Passam o Fim de Ano?*): **PUBLICADO** — longo `ZsmyyxZNQLU` (`37v` em 25/12) + Shorts V3 `FHCo2UMouPI` (`509v`), `W1lWg44yjkc` (`2.019v`), `NXpqC_8VTDs` (`727v`). *Repackage v3 aprovado:* `ep07_thumb_v3_1280x720.jpg` (`14 EM MÔNACO` grid inteiro, Drive `1bwLHsmMQBvJWXtLOcJRpX14ep6_3oMPm`).
  - **EP08** (`videos/V011_EP08_Mercedes_Antonelli_Wolff_9B`, *Antonelli Campeão aos 20 por US$ 5M*): **AGENDADO** — longo `1Gpeb4CeLlY` (`Sex 25/12 19:00 BRT`, Thumb `ep08_thumb_b_numbers_1280x720.jpg` v3 Kimi comemorando P1, Drive `1R3pQGVG79YvrWNC7HujF4R233XnQPP1Y`) + Shorts V3 `KDlU5ZdMlA8`, `x5diZKE1PCE`, `-R_Jo-3F3rw`.
  - **EP09** (`videos/V012_EP09_Destruidores_F1_2026_30M`, *Quem Mais Destruiu Carros na F1 2026?*): **AGENDADO** — longo `b2fWD67V1Ic` (`Seg 28/12 19:00 BRT`, Thumb `ep09_thumb_b_numbers_1280x720.jpg` v3 uniformes reais Ferrari/Red Bull, Drive `1Vwcu1_ti9L50KIgd5hrai4kYZBPmOy3s`) + Shorts V3 `_0KLw6NKDHY`, `qrGmnGv-BXI`, `R2hfRzWuEWg`.
  - **EP10** (`videos/V013_EP10_Senna_1993_1M_McLaren`, *Senna: US$ 1M por Corrida e o V12 Oculto*): **PRONTO NO DRIVE / AGUARDANDO OPERAÇÕES** (`1hVj2so_uVHn165Xj-fUrXZYAw0QbE1jH`) — Master `16:9` **V6.0 Cinetic-VOX** (`147MB`, `535.50s`, `drift=0.0061s`, **`32/32` cenas ativas** `min max_diff = 6.33`, `dx_rev=0` intra-cena, `-14.05 LUFS`, `TP -1.27 dBTP`, `10/10` templates, reconstrução editorial MP4/8B rotulada e acordo US$ 1M/GP reportado pela imprensa; ID `1P_hxLpCcdeqCGOlu4wIaSS1KxUeyVFyT`), 3 Shorts V3 (`10/10/9` cortes, `y=1260`, `max_dx_rev=0`, `-14.11` a `-14.24 LUFS`, CTA dourado sobre paisagens puras Interlagos/Donington/Mônaco), Thumbs A/B v2 (`Thumb B v2` primária `V12 PROIBIDO` + `Thumb A v2` `NUNCA CORREU`, `title.py 100/100`, 40c) e `04_entregaveis_16x9/publish_manifest.json` pronto para agendamento (sugestão: Longo `Qui 31/12 21:30 BRT`; Shorts `Sex 01/01 12:00/19:00 BRT`, `Sáb 02/01 12:00 BRT`).

## 4. Pendente Agora & Pontos em Aberto
- **Ação manual no YouTube Studio:** Vincular **"Vídeo relacionado"** + fixar comentários polarizadores (`pinned_comment` nos manifestos) nos Shorts de **EP08** → `1Gpeb4CeLlY`, **EP09** → `b2fWD67V1Ic`, **EP07** → `ZsmyyxZNQLU`, EP06 → `8H_KQST4-Ek`, EP05 → `6a6Gy6MLiCo` e EP04 → `bpsfyIGAVbQ`.
- **Analytics privado (OAuth):** `secrets/yt_sob_a_viseira_token.json` autenticado no chat de Operações (fora do git). Snapshot em `brand/analytics/SOB_A_VISEIRA_LIVE_API.json` (`25/12`: `39` inscritos, `31.020` views, EP04 Hamilton `4.628v`).
- **Próximo marco:** (1) No chat fixo de Operações, aplicar **`brand/analytics/repackage_ep04_ep09_manifest.json`** via YouTube Data API v3 (`6` novos títulos `<= 40c` + `5` novas thumbs aprovadas `EP05–EP09`), agendar o **EP10** (`Qui 31/12 21:30 BRT`) via `04_entregaveis_16x9/publish_manifest.json` e, após `30/12`, puxar métricas de retenção de EP08/EP09; (2) Abrir chat novo para pesquisa/produção do **EP11** no padrão oficial **V6.0 Cinetic-VOX**.
