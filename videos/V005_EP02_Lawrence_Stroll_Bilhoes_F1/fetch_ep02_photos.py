#!/usr/bin/env python3
"""Fetch unique real horizontal 16:9 HD Wikimedia Commons archival photos for EP02 (Lawrence Stroll & Aston Martin F1) and build visual QA sheet."""
import json
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

BASE = Path("/home/antigravity/f1-channel-factory/videos/V005_EP02_Lawrence_Stroll_Bilhoes_F1")
OUT = BASE / "03_assets_e_qa/real_photos"
OUT.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "SobAViseiraBot/1.0 (https://github.com/mateusjsantana/formula-contada-factory)"}

QUERIES = [
    ("01_lawrence_stroll_a", "Lawrence Stroll"),
    ("02_lance_stroll_portrait", "Lance Stroll Formula One"),
    ("03_tommy_hilfiger_store", "Tommy Hilfiger flagship store"),
    ("04_michael_kors_store", "Michael Kors store"),
    ("05_mont_tremblant_circuit", "Circuit Mont-Tremblant"),
    ("06_ferrari_250_gto", "Ferrari 250 GTO"),
    ("07_faith_superyacht", "Faith Feadship yacht"),
    ("08_monaco_superyachts", "Port Hercule Monaco superyacht"),
    ("09_lance_stroll_williams_2017", "Lance Stroll Williams 2017"),
    ("10_lance_stroll_williams_2018", "Lance Stroll Williams 2018"),
    ("11_force_india_2018", "Force India VJM11 2018"),
    ("12_perez_force_india", "Sergio Perez Force India 2018"),
    ("13_racing_point_2019", "Racing Point RP19 2019"),
    ("14_racing_point_2020", "Racing Point RP20 2020"),
    ("15_aston_martin_dbx", "Aston Martin DBX"),
    ("16_aston_martin_amr21", "Aston Martin AMR21 Vettel"),
    ("17_aston_martin_amr23_alonso", "Fernando Alonso Aston Martin 2023"),
    ("18_aston_martin_amr24_stroll", "Lance Stroll Aston Martin 2024"),
    ("19_silverstone_circuit", "Silverstone Circuit aerial Formula One"),
    ("20_sebastian_vettel_aston", "Sebastian Vettel Aston Martin"),
    ("21_fernando_alonso_aston", "Fernando Alonso Aston Martin portrait"),
    ("22_adrian_newey", "Adrian Newey Formula One"),
    ("23_aston_martin_pitstop", "Aston Martin F1 pit"),
    ("24_aston_martin_vantage", "Aston Martin Vantage F1"),
]


def search_and_download(slug: str, query: str):
    dest = OUT / f"{slug}.jpg"
    if dest.exists() and dest.stat().st_size > 20_000:
        return dest
    params = urllib.parse.urlencode({
        "action": "query",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrsearch": query,
        "gsrlimit": "12",
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": "1920",
        "format": "json",
    })
    req = urllib.request.Request(f"https://commons.wikimedia.org/w/api.php?{params}", headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print(f"[ERR] {slug}: {e}")
        return None

    pages = list((data.get("query") or {}).get("pages", {}).values())
    # Sort: prefer landscape >= 1.25 aspect & high width
    candidates = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        mime = ii.get("mime", "")
        if mime not in ("image/jpeg", "image/png"):
            continue
        w, h = ii.get("width", 0), ii.get("height", 0)
        if w < 900 or h < 500:
            continue
        aspect = w / max(1, h)
        url = ii.get("thumburl") or ii.get("url")
        if not url:
            continue
        score = (1000 if 1.25 <= aspect <= 2.1 else 0) + min(w, 2400) / 10.0
        candidates.append((score, url, w, h, p.get("title", "")))

    candidates.sort(reverse=True)
    for _, url, w, h, title in candidates[:3]:
        try:
            r2 = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(r2, timeout=25) as resp:
                raw = resp.read()
            tmp = OUT / f"_{slug}_tmp"
            tmp.write_bytes(raw)
            im = Image.open(tmp).convert("RGB")
            im.save(dest, "JPEG", quality=92)
            tmp.unlink(missing_ok=True)
            print(f"[OK] {slug:<30} {im.size[0]}x{im.size[1]} | {title[:45]}", flush=True)
            return dest
        except Exception:
            continue
    print(f"[MISS] {slug} ({query})", flush=True)
    return None


def main():
    saved = []
    for slug, q in QUERIES:
        p = search_and_download(slug, q)
        if p:
            saved.append(p)
    # Build visual QA sheet
    cols, tw, th = 4, 420, 236
    rows = (len(saved) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (12, 12, 12))
    for i, p in enumerate(saved):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([4, 4, 340, 26], fill=(0, 0, 0))
        d.text((8, 7), f"{p.stem[:32]}", fill=(255, 212, 0))
        r, c = divmod(i, cols)
        sheet.paste(im, (c * tw, r * th))
    out_qa = BASE / "03_assets_e_qa/ep02_photos_qa.jpg"
    sheet.save(out_qa, quality=86)
    print(f"\n[PHOTOS DONE] {len(saved)}/{len(QUERIES)} downloaded -> {out_qa}", flush=True)


if __name__ == "__main__":
    main()
