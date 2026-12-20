# REGRAS DO PIPELINE ATUAL — SOB A VISEIRA (`@sobaviseira`)

Documento-mestre consolidado até o **EP05 V3** (Dez/2026). Todo chat novo deve seguir estas regras à risca para replicar o padrão exato aprovado no EP05.

---

## 1. Travas Inegociáveis (V5.3+)
- **Legendas em vídeos longos (`16:9`):** **PROIBIDO** queimar legendas em vídeos longos (decisão explícita do usuário).
- **Legendas em Shorts (`9:16`):** Obrigatórias em estilo cinético, sempre na safe zone elevada **`y=1260`** (660px acima da base) para nunca cortar na UI do YouTube Shorts.
- **Fotos reais obrigatórias:** Toda personalidade citada na narração **DEVE** aparecer com foto real (nunca genérica, nunca omitida — buscar via imprensa/Wikimedia e conferir visualmente).
- **Zero Polaroids estáticas em Python:** Proibido usar colagens/Polaroids estáticas via PIL/OpenCV. 100% dos cards editoriais, timelines e citações devem ser cenas animadas em **Remotion (VOX Editorial + Naomi Cookbook)**.
- **Zero equipe rival no B-roll:** Nunca inserir imagens de outra equipe em vídeo focado em uma escuderia (ex.: zero Red Bull em documentário da Ferrari).
- **Zero lixo visual / direitos autorais:** Proibido usar clipes com legendas embutidas, marcas d'água de canais, placas de texto ou recortes amadores. Todo clipe de vídeo passa por auditoria de 5 pontos (`*_5pt_audit.jpg`).
- **Incidentes e batidas de pista:** Usar obrigatoriamente sequência editorial de **3 fotos reais de imprensa** sobre fundo escuro VOX com flash de câmera e **crédito do fotógrafo/veículo no canto superior direito** (`PhotoSequenceScene`).
- **Tipografia sem sobreposição:** Manter headlines em 1 linha (`whiteSpace: 'nowrap'`), carimbos 100% dentro das bordas da foto e zero colisão entre legenda inferior e crédito superior. Validar **100% dos frames** via `view_file` antes de entregar.
- **Publicação controlada:** **NUNCA** subir ou agendar no YouTube sem ordem explícita do usuário. Sempre enviar primeiro para revisão no Google Drive.

---

## 2. Pesquisa e Roteiro
- **Descoberta de pauta:** Usar `scripts/yt_research.py` (workflow gratuito via `yt-dlp`, sem depender de TubeLab) para mapear assuntos quentes das últimas 48h na F1 e identificar **outliers reais** (ex.: EP05 surfou outlier `83.1x` da saída de Vasseur), criando ângulo investigativo próprio (semelhante, nunca igual).
- **Pautas que funcionam no canal:** Bastidores financeiros/contratos milionários (como pilotos/donos gastam e lucram), crises de poder nas equipes e viradas históricas técnicas/políticas.
- **Duração-alvo:** Longos de **6m30s a 7m40s** (ritmo denso, zero enrolação); Shorts V3 de **25s a 32s** com gancho polarizador para gerar comentários.
- **Estrutura do roteiro:** Gancho imediato nos primeiros 10–15s (fato chocante ou cifra real) → contexto factual com datas/números → virada/conflito principal (ex.: guerra interna, timeline histórica) → bastidores ocultos → fechamento com pergunta polarizadora para comentários.
- **Fontes aceitas:** Imprensa oficial F1/FIA, Motorsport.com, Reuters, Sportico, Forbes, BBC/Sky Sports e comunicados oficiais. Nunca inventar números ou declarações.
- **Escrita limpa para TTS:** Texto **100% PT-BR puro**, sem rubricas, marcações de cena ou instruções entre colchetes no texto enviado à API de voz (evita vazamento de prompt no áudio).

---

## 3. Voz, Áudio e Ritmo
- **TTS oficial:** **Gemini 3.8 Flash TTS** (`MODEL = "gemini-3.8-flash-tts"`, `VOICE = "Algenib"`, endpoint `generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent`), executado via `.venv` (`/home/antigravity/f1-channel-factory/.venv/bin/python3`).
- **Alinhamento word-level:** Rodar `faster-whisper` sobre o áudio final para gerar `whisper_*_segments.json` e `whisper_*_words.json`. **Regra crítica (corrigida no EP05 V3):** sincronizar entradas de cards/timelines/fotos no Remotion aos **timestamps exatos das palavras** do narrador (não apenas duração total) para eliminar atraso semântico entre voz e imagem.
- **BGM & Mixagem:** Usar cama sonora base `videos/V004_EP01_Brawn_GP_2009_1_Libra/02_roteiro_e_audio/ep01_bgm_bed.wav` (com `bgm_offset` variado por Short) com ducking automático via `sidechaincompress` sob a voz `Algenib` e normalização em `-14 LUFS`.
- **Sincronia de master:** Garantir drift áudio/vídeo `<= 0.05s` (no EP05 V3: `0.015s`) e 30fps CFR limpo.

---

## 4. Visual, Remotion e Montagem
- **Evolução consolidada (V1 → V2 → V3 no EP05):**
  - *V1 → V2:* Eliminadas Polaroids estáticas em Python; criadas timelines animadas em 3 atos (2008→2026), highlighters VOX amarelos animados e bolha de WhatsApp animada.
  - *V2 → V3:* Removido 100% do B-roll rival (Red Bull) e clipes com legendas embutidas; criadas sequências de 3 fotos reais de imprensa com crédito (México e Las Vegas); sincronizados os frames exatos do Remotion ao `whisper_ep05_words.json`; corrigida tipografia/carimbos em todas as cenas VOX (`#08`, `#14`, `#16`, `#20`, `#24`, `#28`).
- **Arquivos-modelo de referência (copiar estrutura para novos episódios):**
  - Áudio + Whisper: `videos/V008_EP05_Ferrari_Queda_Vasseur_Horner/build_ep05_audio.py`
  - Coleta de fotos reais: `videos/V008_EP05_Ferrari_Queda_Vasseur_Horner/fetch_ep05_photos.py`
  - Montagem 16:9 V3 (cache em `/tmp/*_ts/` + QA grid): `videos/V008_EP05_Ferrari_Queda_Vasseur_Horner/assemble_ep05_v3_vox.py`
  - 3 Shorts V3 Full-Screen 9:16: `videos/V008_EP05_Ferrari_Queda_Vasseur_Horner/build_ep05_shorts_v3.py`
  - Composições Remotion VOX: `templates/remotion/src/compositions/EP05FerrariVasseurVox.tsx`, `EP05VoxAnimationsV2.tsx`, `EP05VoxSyncV3.tsx`
- **Comandos padrão de execução:**
  - **Render Remotion** (VM tem 2 cores → usar `--concurrency=2`):
    `npx remotion render <CompId> <out.mp4> --props='{"sceneId":"<id>"}' --codec=h264 --concurrency=2` (em `templates/remotion/`)
  - **Montagem / Shorts / Áudio** (sempre com `.venv` que tem `cv2` e `faster-whisper`):
    `/home/antigravity/f1-channel-factory/.venv/bin/python3 <script.py>`
  - **Re-render rápido de ajuste:** Deletar apenas os `.ts` afetados em `/tmp/ep05_v3_ts/` e re-executar `assemble_*_v3_vox.py` (~15s).
  - **B-roll real de corridas/onboard:** Baixar em 1080p via offload no Google Colab (`scripts/colab_render_offload.ipynb`), encerrando a sessão ao terminar.
- **Anti-tremor obrigatório (Lição EP06 0:20):** **Proibido** Ken Burns por slice inteiro (`src[y0:y0+vh, x0:x0+vw]`) e `wiggle1D`/posterização 12fps em cards ou retratos com zoom — usar obrigatoriamente `cv2.warpAffine` sub-pixel (`np.float64`, `INTER_CUBIC`/`INTER_LINEAR`, `BORDER_REFLECT_101`), render Remotion `--concurrency=1` quando houver interpolação fina e teste automático `dx_rev == 0` e `jitter_ratio < 0.20` em todos os shots `img`.

---

## 5. Thumbnail, SEO e Shorts
- **Thumbnails (`1280x720`):** Seguir `brand/THUMBNAIL_PLAYBOOK_F1.md` (12 formatos de alta CTR filtrados de `@Richard_YTS` 2026; ex.: `#49 The Center Headline` usado no EP05) geradas com **Nano Banana Pro** (`generate_image`), texto curto de impacto (3–4 palavras, ex.: `6º EM 18 ANOS`), sem repetir literalmente o título.
- **Pacote obrigatório por episódio:** **1 vídeo longo `16:9` + 3 Shorts V3 Full-Screen `9:16`** (com áudio próprio Gemini 3.8 TTS, gancho nos primeiros 2s, pergunta polarizadora no final e legendas em `y=1260`).
- **SEO (`seo_and_chapters.md`):** Título curto e forte (<55 caracteres), descrição com gancho real + **capítulos com timestamps começando em `00:00`** (compatíveis com regras do YouTube), 12–15 tags focadas em busca PT-BR, hashtags no final e **comentário fixado** sugerido.
- **Vínculo Shorts → Longo (obrigatório pós-upload):** A API v3 não preenche **"Vídeo relacionado"** nos Shorts; sempre orientar o usuário a vincular os 3 Shorts ao longo correspondente no YouTube Studio para quebrar o *cold start* do longo.

---

## 6. Publicação e Entrega
- **Checklist pré-entrega (obrigatório antes de mostrar ao usuário):**
  1. Grid de todos os shots (`*_all_shots_qa.jpg`) + auditoria de 5 pontos dos vídeos (`*_5pt_audit.jpg`) inspecionados via `view_file`.
  2. Inspeção full-res das cenas Remotion com texto/carimbos/créditos e 15/15 frames dos 3 Shorts.
  3. Zero equipe rival, zero legendas em longo, drift `<= 0.05s`, áudio sem corte/ruído.
- **Entrega para aprovação (Google Drive):** Subir entregas para a pasta do episódio no Drive com `gdrive mutate upload <arquivo> --parent <FOLDER_ID>` (nota: a CLI **não** aceita `--name` nem `--file`) e criar cards `.url.json` (`UserFacing: true`).
- **Publicação YouTube (somente após "OK" explícito):**
  - Usar scripts baseados em `scripts/publish_ep05_batch.py` com token `secrets/yt_sob_a_viseira_token.json` (`categoryId="17"`, `defaultLanguage="pt-BR"`, `privacyStatus="private"`, `publishAt` em UTC).
  - Aplicar thumbnail via `yt.thumbnails().set(...)` e inserir o vídeo longo no topo (`position: 0`) da Playlist Oficial **`PLZbkwsVUF_38`** (*Dossiês Bilionários da Fórmula 1 | Sob a Viseira*).
  - **Regra de calendário (zero concorrência):** Consultar a API ao vivo antes de agendar; manter **48h–72h de intervalo entre vídeos longos** e **>= 6h entre Shorts** (máximo 2 Shorts/dia, nunca no mesmo horário).
