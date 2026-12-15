#!/usr/bin/env python3
"""Fetch & visually audit all verified portraits + HD photos for EP05 (Ferrari Vasseur Exit & Revolving Door)."""
import json
import shutil
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/antigravity/f1-channel-factory")
EP04 = ROOT / "videos/V007_EP04_Hamilton_Ferrari_100M/03_assets_e_qa"
BASE = ROOT / "videos/V008_EP05_Ferrari_Queda_Vasseur_Horner"
PEOPLE_DIR = BASE / "03_assets_e_qa/people"
PHOTO_DIR = BASE / "03_assets_e_qa/photos"
QA_DIR = BASE / "03_assets_e_qa"
PEOPLE_DIR.mkdir(parents=True, exist_ok=True)
PHOTO_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "SobAViseiraDocFactory/1.0 (https://github.com/mateusjsantana; documentary research)"}

# Reuse already visually verified portraits from EP04
for name in ["frederic_vasseur.jpg", "lewis_hamilton.jpg", "charles_leclerc.jpg", "john_elkann.jpg", "michael_schumacher.jpg"]:
    shutil.copy2(EP04 / "people" / name, PEOPLE_DIR / name)
for name in ["ferrari_maranello.jpg", "ferrari_f2004.jpg"]:
    shutil.copy2(EP04 / "photos" / name, PHOTO_DIR / name)

PEOPLE_NEW = {
    "christian_horner": "Christian Horner",
    "jean_todt": "Jean Todt",
    "stefano_domenicali": "Stefano Domenicali",
    "maurizio_arrivabene": "Maurizio Arrivabene",
    "mattia_binotto": "Mattia Binotto",
    "bernie_ecclestone": "Bernie Ecclestone",
    "andrea_stella": "Andrea Stella (engineer)",
}

PHOTOS_NEW = {
    "monza_circuit": "Autodromo Nazionale Monza",
    "ferrari_499p_lemans": "Ferrari 499P",
    "las_vegas_strip": "Las Vegas Strip",
    "mexico_city_gp": "Autódromo Hermanos Rodríguez",
}


def fetch_wiki(title: str, out_path: Path, thumb_size: int = 1400) -> bool:
    url = (
        "https://en.wikipedia.org/w/api.php?action=query&format=json&redirects=1"
        f"&titles={urllib.parse.quote(title)}&prop=pageimages&piprop=thumbnail|original&pithumbsize={thumb_size}"
    )
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        data = json.loads(r.read().decode("utf-8"))
    for p in data.get("query", {}).get("pages", {}).values():
        img_url = (p.get("thumbnail") or {}).get("source") or (p.get("original") or {}).get("source")
        if not img_url or img_url.lower().endswith(".svg"):
            continue
        raw = urllib.request.urlopen(urllib.request.Request(img_url, headers=HEADERS), timeout=30).read()
        tmp = out_path.with_suffix(".tmp")
        tmp.write_bytes(raw)
        im = Image.open(tmp).convert("RGB")
        im.save(out_path, "JPEG", quality=93)
        tmp.unlink(missing_ok=True)
        print(f"OK {out_path.name:28s} | {im.size[0]}x{im.size[1]} | {title}")
        return True
    print(f"MISS {out_path.name} ({title})")
    return False


def make_grid(files: list[Path], out_path: Path, cols: int = 4, cell_w: int = 400, cell_h: int = 330):
    rows = (len(files) + cols - 1) // cols
    grid = Image.new("RGB", (cols * cell_w, rows * cell_h), (16, 16, 20))
    draw = ImageDraw.Draw(grid)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    for idx, f in enumerate(files):
        r, c = divmod(idx, cols)
        im = Image.open(f).convert("RGB")
        im.thumbnail((cell_w - 16, cell_h - 44), Image.LANCZOS)
        grid.paste(im, (c * cell_w + (cell_w - im.width) // 2, r * cell_h + 8))
        draw.rectangle([c * cell_w, (r + 1) * cell_h - 32, (c + 1) * cell_w, (r + 1) * cell_h], fill=(24, 24, 30))
        draw.text((c * cell_w + 10, (r + 1) * cell_h - 27), f"{f.stem} ({im.width}x{im.height})", fill=(255, 220, 80), font=font)
    grid.save(out_path, "JPEG", quality=90)
    print(f"SAVED QA GRID: {out_path}")


def main():
    for k, t in PEOPLE_NEW.items():
        fetch_wiki(t, PEOPLE_DIR / f"{k}.jpg")
    for k, t in PHOTOS_NEW.items():
        fetch_wiki(t, PHOTO_DIR / f"{k}.jpg")

    make_grid(sorted(PEOPLE_DIR.glob("*.jpg")), QA_DIR / "ep05_people_qa.jpg", cols=4, cell_w=400, cell_h=340)
    make_grid(sorted(PHOTO_DIR.glob("*.jpg")), QA_DIR / "ep05_photos_qa.jpg", cols=3, cell_w=460, cell_h=300)


if __name__ == "__main__":
    main()
