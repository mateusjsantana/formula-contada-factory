#!/usr/bin/env python3
"""
Sob a Viseira (@SobAViseira) — Sincronizador Automático YouTube Analytics -> Google Drive
---------------------------------------------------------------------------------
Coleta via APIs oficiais do Google (100% gratuito, OAuth2 somente leitura no YouTube):
  1. Metadados completos dos últimos vídeos (título, privacidade, idioma de áudio/texto,
     tags, duração, madeForKids, status de processamento/bloqueio).
  2. Métricas de desempenho por vídeo (views, tempo de exibição, duração média,
     % média assistida, inscritos ganhos, likes, comentários, compartilhamentos).
  3. Origens de tráfego por vídeo (Shorts Feed, Busca, Sugeridos, Navegação, Externo).
  4. Curva de retenção (audienceWatchRatio) dos últimos 5 vídeos.
  5. Envia/atualiza automaticamente `05_ANALYTICS_YOUTUBE_ATUAL.json` e
     `05_ANALYTICS_YOUTUBE_ATUAL.md` na pasta `00_MEMORIA_DO_PROJETO` do Google Drive.

Uso local:
    pip install google-auth-oauthlib google-api-python-client
    python scripts/yt_analytics_sync.py --secrets client_secrets.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

# Pasta oficial 00_MEMORIA_DO_PROJETO no Google Drive do canal Vai e Faz
DEFAULT_DRIVE_FOLDER_ID = "1pjcG4Qu1LDVv5HAl2fDVWq8lrVvPRXze"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def authenticate(secrets_path: Path, token_path: Path, manual_auth: bool = False) -> Credentials:
    creds: Credentials | None = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not secrets_path.exists():
                raise FileNotFoundError(
                    f"Arquivo '{secrets_path}' não encontrado. "
                    "Baixe o OAuth Client JSON (Desktop App) no Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(secrets_path), SCOPES)
            if manual_auth:
                flow.redirect_uri = "http://localhost:8080/"
                auth_url, _ = flow.authorization_url(prompt="consent", access_type="offline")
                print("\n=== PASSO 1: Abra este link no seu navegador e autorize a conta do @fazevai ===\n")
                print(auth_url)
                print(
                    "\n=== PASSO 2: Após autorizar, o navegador vai mostrar 'Não é possível acessar esse site' "
                    "em http://localhost:8080/?... (ISSO É NORMAL!).\n"
                    "Copie a URL INTEIRA da barra de endereço do navegador e cole aqui abaixo ===\n"
                )
                redirected = input("Cole a URL completa (http://localhost:8080/?...): ").strip()
                os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
                flow.fetch_token(authorization_response=redirected)
                creds = flow.credentials
            else:
                creds = flow.run_local_server(port=0)
        token_path.write_text(creds.to_json(), encoding="utf-8")
    return creds


def fetch_channel_and_videos(youtube: Any, max_videos: int = 25) -> dict[str, Any]:
    ch_resp = youtube.channels().list(
        part="snippet,contentDetails,statistics,status",
        mine=True,
    ).execute()
    if not ch_resp.get("items"):
        raise RuntimeError("Nenhum canal YouTube encontrado para a conta autenticada.")

    ch = ch_resp["items"][0]
    uploads_playlist = ch["contentDetails"]["relatedPlaylists"]["uploads"]

    video_ids: list[str] = []
    next_page: str | None = None
    while len(video_ids) < max_videos:
        pl_resp = youtube.playlistItems().list(
            part="contentDetails",
            playlistId=uploads_playlist,
            maxResults=min(50, max_videos - len(video_ids)),
            pageToken=next_page,
        ).execute()
        for item in pl_resp.get("items", []):
            video_ids.append(item["contentDetails"]["videoId"])
        next_page = pl_resp.get("nextPageToken")
        if not next_page:
            break

    videos: list[dict[str, Any]] = []
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i : i + 50]
        v_resp = youtube.videos().list(
            part="snippet,contentDetails,statistics,status",
            id=",".join(batch),
        ).execute()
        for v in v_resp.get("items", []):
            sn = v.get("snippet", {})
            st = v.get("status", {})
            cd = v.get("contentDetails", {})
            stats = v.get("statistics", {})
            videos.append(
                {
                    "video_id": v["id"],
                    "url": f"https://www.youtube.com/watch?v={v['id']}",
                    "title": sn.get("title", ""),
                    "published_at": sn.get("publishedAt", ""),
                    "category_id": sn.get("categoryId", ""),
                    "default_language": sn.get("defaultLanguage"),
                    "default_audio_language": sn.get("defaultAudioLanguage"),
                    "tags_count": len(sn.get("tags", [])),
                    "tags": sn.get("tags", [])[:15],
                    "description_chars": len(sn.get("description", "")),
                    "duration_iso": cd.get("duration", ""),
                    "privacy_status": st.get("privacyStatus", ""),
                    "upload_status": st.get("uploadStatus", ""),
                    "made_for_kids": st.get("selfDeclaredMadeForKids"),
                    "embeddable": st.get("embeddable"),
                    "public_views": int(stats.get("viewCount", 0)),
                    "public_likes": int(stats.get("likeCount", 0)),
                    "public_comments": int(stats.get("commentCount", 0)),
                }
            )

    return {
        "channel_id": ch["id"],
        "channel_title": ch["snippet"].get("title", ""),
        "custom_url": ch["snippet"].get("customUrl", ""),
        "country": ch["snippet"].get("country", ""),
        "subscribers": int(ch["statistics"].get("subscriberCount", 0)),
        "total_views": int(ch["statistics"].get("viewCount", 0)),
        "total_videos": int(ch["statistics"].get("videoCount", 0)),
        "videos": videos,
    }


def fetch_analytics(yt_analytics: Any, videos: list[dict[str, Any]], days: int = 90) -> dict[str, Any]:
    end_date = dt.date.today().isoformat()
    start_date = (dt.date.today() - dt.timedelta(days=days)).isoformat()

    # 1. Métricas gerais por vídeo nos últimos N dias
    per_video: dict[str, dict[str, Any]] = {}
    try:
        resp = yt_analytics.reports().query(
            ids="channel==MINE",
            startDate=start_date,
            endDate=end_date,
            metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained",
            dimensions="video",
            sort="-views",
            maxResults=50,
        ).execute()
        headers = [h["name"] for h in resp.get("columnHeaders", [])]
        for row in resp.get("rows", []):
            rec = dict(zip(headers, row))
            vid = rec.pop("video")
            per_video[vid] = rec
    except Exception as exc:
        per_video["_error"] = {"message": str(exc)}

    # 2. Origens de tráfego + curva de retenção dos 5 vídeos mais recentes
    traffic_by_video: dict[str, list[dict[str, Any]]] = {}
    retention_by_video: dict[str, list[dict[str, Any]]] = {}
    for v in videos[:5]:
        vid = v["video_id"]
        try:
            tr = yt_analytics.reports().query(
                ids="channel==MINE",
                startDate=start_date,
                endDate=end_date,
                metrics="views,estimatedMinutesWatched",
                dimensions="insightTrafficSourceType",
                filters=f"video=={vid}",
                sort="-views",
            ).execute()
            th = [h["name"] for h in tr.get("columnHeaders", [])]
            traffic_by_video[vid] = [dict(zip(th, r)) for r in tr.get("rows", [])]
        except Exception as exc:
            traffic_by_video[vid] = [{"error": str(exc)}]

        try:
            ret = yt_analytics.reports().query(
                ids="channel==MINE",
                startDate=start_date,
                endDate=end_date,
                metrics="audienceWatchRatio,relativeRetentionPerformance",
                dimensions="elapsedVideoTimeRatio",
                filters=f"video=={vid}",
            ).execute()
            rh = [h["name"] for h in ret.get("columnHeaders", [])]
            rows = [dict(zip(rh, r)) for r in ret.get("rows", [])]
            # Amostra de 10 em 10% para manter relatório compacto e legível
            retention_by_video[vid] = rows[::10] if len(rows) > 20 else rows
        except Exception as exc:
            retention_by_video[vid] = [{"error": str(exc)}]

    return {
        "window": {"start_date": start_date, "end_date": end_date, "days": days},
        "per_video": per_video,
        "traffic_by_video": traffic_by_video,
        "retention_by_video": retention_by_video,
    }


def render_markdown(payload: dict[str, Any]) -> str:
    ch = payload["channel"]
    an = payload["analytics"]
    per_v = an.get("per_video", {})
    traffic = an.get("traffic_by_video", {})

    lines = [
        f"# 05 — Analytics YouTube Atual ({ch['channel_title']} / {ch['custom_url']})",
        "",
        f"**Atualizado em (UTC):** `{payload['generated_at_utc']}`  ",
        f"**Inscritos:** `{ch['subscribers']}` | **Views totais:** `{ch['total_views']}` | **Vídeos:** `{ch['total_videos']}` | **País:** `{ch['country'] or 'N/D'}`",
        "",
        "## Últimos Vídeos (Metadados + Desempenho)",
        "",
        "| Publicação | Título | Status | Idioma Áudio | Idioma Texto | Views | Avg % | Avg Dur (s) | Subs+ |",
        "| :--- | :--- | :---: | :---: | :---: | ---: | ---: | ---: | ---: |",
    ]

    for v in ch["videos"]:
        vid = v["video_id"]
        m = per_v.get(vid, {})
        pub = (v["published_at"] or "")[:10]
        title = v["title"].replace("|", "/")
        views = m.get("views", v["public_views"])
        avg_pct = f"{m['averageViewPercentage']:.1f}%" if "averageViewPercentage" in m else "-"
        avg_dur = f"{m['averageViewDuration']:.0f}s" if "averageViewDuration" in m else "-"
        subs = m.get("subscribersGained", "-")
        lines.append(
            f"| `{pub}` | [{title}]({v['url']}) | `{v['privacy_status']}` | "
            f"`{v['default_audio_language'] or 'N/D'}` | `{v['default_language'] or 'N/D'}` | "
            f"{views} | {avg_pct} | {avg_dur} | {subs} |"
        )

    lines.extend(["", "## Origens de Tráfego (5 Vídeos Mais Recentes)", ""])
    for v in ch["videos"][:5]:
        vid = v["video_id"]
        lines.append(f"### {v['title']} (`{vid}`)")
        rows = traffic.get(vid, [])
        if not rows:
            lines.append("- Sem dados de tráfego registrados ainda pela YouTube Analytics API.")
        else:
            for r in rows:
                if "error" in r:
                    lines.append(f"- Erro: `{r['error']}`")
                else:
                    lines.append(
                        f"- `{r.get('insightTrafficSourceType')}`: **{r.get('views', 0)} views** "
                        f"({r.get('estimatedMinutesWatched', 0)} min)"
                    )
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def upload_or_update_drive(
    drive: Any,
    folder_id: str,
    filename: str,
    content_bytes: bytes,
    mime_type: str,
) -> str:
    q = f"name = '{filename}' and '{folder_id}' in parents and trashed = false"
    existing = drive.files().list(q=q, fields="files(id, name)").execute().get("files", [])
    media = MediaIoBaseUpload(io.BytesIO(content_bytes), mimetype=mime_type, resumable=False)

    if existing:
        file_id = existing[0]["id"]
        drive.files().update(fileId=file_id, media_body=media).execute()
        return file_id
    meta = {"name": filename, "parents": [folder_id]}
    created = drive.files().create(body=meta, media_body=media, fields="id").execute()
    return created["id"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Sincroniza YouTube Analytics para o Google Drive (Vai e Faz).")
    parser.add_argument("--secrets", default="secrets/client_secret.json", help="Caminho para o OAuth client_secrets.json")
    parser.add_argument("--token", default="secrets/yt_sob_a_viseira_token.json", help="Arquivo de cache do token OAuth")
    parser.add_argument("--folder-id", default=DEFAULT_DRIVE_FOLDER_ID, help="ID da pasta no Google Drive")
    parser.add_argument("--max-videos", type=int, default=20, help="Quantidade de vídeos recentes para auditar")
    parser.add_argument("--days", type=int, default=90, help="Janela de dias do Analytics")
    parser.add_argument("--no-drive", action="store_true", help="Salva apenas localmente sem enviar ao Drive")
    parser.add_argument("--manual-auth", action="store_true", help="Modo manual para terminal remoto/VM sem navegador local")
    parser.add_argument("--out-dir", default=".", help="Diretório local para salvar os relatórios")
    args = parser.parse_args()

    creds = authenticate(Path(args.secrets), Path(args.token), manual_auth=args.manual_auth)
    youtube = build("youtube", "v3", credentials=creds)
    yt_analytics = build("youtubeAnalytics", "v2", credentials=creds)

    channel_data = fetch_channel_and_videos(youtube, max_videos=args.max_videos)
    analytics_data = fetch_analytics(yt_analytics, channel_data["videos"], days=args.days)

    payload = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "channel": channel_data,
        "analytics": analytics_data,
    }

    md_text = render_markdown(payload)
    json_bytes = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    md_bytes = md_text.encode("utf-8")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "05_ANALYTICS_YOUTUBE_ATUAL.json").write_bytes(json_bytes)
    (out_dir / "05_ANALYTICS_YOUTUBE_ATUAL.md").write_bytes(md_bytes)
    print(f"Salvo localmente em: {out_dir.resolve()}")

    if not args.no_drive:
        drive = build("drive", "v3", credentials=creds)
        json_id = upload_or_update_drive(
            drive, args.folder_id, "05_ANALYTICS_YOUTUBE_ATUAL.json", json_bytes, "application/json"
        )
        md_id = upload_or_update_drive(
            drive, args.folder_id, "05_ANALYTICS_YOUTUBE_ATUAL.md", md_bytes, "text/markdown"
        )
        print(f"Drive atualizado! JSON ID: {json_id} | MD ID: {md_id}")


if __name__ == "__main__":
    main()
