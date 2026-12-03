#!/usr/bin/env python3
"""
Sob a Viseira — Gerador Padrão de Pasta por Vídeo (1 Pasta = 1 Vídeo)
Cria a estrutura padronizada de 5 subpastas localmente em videos/<VIDEO_ID>/
e opcionalmente espelha a mesma estrutura no Google Drive (Sob_a_Viseira/VIDEOS/<VIDEO_ID>/).

Uso:
  .venv/bin/python scripts/new_video.py V003_Senna_vs_Prost_Suzuka --format 16x9 --drive
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRIVE_VIDEOS_FOLDER_ID = "10sy4QaM3LKJmkMqE_5_o2iXiy10HR23A"

SUBFOLDERS = [
    "01_brief_e_fontes",
    "02_roteiro_e_audio",
    "03_assets_e_qa",
    "04_entregaveis_16x9",
    "05_shorts_9x16",
]


def create_drive_folder(name: str, parent_id: str) -> str:
    subprocess.run(
        ["gdrive", "mutate", "mkdir", name, "--parent", parent_id],
        check=True,
        capture_output=True,
        text=True,
    )
    res = subprocess.run(
        ["gdrive", "readonly", "ls", parent_id, "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    items = json.loads(res.stdout)
    matches = [x["id"] for x in items if x["name"] == name]
    if not matches:
        raise RuntimeError(f"Could not find newly created Drive folder {name}")
    return matches[0]


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a standardized 1-folder-per-video workspace for Sob a Viseira")
    parser.add_argument("video_id", help="Ex: V003_Senna_vs_Prost_Suzuka")
    parser.add_argument("--format", dest="fmt", default="16x9", choices=["16x9", "9x16", "both"])
    parser.add_argument("--title", default="", help="Título provisório do vídeo")
    parser.add_argument("--drive", action="store_true", help="Espelhar a pasta no Google Drive (Sob_a_Viseira/VIDEOS/)")
    args = parser.parse_args()

    vid_dir = ROOT / "videos" / args.video_id
    for sub in SUBFOLDERS:
        (vid_dir / sub).mkdir(parents=True, exist_ok=True)

    drive_ids: dict[str, str] = {}
    if args.drive:
        vid_drive_id = create_drive_folder(args.video_id, DRIVE_VIDEOS_FOLDER_ID)
        drive_ids["root"] = vid_drive_id
        for sub in SUBFOLDERS:
            drive_ids[sub] = create_drive_folder(sub, vid_drive_id)
        print(f"[DRIVE] Created Sob_a_Viseira/VIDEOS/{args.video_id}/ (ID: {vid_drive_id})")

    brief_path = vid_dir / "01_brief_e_fontes" / "BRIEF.md"
    if not brief_path.exists():
        brief_path.write_text(
            f"# {args.video_id} — {args.title or 'Título Provisório'}\n\n"
            f"- **Canal:** Sob a Viseira (`@SobAViseira`)\n"
            f"- **Formato:** `{args.fmt}`\n"
            f"- **Voz:** Gemini 2.5 Flash TTS (`Algenib`, `atempo={'1.18' if args.fmt == '9x16' else '1.14'}`)\n"
            f"- **Criado em:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n\n"
            "## Fatos Verificados (com Fontes)\n"
            "| # | Fato / Número | Fonte Primária |\n"
            "|---:|---|---|\n"
            "| 1 | ... | ... |\n",
            encoding="utf-8",
        )

    sources_path = vid_dir / "01_brief_e_fontes" / "SOURCES.md"
    if not sources_path.exists():
        sources_path.write_text(
            f"# SOURCES — {args.video_id}\n\n"
            "Registre aqui a licença e autoria de toda foto, documento ou clipe usado neste vídeo.\n",
            encoding="utf-8",
        )

    meta_path = vid_dir / "video_manifest.json"
    meta_path.write_text(
        json.dumps(
            {
                "video_id": args.video_id,
                "channel": "Sob a Viseira",
                "handle": "@SobAViseira",
                "format": args.fmt,
                "title": args.title,
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "drive_folders": drive_ids,
                "status": "draft",
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"[OK] Created video folder: {vid_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
