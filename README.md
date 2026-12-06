# Sob a Viseira (`@SobAViseira`) — Fábrica de Documentários de Fórmula 1

Fábrica automatizada e padronizada para produção de documentários investigativos de Fórmula 1 em alta retenção (**Padrão Ouro `Estilo C`** aprovado no EP01), combinando **Remotion (React/TS)**, **vídeos reais de corrida via Google Colab (`yt-dlp`)**, **fotos reais `16:9` de época**, **Gemini 2.5 Flash TTS (`Algenib`)**, **sincronia exata `faster-whisper`**, **FFmpeg** e pesquisa de outliers (`scripts/yt_research.py`).

## Documentação Oficial da Estrutura (`brand/`)
- **Bíblia do Canal:** [`brand/CONCEITO_CANAL_SOB_A_VISEIRA.md`](brand/CONCEITO_CANAL_SOB_A_VISEIRA.md) — posicionamento, identidade visual, os 3 estilos oficiais (`A`, `B`, `C`) e regras permanentes de QA.
- **Manual Técnico de Produção (Padrão Ouro EP01):** [`brand/MANUAL_PRODUCAO_ESTILO_C.md`](brand/MANUAL_PRODUCAO_ESTILO_C.md) — proporção exata de takes (`~30% Remotion` + `~30% Vídeos Reais` + `~40% Fotos Reais`), pipeline passo a passo, anti-logo F1 / varredura de 1s anti-replay, anti-flicker Remotion e checklist obrigatório de 10 pontos.
- **Guia Visual Noir 2.5D (`Ref-01`):** [`brand/ESTILO_REF01_NOIR_25D.md`](brand/ESTILO_REF01_NOIR_25D.md).

## Arquitetura Oficial (`Estilo C`)
1. **Pesquisa & Packaging (`scripts/yt_research.py`, `skills/yt-research-pack/`):** Mineração gratuita de outliers (`>= 2,0x`), fórmulas de título, conceitos de thumbnail `1280x720` e auditoria `yt-package`.
2. **Roteiro, Fonética & Áudio (`Gemini 2.5 Flash TTS — Algenib`):** 3–5 blocos contínuos com dicionário fonético PT-BR, zero `silenceremove` mid-speech, masterização em `-14 LUFS` / `-1,3 dBTP` e timestamps exatos por palavra via `faster-whisper`.
3. **Coleta Real & Animações Autorais:**
   - **Remotion (`templates/remotion/`):** `EP01BrawnGP16x9.tsx` (`16:9`), `NoirDiorama9x16.tsx` (`9:16`), `EditorialCollage.tsx` — paleta Vermelho F1 + Carbono Preto e Noir Obsidiana + Âmbar, validados contra flicker frame-a-frame.
   - **Vídeos Reais (`yt-dlp` via Colab):** Recorte superior `>= 1,21x` (`y=0`) + varredura visual de 1 em 1 segundo (zero logos F1, zero wipes de replay, zero texto em inglês).
   - **Fotos Reais `16:9` HD:** Ken Burns sub-pixel OpenCV, ancoragem superior em retratos (zero rostos cortados) e zero repetições garantido por `assert`.
4. **Montagem Frame-Locked (`videos/V00X_<Slug>/`):** Exact integer frame counts (`0,000s` drift), tarjas PT-BR dinâmicas, grade visual QA de todos os takes, capítulos sincronizados e upload estruturado no Google Drive (`Sob_a_Viseira/`).

## Episódio Oficial de Referência (EP01 — Aprovado)
- **Pasta:** `videos/V004_EP01_Brawn_GP_2009_1_Libra/`
- **Título (`44 chars`, fórmula `#1` — `8,23x`):** *Por Que Este Carro Genial de 2009 Foi Banido*
- **Entregáveis:** `04_entregaveis_16x9/EP01_Brawn_GP_2009_EstiloC_16x9.mp4` (`375,40s`, `40 takes únicos`), `EP01_thumbnail_1280x720.png` e `seo_and_chapters.md`.
