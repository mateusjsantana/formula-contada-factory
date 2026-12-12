#!/usr/bin/env python3
"""
Sob a Viseira (@SobAViseira) — Autenticação Unificada YouTube Data API v3 + Analytics API
-----------------------------------------------------------------------------------------
Gera um único token OAuth2 (secrets/yt_sob_a_viseira_token.json) com os escopos:
  - youtube.upload        (subida de vídeos 16:9, Shorts 9:16 e thumbnails como rascunho)
  - youtube               (leitura/gestão de metadados do canal e vídeos)
  - yt-analytics.readonly (views, retenção, watch time, fontes de tráfego e inscritos)

Uso:
  1) Gerar link de autorização:
       .venv/bin/python3 scripts/yt_auth.py --auth-url
  2) Trocar a URL/código de retorno pelo token permanente:
       .venv/bin/python3 scripts/yt_auth.py --auth-code "http://localhost:8080/?code=4/0A..."
  3) Validar canal autenticado:
       .venv/bin/python3 scripts/yt_auth.py --whoami
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

ROOT = Path("/home/antigravity/f1-channel-factory")
SECRETS_PATH = ROOT / "secrets/client_secret.json"
TOKEN_PATH = ROOT / "secrets/yt_sob_a_viseira_token.json"
PKCE_STATE = ROOT / "secrets/.oauth_pkce_state.json"
REDIRECT_URI = "http://localhost:8080/"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def build_flow() -> InstalledAppFlow:
    if not SECRETS_PATH.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {SECRETS_PATH}")
    flow = InstalledAppFlow.from_client_secrets_file(str(SECRETS_PATH), SCOPES)
    flow.redirect_uri = REDIRECT_URI
    return flow


def cmd_auth_url() -> None:
    flow = build_flow()
    auth_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent select_account",
    )
    PKCE_STATE.parent.mkdir(parents=True, exist_ok=True)
    PKCE_STATE.write_text(
        json.dumps({"state": state, "code_verifier": getattr(flow, "code_verifier", None)}),
        encoding="utf-8",
    )
    print(auth_url)


def extract_code(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("http://") or raw.startswith("https://"):
        qs = parse_qs(urlparse(raw).query)
        if "code" in qs and qs["code"]:
            return qs["code"][0]
    return raw


def cmd_auth_code(raw_code: str) -> None:
    flow = build_flow()
    if PKCE_STATE.exists():
        st = json.loads(PKCE_STATE.read_text(encoding="utf-8"))
        if st.get("code_verifier"):
            flow.code_verifier = st["code_verifier"]
    code = extract_code(raw_code)
    flow.fetch_token(code=code)
    creds = flow.credentials
    TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
    TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    PKCE_STATE.unlink(missing_ok=True)
    print(f"[OK] Token salvo em {TOKEN_PATH}")
    cmd_whoami()


def load_creds() -> Credentials:
    if not TOKEN_PATH.exists():
        raise FileNotFoundError(
            f"Token não encontrado em {TOKEN_PATH}. Execute --auth-url primeiro."
        )
    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    return creds


def cmd_whoami() -> None:
    creds = load_creds()
    yt = build("youtube", "v3", credentials=creds)
    resp = yt.channels().list(part="snippet,statistics,status", mine=True).execute()
    items = resp.get("items", [])
    if not items:
        print("[WARN] Nenhum canal YouTube encontrado para esta conta.")
        return
    ch = items[0]
    sn = ch.get("snippet", {})
    st = ch.get("statistics", {})
    print(
        json.dumps(
            {
                "channel_id": ch.get("id"),
                "title": sn.get("title"),
                "customUrl": sn.get("customUrl"),
                "subscribers": st.get("subscriberCount"),
                "views": st.get("viewCount"),
                "videos": st.get("videoCount"),
                "scopes": creds.scopes,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--auth-url", action="store_true")
    ap.add_argument("--auth-code", type=str)
    ap.add_argument("--whoami", action="store_true")
    args = ap.parse_args()
    if args.auth_url:
        cmd_auth_url()
    elif args.auth_code:
        cmd_auth_code(args.auth_code)
    elif args.whoami:
        cmd_whoami()
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
