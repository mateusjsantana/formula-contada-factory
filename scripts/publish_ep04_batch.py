#!/usr/bin/env python3
"""Upload & Schedule EP04 Master 16:9 (with Nano Banana Pro Thumbnail + Official Playlist) + 3 Shorts V3 to @sobaviseira."""
from __future__ import annotations

import json
import re
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path("/home/antigravity/f1-channel-factory")
BASE = ROOT / "videos/V007_EP04_Hamilton_Ferrari_100M"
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
        "Em 1º de fevereiro de 2024, sem dar uma única volta de Ferrari e sem sequer pisar em Fiorano, "
        "Lewis Hamilton fez a Scuderia ganhar US$ 7 bilhões em valor de mercado em um único dia na Bolsa de Nova Iorque.\n\n"
        "Muita gente no paddock chamou de loucura a Ferrari montar um pacote de US$ 100 milhões por ano para um piloto de 40 anos — "
        "tornando Hamilton o primeiro piloto da história da Fórmula 1 a romper a barreira dos 100 milhões de dólares em uma única temporada (Sportico, 2026). "
        "Mas, quando você abre a planilha de Wall Street, os bastidores da negociação entre John Elkann, Frédéric Vasseur e Toto Wolff, "
        "o império paralelo em Hollywood com Brad Pitt (Dawn Apollo Films) e a reviravolta bizarra da garagem de US$ 30 milhões, a conta muda completamente.\n\n"
        "⏱️ CAPÍTULOS:\n"
        "00:00 O choque de +US$ 7 bilhões na Bolsa de Nova Iorque\n"
        "00:47 O primeiro piloto de US$ 100 milhões da história da F1\n"
        "01:18 Os bastidores do contrato: John Elkann, Vasseur e Toto Wolff\n"
        "02:46 A realidade da pista em 2025: Fiorano, Schumacher e Charles Leclerc\n"
        "04:21 O império paralelo em Hollywood (Dawn Apollo Films e Brad Pitt)\n"
        "05:42 A bomba da garagem de US$ 30M e o único carro que Hamilton ainda sonha ter\n\n"
        "📌 Inscreva-se no Sob a Viseira para mais dossiês financeiros, contratos milionários e bastidores reais da Fórmula 1.\n\n"
        "#Formula1 #LewisHamilton #Ferrari #F1 #Maranello #SobAViseira"
    )

    long_tags = [
        "Lewis Hamilton", "Ferrari", "Hamilton Ferrari", "salário Lewis Hamilton",
        "contrato Hamilton Ferrari", "Fórmula 1", "F1 2025", "F1 2026",
        "John Elkann", "Frédéric Vasseur", "Charles Leclerc", "Toto Wolff",
        "Michael Schumacher", "Ferrari F40", "bastidores F1", "Sob a Viseira",
    ]

    results = {}

    # 1. EP04 Long 16:9 — Wed Dec 16, 2026 18:00 BRT (21:00 UTC)
    ep04_id = upload_video(
        yt,
        video_path=BASE / "04_entregaveis_16x9/EP04_Hamilton_Ferrari_100M_VOX_16x9.mp4",
        title="Por Que a Ferrari Pagou US$ 100M a Hamilton",
        description=long_desc,
        tags=long_tags,
        publish_at_utc="2026-12-16T21:00:00Z",
        thumbnail_path=BASE / "04_entregaveis_16x9/EP04_thumbnail_1280x720.png",
    )
    results["ep04_long"] = {"id": ep04_id, "publishAt": "2026-12-16T21:00:00Z", "brt": "Qua 16/12 18:00 BRT"}

    # Add EP04 to Official Playlist at position 0 (top!)
    yt.playlistItems().insert(
        part="snippet",
        body={
            "snippet": {
                "playlistId": PLAYLIST_ID,
                "position": 0,
                "resourceId": {"kind": "youtube#video", "videoId": ep04_id},
            }
        },
    ).execute()
    print(f"  [PLAYLIST OK] Added {ep04_id} to {PLAYLIST_ID} at position 0", flush=True)

    # 2. 3 Standalone EP04 Shorts V3 (Full-Screen 9:16, 29-31s)
    shorts_plan = [
        (
            "short01",
            BASE / "05_shorts_9x16/v3_fullscreen/EP04_V3_Short01_Hamilton_7Bi_em_1_Dia_9x16.mp4",
            "Como Hamilton Deu US$ 7 Bi à Ferrari em 1 Dia",
            "Sem dar uma única volta de Ferrari, Lewis Hamilton fez a Scuderia ganhar US$ 7 bilhões em valor de mercado em um único dia na Bolsa de Nova Iorque. Pra você: jogada de gênio da Ferrari ou dinheiro jogado fora? Comenta aqui!\n\nAssista ao documentário completo no link abaixo.\n\n#Formula1 #LewisHamilton #Ferrari #F1 #Shorts #SobAViseira",
            ["Lewis Hamilton", "Ferrari", "F1", "Formula 1", "Wall Street", "Shorts", "Sob a Viseira"],
            "2026-12-16T23:00:00Z",
            "Qua 16/12 20:00 BRT",
        ),
        (
            "short02",
            BASE / "05_shorts_9x16/v3_fullscreen/EP04_V3_Short02_Hamilton_Vendeu_Todos_os_Carros_9x16.mp4",
            "Por Que Hamilton Vendeu Todos os Seus Carros",
            "O piloto mais bem pago da história da Ferrari vendeu toda a sua coleção de US$ 30 milhões (Pagani Zonda, McLaren F1, LaFerrari) para investir em arte — e revelou o único carro que ainda compraria: uma Ferrari F40 clássica. Você faria o mesmo?\n\nAssista ao documentário completo no link abaixo.\n\n#Formula1 #LewisHamilton #FerrariF40 #F1 #Shorts #SobAViseira",
            ["Lewis Hamilton", "Ferrari F40", "Pagani Zonda", "McLaren F1", "Formula 1", "Shorts", "Sob a Viseira"],
            "2026-12-17T21:00:00Z",
            "Qui 17/12 18:00 BRT",
        ),
        (
            "short03",
            BASE / "05_shorts_9x16/v3_fullscreen/EP04_V3_Short03_Primeiro_Piloto_100M_na_F1_9x16.mp4",
            "O 1º Piloto de US$ 100 Milhões na História da F1",
            "Lewis Hamilton se tornou o primeiro piloto da história da Fórmula 1 a faturar US$ 100 milhões em uma única temporada — somando Ferrari, marcas globais e Hollywood com Brad Pitt. Ele já passou Schumacher fora das pistas? Sim ou não nos comentários!\n\nAssista ao documentário completo no link abaixo.\n\n#Formula1 #LewisHamilton #Ferrari #MichaelSchumacher #F1 #Shorts #SobAViseira",
            ["Lewis Hamilton", "Ferrari", "Michael Schumacher", "Brad Pitt", "Formula 1", "Shorts", "Sob a Viseira"],
            "2026-12-18T21:00:00Z",
            "Sex 18/12 18:00 BRT",
        ),
    ]

    for key, path, title, desc, tags, pub_utc, brt in shorts_plan:
        sid = upload_video(yt, path, title, desc, tags, pub_utc)
        results[key] = {"id": sid, "title": title, "publishAt": pub_utc, "brt": brt}

    out_log = BASE / "04_entregaveis_16x9/youtube_publish_receipt.json"
    out_log.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n=== EP04 YOUTUBE SCHEDULE COMPLETE ===")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
