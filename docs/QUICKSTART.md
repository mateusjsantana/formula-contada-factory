# QUICKSTART — Sob a Viseira (`@sobaviseira` | `UC8VZO0fmT3mJ-h6DmShSL7A`)

> **Bootstrap 1-shot em chat novo:** rode `bash scripts/bootstrap_novo_chat.sh` e leia apenas este arquivo + `STATE.md`. Carregue manuais em `brand/` só na fase correspondente.

## 1. Travas Inegociáveis
- **YouTube:** **NUNCA** subir, editar, agendar ou apagar nada sem ordem explícita do usuário. Longos sempre entram na Playlist `PLZbkwsVUF_38` (posição 0).
- **Segredos:** **NUNCA** imprimir, logar ou commitar tokens, cookies, keyrings ou valores de variáveis de ambiente.
- **Google Drive:** Sempre usar `gdrive mutate update <file_id> <arq>` para atualizar arquivos existentes (preserva ID).
- **Colab GPU:** Sempre encerrar sessões de GPU ao terminar e confirmar `Active assignments: 0` via `colab usage`.
- **Anti-bloat:** Zero `.tsx`/`.py` exclusivo por episódio; usar sempre `VoxEpisodeEngine` + runners genéricos em `scripts/`.

## 2. Padrões Técnicos Ativos
- **Master `16:9` (V6.0 Cinetic-VOX):** 6–8 min, Remotion `VoxEpisodeEngine` + `src/cinetic/` via `scene_plan.json`, **ZERO legendas**, narração pura Gemini TTS (`Algenib`, sem vazar prompt), `-14 LUFS`, `TP <= -1.0 dBTP`, `drift <= 0.05s`, `mean_diff > 0.25` em 100% das cenas.
- **Shorts `9:16` (V4 Híbrido em Loop):** 3 por episódio (`32–37s`), vídeos reais CC + cortes `fit` (`contain 1048px`) do Master, legendas `InterVariable ExtraBold` com sombra suave em `y=1260` (quebra sintática, zero borda/bloco preto), `hook_banner <= 2.4s`, loop `Algenib` (`hookscore >= 70`).
- **Thumbnails (V2.0 Alto CTR):** `brand/THUMBNAIL_PLAYBOOK_F1.md` — fotos reais como referência, zero rosto neutro 3×4, alto contraste Dark Mode, 0–4 palavras, `title.py 100/100` (0% duplicação com título `<= 40c`).
- **YouTube Download (`Deno` + `yt-dlp[default]`/`yt-dlp-ejs`):** Na VM usar apenas para `--simulate`, metadados e legendas (IP da VM toma `HTTP 403` em `googlevideo.com`). Para baixar MP4 `1080p` (`137+140`), rodar no **Colab T4 SEM `--cookies`** com `--js-runtimes deno:$HOME/.deno/bin/deno` (`--download-sections "*INI-FIM"` para trechos); se der login/403, não tentar contornar — usar arquivo autorizado do Drive; encerrar com `colab stop --all && colab usage` → `Active assignments: 0`.
- **QA Obrigatório:** `scripts/pre_qa_gate.py` + inspeção visual via subagente em contact sheets `<= 1280px` (nunca acumular PNGs full-res no chat principal).

## 3. Google Drive — IDs Fixos (`owner-only: mateusjosesan@gmail.com`)
- **Raiz `Sob_a_Viseira`:** `1DpMHsxxCw_dsKVO6QzpSw1BEz2Dztdm-` (`VIDEOS`: `10sy4QaM3LKJmkMqE_5_o2iXiy10HR23A` | `00_BRAND`: `1rIT5E-ox6TCCoJ7SypBATDvv6W2Y9rOn`)
- **`00_MEMORIA_DO_PROJETO`:** `12Xv4viyLTthEhs1uq1E-sN9V0x_TMVBD` (`QUICKSTART.md` e `bootstrap_novo_chat.sh`)
- **`Referências/Token` (privada):** `1MqeGPp3XDXguyt_Sd1WhQTmVfbEpp4fT`
  - `client_secret.json`: `1HHwfcVf3MZZZ5BEPjqR5spY5frD4lH19`
  - `colab_keyringrc.cfg`: `1LE87XJ3f0qCsFPFE_MERgxY0-IvglQHb`
  - `colab_keyring_pass.cfg`: `1_dg9f6oFwt1t6GYXM9aKFFJiVy1xc5Y0`
  - `yt_sob_a_viseira_token.json`: *pendente backup 1-shot pelo chat de Operações nesta mesma pasta*

## 4. Scripts Principais (`scripts/`)
- `bootstrap_novo_chat.sh` — restaura credenciais, deps, OAuth e Colab em 1 comando.
- `yt_research.py` — pesquisa de outliers/tendências sem TubeLab pago.
- `build_episode_audio.py` — TTS `Algenib` + Whisper word-level + BGM `-14 LUFS`.
- `assemble_vox_episode.py` — render paralelo `VoxEpisodeEngine` + mux Master `16:9`.
- `build_episode_shorts.py` — motor V4 streaming de Shorts `9:16` em loop.
- `pre_qa_gate.py` — auditoria automática (schema, drift, anti-tremor, contact sheet).
- `publish_episode_batch.py` / `yt_auth.py` — agendamento YouTube Data API v3 + OAuth.

## 5. Variáveis de Ambiente Necessárias (Somente Nomes)
`GEMINI_API_KEY`, `GEMINI_API_KEY_V`, `YOUTUBE_API`, `YT_AUTH`, `BUFFER_API_KEY`

## 6. Estado Atual do Canal (`29/12/2026`)
- **EP01–EP09:** Publicados com **Thumbs V2.0 + Títulos `100/100`** aplicados (`EP04` líder: 4,6k+ v).
- **EP10 Senna (`MiwGmqC6zLI`):** Agendado `Qui 31/12 21:30 BRT` (Thumb V2.0 `NUNCA | CORREU` aplicada) + 3 Shorts (`01/01–02/01`).
- **EP11 Bortoleto & Câmara (`Dqhhvdhn_5I`):** Agendado `Dom 03/01 19:00 BRT` (Thumb V2-A; ativar A/B manual com V2-B no Studio) + **3 Shorts V4** (`04/01–05/01`).
- **Próximo episódio:** **EP12** (pautas validadas `100/100`: *Rich Energy* ou *Aston Martin/Honda 2026*).
