# Fórmula Contada — F1 Documentary Video Factory

Fábrica automatizada e reutilizável para produção de documentários investigativos de Fórmula 1 em alta retenção (**100% FOM-Free** — zero clipes de transmissão oficial), combinando **HyperFrames (Canvas 2D)**, **Remotion (React/TS)**, **FFmpeg**, **edge-tts**, **OpenF1 + Jolpica-F1** e o workflow do `youtube-agent-skill`.

## Arquitetura da Pipeline

1. **Pesquisa & Pacote (`research/`, `episodes/EPXX/01_package/`)**: Mineração de outliers, validação de título + thumbnail (1280x720) e `hookscore`.
2. **Roteiro & Dados (`episodes/EPXX/02_script/`)**: Roteiro PT-BR (pronto para dublagem EN), telemetria real (OpenF1 + Jolpica-F1), assets licenciados CC (Wikimedia Commons) e `scene_plan.json` validado por JSON Schema.
3. **Áudio & Timestamps (`scripts/build_audio.py`)**: Narração neural (`pt-BR-AntonioNeural`) com timestamps por palavra, corte de silêncios (`deadair.py`), geração de `subtitles.srt` e síntese procedural 100% royalty-free de BGM e SFX.
4. **Renderização em Chunks (`scripts/render_chunks.py`)**:
   - **HyperFrames (Canvas 2D):** 6 blocos reutilizáveis (`mapa`, `card_financeiro`, `timeline`, `foto_paralaxe`, `manchete`, `capitulo`).
   - **Remotion (React/TS):** Templates data-driven (`TelemetriaFastF1`, `ChartRace`, `LowerThird`, `Shorts9x16`).
   - **FFmpeg Ken Burns:** Movimento editorial suave em fotos CC de alta resolução.
   - **Offload Google Colab:** `scripts/colab_render_offload.ipynb` pronto para renderização em GPU no Colab conectado ao Drive.
5. **Masterização & Shorts (`scripts/master_and_package.py`)**:
   - Concatenação lossless dos chunks (`1920x1080`, `30fps` CFR, `yuv420p`).
   - Mixagem com **sidechain ducking** automático (BGM abaixa sob a voz) + normalização `-14 LUFS` / `-1.5 dBTP`.
   - Derivação de **3 Shorts verticais `9:16`** (`1080x1920`, `30–50s`) com legendas cinéticas sincronizadas.
   - Geração da **Tabela de Direção** (`direction_table.md`), capítulos YouTube (`chapters.txt`) e `seo_metadata.json`.

## Identidade Visual (`brand/style-guide.json`)

- **Fundo Carbono:** `#0B0D10`
- **Vermelho F1:** `#E10600`
- **Branco Editorial:** `#F4F5F7`
- **Destaque Financeiro:** `#D4AF37`

## Como Rodar um Episódio

```bash
# 1. Validar schemas
.venv/bin/python scripts/validate_schemas.py --all

# 2. Gerar narração, timestamps, BGM e SFX (M4)
.venv/bin/python scripts/build_audio.py EP01

# 3. Renderizar chunks + screenshots de QA (M5)
.venv/bin/python scripts/render_chunks.py EP01

# 4. Masterizar vídeo 16:9, 3 Shorts 9:16, tabela de direção e SEO (M6)
.venv/bin/python scripts/master_and_package.py EP01

# 5. Rodar suíte E2E
.venv/bin/python tests/e2e/run_e2e.py
```

## Episódio Piloto (EP01)

- **Título:** *A Demissão de R$ 600M na F1: Horner, Pérez e Ricciardo*
- **Master 16:9 + 3 Shorts 9:16:** Publicados na pasta `Formula_Contada_Factory/EP01/` no Google Drive.
