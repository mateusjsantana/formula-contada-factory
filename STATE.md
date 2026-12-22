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
  - **EP05** (`videos/V008_EP05_Ferrari_Queda_Vasseur_Horner`, *Por Que Ninguém Sobrevive no Comando da Ferrari*): **PUBLICADO** Ter 15/12 18:30 (`6a6Gy6MLiCo`, 542 views em 20/12) + Shorts `px-MGqQKks8` (1.374), `933AnLY4S6Q` (718), `Tsob1OT4Otk` (1.153).
  - **EP04** (`videos/V007_EP04_Hamilton_Ferrari_100M`, *Por Que a Ferrari Pagou US$ 100M a Hamilton*): **PUBLICADO** Sex 18/12 18:00 (`bpsfyIGAVbQ`, 60 views em 20/12) + Shorts `0uI5kdP5HyM`, `UBWVMFaN6Zs`, `edNlpCbcbMg`.
  - **EP06** (`videos/V009_EP06_Cadillac_F1_450M_Colapso_2026`, *O Erro de US$ 450M? Como a Cadillac Afundou em 2026*): **AGENDADO NO YOUTUBE** — longo `8H_KQST4-Ek` (`Dom 20/12 21:30 BRT`, Thumb v2 + Playlist `PLZbkwsVUF_38` pos. 0) + Shorts `kKunEqtBEqQ` (`Dom 20/12 23:00 BRT`), `fRg4a9tNmQA` (`Seg 21/12 12:00 BRT`), `e5jV1gUl9yw` (`Ter 22/12 12:00 BRT`). Recibo em `04_entregaveis_16x9/youtube_publish_receipt.json`; Drive em `1J39GqX39la4wbo-vIiiNFFVlNRY7l1PE`.
  - **EP07** (`videos/V010_EP07_Fim_De_Ano_Pilotos_F1_2026`, *Onde os Pilotos da F1 Passam o Fim de Ano (E o Custo)*): **AGENDADO NO YOUTUBE** — longo `ZsmyyxZNQLU` (`Ter 22/12 21:30 BRT`, Thumb C + Playlist `PLZbkwsVUF_38` pos. 0) + Shorts V3 (teste 48h cortes ~3s + CTA dourado) `FHCo2UMouPI` (`Qua 23/12 12:00 BRT`), `W1lWg44yjkc` (`Qua 23/12 19:00 BRT`), `NXpqC_8VTDs` (`Qui 24/12 12:00 BRT`). Recibo em `04_entregaveis_16x9/youtube_publish_receipt.json`; Drive em `1QjW-dqMtj5aedr1bbF8rXThdppUZ1CEM`.
  - **EP08** (`videos/V011_EP08_Mercedes_Antonelli_Wolff_9B`, *Mercedes e Antonelli: Campeão aos 20 por US$ 5M*): **PRONTO NO DRIVE / AGUARDANDO OPERAÇÕES** (`1TeP1u7-sTirICPu1jDb4E_ioN42G15lw`) — Master `16:9` **V6.0 Cinetic-VOX** (`116MB`, `366.57s`, 23/23 cenas com movimento contínuo, gráficos animados `bar_compare`/`donut_split`/`growth_curve`, HUD telemetria, `Camera` 3D e `PenMarks`; atualizado in-place em `1eRIAYL4AIL0fksLdCFMyHp-krFypD9AV`), 3 Shorts V3 (`10` cortes ~3s, `y=1260`, CTA dourado sobre paisagem pura), Thumbs A/B (`Thumb B` primária `£1 → 9,2 BI` + `Thumb A` variante) e `04_entregaveis_16x9/publish_manifest.json` pronto para agendamento (sugestão: Longo `Sex 25/12 21:30 BRT`; Shorts `Sáb 26/12 12:00/19:00 BRT`, `Dom 27/12 12:00 BRT`).

## 4. Pendente Agora & Pontos em Aberto
- **Ação manual no YouTube Studio (crítica para o teste 48h):** Vincular **"Vídeo relacionado"** nos 3 Shorts do **EP07** → `ZsmyyxZNQLU` (e fixar os comentários polarizadores), do EP06 → `8H_KQST4-Ek`, do EP05 → `6a6Gy6MLiCo` e do EP04 → `bpsfyIGAVbQ`.
- **Analytics privado (OAuth):** `secrets/yt_sob_a_viseira_token.json` autenticado nesta VM (fora do git; `client_secret.json` baixado do Drive). Snapshot em `brand/analytics/SOB_A_VISEIRA_LIVE_API.json`.
- **Próximo marco:** (1) No chat fixo de Operações, agendar o **EP08** via `04_entregaveis_16x9/publish_manifest.json` + revisar o **teste 48h dos Shorts do EP07** (pós-`24/12`); (2) Abrir chat novo de produção para o **EP09**, já no padrão oficial **V6.0 Cinetic-VOX**.
