# STATE.md — Sob a Viseira (`@sobaviseira`)

## 1. Objetivo & Stack Principal
- **Canal:** Sob a Viseira (`UC8VZO0fmT3mJ-h6DmShSL7A`, PT-BR) — documentários investigativos e financeiros de Fórmula 1 (`16:9`, 6–8 min) + **3 Shorts V4 Híbridos em Loop** (`9:16`, 32–37s: vídeo real CC + cortes `fit` do Master Cinetic-VOX) por episódio.
- **Repo:** `/home/antigravity/f1-channel-factory` (`origin/main` = `mateusjsantana/formula-contada-factory`).
- **Stack:** Remotion (VOX Editorial + Naomi Cookbook em `templates/remotion/`), Python `.venv` (`/home/antigravity/f1-channel-factory/.venv/bin/python3`), FFmpeg, Whisper word-level sync, Gemini 3.8 Flash TTS (`Algenib`), Nano Banana Pro (thumbnails `1280x720`), YouTube Data/Analytics API (`secrets/yt_sob_a_viseira_token.json`), Google Drive (`gdrive` CLI) e Google Colab (offload de B-roll real 1080p de corridas).

## 2. Regras, Preferências & Decisões Técnicas (V5.3 — Inegociáveis)
- **Narração:** Gemini 3.8 Flash TTS (voz `Algenib`, texto PT-BR puro sem vazar prompt).
- **Legendas:** **PROIBIDO** em vídeos longos `16:9`. Nos Shorts V4 (`9:16`), usar `InterVariable.ttf` `ExtraBold` com sombra suave (zero borda/bloco preto), quebra sintática sem separar termos/números, safe zone `y=1260`, `hook_banner <= 2,4s` e roteiro em **loop contínuo** (`hookscore >= 70`).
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
  - **EP01–EP03:** Publicados (`BvkkoIGXLZQ` Brawn GP, `uzp-n11jz0A` Stroll, `VXr5RRyiPlM` Verstappen). *Thumbs V2.0 APLICADAS (28/12):* EP01 (`ep01_thumb_v2_1280x720.jpg`), EP02 (`ep02_thumb_v2_1280x720.jpg`).
  - **EP05** (`videos/V008_EP05_Ferrari_Queda_Vasseur_Horner`, *Ferrari: 6 Chefes Demitidos em 18 Anos*): **PUBLICADO** (`6a6Gy6MLiCo`). *Repackage v2 APLICADO (26/12):* título `<= 40c` + `ep05_thumb_v2_1280x720.jpg`.
  - **EP04** (`videos/V007_EP04_Hamilton_Ferrari_100M`, *Hamilton na Ferrari: O Golpe de US$ 100M*): **PUBLICADO** (`bpsfyIGAVbQ`, 4,6k v). *Repackage APLICADO (26/12):* título 40c (thumb `+US$ 7 BILHÕES` mantida).
  - **EP06** (`videos/V009_EP06_Cadillac_F1_450M_Colapso_2026`, *Cadillac na F1: O Fiasco de US$ 450M*): **PUBLICADO** (`8H_KQST4-Ek`) + Shorts `kKunEqtBEqQ`, `fRg4a9tNmQA`, `e5jV1gUl9yw`. *Thumb V2.0 APLICADA (28/12):* `ep06_thumb_v2_alto_ctr_1280x720.jpg`.
  - **EP07** (`videos/V010_EP07_Fim_De_Ano_Pilotos_F1_2026`, *Onde Pilotos da F1 Passam o Fim de Ano?*): **PUBLICADO** (`ZsmyyxZNQLU`) + Shorts V3 `FHCo2UMouPI` (`509v`), `W1lWg44yjkc` (`2.019v`), `NXpqC_8VTDs` (`727v`). *Thumb V2.0 APLICADA (28/12):* `ep07_thumb_v4_alto_ctr_1280x720.jpg`.
  - **EP08** (`videos/V011_EP08_Mercedes_Antonelli_Wolff_9B`, *Antonelli Campeão aos 20 por US$ 5M*): **PUBLICADO** (`1Gpeb4CeLlY`) + Shorts V3 `KDlU5ZdMlA8`, `x5diZKE1PCE`, `-R_Jo-3F3rw`. *Thumb V2.0 APLICADA (28/12):* `ep08_thumb_v2_alto_ctr_1280x720.jpg`.
  - **EP09** (`videos/V012_EP09_Destruidores_F1_2026_30M`, *Quem Mais Destruiu Carros na F1 2026?*): **PUBLICADO** (`b2fWD67V1Ic`, `Dom 27/12 19:00 BRT`) + Shorts V3 `_0KLw6NKDHY`, `qrGmnGv-BXI`, `R2hfRzWuEWg`. *Thumb V2.0 APLICADA (28/12):* `ep09_thumb_v2_alto_ctr_1280x720.jpg`.
  - **EP10** (`videos/V013_EP10_Senna_1993_1M_McLaren`, *Senna: US$ 1M por Corrida e o V12 Oculto*): **AGENDADO NO YOUTUBE** — longo `MiwGmqC6zLI` (`Qui 31/12 21:30 BRT`, Playlist `PLZbkwsVUF_38` pos. 0) + Shorts V3 `OPIuSTDlNbo` (`Sex 01/01 12:00 BRT`), `4f3rRlYD4eg` (`Sex 01/01 19:00 BRT`), `7DC8DLvjemQ` (`Sáb 02/01 12:00 BRT`). *Thumb V2.0 APLICADA (28/12):* `ep10_thumb_v2_alto_ctr_1280x720.jpg` (`NUNCA | CORREU`). Recibo em `04_entregaveis_16x9/youtube_publish_receipt.json`; Drive em `1hVj2so_uVHn165Xj-fUrXZYAw0QbE1jH`.
  - **EP11** (`videos/V014_EP11_Bortoleto_Camara_Brasil_2027`, *Bortoleto e Câmara: F1 2027*): **AGENDADO NO YOUTUBE** — longo `Dqhhvdhn_5I` (`Dom 03/01/2027 19:00 BRT`, Thumb V2-A `ep11_thumb_v2_a_diagonal_1280x720.jpg` + Playlist `PLZbkwsVUF_38` pos. 0) + **3 Shorts V4** `kfuUVeI6dbg` (`Seg 04/01 12:00 BRT`), `ec05OmSz_MY` (`Seg 04/01 19:00 BRT`), `QyAKhmYR9QM` (`Ter 05/01 12:00 BRT`). Recibo em `04_entregaveis_16x9/youtube_publish_receipt.json`; Drive em `1Gsq2pB3kWjXUXNPNn8CXmrO6jPOZauMN`.

## 4. Pendente Agora & Pontos em Aberto
- **Títulos Virais (`100/100`, chat de Operações):** Aplicar **3 títulos aprovados** via `brand/analytics/repackage_v2_alto_ctr_manifest.json` (`title_updates`): **EP01** (`BvkkoIGXLZQ` → `Brawn GP: O Golpe de £1 Que Venceu a F1`), **EP02** (`uzp-n11jz0A` → `Por Que Stroll Pagou US$ 2 BI na F1?`), **EP11** (`Dqhhvdhn_5I` → `Como Bortoleto e Câmara Chegaram à F1`).
- **Ação manual no YouTube Studio:** No **EP11** (`Dqhhvdhn_5I`), ativar **"Testar e comparar"** com Thumb V2-B (`ep11_thumb_v2_b_split_1280x720.jpg`). Vincular **"Vídeo relacionado"** + fixar comentários polarizadores (`pinned_comment` nos manifestos) nos Shorts de **EP11** → `Dqhhvdhn_5I`, **EP10** → `MiwGmqC6zLI`, **EP09** → `b2fWD67V1Ic`, **EP08** → `1Gpeb4CeLlY`, **EP07** → `ZsmyyxZNQLU`, EP06 → `8H_KQST4-Ek`, EP05 → `6a6Gy6MLiCo` e EP04 → `bpsfyIGAVbQ`.
- **Analytics privado (OAuth):** `secrets/yt_sob_a_viseira_token.json` autenticado no chat de Operações (fora do git). Snapshot em `brand/analytics/SOB_A_VISEIRA_LIVE_API.json` (`25/12`: `39` inscritos, `31.020` views, EP04 Hamilton `4.628v`).
- **Próximo marco:** Após `30/12`, puxar métricas de retenção de EP08/EP09 e efeito CTR do repackage V2.0 no chat de Operações; abrir chat novo para pesquisar **EP12** (`Rich Energy: O Maior Golpe da F1` e `Aston Martin 2026: Fiasco da Honda?` já validados com `100/100`).
