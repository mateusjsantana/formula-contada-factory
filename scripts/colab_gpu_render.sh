#!/usr/bin/env bash
# Fórmula Contada — Google Colab GPU Offload Runner (T4 / L4)
# Usage: ./scripts/colab_gpu_render.sh [EP01] [T4|L4]
# Automatically stops the Colab GPU session on exit so compute units are never wasted.

set -euo pipefail

EPISODE="${1:-EP01}"
GPU="${2:-T4}"
SESSION="f1-render"
COLAB_BIN="${COLAB_BIN:-$HOME/.local/bin/colab}"

cleanup() {
  echo "[COLAB-GPU] Stopping session '${SESSION}' to prevent idle compute burn..."
  "$COLAB_BIN" stop -s "$SESSION" >/dev/null 2>&1 || true
  "$COLAB_BIN" usage || true
}
trap cleanup EXIT

echo "[COLAB-GPU] Starting Colab session '${SESSION}' with GPU=${GPU}..."
"$COLAB_BIN" new -s "$SESSION" --gpu "$GPU"

echo "[COLAB-GPU] Checking GPU & FFmpeg NVENC on Colab..."
ssh -o ProxyCommand="$COLAB_BIN ssh --proxy-mode -s $SESSION -i $HOME/.ssh/id_ed25519.pub" \
    -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    root@colab "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader && ffmpeg -hide_banner -encoders 2>/dev/null | grep -i nvenc | head -n 3"

echo "[COLAB-GPU] Syncing repo and running GPU pipeline for ${EPISODE}..."
ssh -o ProxyCommand="$COLAB_BIN ssh --proxy-mode -s $SESSION -i $HOME/.ssh/id_ed25519.pub" \
    -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    root@colab "set -e
      if [ ! -d /content/formula-contada-factory ]; then
        git clone --depth 1 https://github.com/mateusjsantana/formula-contada-factory.git /content/formula-contada-factory
      else
        cd /content/formula-contada-factory && git pull --ff-only
      fi
      cd /content/formula-contada-factory
      pip install -q opencv-python-headless pillow numpy faster-whisper
      echo '[COLAB-GPU] Environment ready for ${EPISODE}!'
    "
