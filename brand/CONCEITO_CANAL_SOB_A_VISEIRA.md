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

## 3. Os 3 Estilos Visuais Oficiais do Canal (`A`, `B` e `C`)

O **Sob a Viseira** opera com **3 estilos visuais oficiais** intercambiáveis conforme o tom de cada pauta:

### Estilo A — Colagem Editorial Cinética (`video-ref.mp4`)
- **Referência & Composição:** `EditorialCollage.tsx` (`9:16`) e `HookEP01_16x9.tsx` (`16:9`).
- **Visual:** Alta energia editorial — fundo `#0B0D12` / `#1C33D8` com retícula branca / papel creme `#EFE9DC`, destaque amarelo `#FFD400` e etiquetas vermelhas `#E5262C`, recortes P&B com *rim-light* + *feather* orgânico, rig facial MediaPipe, chicotes (*whip-pan*) e legendas palavra por palavra em `Plus Jakarta Sans 800`.
- **Uso ideal:** Shorts explosivos (20–28s), curiosidades ("O que A e B têm em comum?"), listas rápidas e blocos de dados/números.

### Estilo B — Noir 2.5D Documentary Diorama (`Ref-01`)
- **Referência & Composição:** `NoirDiorama9x16.tsx` e dossiê [ESTILO_REF01_NOIR_25D.md](ESTILO_REF01_NOIR_25D.md).
- **Visual:** Cinema noir investigativo — obsidiana `#07080A`, luz quente âmbar `#D89A4B`, vermelho neon `#D92329`, **Rack Focus ao vivo em 2.5D** entre personagens em planos Z distintos, mesa física em perspectiva com Polaroids e etiquetas manila, datas gigantes vermelhas atrás do sujeito, blueprints inclinados com anel de alerta, legendas condensadas contidas (`Oswald` 2–4 palavras no terço inferior) e callouts monoespaçados `[ TEXTO ]` com linha-guia.
- **Uso ideal:** Bastidores sombrios, conspirações de paddock, rivalidades pessoais, decisões milionárias e confrontos dramáticos.

### Estilo C — Híbrido Documental de Pista (`A + B + B-Rolls Reais de Corrida`)
- **Conceito:** Fusão oficial dos **Estilos A e B** integrada a **B-rolls reais de corridas, pit stops, largadas e paddock** (domínio público / YouTube via `yt-dlp`, sempre pré-inspecionados frame a frame antes do render e tratados com color grade coerente + vinheta + cortes no beat).
- **Estrutura típica em vídeo longo (`16:9`, 8–12 min):**
  - **0–45s (Hook):** Estilo A ou B de alto impacto + flashes rápidos de B-roll real de pista.
  - **Desenvolvimento:** Alternância dinâmica entre **B-rolls reais de corrida** (contexto de pista), **Estilo A** (telemetria, gráficos, números financeiros e comparações) e **Estilo B** (confrontos de bastidor em Rack Focus, documentos na mesa e viradas dramáticas).
- **Uso ideal:** Episódios longos principais (`16:9`) e Shorts documentais premium (`9:16`).

### Identidade de Marca (`00_BRAND/LOGOS_E_BANNER/`)
- **Logo Oficial (`sob_a_viseira_logo_1024x1024.png`):** Capacete de F1 inspirado no clássico capacete brasileiro do Senna (amarelo `#FFD400`, verde `#009C3B`, azul `#002776`) integrado a pista em S com zebras brasileiras e reflexo de curva sob a viseira.
- **Banner YouTube (`sob_a_viseira_banner_2560x1440.png`):** Mesma identidade visual com área segura centralizada para TV, desktop e mobile (`1546x423`).

---

## 4. Identidade Sonora & Ritmo
- **Voz Oficial:** **Gemini 2.5 Flash TTS — `Algenib`** (timbre grave cinematográfico):
  - **Estilo A (Shorts rápidos):** `atempo=1.18` (~175 WPM), pausas `> 0,35s` reduzidas.
  - **Estilo B (Noir 2.5D):** `atempo=1.12–1.24` (~150–155 WPM), cadência grave e pausada + trilha em 3 atos (pulso tenso → pad orquestral no confronto → *BRAAM* na virada).
  - **Estilo C (Longos `16:9` híbridos):** `atempo=1.14` (~160 WPM) + som ambiente real de motores/pista sob os B-rolls.
- **Sincronia:** Alinhamento preciso de frases/palavras (Whisper / Gemini timestamps).
- **Masterização:** Mixagem com *ducking* automático e normalização final **`-14 LUFS`** / `-1.3 a -1.5 dBTP` (`AAC 192k`, `48 kHz`).

---

## 5. Formatos & Cadência
- **1 Vídeo Longo por semana (`16:9`, `1920x1080`, `30fps`, 8–12 min):** Preferencialmente no **Estilo C (Híbrido A + B + B-rolls de corrida)**.
- **3 Shorts por semana (`9:16`, `1080x1920`, `30fps`, 25–45s):** Alternando **Estilo A** (Colagem Editorial), **Estilo B** (Noir 2.5D) e **Estilo C** (com B-rolls reais de pista).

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

---

## 8. Regras Obrigatórias de Qualidade & QA (Padrão Fixo para Todos os Vídeos)

1. **Enquadramento Portrait-Safe (`ZERO rostos cortados`):**
   - Nenhuma foto vertical ou quadrada (`aspect < 1.28`) pode sofrer *center-crop* em tela cheia `16:9`.
   - Toda foto vertical/quadrada entra automaticamente no modo **Retrato Documental em Estúdio** (fundo desfocado escurecido em `16:9` + retrato inteiro sem corte de cabeça/olhos, borda editorial fina e movimento sub-pixel suave).
   - Obrigatório gerar e inspecionar visualmente `03_assets_e_qa/photo_framing_qa.jpg` (frame central de todos os planos fotográficos) antes do upload.
2. **Sincronia 100% Travada no Áudio Final (`Beat-Locked Sync`):**
   - A timeline visual **sempre** é calculada após a aprovação da faixa de áudio final, usando os timestamps reais falados extraídos do áudio definitivo (`v2_beats.json` / Whisper).
   - Se o áudio for regenerado, a timeline visual e os capítulos do YouTube **devem** ser recalculados automaticamente.
3. **Padrão Vocal `Algenib` PT-BR (Zero picotes, Zero sotaque inglês):**
   - **Proibido** usar `silenceremove` no meio das frases (causa voz picotada). Remover apenas silêncio inicial/final (`-50dB`).
   - Gerar em poucos blocos longos nivelados individualmente em `-16 LUFS` antes da mixagem final (`-14 LUFS`, `LRA <= 4.5 LU`) para manter timbre uniforme do início ao fim.
   - Passar todo roteiro pelo **dicionário fonético PT-BR** antes do TTS (`padóque`, `carga aerodinâmica`, nomes estrangeiros adaptados) para evitar *code-switching* para inglês.
4. **Paleta Coerente com F1:**
   - Priorizar **Vermelho F1 + Carbono Preto**, **Noir Obsidiana + Âmbar** e **Creme/Arquivo** (evitar fundos azuis chapados fora de contexto).
5. **Zero Repetição & Zero B-roll Fora de Contexto:**
   - Trava obrigatória em código (`assert`): **nenhuma foto**, **nenhuma animação Remotion** e **nenhum trecho de vídeo** pode ser repetido no mesmo episódio.
   - Sempre usar imagens e vídeos reais da equipe/temporada narrada (baixados via `yt-dlp` no Google Colab quando necessário, encerrando a sessão imediatamente após o download).
6. **Limpeza de Transmissão (`ZERO logo F1 / ZERO texto em inglês`):**
   - Todo clipe de corrida/arquivo de transmissão deve receber recorte superior (`scale >= 1.21x` ancorado em `y=0`) removendo os `~17%` inferiores (logo `F1`, badges de GP e barras de texto em inglês). Em planos com legendas maiores (ex.: pódio), aplicar zoom focado (`>= 1.45x`) nos sujeitos principais.
   - Evitar cortes consecutivos no mesmo cenário/ângulo de câmera — alternar pista aberta, pit wall/boxes, onboard e comemoração/pódio.
7. **Estabilidade de Frame no Remotion (`ZERO tremor/flicker`):**
   - Checar automaticamente `mean(abs(f[t] - f[t+1]))` em todos os clipes Remotion gerados (se `d(t, t+1) > 2.5` enquanto `d(t, t+2) < 1.0`, indica alternância par/ímpar de render paralelo — re-renderizar imediatamente com `--concurrency=1`).

