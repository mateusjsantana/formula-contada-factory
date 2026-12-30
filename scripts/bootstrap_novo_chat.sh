#!/usr/bin/env bash
# Sob a Viseira (@sobaviseira) — Bootstrap 1-shot para novos chats
# Restaura dependências, credenciais privadas do Drive (owner-only), OAuth e Colab CLI
# REGRA ABSOLUTA: nunca imprimir ou logar conteúdo de tokens, credenciais ou env vars.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

# IDs fixos do Google Drive (Sob_a_Viseira, owner-only)
TOKEN_FOLDER_ID="1MqeGPp3XDXguyt_Sd1WhQTmVfbEpp4fT"
CLIENT_SECRET_ID="1HHwfcVf3MZZZ5BEPjqR5spY5frD4lH19"
COLAB_KEYRINGRC_ID="1LE87XJ3f0qCsFPFE_MERgxY0-IvglQHb"
COLAB_KEYRINGPASS_ID="1_dg9f6oFwt1t6GYXM9aKFFJiVy1xc5Y0"

echo "=== [1/5] Checando ferramentas e dependências ==="
command -v gdrive >/dev/null 2>&1 || { echo "ERROR: gdrive CLI ausente"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "ERROR: python3 ausente"; exit 1; }

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "Instalando ffmpeg..."
  sudo apt-get update -qq >/dev/null 2>&1 && sudo apt-get install -y -qq ffmpeg >/dev/null 2>&1
fi

PY_BIN="python3"
[ -x "$REPO_ROOT/.venv/bin/python3" ] && PY_BIN="$REPO_ROOT/.venv/bin/python3"

if ! "$PY_BIN" -c "import google.auth, requests" >/dev/null 2>&1; then
  echo "Instalando google-auth e requests..."
  "$PY_BIN" -m pip install -q google-auth google-auth-oauthlib google-api-python-client requests >/dev/null 2>&1
fi

# Deno + yt-dlp[default] (yt-dlp-ejs) para metadados/legendas na VM
mkdir -p "$HOME/.local/bin" "$HOME/.config/yt-dlp"
if [ ! -x "$HOME/.deno/bin/deno" ]; then
  echo "Instalando Deno..."
  curl -fsSL https://deno.land/install.sh | sh -s -- -y >/dev/null 2>&1
fi
export PATH="$HOME/.deno/bin:$HOME/.local/bin:$PATH"
ln -sf "$HOME/.deno/bin/deno" "$HOME/.local/bin/deno"
echo "--js-runtimes deno:$HOME/.deno/bin/deno" > "$HOME/.config/yt-dlp/config"

if ! "$PY_BIN" -m pip show yt-dlp-ejs >/dev/null 2>&1; then
  echo "Instalando yt-dlp[default] (yt-dlp-ejs)..."
  "$PY_BIN" -m pip install -q -U "yt-dlp[default]" >/dev/null 2>&1
fi

DENO_VER="$(deno --version 2>/dev/null | head -n 1 | awk '{print $2}' || echo '?')"
YTDLP_VER="$("$PY_BIN" -m yt_dlp --version 2>/dev/null || echo '?')"
EJS_VER="$("$PY_BIN" -m pip show yt-dlp-ejs 2>/dev/null | awk '/^Version:/{print $2}' || echo '?')"
echo "TOOLS_OK: gdrive, python3 ($PY_BIN), ffmpeg, google-auth, requests, deno=$DENO_VER, yt-dlp=$YTDLP_VER, yt-dlp-ejs=$EJS_VER"

echo "=== [2/5] Restaurando credenciais privadas do Drive (chmod 700/600) ==="
mkdir -p "$REPO_ROOT/secrets" "$HOME/.config/python_keyring" "$HOME/.local/share/python_keyring"
chmod 700 "$REPO_ROOT/secrets" "$HOME/.config/python_keyring" "$HOME/.local/share/python_keyring"

dl_secret() {
  local fid="$1" dest="$2"
  gdrive readonly download "$fid" --out "$dest" >/dev/null 2>&1
  chmod 600 "$dest"
}

dl_secret "$CLIENT_SECRET_ID" "$REPO_ROOT/secrets/client_secret.json"
sleep 1
dl_secret "$COLAB_KEYRINGRC_ID" "$HOME/.config/python_keyring/keyringrc.cfg"
sleep 1
dl_secret "$COLAB_KEYRINGPASS_ID" "$HOME/.local/share/python_keyring/keyring_pass.cfg"
sleep 1

# Auto-descoberta de tokens YouTube/cookies na pasta privada Referências/Token (sem expor valores)
TOKEN_LIST_JSON="$(gdrive readonly ls "$TOKEN_FOLDER_ID" --json 2>/dev/null || echo "[]")"
YT_UNI_ID="$("$PY_BIN" -c 'import json,sys; d=json.loads(sys.argv[1]); fs=d if isinstance(d,list) else d.get("files",[]); print(next((f["id"] for f in fs if f.get("name")=="yt_sob_a_viseira_token.json"), ""))' "$TOKEN_LIST_JSON")"
YT_UP_ID="$("$PY_BIN" -c 'import json,sys; d=json.loads(sys.argv[1]); fs=d if isinstance(d,list) else d.get("files",[]); print(next((f["id"] for f in fs if f.get("name")=="yt_upload_token.json"), ""))' "$TOKEN_LIST_JSON")"
YT_AN_ID="$("$PY_BIN" -c 'import json,sys; d=json.loads(sys.argv[1]); fs=d if isinstance(d,list) else d.get("files",[]); print(next((f["id"] for f in fs if f.get("name")=="yt_analytics_token.json"), ""))' "$TOKEN_LIST_JSON")"
COOKIES_ID="$("$PY_BIN" -c 'import json,sys; d=json.loads(sys.argv[1]); fs=d if isinstance(d,list) else d.get("files",[]); print(next((f["id"] for f in fs if f.get("name")=="cookies.txt"), ""))' "$TOKEN_LIST_JSON")"

if [ -n "$YT_UNI_ID" ]; then
  dl_secret "$YT_UNI_ID" "$REPO_ROOT/secrets/yt_sob_a_viseira_token.json"
  sleep 1
fi
if [ -n "$YT_UP_ID" ]; then
  dl_secret "$YT_UP_ID" "$REPO_ROOT/secrets/yt_upload_token.json"
  sleep 1
fi
if [ -n "$YT_AN_ID" ]; then
  dl_secret "$YT_AN_ID" "$REPO_ROOT/secrets/yt_analytics_token.json"
  sleep 1
fi
if [ -n "$COOKIES_ID" ]; then
  dl_secret "$COOKIES_ID" "$REPO_ROOT/secrets/cookies.txt"
  sleep 1
fi
echo "CREDS_RESTORED: client_secret + colab_keyring (+ tokens opcionais encontrados na pasta)"

echo "=== [3/5] Preparando diretório de áudio/assets fixos ==="
mkdir -p /tmp/sob_a_viseira_audio
echo "AUDIO_DIR_READY: /tmp/sob_a_viseira_audio (trilhas geradas por episódio via build_episode_audio.py)"

echo "=== [4/5] Validando YouTube OAuth e variáveis de ambiente ==="
"$PY_BIN" - << 'PY'
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

def check_tok(path: Path, label: str):
    if not path.is_file():
        print(f"{label}=MISSING_BACKUP (subir {path.name} em Referências/Token pelo chat de Operações)")
        return False
    try:
        c = Credentials.from_authorized_user_file(str(path))
        if c.expired and c.refresh_token:
            c.refresh(Request())
            path.write_text(c.to_json(), encoding="utf-8")
            path.chmod(0o600)
        print(f"{label}=OK")
        return True
    except Exception as e:
        print(f"{label}=ERROR ({type(e).__name__})")
        return False

uni = Path("secrets/yt_sob_a_viseira_token.json")
if uni.is_file():
    ok = check_tok(uni, "YOUTUBE_OAUTH_OK")
    print("ANALYTICS_OAUTH_OK=OK" if ok else "ANALYTICS_OAUTH_OK=ERROR")
else:
    check_tok(Path("secrets/yt_upload_token.json"), "YOUTUBE_OAUTH_OK")
    check_tok(Path("secrets/yt_analytics_token.json"), "ANALYTICS_OAUTH_OK")
PY

for var in GEMINI_API_KEY GEMINI_API_KEY_V YOUTUBE_API YT_AUTH BUFFER_API_KEY; do
  if [ -n "${!var:-}" ]; then
    echo "ENV_${var}=SET"
  else
    echo "ENV_${var}=MISSING"
  fi
done

echo "=== [5/5] Verificando Google Colab CLI ==="
export PATH="$HOME/.local/bin:$PATH"
if ! command -v colab >/dev/null 2>&1; then
  if command -v uv >/dev/null 2>&1; then
    echo "Instalando google-colab-cli via uv..."
    uv tool install --force --with keyrings.alt google-colab-cli >/dev/null 2>&1
  else
    echo "COLAB_CLI=MISSING (uv não disponível)"
  fi
fi

if command -v colab >/dev/null 2>&1; then
  colab usage 2>&1 | grep -E "Active assignments|Compute units|balance|tier" || colab usage 2>&1 | head -n 6 || true
fi

echo ""
echo "=== BOOTSTRAP CONCLUÍDO ==="
echo "Próximo passo: leia docs/QUICKSTART.md (50 linhas) e STATE.md antes de iniciar o episódio."
