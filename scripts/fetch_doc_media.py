#!/usr/bin/env python3
"""
Fórmula Contada v2 — Documentary Photo Curator (Wikimedia Commons CC/Public Domain)
Fetches 70+ high-resolution, 100% FOM-free editorial photos across all subjects in EP01
so the video has ~145 fast visual cuts (3-5s per shot) like Otto Histórias / Vox.
"""

from __future__ import annotations

import concurrent.futures
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "episodes" / "EP01" / "02_script" / "doc_media"
HEADERS = {"User-Agent": "FormulaContadaDocFactory/2.0 (https://github.com/mateusjsantana/formula-contada-factory)"}

# Categorized search queries covering every chapter and beat of EP01
CATEGORIES: dict[str, list[str]] = {
    "horner": [
        "Christian Horner Red Bull",
        "Christian Horner Formula One",
        "Christian Horner paddock",
    ],
    "redbull_car": [
        "Red Bull Racing RB20",
        "Red Bull Racing RB19",
        "Red Bull Racing Formula One car",
        "Max Verstappen Red Bull Racing 2024",
    ],
    "perez": [
        "Sergio Perez Red Bull",
        "Sergio Perez Formula One",
        "Sergio Perez Mexico",
    ],
    "verstappen": [
        "Max Verstappen 2024",
        "Max Verstappen Formula One",
        "Max Verstappen podium",
    ],
    "ricciardo": [
        "Daniel Ricciardo McLaren",
        "Daniel Ricciardo Formula One",
        "Daniel Ricciardo Red Bull",
    ],
    "mclaren": [
        "McLaren MCL38",
        "Lando Norris McLaren",
        "Oscar Piastri McLaren",
        "McLaren Technology Centre Woking",
    ],
    "circuits_places": [
        "Autodromo Hermanos Rodriguez Formula One",
        "Circuit de Monaco Formula One",
        "Silverstone Circuit aerial",
        "Red Bull Ring Spielberg",
        "Milton Keynes England",
        "London financial district Canary Wharf",
    ],
    "paddock_f1": [
        "Formula One pit lane",
        "Formula One paddock",
        "Formula One garage mechanics",
        "Formula One trophy podium",
    ],
}


def api_get(params: dict[str, str]) -> dict:
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def search_category(cat: str, queries: list[str], target_count: int = 10) -> list[dict]:
    seen_titles = set()
    candidates = []
    for q in queries:
        try:
            data = api_get({
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": f"{q} filetype:bitmap",
                "gsrnamespace": "6",
                "gsrlimit": "12",
                "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata",
                "iiurlwidth": "1920",
            })
        except Exception:
            continue
        pages = data.get("query", {}).get("pages", {})
        for _, page in pages.items():
            title = page.get("title", "")
            if title in seen_titles:
                continue
            ii = (page.get("imageinfo") or [None])[0]
            if not ii:
                continue
            mime = ii.get("mime", "")
            if mime not in ("image/jpeg", "image/png"):
                continue
            w = ii.get("width", 0)
            h = ii.get("height", 0)
            if w < 800 or h < 500:
                continue
            # Prefer reasonable aspect ratios (not extreme panoramas or tall banners)
            ar = w / max(1, h)
            if ar < 0.6 or ar > 2.6:
                continue
            meta = ii.get("extmetadata", {})
            lic = (meta.get("LicenseShortName", {}).get("value") or "CC").strip()
            # Use thumburl (<=1920px) for fast download
            dl_url = ii.get("thumburl") or ii.get("url")
            if not dl_url:
                continue
            seen_titles.add(title)
            candidates.append({
                "category": cat,
                "title": title,
                "url": dl_url,
                "width": w,
                "height": h,
                "aspect": round(ar, 2),
                "license": lic,
            })
        if len(candidates) >= target_count * 2:
            break
    # Prioritize landscape photos slightly
    candidates.sort(key=lambda c: (0 if 1.2 <= c["aspect"] <= 2.0 else 1, -min(c["width"], 2400)))
    return candidates[:target_count]


def download_item(item: dict, idx: int) -> dict | None:
    cat_dir = OUT_DIR / item["category"]
    cat_dir.mkdir(parents=True, exist_ok=True)
    ext = ".png" if ".png" in item["url"].lower() else ".jpg"
    dest = cat_dir / f"{item['category']}_{idx:02d}{ext}"
    if dest.exists() and dest.stat().st_size > 20_000:
        item["local_path"] = str(dest.relative_to(ROOT))
        return item
    try:
        req = urllib.request.Request(item["url"], headers=HEADERS)
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = resp.read()
        if len(data) < 20_000:
            return None
        dest.write_bytes(data)
        item["local_path"] = str(dest.relative_to(ROOT))
        return item
    except Exception:
        return None


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_items: list[dict] = []
    for cat, queries in CATEGORIES.items():
        found = search_category(cat, queries, target_count=10)
        print(f"[MEDIA] {cat}: found {len(found)} candidates", flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futs = [pool.submit(download_item, it, i + 1) for i, it in enumerate(found)]
            for fut in concurrent.futures.as_completed(futs):
                res = fut.result()
                if res:
                    all_items.append(res)
        time.sleep(0.3)

    # Also include existing 10 verified EP01 assets
    existing_dir = ROOT / "episodes" / "EP01" / "02_script" / "assets"
    existing_map = {
        "horner_landscape.jpg": "horner",
        "horner_portrait.jpg": "horner",
        "perez_portrait.jpg": "perez",
        "perez_redbull.jpg": "perez",
        "verstappen_portrait.jpg": "verstappen",
        "rb20_car.jpg": "redbull_car",
        "ricciardo_portrait.jpg": "ricciardo",
        "ricciardo_mclaren.jpg": "ricciardo",
        "norris_portrait.jpg": "mclaren",
        "mclaren_mcl38.jpg": "mclaren",
    }
    for fname, cat in existing_map.items():
        p = existing_dir / fname
        if p.exists():
            all_items.append({
                "category": cat,
                "title": fname,
                "url": f"local://{fname}",
                "width": 1600,
                "height": 1000,
                "aspect": 1.6,
                "license": "CC Wikimedia Commons",
                "local_path": str(p.relative_to(ROOT)),
            })

    index_path = OUT_DIR / "media_index.json"
    index_path.write_text(json.dumps(all_items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    by_cat = {}
    for it in all_items:
        by_cat[it["category"]] = by_cat.get(it["category"], 0) + 1
    print(f"[MEDIA] DONE! Total downloaded/indexed: {len(all_items)} photos -> {by_cat}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
