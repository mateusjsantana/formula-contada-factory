#!/usr/bin/env python3
"""Upload & Schedule EP05 V3 Master 16:9 (with Nano Banana Pro Thumbnail + Official Playlist) + 3 Shorts V3 to @sobaviseira."""
from __future__ import annotations

import json
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path("/home/antigravity/f1-channel-factory")
BASE = ROOT / "videos/V008_EP05_Ferrari_Queda_Vasseur_Horner"
TOKEN = ROOT / "secrets/yt_sob_a_viseira_token.json"
PLAYLIST_ID = "PLZbkwsVUF_38"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def get_yt():
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def upload_video(
    yt,
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    publish_at_utc: str,
    thumbnail_path: Path | None = None,
) -> str:
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "17",  # Sports
            "defaultLanguage": "pt-BR",
            "defaultAudioLanguage": "pt-BR",
        },
        "status": {
            "privacyStatus": "private",
            "publishAt": publish_at_utc,
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True, chunksize=8 * 1024 * 1024)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"  [{video_path.name}] {int(status.progress() * 100)}%", flush=True)
    vid = resp["id"]
    print(f"[UPLOAD OK] {vid} | {publish_at_utc} | {title}", flush=True)

    if thumbnail_path and thumbnail_path.exists():
        yt.thumbnails().set(
            videoId=vid,
            media_body=MediaFileUpload(str(thumbnail_path), mimetype="image/png"),
        ).execute()
        print(f"  [THUMBNAIL OK] {thumbnail_path.name} -> {vid}", flush=True)
    return vid


def main():
    yt = get_yt()

    long_desc = (
        "Em 14 de dezembro de 2026, uma semana após o fim da temporada em Abu Dhabi, Frédéric Vasseur pediu demissão "
        "da Ferrari com efeito imediato — encerrando um ciclo de 4 anos com 8 vitórias, 2 vice-campeonatos de Construtores "
        "e zero títulos mundiais.\n\n"
        "Com a saída de Vasseur e a entrada interina do CEO Benedetto Vigna, a Scuderia completou 18 anos consecutivos "
        "sem conquistar um campeonato e chegou ao 6º nome no comando desde 2008. Neste dossiê do Sob a Viseira, abrimos "
        "os bastidores da guerra interna entre Lewis Hamilton e Charles Leclerc em 2026 (México e Las Vegas), o histórico "
        "da porta giratória de Maranello desde Jean Todt e o motivo real pelo qual a Ferrari descartou Christian Horner.\n\n"
        "⏱️ CAPÍTULOS:\n"
        "00:00 14 de dezembro de 2026: a demissão relâmpago de Fred Vasseur\n"
        "01:13 A guerra interna Hamilton vs. Leclerc em 2026 (México e Las Vegas)\n"
        "02:35 A porta giratória de 18 anos: de Jean Todt a Mattia Binotto\n"
        "04:12 Por que a Ferrari descartou Christian Horner — e quem pode assumir\n"
        "05:35 A verdadeira maldição de Maranello\n\n"
        "📌 Inscreva-se no Sob a Viseira para os bastidores reais e dossiês financeiros da Fórmula 1.\n\n"
        "#Formula1 #Ferrari #FredVasseur #ChristianHorner #LewisHamilton #CharlesLeclerc #F1 #SobAViseira"
    )

    long_tags = [
        "Fred Vasseur", "Ferrari", "Vasseur sai da Ferrari", "Christian Horner Ferrari",
        "Lewis Hamilton Ferrari", "Charles Leclerc", "Fórmula 1", "F1 2026", "F1 2027",
        "John Elkann", "Jean Todt", "Mattia Binotto", "bastidores F1", "crise na Ferrari",
        "Sob a Viseira",
    ]

    results = {}

    # 1. EP05 Long 16:9 — TODAY Tue Dec 15, 2026 18:30 BRT (21:30 UTC)
    ep05_id = upload_video(
        yt,
        video_path=BASE / "04_entregaveis_16x9/EP05_Ferrari_Queda_Vasseur_Horner_VOX_V3_16x9.mp4",
        title="Por Que Ninguém Sobrevive no Comando da Ferrari",
        description=long_desc,
        tags=long_tags,
        publish_at_utc="2026-12-15T21:30:00Z",
        thumbnail_path=BASE / "04_entregaveis_16x9/EP05_thumbnail_1280x720.png",
    )
    results["ep05_long"] = {
        "id": ep05_id,
        "url": f"https://studio.youtube.com/video/{ep05_id}/edit",
        "publishAt": "2026-12-15T21:30:00Z",
        "brt": "Ter 15/12 18:30 BRT",
    }

    # Add EP05 to Official Playlist at position 0 (top!)
    yt.playlistItems().insert(
        part="snippet",
        body={
            "snippet": {
                "playlistId": PLAYLIST_ID,
                "position": 0,
                "resourceId": {"kind": "youtube#video", "videoId": ep05_id},
            }
        },
    ).execute()
    print(f"  [PLAYLIST OK] Added {ep05_id} to {PLAYLIST_ID} at position 0", flush=True)

    # 2. 3 Standalone EP05 Shorts V3 (Full-Screen 9:16)
    shorts_plan = [
        (
            "short01",
            BASE / "05_shorts_9x16/EP05_V3_Short01_Por_Que_Vasseur_Saiu_da_Ferrari_9x16.mp4",
            "Por Que Vasseur Saiu da Ferrari? 6º Chefe em 18 Anos",
            "Frédéric Vasseur pediu demissão da Ferrari com efeito imediato — o 6º chefe de equipe em 18 anos sem título em Maranello. A culpa era do Vasseur ou da diretoria da Ferrari? Comenta aqui!\n\nAssista ao dossiê completo no canal Sob a Viseira.\n\n#Formula1 #Ferrari #FredVasseur #F1 #Shorts #SobAViseira",
            ["Fred Vasseur", "Ferrari", "F1", "Formula 1", "Maranello", "Shorts", "Sob a Viseira"],
            "2026-12-15T23:00:00Z",
            "Ter 15/12 20:00 BRT",
        ),
        (
            "short02",
            BASE / "05_shorts_9x16/EP05_V3_Short02_Por_Que_Ferrari_Descartou_Horner_9x16.mp4",
            "Por Que a Ferrari Descartou Christian Horner",
            "Duas horas após a saída de Vasseur, o nome de Christian Horner incendiou o paddock — mas a Ferrari descartou a contratação na hora. Maranello errou em vetar Horner? Sim ou não nos comentários!\n\nAssista ao dossiê completo no canal Sob a Viseira.\n\n#Formula1 #Ferrari #ChristianHorner #LewisHamilton #F1 #Shorts #SobAViseira",
            ["Christian Horner", "Ferrari", "John Elkann", "Lewis Hamilton", "Formula 1", "Shorts", "Sob a Viseira"],
            "2026-12-16T15:00:00Z",
            "Qua 16/12 12:00 BRT",
        ),
        (
            "short03",
            BASE / "05_shorts_9x16/EP05_V3_Short03_Guerra_Hamilton_vs_Leclerc_2026_9x16.mp4",
            "A Guerra Hamilton vs. Leclerc Que Derrubou Vasseur",
            "Os choques entre Lewis Hamilton e Charles Leclerc no México e em Las Vegas expuseram a falta de comando na garagem da Ferrari em 2026. De quem foi a culpa? Hamilton ou Leclerc? Comenta!\n\nAssista ao dossiê completo no canal Sob a Viseira.\n\n#Formula1 #LewisHamilton #CharlesLeclerc #Ferrari #F1 #Shorts #SobAViseira",
            ["Lewis Hamilton", "Charles Leclerc", "Ferrari", "F1 2026", "Formula 1", "Shorts", "Sob a Viseira"],
            "2026-12-17T15:00:00Z",
            "Qui 17/12 12:00 BRT",
        ),
    ]

    for key, path, title, desc, tags, pub_utc, brt in shorts_plan:
        sid = upload_video(yt, path, title, desc, tags, pub_utc)
        results[key] = {
            "id": sid,
            "url": f"https://studio.youtube.com/video/{sid}/edit",
            "title": title,
            "publishAt": pub_utc,
            "brt": brt,
        }

    out_log = BASE / "04_entregaveis_16x9/youtube_publish_receipt.json"
    out_log.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n=== EP05 YOUTUBE SCHEDULE COMPLETE ===")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
