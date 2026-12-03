#!/usr/bin/env python3
"""
Fórmula Contada v3 — Real Video B-Roll Curator (Wikimedia Commons CC Video)
Downloads real moving video clips (F1 cars, pit lanes, Monaco, Silverstone, London,
Red Bull, McLaren, motorsport action) so EP01 v3 mixes real moving video with smooth sub-pixel photos.
"""

from __future__ import annotations

import concurrent.futures
import json
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "episodes" / "EP01" / "02_script" / "doc_videos"
HEADERS = {"User-Agent": "FormulaContadaDocFactory/3.0 (https://github.com/mateusjsantana/formula-contada-factory)"}

QUERIES = [
    ("f1_track", "Formula One car racing"),
    ("f1_track", "Red Bull Formula One"),
    ("f1_track", "McLaren Formula One"),
    ("f1_track", "Formula 1 pit stop"),
    ("f1_track", "Formula One Monaco"),
    ("f1_track", "Formula One Silverstone"),
    ("f1_track", "Formula One Mexico"),
    ("cities_f1", "Monaco harbor aerial"),
    ("cities_f1", "London financial district"),
    ("motorsport", "racing car pit lane"),
]


def api_get(params: dict[str, str]) -> dict:
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def probe_video(path: Path) -> tuple[int, int, float] | None:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height:format=duration",
            "-of", "json", str(path),
        ],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        return None
    try:
        d = json.loads(res.stdout)
        st = d["streams"][0]
        w = int(st.get("width", 0))
        h = int(st.get("height", 0))
        dur = float(d["format"].get("duration", 0.0))
        if w >= 640 and h >= 360 and dur >= 3.5:
            return (w, h, dur)
    except Exception:
        return None
    return None


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    seen = set()
    candidates = []

    for cat, q in QUERIES:
        try:
            data = api_get({
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": f"{q} filetype:video",
                "gsrnamespace": "6",
                "gsrlimit": "8",
                "prop": "imageinfo",
                "iiprop": "url|size|mime|duration",
            })
        except Exception:
            continue
        pages = data.get("query", {}).get("pages", {})
        for _, page in pages.items():
            title = page.get("title", "")
            if title in seen:
                continue
            ii = (page.get("imageinfo") or [None])[0]
            if not ii:
                continue
            size = int(ii.get("size", 0))
            url = ii.get("url", "")
            # Keep files between 500KB and 35MB for fast cloud download
            if not url or size < 400_000 or size > 35_000_000:
                continue
            seen.add(title)
            candidates.append({"category": cat, "title": title, "url": url, "size": size})

    print(f"[VID-CURATOR] Found {len(candidates)} Wikimedia video candidates...", flush=True)

    def dl_one(idx: int, item: dict) -> dict | None:
        ext = ".webm" if ".webm" in item["url"].lower() else (".ogv" if ".ogv" in item["url"].lower() else ".mp4")
        dest = OUT_DIR / f"clip_{idx:02d}_{item['category']}{ext}"
        if not dest.exists():
            try:
                req = urllib.request.Request(item["url"], headers=HEADERS)
                with urllib.request.urlopen(req, timeout=30) as resp:
                    dest.write_bytes(resp.read())
            except Exception:
                dest.unlink(missing_ok=True)
                return None
        info = probe_video(dest)
        if not info:
            dest.unlink(missing_ok=True)
            return None
        w, h, dur = info
        return {
            "category": item["category"],
            "title": item["title"],
            "local_path": str(dest.relative_to(ROOT)),
            "width": w,
            "height": h,
            "duration_sec": round(dur, 2),
        }

    verified = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(dl_one, i + 1, it) for i, it in enumerate(candidates[:24])]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            if res:
                verified.append(res)

    idx_path = OUT_DIR / "video_index.json"
    idx_path.write_text(json.dumps(verified, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[VID-CURATOR] DONE! Verified {len(verified)} real moving video clips.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
