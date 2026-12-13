#!/usr/bin/env python3
"""Upload & schedule the 3 EP01 (Brawn GP 2009) Shorts with raised mobile safe-zone captions (y=1230)."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path("/home/antigravity/f1-channel-factory")
sys.path.insert(0, str(ROOT / "scripts"))
from yt_auth import load_creds

LOG_PATH = ROOT / "brand/analytics/youtube_upload_log.json"
EP01_SHORTS = ROOT / "videos/V004_EP01_Brawn_GP_2009_1_Libra/05_shorts_9x16"

JOBS = [
    {
        "key": "ep01_short01",
        "video": EP01_SHORTS / "EP01_Short01_A_Brecha_do_Difusor_Duplo_9x16.mp4",
        "title": "A Brecha de 2 Linhas Que Humilhou a F1",
        "publishAt": "2026-12-14T21:00:00Z",  # Segunda 14/12 18:00 BRT
        "brt_label": "Segunda 14/12 às 18:00 BRT",
        "tags": ["shorts", "formula 1", "f1", "brawn gp", "difusor duplo", "ferrari", "sob a viseira"],
        "description": (
            "Em 2009, uma equipe comprada por 1 libra leu o regulamento da FIA como advogado e achou "
            "uma brecha de duas linhas que humilhou Ferrari, McLaren e Red Bull.\n\n"
            "▶ Assista ao documentário completo no canal Sob a Viseira!\n\n"
            "#shorts #formula1 #f1 #brawngp #ferrari #sobaviseira"
        ),
    },
    {
        "key": "ep01_short02",
        "video": EP01_SHORTS / "EP01_Short02_O_Tribunal_de_Paris_e_o_Dominio_9x16.mp4",
        "title": "O Dia em que a Ferrari Tentou Banir a Brawn",
        "publishAt": "2026-12-15T15:00:00Z",  # Terça 15/12 12:00 BRT
        "brt_label": "Terça 15/12 às 12:00 BRT",
        "tags": ["shorts", "formula 1", "f1", "brawn gp", "ferrari", "fia", "barrichello", "sob a viseira"],
        "description": (
            "Ferrari, Red Bull e Renault levaram a Brawn GP ao Tribunal Internacional da FIA em Paris "
            "para tentar banir o difusor duplo — mas o veredito mudou a história da Fórmula 1.\n\n"
            "▶ Assista ao documentário completo no canal Sob a Viseira!\n\n"
            "#shorts #formula1 #f1 #brawngp #ferrari #sobaviseira"
        ),
    },
    {
        "key": "ep01_short03",
        "video": EP01_SHORTS / "EP01_Short03_De_1_Libra_a_110_Milhoes_9x16.mp4",
        "title": "Como 1 Libra Virou £110 Milhões na F1",
        "publishAt": "2026-12-15T21:00:00Z",  # Terça 15/12 18:00 BRT
        "brt_label": "Terça 15/12 às 18:00 BRT",
        "tags": ["shorts", "formula 1", "f1", "brawn gp", "mercedes f1", "ross brawn", "sob a viseira"],
        "description": (
            "Ross Brawn comprou os restos da Honda F1 por 1 libra simbólica, venceu os dois títulos "
            "mundiais em 2009 e vendeu a equipe para a Mercedes por £110 milhões dez meses depois.\n\n"
            "▶ Assista ao documentário completo no canal Sob a Viseira!\n\n"
            "#shorts #formula1 #f1 #brawngp #mercedes #sobaviseira"
        ),
    },
]


def main() -> None:
    creds = load_creds()
    yt = build("youtube", "v3", credentials=creds)
    log = json.loads(LOG_PATH.read_text(encoding="utf-8")) if LOG_PATH.exists() else {"uploads": {}}

    for job in JOBS:
        key = job["key"]
        if key in log["uploads"]:
            print(f"[SKIP] {key} -> {log['uploads'][key]['video_id']}", flush=True)
            continue
        body = {
            "snippet": {
                "title": job["title"],
                "description": job["description"],
                "tags": job["tags"],
                "categoryId": "17",
                "defaultLanguage": "pt-BR",
                "defaultAudioLanguage": "pt-BR",
            },
            "status": {
                "privacyStatus": "private",
                "publishAt": job["publishAt"],
                "selfDeclaredMadeForKids": False,
            },
        }
        media = MediaFileUpload(str(job["video"]), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
        req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
        resp = None
        while resp is None:
            _, resp = req.next_chunk()
        vid = resp["id"]
        log["uploads"][key] = {
            "video_id": vid,
            "url": f"https://studio.youtube.com/video/{vid}/edit",
            "title": job["title"],
            "privacyStatus": resp.get("status", {}).get("privacyStatus"),
            "publishAt": resp.get("status", {}).get("publishAt"),
            "brt_label": job["brt_label"],
        }
        LOG_PATH.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[DONE] {key} -> id={vid} | {job['brt_label']} | https://studio.youtube.com/video/{vid}/edit", flush=True)
        time.sleep(1.0)


if __name__ == "__main__":
    main()
