#!/usr/bin/env python3
"""Fetch 26 unique real horizontal 16:9 HD Wikimedia Commons archival photos for EP03 (Max Verstappen) + visual QA sheet."""
import json
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

BASE = Path("/home/antigravity/f1-channel-factory/videos/V006_EP03_Max_Verstappen_400M_Ano")
OUT = BASE / "03_assets_e_qa/real_photos"
OUT.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "SobAViseiraBot/1.0 (https://github.com/mateusjsantana/formula-contada-factory)"}

QUERIES = [
    ("01_verstappen_rb19", "Max Verstappen 2023 Red Bull"),
    ("02_verstappen_rb20", "Max Verstappen 2024 Red Bull"),
    ("03_verstappen_portrait", "Max Verstappen 2023"),
    ("04_hamilton_ferrari_f1", "Lewis Hamilton Formula One"),
    ("05_redbull_pitstop", "Red Bull Racing pit stop"),
    ("06_monaco_fontvieille", "Fontvieille Monaco harbour"),
    ("07_monaco_aerial", "Monaco Monte Carlo aerial harbor"),
    ("08_monaco_gp_track", "Monaco Grand Prix Formula One"),
    ("09_orange_army_zandvoort", "Zandvoort Formula One crowd orange"),
    ("10_falcon_8x_jet", "Dassault Falcon 8X"),
    ("11_falcon_900ex_jet", "Dassault Falcon 900EX"),
    ("12_private_jet_cabin", "Dassault Falcon cabin interior"),
    ("13_mangusta_yacht", "Mangusta GranSport yacht"),
    ("14_monaco_yachts_harbor", "Port Hercule Monaco superyachts"),
    ("15_aston_martin_valkyrie", "Aston Martin Valkyrie"),
    ("16_ferrari_monza_sp2", "Ferrari Monza SP2"),
    ("17_porsche_911_gt3_rs", "Porsche 911 GT3 RS 992"),
    ("18_interlagos_brazil", "Autodromo Jose Carlos Pace Interlagos"),
    ("19_nelson_piquet", "Nelson Piquet Formula One"),
    ("20_gt3_race_car", "Ferrari 296 GT3 race"),
    ("21_sim_racing_cockpit", "Sim racing cockpit wheel"),
    ("22_karting_race_italy", "Kart racing track"),
    ("23_jos_verstappen", "Jos Verstappen Formula One"),
    ("24_verstappen_toro_rosso", "Max Verstappen 2015 Toro Rosso"),
    ("25_verstappen_podium", "Max Verstappen podium celebration"),
    ("26_verstappen_2022_rb18", "Max Verstappen 2022 Red Bull"),
]


def fetch(slug: str, query: str):
    dest = OUT / f"{slug}.jpg"
    if dest.exists() and dest.stat().st_size > 20_000:
        return dest
    params = urllib.parse.urlencode({
        "action": "query", "generator": "search", "gsrnamespace": "6",
        "gsrsearch": query, "gsrlimit": "12", "prop": "imageinfo",
        "iiprop": "url|size|mime", "iiurlwidth": "1920", "format": "json"
    })
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://commons.wikimedia.org/w/api.php?{params}", headers=HEADERS), timeout=20) as r:
            pages = list((json.loads(r.read().decode()).get("query") or {}).get("pages", {}).values())
    except Exception as e:
        print(f"[ERR] {slug}: {e}", flush=True)
        return None
    cands = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        w, h = ii.get("width", 0), ii.get("height", 0)
        if w < 900 or h < 500:
            continue
        url = ii.get("thumburl") or ii.get("url")
        if not url:
            continue
        cands.append(((1000 if 1.25 <= w / max(1, h) <= 2.1 else 0) + min(w, 2400) / 10.0, url, p.get("title", "")))
    cands.sort(reverse=True)
    for _, url, title in cands[:3]:
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=20).read()
            tmp = OUT / f"_{slug}.tmp"
            tmp.write_bytes(raw)
            im = Image.open(tmp).convert("RGB")
            im.save(dest, "JPEG", quality=92)
            tmp.unlink(missing_ok=True)
            print(f"[OK] {slug:<28} {im.size[0]}x{im.size[1]} | {title[:42]}", flush=True)
            return dest
        except Exception:
            continue
    print(f"[MISS] {slug}", flush=True)
    return None


def main():
    saved = [p for slug, q in QUERIES if (p := fetch(slug, q))]
    cols, tw, th = 4, 420, 236
    rows = (len(saved) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (12, 12, 12))
    for i, p in enumerate(saved):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([4, 4, 340, 26], fill=(0, 0, 0))
        d.text((8, 7), p.stem[:32], fill=(255, 212, 0))
        r, c = divmod(i, cols)
        sheet.paste(im, (c * tw, r * th))
    out_qa = BASE / "03_assets_e_qa/ep03_photos_qa.jpg"
    sheet.save(out_qa, quality=86)
    print(f"\n[EP03 PHOTOS DONE] {len(saved)}/{len(QUERIES)} -> {out_qa}", flush=True)


if __name__ == "__main__":
    main()
