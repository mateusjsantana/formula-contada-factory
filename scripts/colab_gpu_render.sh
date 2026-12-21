#!/usr/bin/env bash
# Sob a Viseira — Google Colab GPU Offload Runner (T4 / L4)
# Usage: ./scripts/colab_gpu_render.sh [EP07] [T4|L4] [command...]
# Automatically stops the Colab GPU session on exit so compute units are never wasted.

set -euo pipefail

EPISODE="${1:-EP07}"
GPU="${2:-T4}"
shift 2 || true
REMOTE_CMD="${*:-}"
SESSION="f1-render"
COLAB_BIN="${COLAB_BIN:-$(command -v colab || echo "$HOME/.local/bin/colab")}"
SSH_PUB="${SSH_PUB:-$HOME/.ssh/id_ed25519.pub}"
REPO_URL="${REPO_URL:-https://github.com/mateusjsantana/formula-contada-factory.git}"
REMOTE_DIR="/content/formula-contada-factory"

if [ ! -x "$COLAB_BIN" ]; then
  echo "[COLAB-GPU][ERR] Colab CLI not found at '$COLAB_BIN'." >&2
  echo "  Fallback: python3 scripts/compute_runner.py --offload-t4 --episode ${EPISODE}" >&2
  exit 2
fi

if [ ! -f "$SSH_PUB" ]; then
  echo "[COLAB-GPU][ERR] SSH public key not found at '$SSH_PUB'." >&2
  echo "  Run: ssh-keygen -t ed25519 -N \"\" -f \"${SSH_PUB%.pub}\"" >&2
  exit 2
fi

PROXY_CMD="$COLAB_BIN ssh --proxy-mode -s $SESSION -i $SSH_PUB"
SSH_OPTS=(-o "ProxyCommand=${PROXY_CMD}" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null)

cleanup() {
  echo "[COLAB-GPU] Stopping session '${SESSION}' to prevent idle compute burn..."
  "$COLAB_BIN" stop -s "$SESSION" >/dev/null 2>&1 || true
  "$COLAB_BIN" usage || true
}
trap cleanup EXIT

echo "[COLAB-GPU] Starting Colab session '${SESSION}' with GPU=${GPU}..."
"$COLAB_BIN" new -s "$SESSION" --gpu "$GPU"

echo "[COLAB-GPU] Checking GPU & FFmpeg NVENC on Colab..."
ssh "${SSH_OPTS[@]}" root@colab \
  "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader && ffmpeg -hide_banner -encoders 2>/dev/null | grep -i nvenc | head -n 3 || true"

echo "[COLAB-GPU] Syncing formula-contada-factory and preparing GPU environment for ${EPISODE}..."
ssh "${SSH_OPTS[@]}" root@colab "set -e
  if [ ! -d ${REMOTE_DIR} ]; then
    git clone --depth 1 ${REPO_URL} ${REMOTE_DIR}
  else
    cd ${REMOTE_DIR} && git pull --ff-only
  fi
  cd ${REMOTE_DIR}
  pip install -q opencv-python-headless pillow numpy faster-whisper
  python3 scripts/compute_runner.py --info
  echo '[COLAB-GPU] Environment ready for ${EPISODE}!'
"

if [ -n "$REMOTE_CMD" ]; then
  echo "[COLAB-GPU] Running remote command for ${EPISODE}: ${REMOTE_CMD}"
  ssh "${SSH_OPTS[@]}" root@colab "set -e; cd ${REMOTE_DIR}; ${REMOTE_CMD}"
fi
