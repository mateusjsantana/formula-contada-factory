# Como Conectar e Usar a VM do Google Colab — Sob a Viseira (`@sobaviseira`)

Este guia registra exatamente como nossa VM remota se conecta ao **Google Colab GPU (T4 / L4)** para offload pesado (download de B-roll 1080p de corridas, FFmpeg NVENC, Whisper em GPU, renderizações pesadas) sem estourar os 2 vCPUs da VM local.

> **Segurança:** Nenhum token, credencial OAuth ou chave SSH privada é armazenado nesta pasta do Drive. Apenas scripts públicos/operacionais e documentação.

---

## 1. Como Estamos Conectados (Arquitetura Atual)

- **CLI instalada na VM local:** `/home/antigravity/.local/bin/colab` (wrapper Python 3.12 para `colab_cli.cli`).
- **Chave SSH utilizada no proxy:** `~/.ssh/id_ed25519.pub` (gerada na VM local; a chave privada permanece apenas em `~/.ssh/id_ed25519` e **nunca** vai para Git/Drive).
- **Modo de conexão:** SSH tunelado via `colab ssh --proxy-mode -s <SESSION> -i $HOME/.ssh/id_ed25519.pub`.
- **Proteção contra gasto ocioso:** O script `colab_gpu_render.sh` registra `trap cleanup EXIT`, garantindo que a sessão Colab seja encerrada (`colab stop`) assim que o comando termina ou falha.

---

## 2. Pré-Requisitos em uma Nova VM / Ambiente

1. Verificar se a CLI e a chave SSH existem:
   ```bash
   which colab || ls -la "$HOME/.local/bin/colab"
   ls -la "$HOME/.ssh/id_ed25519.pub"
   ```
2. Caso a chave SSH ainda não exista na nova VM:
   ```bash
   ssh-keygen -t ed25519 -N "" -f "$HOME/.ssh/id_ed25519"
   ```
3. Conferir autenticação / créditos disponíveis no Colab:
   ```bash
   colab usage
   ```
4. Verificar se não há sessões antigas abertas:
   ```bash
   colab list
   ```

---

## 3. Passo a Passo — Conectar, Executar e Encerrar

### Opção A — Script Automático (Recomendado)
Use o script `colab_gpu_render.sh` (incluso nesta pasta e em `scripts/colab_gpu_render.sh` no repositório):
```bash
chmod +x scripts/colab_gpu_render.sh
./scripts/colab_gpu_render.sh EP06 T4   # ou L4 para render mais pesado
```
O que ele faz automaticamente:
1. Cria a sessão `f1-render` com GPU (`T4` ou `L4`).
2. Testa `nvidia-smi` e encoders `nvenc` do `ffmpeg`.
3. Conecta via SSH proxy em `root@colab`, clona/atualiza o repositório e instala `opencv-python-headless`, `pillow`, `numpy`, `faster-whisper`.
4. Ao finalizar (ou dar erro), executa `colab stop -s f1-render` e imprime `colab usage`.

### Opção B — Comandos Manuais (para tarefas pontuais como B-roll 1080p)
```bash
SESSION="ep-broll"
COLAB_BIN="$HOME/.local/bin/colab"

# 1. Subir sessão (CPU ou GPU)
"$COLAB_BIN" new -s "$SESSION" --gpu T4

# 2. Executar comando remoto via SSH Proxy
ssh -o ProxyCommand="$COLAB_BIN ssh --proxy-mode -s $SESSION -i $HOME/.ssh/id_ed25519.pub" \
    -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    root@colab "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader"

# 3. Enviar ou baixar arquivos via scp (mesmo ProxyCommand)
scp -o ProxyCommand="$COLAB_BIN ssh --proxy-mode -s $SESSION -i $HOME/.ssh/id_ed25519.pub" \
    -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    root@colab:/content/saida.mp4 ./saida.mp4

# 4. OBRIGATÓRIO: Encerrar sessão ao terminar!
"$COLAB_BIN" stop -s "$SESSION"
"$COLAB_BIN" usage
```

### Opção C — Notebook no Navegador (Fallback Manual)
Se a CLI `colab` não estiver disponível ou expirar, suba/abra **`colab_render_offload.ipynb`** (incluso nesta pasta) diretamente no [Google Colab](https://colab.research.google.com/), selecione `Runtime → Change runtime type → T4 GPU` e execute as células.

---

## 4. Detecção Automática de Ambiente (`compute_runner.py`)
O script `compute_runner.py` (também incluso nesta pasta) detecta automaticamente se o código está rodando em:
- **`local_vm` (2 vCPUs):** aplica limites seguros (`ffmpeg_threads <= 2`, `remotion_concurrency = 1` ou `--concurrency=2` manual no CLI).
- **`colab` (GPU/CPU):** libera paralelismo maior (`ffmpeg_threads` até 8, `remotion_concurrency` até 4).

---

## 5. Arquivos Nesta Pasta (`Sob_a_Viseira / COLAB_CONEXAO`)
| Arquivo | Função |
| :--- | :--- |
| `COMO_CONECTAR_COLAB_VM.md` | Este guia completo de conexão, uso e segurança. |
| `colab_gpu_render.sh` | Runner automático SSH + GPU (`T4`/`L4`) com `trap cleanup EXIT`. |
| `colab_render_offload.ipynb` | Notebook de offload manual no navegador (fallback). |
| `compute_runner.py` | Detector de ambiente (`local_vm` vs `colab`) e limites seguros. |
| `colab_prep.py` | Exemplo de script de preparação de job vertical para Colab. |
| `colab_prep_hook.py` | Exemplo de script de preparação de hook `16:9` para Colab. |
