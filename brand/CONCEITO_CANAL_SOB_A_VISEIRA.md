# Conceito Oficial do Canal — **Sob a Viseira**

> **Tagline:** *Histórias ocultas da Fórmula 1.*  
> **Handle oficial sugerido:** `@SobAViseira`  
> **Idioma principal:** Português (PT-BR), com estrutura pronta para dublagem em Inglês (`en-US`).

---

## 1. Posicionamento e Promessa de Valor
A maioria dos canais de Fórmula 1 comenta o que já aconteceu na transmissão de domingo ou repete fofoca rasa de paddock. O **Sob a Viseira** entra onde as câmeras oficiais não mostram: **o dinheiro por trás das decisões, os contratos milionários, a política de bastidores, a engenharia que virou campeonatos e o lado humano de quem vive a 340 km/h.**

- **O que o espectador sente ao assistir:** *"Eu achava que conhecia essa história da F1, mas nunca tinha visto os números e bastidores reais desse jeito."*
- **Diferencial visual:** Estética de **colagem editorial investigativa em movimento** (100% Remotion — recortes P&B com retícula, rig facial automático via MediaPipe, números gigantes gastos, documentos reais, carimbos, telemetria oficial OpenF1/Jolpica e zero cara de slide corporativo).

---

## 2. Pilares de Conteúdo (4 Verticais de Alto CTR)
1. **Dinheiro & Bastidores Bilionários:** demissões milionárias, salários fora do teto de gastos, patrocínios ocultos, balanços oficiais (*UK Companies House*).
2. **Rivalidades, Traições & Viradas Históricas:** choques de ego que mudaram a história do automobilismo (ex.: *Ferruccio Lamborghini vs. Enzo Ferrari*, *Senna vs. Prost*, *Horner vs. Wolff*).
3. **Telemetria & Engenharia Oculta:** onde os milésimos realmente desaparecem (dados reais via OpenF1 e Jolpica-F1 traduzidos em história humana).
4. **Decisões que Custaram Títulos:** erros de pit wall, trocas de pilotos e cláusulas contratuais que decidiram campeonatos.

---

## 3. Identidade Visual Oficial (`00_BRAND/`)
- **Paleta Editorial (máx. 5 tokens fixos):**
  - **Carbono Estúdio (Fundo):** `#0B0D12`
  - **Azul Royal Editorial (com retícula branca):** `#1C33D8`
  - **Creme Papel / Arquivo:** `#EFE9DC`
  - **Vermelho F1 / Carimbos / Etiquetas:** `#E5262C`
  - **Amarelo Destaque / Números Financeiros:** `#FFD400`
- **Tipografia:**
  - **Display / Números Gigantes (textura gasta `feTurbulence`):** `Archivo 900`
  - **Legendas / Editorial:** `Plus Jakarta Sans 800`
  - **Dados / Telemetria:** `JetBrains Mono`
- **Assets oficiais prontos em `00_BRAND/`:**
  - `sob_a_viseira_logo_1024x1024.png` — Ícone de perfil (`1024x1024`)
  - `sob_a_viseira_banner_2560x1440.png` — Banner do YouTube (`2560x1440`, texto 100% dentro da área segura desktop/mobile `1546x423`)

---

## 4. Identidade Sonora & Ritmo
- **Voz Oficial:** **Gemini 2.5 Flash TTS — `Algenib`** (timbre grave cinematográfico), com cortes de silêncio `> 0,35s` → `0,20s`:
  - **Shorts (`9:16`, 20–28s):** `atempo=1.18` (ritmo explosivo, 60–75 palavras).
  - **Longos (`16:9`, 8–11 min):** `atempo=1.13–1.14` (ritmo ágil sem cansar).
- **Sincronia:** 100% alinhado palavra por palavra no **Whisper** (Colab).
- **Masterização:** Mixagem com *sidechain ducking* automático, SFX alinhados pelo ataque e normalização final **`-14 LUFS`** / `-1.5 dBTP` (`AAC 192k`, `48 kHz`).

---

## 5. Formatos & Cadência
- **1 Vídeo Longo por semana (`16:9`, `1920x1080`, `30fps`, 8–11 min):** Padrão editorial híbrido (35% colagem Remotion + 50% storytelling fotográfico sub-pixel liso + 15% clipes reais curados a dedo).
- **3 Shorts por semana (`9:16`, `1080x1920`, `30fps`, 20–28s):** Padrão **`EditorialCollage`** ("O que A e B têm em comum?" / pílulas de bastidores).

---

## 6. Bio / Descrição Pronta para o YouTube Studio
> **Sob a Viseira** revela o que as câmeras da transmissão não mostram na Fórmula 1: os contratos milionários, os bastidores bilionários, as rivalidades históricas e a telemetria real por trás de cada decisão que mudou um campeonato.  
>  
> Documentários curtos e longos baseados em dados reais, balanços oficiais e fontes verificadas — direto ao ponto, sem fofoca vazia.  
>  
> Novos vídeos toda semana. Inscreva-se e levante a viseira.

---

## 7. Padrão de Organização: **1 Pasta por Vídeo**
Cada vídeo novo nasce isolado dentro de `VIDEOS/<ID>_<Slug>/` (tanto no repositório quanto no Google Drive) usando o comando:
```bash
.venv/bin/python scripts/new_video.py V003_Nome_Do_Video --format 16x9 --drive
```
Estrutura padronizada em 5 subpastas por vídeo:
1. `01_brief_e_fontes/` — `BRIEF.md`, fatos verificados, `SOURCES.md` (licenças obrigatórias)
2. `02_roteiro_e_audio/` — roteiro final, narração `Algenib`, `words.json` (Whisper)
3. `03_assets_e_qa/` — fotos originais, recortes `rembg`, `rigs.json` (MediaPipe), QA magenta & grade de cenas
4. `04_entregaveis_16x9/` — vídeo master `16:9`, thumbnail `1280x720`, `seo_metadata.json`, capítulos e `.srt`
5. `05_shorts_9x16/` — cortes verticais `9:16` (20–28s) + comparações
