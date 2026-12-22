---
description: Regras de fidelidade operacional e economia de tokens do canal Sob a Viseira.
---

# 1. Memória e Roteamento por Fase (Carregamento Progressivo)
- **Ao iniciar um chat novo:** Leia apenas `STATE.md` e `brand/REGRAS_PIPELINE_ATUAL.md`. Não carregue os demais arquivos de `brand/`, `skills/cookbook/` ou composições `.tsx` antes da fase que precisa deles.
- **Consulte cada manual somente na fase correspondente:**
  - *Pesquisa / Pauta:* `brand/CONCEITO_CANAL_SOB_A_VISEIRA.md`
  - *Roteiro / Voz / Áudio:* `brand/voice.md` e `brand/sfx-bgm-rules.md`
  - *Visual / Remotion / Estilo:* `brand/MANUAL_PRODUCAO_ESTILO_C.md`, `brand/style-guide.json`, `templates/remotion/src/cinetic/README.md`, `skills/cookbook/` (só o efeito necessário) e use **`videos/V011_EP08_Mercedes_Antonelli_Wolff_9B/`** como referência aprovada **V6.0 Cinetic-VOX**.
  - *Thumbnail:* `brand/THUMBNAIL_PLAYBOOK_F1.md`
- **Travas absolutas:** Sempre respeitar as travas V5.3+/V6.0 em `brand/REGRAS_PIPELINE_ATUAL.md` e **nunca publicar no YouTube sem aprovação explícita do usuário**.
- **Troca de chat:** No máximo 1 episódio (ou 1 fase pesada) por conversa. Ao fechar um marco (Pesquisa -> Roteiro/Áudio -> Render/QA -> Publicação) ou após 2 falhas no mesmo erro, atualize `STATE.md` (máximo 80 linhas), faça commit/push e avise para abrir um chat novo.

# 2. Uso Obrigatório de Skills e Scripts por Fase (Proibido Improvisar)
Carregue apenas as skills da fase atual (nunca todas juntas) e **sempre declare no topo da entrega quais skills/scripts foram consultados** (Gate de Evidência):

- **Fase 1 — Pesquisa & Pauta:** Consultar `sob-a-viseira-yt-research` + `trend-report` ou `video-ideation` (e `niche-validator` quando testar subtema novo) antes de fechar o tema com `scripts/yt_research.py`.
- **Fase 2 — Roteiro & Gancho (Pré-produção):** Consultar `yt-script`. Obrigatório rodar `~/.gemini/skills/yt-script/hookscore.py` nos candidatos de abertura (3 primeiros segundos/30s) e auditoria Python pré-produção de ritmo, densidade numérica e clichês antes de aprovar.
- **Fase 3 — Título, Thumbnail & SEO (Cruzamento Obrigatório):**
  - *Títulos:* Consultar `title-formulas` para gerar candidatos **e cruzar** rodando `~/.gemini/skills/yt-package/title.py` (skill `yt-package`) para pontuar e justificar o vencedor.
  - *Thumbnail:* Consultar `thumbnail-concepts` em conjunto com `brand/THUMBNAIL_PLAYBOOK_F1.md` antes de gerar a imagem.
  - *SEO e Capítulos:* Consultar `yt-seo` e rodar `~/.gemini/skills/yt-chapters/chapters.py` para capítulos.
- **Fase 4 — Planejamento Visual & Remotion (Cinetic-VOX V6.0 + Data-Driven):**
  - **Proibido criar `.tsx` novo por episódio:** usar a composição única **`VoxEpisodeEngine`** (`templates/remotion/src/compositions/VoxEpisodeEngine.tsx`) + kit reutilizável **`templates/remotion/src/cinetic/`** (adaptado de `Leonxlnx/cinetic`, MIT; ver `src/cinetic/README.md`) alimentada por `scene_plan.json`. Suporta **10 templates animados**: `titlestack`, `bar_compare`, `donut_split`, `growth_curve`, `printcutaway`, `topimages`, `photo_sequence` (+ `stats` HUD), `card_financeiro` (+ `sub_metrics`), `timeline`, `bigwords` (+ `cta_duel`). **Obrigatório** coreografar `beat_times_sec`/`at_sec` sincronizados ao Whisper, `<Odometer>`, `<PenMarks>` fora de texto e transições alternadas (zero PowerPoint estático).
  - **Proibido criar scripts `.py` exclusivos por episódio** (`build_epXX_*.py`, `fetch_epXX_*.py`, `assemble_epXX_*.py`, `publish_epXX_*.py`): reutilizar os runners genéricos (`scripts/build_episode_audio.py`, `scripts/assemble_vox_episode.py`, `scripts/build_episode_shorts.py`, `scripts/publish_episode_batch.py`) passando manifestos JSON/`--episode-dir`, e **agrupar comandos sequenciais em lote** no mesmo comando shell.
  - **Render paralelo em CPU:** build único do bundle, smoke-test de 1 cena complexa antes do lote, workers paralelos de **2 cenas** (`--concurrency=1`). Ao editar `src/cinetic/` ou `VoxEpisodeEngine.tsx`, **deletar `bundle/` e o cache das cenas alteradas** antes de re-renderizar.
  - **Offload Colab T4:** tentar `python3 scripts/compute_runner.py --offload-t4 --episode EPXX` (se `colab` + `~/.ssh/id_ed25519.pub` existirem; senão gera `colab_manifest.json` para fallback e renderiza na VM local).
- **Fase 5 — Shorts & Cortes:** Consultar `yt-shorts`, rodar `~/.gemini/skills/yt-viral/swipe.py` (`yt-viral`) para validar gancho de swipe e consultar `./skills/cookbook/midcaptions/SKILL.md` (respeitando `y=1260` + pílula dourada `cta_prompt` sobre paisagem pura sem rostos).
- **Revisão Pós-Publicação (Analytics):** Consultar `yt-retention` e rodar `~/.gemini/skills/yt-retention/retention.py` somente sobre o CSV exportado do YouTube Studio (`retention.csv`).

### Catálogo do Cookbook (`./skills/cookbook/<nome>/SKILL.md`)
- `bigwords`: Palavras gigantes sincronizadas à fala (até 3 por vez) preenchendo o quadro com margens iguais.
- `clipsonwhite`: 1 a 4 clipes/fotos verticais aparecendo em sequência lado a lado sobre página branca.
- `gridmat`: Fundo estilo cutting-mat quadriculado (verde/azul/rosa/creme/preto) com clipe ou foto em card arredondado com sombra.
- `imagepop`: 1 a 5 imagens/logos/recortes saltando em fila sobre papel creme sincronizados às palavras faladas.
- `midcaptions`: Legendas curtas (1–2 palavras em caixa alta branca com sombra) centralizadas sem caixa nem animação (em Shorts, respeitar `y=1260`).
- `photobehind`: Fotos de prova (títulos, pódios, imprensa) surgindo em corte seco atrás da silhueta recortada no ritmo da fala.
- `printcutaway`: Cutaway estilo colagem de papel/halftone P&B em papel quadriculado (12 fps) com círculo azul e palavras-chave em destaque vermelho.
- `slideup`: Transição vertical cinematográfica revelando foto/card de arquivo nítido sobre fundo desfocado em movimento cadenciado.
- `textbehind`: Título grande posicionado parcialmente atrás da silhueta recortada do sujeito (ótimo para capas/ganchos).
- `titlestack`: Título de abertura em 3 linhas com forte contraste de escala/fonte (palavra pequena → palavra gigante colorida → palavra pequena à direita).
- `topimages`: 1 a 3 imagens em faixa no topo atrás do recorte superior + título de 2 linhas em tipografia mono leve.

# 3. Controle de Logs (Remotion, FFmpeg e Uploads)
- **Remotion silencioso:** Nunca jogue progresso frame a frame no stdout. Use sempre:
  `npx remotion render ... --log=error > /tmp/remotion.log 2>&1; echo "exit=$?"; tail -n 30 /tmp/remotion.log`
- **FFmpeg e scripts Python:** Use `-loglevel error -nostats` no FFmpeg. Em `assemble_*.py` e `publish_*.py`, redirecione logs para `/tmp/job.log` e imprima apenas resumo final, IDs ou erros (`grep -niE "error|exception|traceback|fail" /tmp/job.log | tail -n 30`).
- **Comandos gerais:** Prefira modos silenciosos (`npm ci --silent`, `git diff --stat`, `pytest -q -x`).
- **Token YouTube Analytics ausente:** Se `secrets/yt_sob_a_viseira_token.json` não existir na VM, **não faça buscas repetidas** no Drive/sistema — use métricas públicas via `yt-dlp` ou avise em 1 linha.
- **Sintaxe padrão do Drive CLI:** Nesta VM, use diretamente `gdrive readonly search --name-contains "<termo>" --json`, `gdrive readonly ls <folder_id> --json`, `gdrive mutate upload <arq> --parent <folder_id>` e `gdrive mutate update <file_id> <arq>` (atualização in-place).

# 4. QA Visual e de Movimento Sem Inchar o Contexto (0 Tokens Antes da Visão)
- **Gate Python obrigatório antes de abrir imagem:** Rode `python3 scripts/pre_qa_gate.py --scene-plan <scene_plan.json> --video <master.mp4> --check-jitter --contact-sheet /tmp/qa_sheet.jpg` (valida schema, drift `<= 0.05s`, anti-tremor `dx_rev == 0`/`jitter < 0.20`, safe zone `y=1260` em Shorts e gera 1 contact sheet JPEG `<=1280px`). Para o Master `16:9` V6.0, confirmar também **`mean_diff > 0.25`** em 100% das cenas (movimento contínuo real).
- **Proibido acumular frames full-res no chat principal:** Nunca rode `view_file` em dezenas de PNGs/JPGs individuais nesta conversa.
- **Delegue QA visual e de movimento para subagente:** Use `invoke_subagent` para inspecionar os contact sheets `<=1280px` (grade completa das cenas + sheet de movimento **`15%/50%/85%`** de 6 cenas hero + Shorts + thumbnails) em contexto descartável, retornando apenas um relatório textual curto (cena, defeito, coordenadas `1920x1080` e correção).

# 5. Leitura e Edição Cirúrgica de Código
- **Localize antes de ler:** Antes de abrir `.tsx` ou `.py` longos, rode `wc -l` e `rg -n` para achar a cena/função exata. Leia só o trecho necessário e edite com `replace_file_content`.
- **Sem retrabalho:** Não releia arquivos já carregados neste chat, não reescreva arquivos inteiros à toa e não cole código grande no chat que já está em disco.
- **Paralelismo e objetividade:** Agrupe chamadas independentes no mesmo turno e responda direto ao ponto.
