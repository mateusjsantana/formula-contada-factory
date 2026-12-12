#!/usr/bin/env python3
"""
Sob a Viseira (@SobAViseira) — Uploader Oficial YouTube Data API v3 (Custo: $0,00)
--------------------------------------------------------------------------
Sobe vídeos longos (16:9) e Shorts (9:16) com título, descrição, capítulos,
tags, idioma (pt-BR), categoria e thumbnail HD+ diretamente para o YouTube Studio.

Custo:
  - $0,00 (YouTube Data API v3 não tem plano pago; usa cota diária gratuita).
  - Por padrão, sobe como `private` (rascunho seguro no YouTube Studio).
    Obs.: projetos Google Cloud não auditados ficam travados em `private`
    até aprovação gratuita no YouTube API Services Audit.

Exemplos de uso:
  # 1) Gerar link de autorização OAuth (1 única vez):
  python3 scripts/yt_upload.py --auth-url

  # 2) Salvar token colando a URL de retorno (ou só o código `4/0A...`):
  python3 scripts/yt_upload.py --auth-code "http://localhost:8080/?code=4/0A..."

  # 3) Testar manifesto sem enviar nada (--dry-run):
  python3 scripts/yt_upload.py --manifest ep03_upload_manifest.json --dry-run

  # 4) Subir pacote completo (Master + Shorts) como rascunho privado:
  python3 scripts/yt_upload.py --manifest ep03_upload_manifest.json

  # 5) Subir um único vídeo:
  python3 scripts/yt_upload.py \
      --video video.mp4 \
      --title "5 Hábitos Estranhos de Einstein e Tesla" \
      --description-file desc.txt \
      --tags "albert einstein,nikola tesla,foco" \
      --thumbnail thumb.jpg \
      --privacy private
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import random
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]

REDIRECT_URI = "http://localhost:8080/"
DEFAULT_SECRETS = Path("secrets/client_secret.json")
DEFAULT_TOKEN = Path("secrets/yt_sob_a_viseira_token.json")
DEFAULT_CATEGORY_ID = "17"  # Sports (Fórmula 1 / Documentário)
CHUNK_SIZE = 8 * 1024 * 1024  # 8 MB por chunk (resumable upload)

RETRIABLE_STATUS_CODES = {500, 502, 503, 504}
RETRIABLE_EXCEPTIONS = (
    http.client.NotConnected,
    http.client.IncompleteRead,
    http.client.ImproperConnectionState,
    http.client.CannotSendRequest,
    http.client.CannotSendHeader,
    http.client.ResponseNotReady,
    http.client.BadStatusLine,
    IOError,
)


def build_flow(secrets_path: Path) -> InstalledAppFlow:
    if not secrets_path.exists():
        raise FileNotFoundError(
            f"Arquivo '{secrets_path}' não encontrado. "
            "Coloque o client_secrets.json (OAuth Desktop App) na raiz do projeto."
        )
    flow = InstalledAppFlow.from_client_secrets_file(str(secrets_path), SCOPES)
    flow.redirect_uri = REDIRECT_URI
    return flow


PKCE_STATE_FILE = Path("/tmp/.yt_upload_pkce_verifier")


def print_auth_url(secrets_path: Path) -> None:
    flow = build_flow(secrets_path)
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )
    if getattr(flow, "code_verifier", None):
        PKCE_STATE_FILE.write_text(str(flow.code_verifier), encoding="utf-8")
        os.chmod(PKCE_STATE_FILE, 0o600)
    print("\n=== PASSO 1: Abra este link no navegador e autorize a conta do @fazevai ===\n")
    print(auth_url)
    print(
        "\n=== PASSO 2: Após autorizar, o navegador abrirá http://localhost:8080/?code=... "
        "(pode mostrar 'Não é possível acessar esse site' — isso é normal!).\n"
        "Copie a URL inteira (ou só o valor de code=...) e rode:\n"
        '  python3 scripts/yt_upload.py --auth-code "<COLE_AQUI>"\n'
    )


def save_auth_code(secrets_path: Path, token_path: Path, raw_input: str) -> None:
    raw = raw_input.strip()
    if "code=" in raw:
        candidate = raw if "://" in raw else f"http://{raw}"
        qs = parse_qs(urlparse(candidate).query)
        code = qs.get("code", [None])[0]
        if not code:
            raise ValueError("Parâmetro 'code=' não encontrado na URL fornecida.")
    else:
        code = raw

    os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
    os.environ["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"
    flow = build_flow(secrets_path)
    if PKCE_STATE_FILE.exists():
        flow.code_verifier = PKCE_STATE_FILE.read_text(encoding="utf-8").strip()
    flow.fetch_token(code=code)
    creds = flow.credentials
    token_path.write_text(creds.to_json(), encoding="utf-8")
    os.chmod(token_path, 0o600)
    if PKCE_STATE_FILE.exists():
        PKCE_STATE_FILE.unlink()
    print(f"OK! Token de upload salvo com permissão 600 em: {token_path.resolve()}")


def load_credentials(secrets_path: Path, token_path: Path) -> Credentials:
    if not token_path.exists():
        raise FileNotFoundError(
            f"Token '{token_path}' ainda não existe.\n"
            "Rode primeiro:\n"
            "  python3 scripts/yt_upload.py --auth-url\n"
            "e depois:\n"
            '  python3 scripts/yt_upload.py --auth-code "<URL_OU_CODIGO>"'
        )
    creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            token_path.write_text(creds.to_json(), encoding="utf-8")
            os.chmod(token_path, 0o600)
        else:
            raise RuntimeError(
                "Token expirado/inválido sem refresh_token. Gere novo via --auth-url."
            )
    return creds


def upload_single_video(
    youtube: Any | None,
    *,
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    category_id: str = DEFAULT_CATEGORY_ID,
    privacy: str = "private",
    publish_at: str | None = None,
    default_lang: str = "pt-BR",
    audio_lang: str | None = None,
    thumbnail_path: Path | None = None,
    playlist_id: str | None = None,
    made_for_kids: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    if not video_path.exists():
        raise FileNotFoundError(f"Arquivo de vídeo não encontrado: {video_path}")
    if thumbnail_path and not thumbnail_path.exists():
        raise FileNotFoundError(f"Thumbnail não encontrada: {thumbnail_path}")

    effective_audio_lang = audio_lang or default_lang
    effective_privacy = "private" if publish_at else privacy

    # Limite oficial YouTube: 100 chars no título, 500 chars somados nas tags
    if len(title) > 100:
        raise ValueError(f"Título excede 100 caracteres ({len(title)}c): {title}")

    clean_tags = [t.strip() for t in tags if t.strip()]
    body: dict[str, Any] = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": clean_tags,
            "categoryId": str(category_id),
            "defaultLanguage": default_lang,
            "defaultAudioLanguage": effective_audio_lang,
        },
        "status": {
            "privacyStatus": effective_privacy,
            "embeddable": True,
            "publicStatsViewable": True,
            "selfDeclaredMadeForKids": made_for_kids,
        },
    }
    if publish_at:
        body["status"]["publishAt"] = publish_at

    size_mb = video_path.stat().st_size / (1024 * 1024)
    print(f"\n--- Upload: {video_path.name} ({size_mb:.1f} MB) ---")
    print(f"  Título     : {title} ({len(title)}c)")
    print(f"  Visib.     : {effective_privacy}" + (f" (agendado: {publish_at})" if publish_at else ""))
    print(f"  Idiomas    : texto={default_lang} | áudio={effective_audio_lang}")
    print(f"  Categoria  : {category_id} | Tags: {len(clean_tags)}")
    print(f"  Thumbnail  : {thumbnail_path.name if thumbnail_path else '(nenhuma)'}")

    if dry_run:
        print("  [DRY-RUN] Validação 100% OK — nenhum dado enviado ao YouTube.")
        return {"dry_run": True, "title": title, "video_path": str(video_path)}

    assert youtube is not None
    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        chunksize=CHUNK_SIZE,
        resumable=True,
    )
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    response = None
    retries = 0
    while response is None:
        try:
            status, response = request.next_chunk()
            if status:
                pct = int(status.progress() * 100)
                print(f"  Enviando... {pct:3d}%", flush=True)
        except HttpError as e:
            if e.resp.status in RETRIABLE_STATUS_CODES and retries < 6:
                retries += 1
                sleep_s = random.uniform(1.0, 2.0 ** retries)
                print(f"  HTTP {e.resp.status} temporário — retentando em {sleep_s:.1f}s...")
                time.sleep(sleep_s)
            else:
                raise
        except RETRIABLE_EXCEPTIONS as e:
            if retries < 6:
                retries += 1
                sleep_s = random.uniform(1.0, 2.0 ** retries)
                print(f"  Erro de rede ({e}) — retentando em {sleep_s:.1f}s...")
                time.sleep(sleep_s)
            else:
                raise

    video_id = response["id"]
    watch_url = f"https://www.youtube.com/watch?v={video_id}"
    studio_url = f"https://studio.youtube.com/video/{video_id}/edit"
    print(f"  OK! Vídeo enviado -> ID: {video_id}")
    print(f"  YouTube Studio : {studio_url}")
    print(f"  Link do vídeo  : {watch_url}")

    thumb_ok = False
    if thumbnail_path:
        mime = "image/png" if thumbnail_path.suffix.lower() == ".png" else "image/jpeg"
        thumb_media = MediaFileUpload(str(thumbnail_path), mimetype=mime)
        youtube.thumbnails().set(videoId=video_id, media_body=thumb_media).execute()
        thumb_ok = True
        print(f"  OK! Thumbnail HD+ aplicada: {thumbnail_path.name}")

    if playlist_id:
        youtube.playlistItems().insert(
            part="snippet",
            body={
                "snippet": {
                    "playlistId": playlist_id,
                    "resourceId": {"kind": "youtube#video", "videoId": video_id},
                }
            },
        ).execute()
        print(f"  OK! Adicionado à playlist: {playlist_id}")

    return {
        "video_id": video_id,
        "watch_url": watch_url,
        "studio_url": studio_url,
        "privacy": response.get("status", {}).get("privacyStatus", effective_privacy),
        "thumbnail_set": thumb_ok,
        "title": title,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sob a Viseira (@SobAViseira) — Uploader Oficial YouTube Data API v3 ($0,00)"
    )
    parser.add_argument("--secrets", type=Path, default=DEFAULT_SECRETS, help="Caminho do client_secrets.json")
    parser.add_argument("--token", type=Path, default=DEFAULT_TOKEN, help="Caminho do yt_upload_token.json")
    parser.add_argument("--auth-url", action="store_true", help="Gera a URL de autorização OAuth (youtube.upload)")
    parser.add_argument("--auth-code", type=str, help="URL de retorno ou código OAuth para salvar o token")

    parser.add_argument("--manifest", type=Path, help="JSON com lista de vídeos para subir em lote")
    parser.add_argument("--video", type=Path, help="Arquivo MP4 para upload único")
    parser.add_argument("--title", type=str, help="Título do vídeo (máx. 100 chars)")
    parser.add_argument("--description", type=str, default="", help="Descrição inline")
    parser.add_argument("--description-file", type=Path, help="Arquivo .txt/.md com a descrição")
    parser.add_argument("--tags", type=str, default="", help="Tags separadas por vírgula")
    parser.add_argument("--thumbnail", type=Path, help="Imagem JPG/PNG (<= 2 MB) para thumbnail")
    parser.add_argument("--category", type=str, default=DEFAULT_CATEGORY_ID, help="ID categoria YouTube (padrão 27)")
    parser.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    parser.add_argument("--publish-at", type=str, help="Agendamento RFC3339 (ex: 2026-12-12T18:00:00-03:00)")
    parser.add_argument("--lang", type=str, default="pt-BR", help="Idioma padrão do título/descrição")
    parser.add_argument("--audio-lang", type=str, help="Idioma do áudio (padrão = --lang)")
    parser.add_argument("--playlist", type=str, help="ID opcional da playlist para inserir o vídeo")
    parser.add_argument("--dry-run", action="store_true", help="Valida arquivos e metadados sem fazer upload")
    args = parser.parse_args()

    if args.auth_url:
        print_auth_url(args.secrets)
        return
    if args.auth_code:
        save_auth_code(args.secrets, args.token, args.auth_code)
        return

    youtube = None
    if not args.dry_run:
        creds = load_credentials(args.secrets, args.token)
        youtube = build("youtube", "v3", credentials=creds)

    results: list[dict[str, Any]] = []
    if args.manifest:
        items = json.loads(args.manifest.read_text(encoding="utf-8"))
        if isinstance(items, dict) and "videos" in items:
            items = items["videos"]
        for item in items:
            desc = item.get("description", "")
            if item.get("description_file"):
                desc = Path(item["description_file"]).read_text(encoding="utf-8")
            raw_tags = item.get("tags", [])
            tags = raw_tags.split(",") if isinstance(raw_tags, str) else list(raw_tags)
            res = upload_single_video(
                youtube,
                video_path=Path(item["video"]),
                title=item["title"],
                description=desc,
                tags=tags,
                category_id=str(item.get("category", DEFAULT_CATEGORY_ID)),
                privacy=item.get("privacy", args.privacy),
                publish_at=item.get("publish_at"),
                default_lang=item.get("lang", args.lang),
                audio_lang=item.get("audio_lang"),
                thumbnail_path=Path(item["thumbnail"]) if item.get("thumbnail") else None,
                playlist_id=item.get("playlist"),
                dry_run=args.dry_run,
            )
            results.append(res)
    elif args.video:
        if not args.title:
            parser.error("--title é obrigatório ao usar --video.")
        desc = args.description_file.read_text(encoding="utf-8") if args.description_file else args.description
        tags = [t.strip() for t in args.tags.split(",") if t.strip()]
        res = upload_single_video(
            youtube,
            video_path=args.video,
            title=args.title,
            description=desc,
            tags=tags,
            category_id=args.category,
            privacy=args.privacy,
            publish_at=args.publish_at,
            default_lang=args.lang,
            audio_lang=args.audio_lang,
            thumbnail_path=args.thumbnail,
            playlist_id=args.playlist,
            dry_run=args.dry_run,
        )
        results.append(res)
    else:
        parser.print_help()
        sys.exit(1)

    if results and not args.dry_run:
        out_log = Path("yt_upload_last_result.json")
        out_log.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nResumo salvo em: {out_log.resolve()}")


if __name__ == "__main__":
    main()
