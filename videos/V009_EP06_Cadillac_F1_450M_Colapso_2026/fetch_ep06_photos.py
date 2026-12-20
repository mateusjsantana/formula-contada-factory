#!/usr/bin/env python3
"""Fetch real, watermark-free photos for EP06 (12 personalities + 3 PhotoSequenceScene blocks + context HD photos)."""
import io
import json
import shutil
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/antigravity/mateusjsantana/formula-contada-factory")
BASE = ROOT / "videos/V009_EP06_Cadillac_F1_450M_Colapso_2026"
PEOPLE_DIR = BASE / "03_assets_e_qa/people"
PHOTO_DIR = BASE / "03_assets_e_qa/photos"
REM_PUB = ROOT / "templates/remotion/public/ep06_assets"
QA_DIR = BASE / "03_assets_e_qa"
for d in (PEOPLE_DIR, PHOTO_DIR, REM_PUB / "people", REM_PUB / "photos"):
    d.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "SobAViseiraDocFactory/1.0 (https://github.com/mateusjsantana; documentary research)"}

PEOPLE = {
    "mark_walter": ["Mark Walter", "Mark Walter Guggenheim"],
    "dan_towriss": ["Dan Towriss", "Dan Towriss Andretti"],
    "michael_andretti": ["Michael Andretti"],
    "graeme_lowdon": ["Graeme Lowdon"],
    "marcin_budkowski": ["Marcin Budkowski"],
    "pat_symonds": ["Pat Symonds"],
    "marc_hynes": ["Marc Hynes", "Marc Hynes racing driver"],
    "sergio_perez": ["Sergio Pérez", "Sergio Perez"],
    "valtteri_bottas": ["Valtteri Bottas"],
    "toto_wolff": ["Toto Wolff"],
    "zak_brown": ["Zak Brown"],
    "mohammed_ben_sulayem": ["Mohammed Ben Sulayem"],
}

# Context + PhotoSequenceScene editorial photos via Wikipedia/Commons
PHOTOS = {
    # Context / locations
    "cadillac_gm_hq": ["General Motors", "Renaissance Center Detroit"],
    "cadillac_emblem": ["Cadillac", "Cadillac V-Series.R"],
    "silverstone_circuit": ["Silverstone Circuit"],
    "indianapolis_hq": ["Indianapolis Motor Speedway", "Fishers, Indiana"],
    "shanghai_circuit": ["Shanghai International Circuit"],
    "zandvoort_circuit": ["Circuit Zandvoort"],
    "lakers_arena": ["Crypto.com Arena", "Los Angeles Lakers"],
    "chelsea_stadium": ["Stamford Bridge (stadium)"],
    "doj_building": ["Robert F. Kennedy Department of Justice Building"],
    # PhotoSequenceScene 1: Grid / season context (3 real press photos)
    "seq1_perez_track": ["Sergio Pérez", "2024 Mexico City Grand Prix"],
    "seq1_bottas_track": ["Valtteri Bottas 2024", "2024 Bahrain Grand Prix"],
    "seq1_f1_grid": ["2024 Australian Grand Prix", "2024 Chinese Grand Prix"],
    # PhotoSequenceScene 2: Mexico City GP & technical crisis (3 real press photos)
    "seq2_mexico_track": ["Autódromo Hermanos Rodríguez"],
    "seq2_mexico_race": ["Mexico City Grand Prix"],
    "seq2_f1_pit_crisis": ["Formula One pit stop", "Formula One garage"],
    # PhotoSequenceScene 3: Qatar / Abu Dhabi paddock clash (3 real press photos)
    "seq3_qatar_track": ["Lusail International Circuit"],
    "seq3_abudhabi_track": ["Yas Marina Circuit"],
    "seq3_fia_paddock": ["FIA", "2024 Abu Dhabi Grand Prix"],
}


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def download_image(img_url: str, out_path: Path, min_dim: int = 300) -> tuple[bool, int, int]:
    try:
        req = urllib.request.Request(img_url, headers=HEADERS)
        raw = urllib.request.urlopen(req, timeout=30).read()
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if im.width < min_dim or im.height < min_dim:
            return False, im.width, im.height
        im.save(out_path, "JPEG", quality=92)
        return True, im.width, im.height
    except Exception:
        return False, 0, 0


def fetch_wiki_pageimage(title: str, out_path: Path, thumb_size: int = 1400) -> tuple[bool, str]:
    url = (
        "https://en.wikipedia.org/w/api.php?action=query&format=json&redirects=1"
        f"&titles={urllib.parse.quote(title)}&prop=pageimages&piprop=thumbnail|original&pithumbsize={thumb_size}"
    )
    try:
        data = http_get_json(url)
    except Exception:
        return False, ""
    for p in data.get("query", {}).get("pages", {}).values():
        img_url = (p.get("thumbnail") or {}).get("source") or (p.get("original") or {}).get("source")
        if not img_url or img_url.lower().endswith((".svg", ".pdf", ".tif", ".tiff")):
            continue
        ok, w, h = download_image(img_url, out_path)
        if ok:
            return True, f"Wikimedia Commons / Wikipedia ({title}, {w}x{h})"
    return False, ""


def fetch_commons_search(query: str, out_path: Path, min_w: int = 500, skip_words: tuple[str, ...] = ()) -> tuple[bool, str]:
    url = (
        "https://commons.wikimedia.org/w/api.php?action=query&format=json"
        f"&generator=search&gsrnamespace=6&gsrsearch={urllib.parse.quote(query + ' filetype:bitmap')}"
        "&gsrlimit=8&prop=imageinfo&iiprop=url|size|mime|extmetadata&iiurlwidth=1280"
    )
    try:
        data = http_get_json(url)
    except Exception:
        return False, ""
    pages = list((data.get("query", {}).get("pages") or {}).values())
    pages.sort(key=lambda x: x.get("index", 999))
    for p in pages:
        title = p.get("title", "")
        tlow = title.lower()
        if any(bad in tlow for bad in ("logo", "flag", "map", "icon", "signature", "diagram", "svg", "coat_of_arms", *skip_words)):
            continue
        iis = p.get("imageinfo") or []
        if not iis:
            continue
        ii = iis[0]
        mime = ii.get("mime", "")
        if mime not in ("image/jpeg", "image/png"):
            continue
        img_url = ii.get("thumburl") or ii.get("url")
        if not img_url:
            continue
        ok, w, h = download_image(img_url, out_path, min_dim=min_w // 2)
        if ok:
            meta = ii.get("extmetadata") or {}
            artist = (meta.get("Artist") or {}).get("value", "")
            artist = artist.split("<")[0].strip() if "<" in artist else artist.strip()
            credit = f"Wikimedia Commons / {artist[:28]}" if artist else f"Wikimedia Commons ({title.replace('File:', '')[:28]})"
            return True, credit
    return False, ""


def make_contact_sheet(items: list[tuple[str, Path]], out_path: Path, cols: int = 4, cell_w: int = 310, cell_h: int = 240):
    rows = max(1, (len(items) + cols - 1) // cols)
    # Keep final width <= 1280px
    grid = Image.new("RGB", (cols * cell_w, rows * cell_h), (14, 16, 20))
    draw = ImageDraw.Draw(grid)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
    for idx, (label, f) in enumerate(items):
        r, c = divmod(idx, cols)
        if f.exists():
            im = Image.open(f).convert("RGB")
            im.thumbnail((cell_w - 12, cell_h - 34), Image.LANCZOS)
            grid.paste(im, (c * cell_w + (cell_w - im.width) // 2, r * cell_h + 6))
            info = f"{label} ({im.width}x{im.height})"
        else:
            info = f"MISSING: {label}"
        draw.rectangle([c * cell_w, (r + 1) * cell_h - 26, (c + 1) * cell_w, (r + 1) * cell_h], fill=(24, 28, 36))
        draw.text((c * cell_w + 6, (r + 1) * cell_h - 22), info[:34], fill=(255, 220, 80), font=font)
    grid.save(out_path, "JPEG", quality=75)
    print(f"SAVED QA SHEET: {out_path} ({grid.size[0]}x{grid.size[1]})", flush=True)


def main():
    credits = {"people": {}, "photos": {}}
    missing_people = []
    for k, candidates in PEOPLE.items():
        out = PEOPLE_DIR / f"{k}.jpg"
        ok = False
        credit = ""
        for title in candidates:
            ok, credit = fetch_wiki_pageimage(title, out)
            if ok:
                break
        if not ok:
            ok, credit = fetch_commons_search(k.replace("_", " "), out, min_w=400, skip_words=("car", "helmet", "building"))
        if ok:
            shutil.copy2(out, REM_PUB / "people" / out.name)
            credits["people"][k] = credit
            print(f"OK   people/{k}.jpg | {credit}", flush=True)
        else:
            missing_people.append(k)
            print(f"MISS people/{k}.jpg", flush=True)

    missing_photos = []
    for k, candidates in PHOTOS.items():
        out = PHOTO_DIR / f"{k}.jpg"
        ok = False
        credit = ""
        for title in candidates:
            ok, credit = fetch_commons_search(title, out, min_w=700)
            if ok:
                break
            ok, credit = fetch_wiki_pageimage(title, out)
            if ok:
                break
        if ok:
            shutil.copy2(out, REM_PUB / "photos" / out.name)
            credits["photos"][k] = credit
            print(f"OK   photos/{k}.jpg | {credit}", flush=True)
        else:
            missing_photos.append(k)
            print(f"MISS photos/{k}.jpg", flush=True)

    (QA_DIR / "ep06_media_credits.json").write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")

    p_items = [(k, PEOPLE_DIR / f"{k}.jpg") for k in PEOPLE]
    make_contact_sheet(p_items, QA_DIR / "ep06_people_12_qa_sheet.jpg", cols=4, cell_w=310, cell_h=270)

    ph_items = [(k, PHOTO_DIR / f"{k}.jpg") for k in PHOTOS]
    make_contact_sheet(ph_items, QA_DIR / "ep06_media_qa.jpg", cols=4, cell_w=310, cell_h=210)

    print(f"\nSUMMARY: people={len(PEOPLE)-len(missing_people)}/{len(PEOPLE)} missing={missing_people}", flush=True)
    print(f"SUMMARY: photos={len(PHOTOS)-len(missing_photos)}/{len(PHOTOS)} missing={missing_photos}", flush=True)


if __name__ == "__main__":
    main()
