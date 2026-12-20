---
description: Regras de fidelidade operacional e economia de tokens do canal Sob a Viseira.
---

# 1. Memória e Roteamento por Fase (Carregamento Progressivo)
- **Ao iniciar um chat novo:** Leia apenas `STATE.md` e `brand/REGRAS_PIPELINE_ATUAL.md`. Não carregue os demais arquivos de `brand/`, `skills/cookbook/` ou composições `.tsx` antes da fase que precisa deles.
- **Consulte cada manual somente na fase correspondente:**
  - *Pesquisa / Pauta:* `brand/CONCEITO_CANAL_SOB_A_VISEIRA.md`
  - *Roteiro / Voz / Áudio:* `brand/voice.md` e `brand/sfx-bgm-rules.md`
  - *Visual / Remotion / Estilo:* `brand/MANUAL_PRODUCAO_ESTILO_C.md`, `brand/style-guide.json`, `skills/cookbook/` (só o efeito necessário) e use `videos/V008_EP05_Ferrari_Queda_Vasseur_Horner/` como referência de implementação aprovada.
  - *Thumbnail:* `brand/THUMBNAIL_PLAYBOOK_F1.md`
- **Travas absolutas:** Sempre respeitar as travas V5.3+ em `brand/REGRAS_PIPELINE_ATUAL.md` e **nunca publicar no YouTube sem aprovação explícita do usuário**.
- **Troca de chat:** No máximo 1 episódio (ou 1 fase pesada) por conversa. Ao fechar um marco (Pesquisa -> Roteiro/Áudio -> Render/QA -> Publicação) ou após 2 falhas no mesmo erro, atualize `STATE.md` (máximo 80 linhas), faça commit/push e avise para abrir um chat novo.

# 2. Controle de Logs (Remotion, FFmpeg e Uploads)
- **Remotion silencioso:** Nunca jogue progresso frame a frame no stdout. Use sempre:
  `npx remotion render ... --log=error > /tmp/remotion.log 2>&1; echo "exit=$?"; tail -n 30 /tmp/remotion.log`
- **FFmpeg e scripts Python:** Use `-loglevel error -nostats` no FFmpeg. Em `assemble_*.py` e `publish_*.py`, redirecione logs para `/tmp/job.log` e imprima apenas resumo final, IDs ou erros (`grep -niE "error|exception|traceback|fail" /tmp/job.log | tail -n 30`).
- **Comandos gerais:** Prefira modos silenciosos (`npm ci --silent`, `git diff --stat`, `pytest -q -x`).

# 3. QA Visual Sem Inchar o Contexto
- **Proibido acumular frames full-res no chat principal:** Nunca rode `view_file` em dezenas de PNGs/JPGs individuais nesta conversa.
- **Delegue QA visual para subagente:** Use `invoke_subagent` para inspecionar renders, grids e thumbnails em contexto descartável, retornando à conversa principal apenas um relatório textual curto (shot, defeito e correção). Quando precisar revisar aqui, gere no máximo 1 contact sheet JPEG comprimido (largura máxima 1280px, qualidade 75).

# 4. Leitura e Edição Cirúrgica de Código
- **Localize antes de ler:** Antes de abrir `.tsx` ou `.py` longos, rode `wc -l` e `rg -n` para achar a cena/função exata. Leia só o trecho necessário e edite com `replace_file_content`.
- **Sem retrabalho:** Não releia arquivos já carregados neste chat, não reescreva arquivos inteiros à toa e não cole código grande no chat que já está em disco.
- **Paralelismo e objetividade:** Agrupe chamadas independentes no mesmo turno e responda direto ao ponto.
