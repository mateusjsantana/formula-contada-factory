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
- **Templates Remotion VOX:** `EP05FerrariVasseurVox.tsx`, `EP05VoxAnimationsV2.tsx`, `EP05VoxSyncV3.tsx`, `EP06CadillacVox.tsx` (Cookbook: `titlestack`, `bigwords`, `printcutaway`, `topimages` + `PhotoSequenceScene`).
- **Scripts de Publicação YouTube:** `scripts/publish_ep04_batch.py`, `scripts/publish_ep05_batch.py`.
- **Episódios Publicados / Agendados (BRT — Zero Colisões):**
  - **EP01–EP03:** Publicados (`BvkkoIGXLZQ` Brawn GP, `uzp-n11jz0A` Stroll, `VXr5RRyiPlM` Verstappen).
  - **EP05** (`videos/V008_EP05_Ferrari_Queda_Vasseur_Horner`, *Por Que Ninguém Sobrevive no Comando da Ferrari*): **PUBLICADO** Ter 15/12 18:30 (`6a6Gy6MLiCo`, 542 views em 20/12) + Shorts `px-MGqQKks8` (1.374), `933AnLY4S6Q` (718), `Tsob1OT4Otk` (1.153).
  - **EP04** (`videos/V007_EP04_Hamilton_Ferrari_100M`, *Por Que a Ferrari Pagou US$ 100M a Hamilton*): **PUBLICADO** Sex 18/12 18:00 (`bpsfyIGAVbQ`, 60 views em 20/12) + Shorts `0uI5kdP5HyM`, `UBWVMFaN6Zs`, `edNlpCbcbMg`.
  - **EP06** (`videos/V009_EP06_Cadillac_F1_450M_Colapso_2026`, *O Erro de US$ 450M? Como a Cadillac Afundou em 2026*): **FASE 4 v5 + FASE 5 PRONTAS — NO DRIVE PARA REVISÃO** (pasta `1J39GqX39la4wbo-vIiiNFFVlNRY7l1PE`; longo `1kCmA0t-CJhZamnSRJ8Tdx4RxhXTxHW_B`, `390,67s`, `-14,02 LUFS`, drift `0,012s`, `132,1 MB`, `dx_rev=0` em 23/23 shots; Thumb v2 `1A8sdI5-pi2EbPv5HtXCwXPi1yT_1u6Yo`; 3 Shorts V3 `9:16` em `y=1260` + cards nativos `9:16`, QA **6/6 PASS** + `jitter_checks=6 failed=0`: S01 `1SapCW-0Neo3nxgANOu1uAp_N9J3KViyS` `31,03s`, S02 `1ftjbx7zsIqPrWgpnsQrA543uMXUZHlnJ` `26,93s`, S03 `1z5UPL-iNLdtnbngrVJw0wXWHpvZY4Klk` `29,30s`; `seo_and_chapters.md` com 7 capítulos validados). **NÃO publicado no YouTube.**

## 4. Pendente Agora & Pontos em Aberto
- **EP06 — Aguardando "OK" explícito para publicação:** Todos os entregáveis (longo v5 + thumb v2 + 3 Shorts V3 + SEO/capítulos) estão prontos. **Atenção:** `secrets/yt_sob_a_viseira_token.json` não está nesta VM (necessário autenticar/subir token antes do `publish_ep06_batch.py`, ou publicar manualmente pelo YouTube Studio). Após publicar, vincular **"Vídeo relacionado"** nos 3 Shorts → longo EP06.
- **Ação manual no YouTube Studio:** Vincular **"Vídeo relacionado"** nos 3 Shorts do EP05 → `6a6Gy6MLiCo` e do EP04 → `bpsfyIGAVbQ` (a API v3 não expõe esse campo).
- **Analytics privado (OAuth):** `secrets/yt_sob_a_viseira_token.json` ausente nesta VM; usar `yt-dlp` para métricas públicas ou reautenticar via `scripts/yt_auth.py` se precisar de CTR/retenção.
