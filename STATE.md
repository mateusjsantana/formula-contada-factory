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
- **Manuais & Playbooks:**
  - `brand/MANUAL_PRODUCAO_ESTILO_C.md` (regras V5.3 permanentes)
  - `brand/THUMBNAIL_PLAYBOOK_F1.md` (playbook de thumbnails F1)
- **Templates Remotion VOX:** `templates/remotion/src/compositions/EP05FerrariVasseurVox.tsx`, `EP05VoxAnimationsV2.tsx`, `EP05VoxSyncV3.tsx` (componentes reutilizáveis: `PhotoSequenceScene`, timelines animadas em 3 atos, highlighters VOX).
- **Scripts de Publicação YouTube:** `scripts/publish_ep04_batch.py`, `scripts/publish_ep05_batch.py`.
- **Episódios Publicados / Agendados (BRT — Zero Colisões):**
  - **EP01–EP03:** Publicados (`BvkkoIGXLZQ` Brawn GP, `uzp-n11jz0A` Stroll, `VXr5RRyiPlM` Verstappen).
  - **EP05** (`videos/V008_EP05_Ferrari_Queda_Vasseur_Horner`, *Por Que Ninguém Sobrevive no Comando da Ferrari*): **PUBLICADO** Ter 15/12 18:30 (`6a6Gy6MLiCo`) + Shorts `px-MGqQKks8` (15/12 20h), `933AnLY4S6Q` (16/12 12h), `Tsob1OT4Otk` (17/12 12h).
  - **EP04** (`videos/V007_EP04_Hamilton_Ferrari_100M`, *Por Que a Ferrari Pagou US$ 100M a Hamilton*): **AGENDADO** Sex 18/12 18:00 (`bpsfyIGAVbQ`) + Shorts `0uI5kdP5HyM` (18/12 20h), `UBWVMFaN6Zs` (19/12 18h), `edNlpCbcbMg` (20/12 18h).
  - **Short avulso pendente:** `B77DM-xiNZU` (EP01 #3, agendado Qui 17/12 18:00).

## 4. Pendente Agora & Pontos em Aberto
- **Ação manual no YouTube Studio:** Vincular o campo **"Vídeo relacionado"** nos 3 Shorts do EP05 (`px-MGqQKks8`, `933AnLY4S6Q`, `Tsob1OT4Otk`) → `6a6Gy6MLiCo` e nos 3 Shorts do EP04 → `bpsfyIGAVbQ` (a API v3 não expõe esse campo).
- **Analytics (48h do EP05):** A partir de **17/12 noite / 18/12**, puxar YouTube Analytics (`yt-analytics.readonly`) do EP05 para validar se o formato VOX V3 + tema quente furou o *cold start* dos vídeos longos (EP02/EP03 tiveram ~0 impressões iniciais; Shorts já passaram de 7.8k views totais).
- **Próximo episódio (EP06):** Pesquisar novos outliers de F1 das últimas 48h com `scripts/yt_research.py` (`sob-a-viseira-yt-research`) para o ciclo da próxima semana.
- **Higiene de Tokens:** Existem 15+ skills de YouTube/TubeLab globais em `~/.gemini/skills/` (~222 KB) que não usamos (sem TubeLab MCP); desabilitar ou limpar as não usadas reduz o contexto fixo em novos chats.
