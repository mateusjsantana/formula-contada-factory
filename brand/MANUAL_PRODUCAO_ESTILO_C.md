# Manual Técnico de Produção — Padrão Ouro **Sob a Viseira** (`Estilo C`)

> **Referência Aprovada:** `V004_EP01_Brawn_GP_2009_1_Libra` (*Por Que Este Carro Genial de 2009 Foi Banido* — `375,40s`, `40 takes únicos`, `1920x1080`, `30fps`, `-13,8 LUFS`).  
> **Regra Geral:** Todo novo vídeo longo (`16:9`) do canal deve seguir exatamente esta arquitetura, estas proporções visuais e todos os portões de QA listados abaixo antes de ser entregue no Google Drive.

---

## 1. Estrutura Visual Oficial (`Estilo C` — Fórmula de 3 Camadas)

Cada episódio longo (**`8m 15s – 9m 30s`**, ideal para desbloquear anúncios *mid-roll* no YouTube e igualar a faixa de maior retenção dos outliers do nicho, com ritmo médio de **1 corte a cada 9–12 segundos**, cerca de **42 a 50 takes únicos**) combina exatamente **3 camadas visuais** — **sem nenhuma repetição de asset**:

| Camada | Proporção Alvo | Função Narrativa | Padrão Técnico Obrigatório |
| :--- | :---: | :--- | :--- |
| **1. Animações Autorais Remotion** | **~30%** (10–14 cenas) | Hook Noir 2.5D, números gigantes, gráficos/mapas, blueprints técnicos (ex.: difusor), colagens de personagens, tribunal/viradas em Rack Focus, payoff financeiro e CTA final | `1920x1080`, `30fps`, `CRF 18`, paleta **Vermelho F1 + Carbono Preto** ou **Noir Obsidiana + Âmbar**, render estável (`--concurrency=1` se houver risco de flicker) |
| **2. Vídeos Reais de Corrida / Paddock** | **~30%** (10–14 trechos) | Largadas, ultrapassagens, onboard, pit wall, boxes, pódios e comemorações reais da temporada/equipe narrada | Baixados via `yt-dlp` no **Google Colab** (`colab exec -f`), recorte superior `>= 1.21x` (zero logo F1), **varredura obrigatória de 1 em 1s** (zero wipes de replay com logo F1 / zero texto em inglês) |
| **3. Fotos Reais de Arquivo (`16:9` HD)** | **~40%** (15–20 fotos) | Contexto histórico da fábrica, carros específicos do ano narrado, chefes de equipe, pilotos e rivais citados na frase exata | Fotos reais `16:9` horizontais do ano/equipe corretos, OpenCV Ken Burns sub-pixel suave, enquadramento superior (`bias=0.0` em retratos/rostos), vinheta cinema e tarja PT-BR limpa |

### Regra de Ouro de Coerência Narrativa & Personalidades
- **100% de aderência visual à frase falada:** Se o narrador cita a **Honda (2008)**, entra foto/vídeo real da **Honda 2008** (jamais B-roll genérico de outra equipe). Se cita **Red Bull / Vettel**, entra **Red Bull 2009**. Se cita **Mercedes**, entra **Mercedes 2010**.
- **REGRA INEGOCIÁVEL DE PERSONALIDADES (ZERO PREGUIÇA):** Toda vez que o roteiro citar **qualquer pessoa pelo nome** (piloto, pai, namorada/esposa, chefe de equipe, engenheiro, bilionário — ex.: *Kelly Piquet, Jos Verstappen, Nelson Piquet, Richard Branson, Lando Norris, Daniel Ricciardo, Adrian Newey*), **É OBRIGATÓRIO buscar e exibir uma foto real reconhecível do rosto/pessoa dela no segundo exato em que ela é mencionada** (em full-bleed `16:9` ou em Polaroid editorial VOX se o retrato for vertical). **PROIBIDO** substituir uma personalidade citada por uma foto genérica de carro antigo!
- **Trava automática em código (`assert`):** O script de montagem (`assemble_*.py`) **deve** abortar a execução se qualquer foto, cena Remotion ou trecho de vídeo aparecer mais de 1 vez no mesmo episódio.

---

## 2. Pipeline Passo a Passo (Do Zero ao YouTube Studio)

### Fase 1 — Pesquisa & Packaging Orientados a Outliers (`sob-a-viseira-yt-research`)
1. Rodar `scripts/yt_research.py` (`scan`, `titles`, `trends`) + skills `yt-research-pack` (`title-formulas`, `thumbnail-concepts`, `video-ideation`, `comment-mining`).
2. Escolher o tema e o título com maior *outlier score* (`40–55 caracteres`, curiosidade concreta, sem clickbait vazio).
3. Validar título + thumbnail juntos via `yt-package`:
   - **Thumbnail `1280x720` PNG:** Pessoa real protagonista (sem confundir o rosto!) + carro/elemento técnico + logo da equipe quando relevante + **no máximo 2–3 palavras** complementares que **não** repitam o título.
4. Criar a pasta isolada do episódio (`videos/V00X_<Slug>/`) com as 5 subpastas padrão (`01_brief_e_fontes`, `02_roteiro_e_audio`, `03_assets_e_qa`, `04_entregaveis_16x9`, `05_shorts_9x16`) localmente e no Google Drive.

### Fase 2 — Roteiro, Dicionário Fonético & Áudio Master (`Gemini 3.8 Flash TTS`)
1. **Regra dos 30s Anti-Hook-Leak (OBRIGATÓRIA — Lição Analytics EP01):**
   - **PROIBIDO** usar sumário/índice no início (*"Nos próximos minutos, você vai ver X, Y e Z..."*) — isso gerou queda de `47,6%` nos primeiros 30s do EP01.
   - `0:00–0:12`: gancho direto + número/conflito chocante; **`0:12` em diante: entrar imediatamente dentro da história real**.
   - **Ritmo visual nos primeiros 30s:** cortes a cada **3–4 segundos** (jamais segurar 1 única cena Remotion parada por 10–16s na abertura).
   - **Estrutura narrativa (6 atos):** Gancho + Entrada Imediata (`0:00–0:30`) → Setup/Crise → Segredo Técnico/Financeiro → Choque na Pista/Bastidores → Virada Humana → Payoff + CTA (`Últimos 10–15s`).
2. **Dicionário Fonético PT-BR obrigatório antes do TTS:** Substituir termos que induzem sotaque inglês no TTS (`paddock` → `padóque`, `downforce` → `carga aerodinâmica`, `Brawn GP` → `Bráun Gê Pê`, `Ross Brawn` → `Róss Bráun`, `Jenson Button` → `Jênson Bâton`, `Vettel` → `Fétel`, `Brackley` → `Brécli`, etc.).
3. **Síntese Vocal (`models/gemini-3.8-flash-tts` — voz `Algenib`):**
   - **REGRA CRÍTICA GEMINI 3.8 TTS:** Enviar **APENAS o texto puro falado em PT-BR** dentro de `contents` (jamais colar prompt de direção como *"Narre em português..."* dentro de `parts[0].text`, pois o 3.8 lê o prompt em voz alta, e ele rejeita `systemInstruction`). Sempre rodar `assert` no Whisper verificando zero vazamento de instrução!
   - Gerar em **poucos blocos contínuos longos** (3 a 5 blocos) para travar o timbre e evitar oscilações entre frases.
   - **PROIBIDO** usar `silenceremove=stop_periods=-1` no meio da fala (causa voz picotada). Cortar apenas silêncio inicial/final em `-50 dB`.
   - Nivelar cada bloco individualmente em `-16 LUFS` antes da concatenação com respiro natural (`0,25–0,40s` entre atos).
4. **Masterização Final:** BGM em 3 atos com *sidechain ducking* suave sob a voz → normalização final **`-14 LUFS` (±0,3)**, **`-1,3 dBTP`**, **`LRA <= 4,5 LU`**, `48 kHz` (`AAC 192k` no MP4).
5. **Sincronia Exata por Palavra (`faster-whisper`):**
   - Extrair `whisper_segments.json` diretamente do áudio master aprovado (pipando `ffmpeg -f f32le -ac 1 -ar 16000` para o `WhisperModel("base", device="cpu", compute_type="int8")`).
   - **Nunca** estimar tempos à mão ou usar timestamps antigos se o áudio mudar.

### Fase 3 — Coleta de Vídeos Reais via Google Colab (`yt-dlp`) & Fotos Reais
1. **Vídeos reais de corrida (`yt-dlp` no Colab):**
   - Usar `colab exec -s <sessao> -f script.py` + `colab download` (o IP do Colab baixa 720p/1080p sem bloqueio 403/SABR).
   - **OBRIGATÓRIO:** Envolver sempre com `trap 'colab stop -s <sessao>' EXIT` e verificar `colab ls` = `0 sessões ativas` logo após o download.
2. **Inspeção Obrigatória Início-ao-Fim (`Anti-Logo de Replay` & `Anti-Outro de Canal` — Lições EP01 `3:41` e EP02 `5:25`):**
   - **Trava em código (`assert` obrigatório):** **NUNCA** usar os primeiros `4s` nem os **últimos `12s`** de qualquer vídeo baixado do YouTube (`ss + dur <= src_dur - 12.0`), onde ficam vinhetas de abertura e telas de `"SUBSCRIBE FOR MORE"` / outros canais.
   - **Auditoria visual obrigatória de 5 pontos (`2%, 25%, 50%, 78%, 97%`) em 100% dos clipes `vid`** (gerar e inspecionar visualmente `all_vids_5pt_audit.jpg` antes do upload — **jamais** inspecionar apenas o frame central!).
   - **Rejeitar ou cortar fora** qualquer segundo que contenha:
     - **Tela final/outro de outro canal** (ex.: `"SUBSCRIBE FOR MORE"`, `@handle`, cards finais);
     - **Vinheta/wipe de replay com logo da Fórmula 1** passando no meio do clipe;
     - **Texto em inglês** na tela (se for cena indispensável como pódio, aplicar zoom `>= 1.45x` ancorado nos sujeitos cortando 100% da barra de texto).
3. **Recorte Anti-Logo Padrão em Todos os Clipes de Corrida (`vid`):**
   - Aplicar `scale=2320:1306:force_original_aspect_ratio=increase,crop=1920:1080:(iw-1920)/2:0` (zoom `1,21x` ancorado no topo `y=0`), eliminando os `17,3%` inferiores onde ficam o logo `F1` e o badge do GP (`BRAZIL 2009`, `AUSTRALIA 2009`).
   - Alternar sempre os cenários/ângulos entre cortes consecutivos (pista aberta → pit wall/boxes → onboard → pódio/parque fechado).
4. **Fotos Reais de Arquivo (`photo`):**
   - Preferir fotos horizontais `16:9` (`>= 1280px` de largura) da equipe/ano exatos.
   - Usar `bias = 0.0` (topo ancorado) em fotos com rostos/pessoas para **zero cabeças cortadas**; se uma foto indispensável for vertical (`aspect < 1.28`), usar obrigatoriamente o **Modo Retrato Documental em Estúdio** (fundo desfocado `16:9` + foto inteira sem corte).
   - Conferir visualmente `real_photos_qa.jpg` para descartar imagens de anos/equipes erradas antes da montagem.

### Fase 4 — Animações Remotion (`templates/remotion/`)
1. **Composições Oficiais & Paleta:**
   - **Editorial de Dados / Colagem (`F1RedCarbonBg`):** Fundo Vermelho F1 + Carbono Preto (`#B8141B` → `#52090D` → `#0B0809`) com retícula sutil — **zero fundos azuis chapados** fora de contexto.
   - **Noir 2.5D (`Ref-01`):** Obsidiana `#07080A` + luz quente âmbar `#D89A4B` + vermelho `#D92329`, *Rack Focus* ao vivo em planos Z, mesa física 2.5D com Polaroids e documentos, carimbos (`100% LEGAL`, `£1`) e blueprints técnicos com callouts `[ TEXTO ]`.
   - **Imagens & Recortes (`ZERO recorte fatiado amador`):** Nunca usar recortes com ombro/cabeça/orelha cortados na reta flutuando sobre fundo liso. Preferir **imagens editoriais full-bleed `16:9` de estúdio** (sujeito 100% inteiro no terço esquerdo + área escura limpa à direita) com os títulos e números animados do Remotion aplicados **diretamente sobre a imagem** com zoom Ken Burns suave.
   - **Grão de Filme:** Usar `grain_tile.png` estático leve (nunca SVG `feTurbulence` em CPU).
2. **Estabilidade de Frame Obrigatória (`Anti-Tremor` — Lição do EP01 `4:11`):**
   - Renderizar sempre com `--concurrency=1 --port=3111` e rodar checagem automática de diferença pixel-a-pixel nos frames `60, 61, 62` (`d12 < 2.5`).

### Fase 5 — Montagem Frame-Locked & Visual Limpo (SEM Legendas nos Vídeos Longos)
1. **Sincronia com Drift Zero (`0,000s`):**
   - Calcular para cada take o número exato de frames inteiros: `n_frames = round(end_s * 30) - round(start_s * 30)`.
   - Passar `-frames:v <n_frames>` no FFmpeg em 100% dos takes, converter para MPEG-TS (`h264_mp4toannexb`) e concatenar com `-movflags +faststart`.
2. **Vídeos Longos (`16:9`) 100% LIMPOS — SEM Legendas / Tarjas Inferiores (Decisão Permanente):**
   - **NÃO colocar legendas nem tarjas de texto (`Lower-Third` / `LowerCaption`) sobre fotos e B-rolls nos vídeos longos `16:9`** — elas poluem e atrapalham a imersão documental.
   - Manter a tela limpa, cinematográfica e respiro visual; textos/números aparecem **apenas integrados ao design das cenas Remotion de estúdio** (quando agregam dados concretos).

---

## 3. Checklist Obrigatório de QA (Portão de Aprovação Antes do Upload)

Nenhum vídeo é marcado como pronto ou entregue no Drive sem passar nos **10 itens** abaixo:

- [ ] **1. Zero Repetições (`assert` em código):** 0 fotos repetidas, 0 cenas Remotion repetidas, 0 clipes de vídeo repetidos.
- [ ] **2. Abertura Anti-Hook-Leak (0–30s):** Zero sumário (*"nos próximos minutos..."*), entrada direta na história aos `0:12`, cortes visuais a cada `3–4s`.
- [ ] **3. Sincronia Whisper (`0,000s` drift):** `duracao_video == duracao_audio` (`±0,05s`) e capítulos do `seo_and_chapters.md` batendo exatamente com os cortes dos atos.
- [ ] **4. Zero Logos F1, Zero Outros & Auditoria 5-Pontos:** Todos os clipes `vid` respeitam `ss >= 4s` e `ss + dur <= src_dur - 12s`, crop `1.21x` (`y=0`) e auditoria visual `all_vids_5pt_audit.jpg` (`2%, 25%, 50%, 78%, 97%`).
- [ ] **5. Zero Textos em Inglês & Zero Recortes Amadores:** Nenhum texto em inglês em B-rolls; todas as cenas Remotion em full-bleed de estúdio.
- [ ] **6. Vídeos Longos `16:9` Sem Legendas/Tarjas:** Tela cinematográfica limpa em 100% das fotos e B-rolls.
- [ ] **7. Zero Tremor no Remotion:** Verificação automatizada `d12 < 2.5` em todas as cenas Remotion no MP4 final.
- [ ] **8. Áudio PT-BR Limpo (`Gemini 3.8 Flash TTS`):** Zero picotes mid-speech, timbre uniforme, pronúncia PT-BR correta, `-14 LUFS` / `-1,3 dBTP`.
- [ ] **9. Shorts `9:16` na Zona Segura Elevada:** Legendas cinéticas em `y = 1230` (mínimo `550px` acima da borda inferior) e CTA em `y = 1430` — zero corte pela UI do YouTube Shorts no celular.
- [ ] **10. Higienização & Sync:** `0` sessões ativas no Google Colab (`colab ls`), idioma `pt-BR` (áudio e texto) no YouTube Studio, arquivos no Drive e scripts commitados no GitHub.

---

## 4. Padrão Obrigatório para Shorts (`9:16`) — Validação com Skills (`SEMPRE`)

**PROIBIDO** cortar trechos soltos do meio do vídeo longo sem contexto. Todo Short do canal **deve** passar obrigatoriamente pelas 3 skills antes de qualquer renderização:

1. **`yt-shorts` (Seleção & Autonomia Narrativa):**
   - O Short precisa **sobreviver 100% sozinho** para quem nunca viu o vídeo longo: **Início autocontido** → **Virada/Prova** → **Fechamento com Loop**.
   - **OBRIGATÓRIO escrever uma NOVA primeira frase** (hook dedicado ao espectador frio do feed de Shorts) e gerar narração contínua própria em **`Gemini 3.8 Flash TTS` (`Algenib` PT-BR)**.
2. **`yt-script` (`hookscore.py`):**
   - Testar opções de abertura (pergunta/lacuna de curiosidade, endereço direto `você`, número concreto e zero spoiler).
3. **`yt-package` (`title.py`):**
   - Validar o par **Título (`<= 40 caracteres`, meta `100/100`) + Texto de Tela (`0–2,8s`, palavras diferentes do título)**.
4. **Zona Segura Mobile (`1080x1920`) — OBRIGATÓRIA:**
   - Janela visual (`seg`/`photo`): `y = 395..1215` (`820px`); Remotion (`rem`): `y = 500..1108` (`608px`).
   - **Legendas cinéticas:** **`y = 1230`** (nunca abaixo de `1250` — garante `>= 550px` livres acima do rodapé da UI do YouTube Shorts).
   - **CTA final:** **`y = 1430`** (`>= 400px` acima do rodapé).
   - **Sempre** revisar a tira visual de QA antes do upload.



---

## 13. Premissas Permanentes V5.3 (Consolidado no EP05 V3 — 15 Dez 2026)

1. **Sequência Editorial de 3 Fotos Reais em Fundo Preto para Batidas / Incidentes / Momentos-Chave (OBRIGATÓRIO):**
   - Sempre que o roteiro citar um incidente, batida ou momento específico de corrida (ex.: *colisão Hamilton vs. Leclerc no México e em Las Vegas*), **NUNCA** usar foto genérica da cidade ou B-roll aleatório.
   - Baixar **3 fotos editoriais reais do acontecimento** (imprensa oficial/agências), auditá-las visualmente e montar em **Remotion VOX sobre fundo preto/dark kraft** com efeito flash fotográfico, zoom suave, legenda editorial e **crédito visível ao fotógrafo/fonte** no canto inferior direito (seguro contra copyright e com cara de documentário de cinema).
2. **ZERO Polaroids Estáticas em Python — 100% Animações VOX Sincronizadas no Segundo Exato do Whisper:**
   - Toda aparição de personalidade ou linha do tempo histórica deve ser animada em **Remotion VOX** (`18fps` stepped, `wiggle1D`, `computeVoxCamera`, marca-texto amarelo varrendo em tempo real, linha SVG desenhando na tela).
   - **Sincronia semântica obrigatória:** Cada card, carimbo ou segundo personagem dentro de uma cena longa deve disparar exatamente no `frame` correspondente ao timestamp da palavra em `whisper_*_words.json` — nunca antecipar 8–10 segundos antes do narrador falar!
3. **Coerência Absoluta de Equipe no B-Roll:**
   - Em um documentário focado na Ferrari, **ZERO imagens de Red Bull** (nem de pit stops ou fábricas de outras equipes) fora de um comparativo explícito — manter `100%` de coerência visual com a equipe protagonista.
4. **Playbook Oficial de Thumbnails (`brand/THUMBNAIL_PLAYBOOK_F1.md`):**
   - Escolher sempre um dos **12 formatos campeões de 2026** (ex.: `#49 The Center Headline`, `#44 Cutaway + One Word`, `#11 Low to Big Number`, `#12 Red to Green`) e executar no **Nano Banana Pro (`models/gemini-3-pro-image`)**.
5. **Shorts V3 Tela Cheia `9:16` (`25s – 32s`):**
   - Vídeos de corrida/onboard e fotos preenchendo `100%` da tela vertical `9:16`, duração enxuta (`25–32s`), abertura de choque em `0.0s`, pergunta polarizadora nos últimos `3s` e legendas cinéticas em zona segura elevada (`y=1260`, CTA `y=1430`).

---

## 14. Evolução Oficial V6.0 — Cinetic-VOX Motion Design (Consolidado no EP08 — 22 Dez 2026)

> **Referência Aprovada:** `V011_EP08_Mercedes_Antonelli_Wolff_9B` (`116MB`, `366.57s`, `drift=0.0113s`, `23/23` cenas com movimento contínuo, QA visual/motion `PASS`).

1. **Kit Reutilizável (`templates/remotion/src/cinetic/`):** Adaptado de `Leonxlnx/cinetic` (MIT, zero deps npm extras, zero `feGaussianBlur` ou `<canvas>` loops para render rápido em CPU): `motion.ts` (`expoOut`, `settle`, `follow`, `logScale`, `onTwos`, `fmtPtBr`), `camera.tsx` (`<Camera>` 3D + `drift`), `type.tsx` (`RiseWords`, `BarReveal`, `Odometer`, `Marker`, `Scramble`, `TextWindow`), `grounds.tsx` (`TelemetryGrid`, `CuttingMat`, `PaperGrid`, `GhostWord`, `ProgressRail`), `fx.tsx` (`PenMarks`, `LightSweep`, `PhotoDevelop`, `SceneTransitionWrapper`) e `charts.tsx` (`AnimatedBarRace`, `DonutSplit`, `ValuationCurve`, `StatTelemetryGrid`).
2. **Engine Única Data-Driven (`VoxEpisodeEngine.tsx`):** Zero `.tsx` novo por episódio. Todos os 10 templates (`titlestack`, `bar_compare`, `donut_split`, `growth_curve`, `printcutaway`, `topimages`, `photo_sequence`, `card_financeiro`, `timeline`, `bigwords`) são dirigidos exclusivamente por `scene_plan.json` (`schemas/scene_plan.schema.json`). Documentação de props e lições de QA em `templates/remotion/src/cinetic/README.md`.
3. **Motion QA Obrigatório (EP09+):** Além de `pre_qa_gate.py`, gerar prova quantitativa (`mean_diff > 0.25` em 100% das cenas), contact sheet de progressão (`15% / 50% / 85%` em 6 cenas hero) e medir bboxes antes de posicionar `PenMarks`. Em edições de `.tsx`, sempre limpar `bundle/` e cache das cenas afetadas.

