#!/usr/bin/env python3
"""Generic reusable YouTube batch scheduler for Sob a Viseira episodes (EP07+).

Uploads 1 long-form 16:9 video (with custom thumbnail + Playlist insertion at pos 0)
and N vertical 9:16 Shorts from a JSON manifest using secrets/yt_sob_a_viseira_token.json.

Usage:
  .venv/bin/python3 scripts/publish_episode_batch.py --manifest <publish_manifest.json>
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
from typing import Any

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TOKEN = ROOT / "secrets" / "yt_sob_a_viseira_token.json"
DEFAULT_PLAYLIST = "PLZbkwsVUF_38"


def upload_video(yt: Any, item: dict[str, Any], base_dir: Path, is_short: bool = False) -> str:
    video_path = base_dir / item["file"]
    if not video_path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")

    body: dict[str, Any] = {
        "snippet": {
            "title": item["title"],
            "description": item["description"],
            "tags": item.get("tags", []),
            "categoryId": str(item.get("category_id", "17")),
            "defaultLanguage": "pt-BR",
            "defaultAudioLanguage": "pt-BR",
        },
        "status": {
            "privacyStatus": "private",
            "publishAt": item["publish_at_utc"],
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _status, resp = req.next_chunk()
    vid = resp["id"]
    label = "SHORT" if is_short else "LONG"
    print(f"[UPLOADED {label}] {vid} | publishAt={item['publish_at_utc']} | {item['title']}", flush=True)
    return vid


def main() -> int:
    ap = argparse.ArgumentParser(description="Generic Sob a Viseira YouTube batch publisher.")
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--token", type=Path, default=DEFAULT_TOKEN)
    args = ap.parse_args()

    if not args.token.is_file():
        raise FileNotFoundError(f"OAuth token missing: {args.token}")

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    base_dir = Path(manifest["episode_dir"])
    if not base_dir.is_absolute():
        base_dir = ROOT / base_dir

    creds = Credentials.from_authorized_user_file(str(args.token))
    yt = build("youtube", "v3", credentials=creds)

    receipt: dict[str, Any] = {
        "episode_id": manifest["episode_id"],
        "uploaded_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "playlist_id": manifest.get("playlist_id", DEFAULT_PLAYLIST),
        "long": None,
        "shorts": [],
    }

    long_item = manifest["long"]
    long_id = upload_video(yt, long_item, base_dir, is_short=False)
    thumb_path = base_dir / long_item["thumbnail"]
    if thumb_path.is_file():
        mime = "image/png" if thumb_path.suffix.lower() == ".png" else "image/jpeg"
        yt.thumbnails().set(videoId=long_id, media_body=MediaFileUpload(str(thumb_path), mimetype=mime)).execute()
        print(f"[THUMB OK] {long_id} <- {thumb_path.name}", flush=True)

    playlist_id = manifest.get("playlist_id", DEFAULT_PLAYLIST)
    if playlist_id:
        yt.playlistItems().insert(
            part="snippet",
            body={
                "snippet": {
                    "playlistId": playlist_id,
                    "position": 0,
                    "resourceId": {"kind": "youtube#video", "videoId": long_id},
                }
            },
        ).execute()
        print(f"[PLAYLIST OK] {long_id} -> {playlist_id} (pos 0)", flush=True)

    receipt["long"] = {
        "video_id": long_id,
        "url": f"https://www.youtube.com/watch?v={long_id}",
        "title": long_item["title"],
        "publish_at_utc": long_item["publish_at_utc"],
        "publish_at_brt": long_item.get("publish_at_brt"),
        "thumbnail": long_item["thumbnail"],
    }

    for sh in manifest.get("shorts", []):
        sid = upload_video(yt, sh, base_dir, is_short=True)
        receipt["shorts"].append({
            "id": sh.get("id"),
            "video_id": sid,
            "url": f"https://www.youtube.com/shorts/{sid}",
            "title": sh["title"],
            "publish_at_utc": sh["publish_at_utc"],
            "publish_at_brt": sh.get("publish_at_brt"),
            "pinned_comment": sh.get("pinned_comment"),
        })

    out_receipt = base_dir / manifest.get("receipt_out", "04_entregaveis_16x9/youtube_publish_receipt.json")
    out_receipt.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[RECEIPT] {out_receipt}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
