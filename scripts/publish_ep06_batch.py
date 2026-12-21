#!/usr/bin/env python3
"""Upload & Schedule EP06 v5 Master 16:9 (with Thumbnail v2 + Official Playlist) + 3 Shorts V3 to @sobaviseira."""
from __future__ import annotations

import json
import os
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path("/home/antigravity/mateusjsantana/formula-contada-factory")
BASE = ROOT / "videos/V009_EP06_Cadillac_F1_450M_Colapso_2026"
TOKEN = ROOT / "secrets/yt_sob_a_viseira_token.json"
UPLOAD_DIR = Path("/home/antigravity/upload")
PLAYLIST_ID = "PLZbkwsVUF_38"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def get_yt():
    creds = None
    token_path: Path | None = None

    if TOKEN.exists():
        token_path = TOKEN
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    elif os.environ.get("YT_SOB_A_VISEIRA_TOKEN_JSON", "").strip():
        info = json.loads(os.environ["YT_SOB_A_VISEIRA_TOKEN_JSON"])
        creds = Credentials.from_authorized_user_info(info, SCOPES)
    elif UPLOAD_DIR.exists():
        candidates = sorted(
            UPLOAD_DIR.rglob("*token*.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if candidates:
            token_path = candidates[0]
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if creds is None:
        raise FileNotFoundError(
            "Missing secrets/yt_sob_a_viseira_token.json or YT_SOB_A_VISEIRA_TOKEN_JSON"
        )

    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        if token_path is not None:
            token_path.write_text(creds.to_json(), encoding="utf-8")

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
    media = MediaFileUpload(
        str(video_path), mimetype="video/mp4", resumable=True, chunksize=8 * 1024 * 1024
    )
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"  [{video_path.name}] {int(status.progress() * 100)}%", flush=True)
    vid = resp["id"]
    print(f"[UPLOAD OK] {vid} | {publish_at_utc} | {title}", flush=True)

    if thumbnail_path and thumbnail_path.exists():
        mime = "image/jpeg" if thumbnail_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        yt.thumbnails().set(
            videoId=vid,
            media_body=MediaFileUpload(str(thumbnail_path), mimetype=mime),
        ).execute()
        print(f"  [THUMBNAIL OK] {thumbnail_path.name} -> {vid}", flush=True)
    return vid


def main():
    long_video = BASE / "04_entregaveis_16x9/EP06_Cadillac_F1_450M_Colapso_2026_16x9.mp4"
    long_thumb = BASE / "04_entregaveis_16x9/EP06_Thumbnail_Cadillac_1280x720.jpg"
    short01 = BASE / "05_shorts_9x16/EP06_V3_Short01_Cadillac_450M_Zero_Pontos_9x16.mp4"
    short02 = BASE / "05_shorts_9x16/EP06_V3_Short02_Por_Que_Toto_Wolff_Detonou_Cadillac_9x16.mp4"
    short03 = BASE / "05_shorts_9x16/EP06_V3_Short03_Colapso_Cadillac_Bottas_Expurgo_2026_9x16.mp4"

    for p in (long_video, long_thumb, short01, short02, short03):
        if not p.exists():
            raise FileNotFoundError(f"Required asset missing: {p}")

    yt = get_yt()

    long_desc = (
        "A Cadillac pagou US$ 450 milhões de taxa anti-diluição para entrar na Fórmula 1, comprometeu mais de "
        "US$ 600 milhões com a fábrica de motores nos EUA e terminou 2026 em 11º lugar com zero pontos — mas já "
        "aparece em relatos de venda avaliada em US$ 3 bilhões.\n\n"
        "Neste dossiê do Sob a Viseira, abrimos os registros da Companies House no Reino Unido (Mark Walter como "
        "único controlador), a divisão societária estimada entre TWG Global e General Motors, os 10 abandonos de "
        "Valtteri Bottas, o expurgo de Graeme Lowdon, Pat Symonds e Marc Hynes, o embate público com Toto Wolff "
        "no Catar e o que realmente diz a carta do Departamento de Justiça dos EUA (DOJ) divulgada em dezembro de 2026.\n\n"
        "⏱️ CAPÍTULOS:\n"
        "00:00 O erro de US$ 450M\n"
        "00:28 De Andretti à taxa recorde\n"
        "01:22 Quem manda na Cadillac F1\n"
        "02:39 Zero pontos e 10 abandonos\n"
        "03:40 O expurgo no comando\n"
        "04:23 Venda por US$ 3 bi?\n"
        "05:39 A carta do DOJ\n\n"
        "📌 Assista também ao nosso dossiê anterior: Por Que Ninguém Sobrevive no Comando da Ferrari (https://youtu.be/6a6Gy6MLiCo)\n"
        "📌 Inscreva-se no Sob a Viseira para os bastidores financeiros e políticos reais da Fórmula 1.\n\n"
        "#Formula1 #CadillacF1 #F12026 #TotoWolff #SergioPerez #ValtteriBottas #GeneralMotors #F1 #SobAViseira"
    )

    long_tags = [
        "Cadillac F1", "Cadillac Fórmula 1 2026", "Cadillac 450 milhões F1",
        "Mark Walter Cadillac", "Toto Wolff Cadillac", "Sergio Perez Cadillac",
        "Valtteri Bottas Cadillac", "Michael Andretti F1", "TWG Global F1",
        "General Motors Fórmula 1", "Graeme Lowdon", "Pat Symonds",
        "Marcin Budkowski", "bastidores Fórmula 1", "Sob a Viseira",
    ]

    results = {}

    # 1. EP06 Long 16:9 — Sun Dec 20, 2026 21:30 BRT (2026-12-21T00:30:00Z)
    ep06_id = upload_video(
        yt,
        video_path=long_video,
        title="O Erro de US$ 450M? Como a Cadillac Afundou em 2026",
        description=long_desc,
        tags=long_tags,
        publish_at_utc="2026-12-21T00:30:00Z",
        thumbnail_path=long_thumb,
    )
    results["ep06_long"] = {
        "id": ep06_id,
        "url": f"https://studio.youtube.com/video/{ep06_id}/edit",
        "publishAt": "2026-12-21T00:30:00Z",
        "brt": "Dom 20/12 21:30 BRT",
    }

    # Add EP06 to Official Playlist at position 0 (top!)
    yt.playlistItems().insert(
        part="snippet",
        body={
            "snippet": {
                "playlistId": PLAYLIST_ID,
                "position": 0,
                "resourceId": {"kind": "youtube#video", "videoId": ep06_id},
            }
        },
    ).execute()
    print(f"  [PLAYLIST OK] Added {ep06_id} to {PLAYLIST_ID} at position 0", flush=True)

    # 2. 3 Standalone EP06 Shorts V3 (Full-Screen 9:16, EP05 cadence: +1h30, D+1 12:00, D+2 12:00 BRT)
    shorts_plan = [
        (
            "short01",
            short01,
            "A Cadillac Pagou US$ 450M Pra Fazer Zero Pontos na F1",
            "Pagar US$ 450 milhões de taxa anti-diluição, comprometer mais de US$ 600 milhões com a fábrica de motores nos EUA e terminar 2026 com zero pontos — mas seguir valendo bilhões em rumores de venda.\n\nO dinheiro da Fórmula 1 já vale mais do que a pista? Comenta aqui!\n\n▶ Dossiê completo no vídeo relacionado acima.\n#Formula1 #CadillacF1 #F12026 #SobAViseira #Shorts",
            ["Cadillac F1", "Fórmula 1", "F1 2026", "450 milhões", "TWG Global", "Shorts", "Sob a Viseira"],
            "2026-12-21T02:00:00Z",
            "Dom 20/12 23:00 BRT",
        ),
        (
            "short02",
            short02,
            "Por Que Toto Wolff Detonou a Cadillac na F1",
            "No GP do Catar 2026, Toto Wolff detonou a Cadillac após relatos de uma possível venda parcial de US$ 3 bilhões sem um único ponto na pista — e Zak Brown apoiou a crítica enquanto a FIA pressionava a General Motors.\n\nWolff tem razão ou está com medo de perder dinheiro? Comenta aí!\n\n▶ Dossiê completo no vídeo relacionado acima.\n#Formula1 #TotoWolff #CadillacF1 #F12026 #SobAViseira #Shorts",
            ["Toto Wolff", "Cadillac F1", "Mark Walter", "Zak Brown", "F1 2026", "Shorts", "Sob a Viseira"],
            "2026-12-21T15:00:00Z",
            "Seg 21/12 12:00 BRT",
        ),
        (
            "short03",
            short03,
            "10 Abandonos e 3 Chefes Fora: O Desastre da Cadillac",
            "Superaquecimento, incêndios nos freios, falha de suspensão no México e 10 abandonos de Valtteri Bottas: mesmo com Sergio Pérez e Bottas, a Cadillac zerou 2026 e viu Graeme Lowdon, Pat Symonds e Marc Hynes saírem em 12 meses.\n\nA Cadillac vira o jogo em 2027 ou segue na lanterna? Responde aqui!\n\n▶ Dossiê completo no vídeo relacionado acima.\n#Formula1 #CadillacF1 #ValtteriBottas #SergioPerez #F12026 #SobAViseira #Shorts",
            ["Cadillac F1", "Valtteri Bottas", "Sergio Perez", "Graeme Lowdon", "Pat Symonds", "Shorts", "Sob a Viseira"],
            "2026-12-22T15:00:00Z",
            "Ter 22/12 12:00 BRT",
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
    print("\n=== EP06 YOUTUBE SCHEDULE COMPLETE ===")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
