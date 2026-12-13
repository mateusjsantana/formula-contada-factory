#!/usr/bin/env python3
"""Fetch & audit all real verified portraits (Rule of Personalities) + 16:9 HD photos for EP04."""
import json
import urllib.parse
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/antigravity/f1-channel-factory")
BASE = ROOT / "videos/V007_EP04_Hamilton_Ferrari_100M"
PEOPLE_DIR = BASE / "03_assets_e_qa/people"
PHOTO_DIR = BASE / "03_assets_e_qa/photos"
QA_DIR = BASE / "03_assets_e_qa"
PEOPLE_DIR.mkdir(parents=True, exist_ok=True)
PHOTO_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "SobAViseiraDocFactory/1.0 (https://github.com/mateusjsantana; documentary research)"}

PEOPLE_WIKI = {
    "lewis_hamilton": "Lewis Hamilton",
    "john_elkann": "John Elkann",
    "frederic_vasseur": "Frédéric Vasseur",
    "charles_leclerc": "Charles Leclerc",
    "toto_wolff": "Toto Wolff",
    "michael_schumacher": "Michael Schumacher",
    "enzo_ferrari": "Enzo Ferrari",
    "brad_pitt": "Brad Pitt",
}

PHOTOS_WIKI = {
    "ferrari_maranello": "Maranello",
    "fiorano_circuit": "Fiorano Circuit",
    "nyse_wall_street": "New York Stock Exchange",
    "mercedes_w11": "Mercedes-AMG F1 W11 EQ Performance",
    "silverstone_circuit": "Silverstone Circuit",
    "ferrari_f40": "Ferrari F40",
    "ferrari_laferrari": "LaFerrari",
    "pagani_zonda": "Pagani Zonda",
    "mclaren_f1": "McLaren F1",
    "challenger_605": "Bombardier Challenger 600 series",
    "ferrari_f2004": "Ferrari F2004",
    "stevenage": "Stevenage",
}


def fetch_wiki_pageimage(title: str, out_path: Path, thumb_size: int = 1400) -> bool:
    url = (
        "https://en.wikipedia.org/w/api.php?action=query&format=json&redirects=1"
        f"&titles={urllib.parse.quote(title)}&prop=pageimages&piprop=thumbnail|original&pithumbsize={thumb_size}"
    )
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        data = json.loads(r.read().decode("utf-8"))
    pages = data.get("query", {}).get("pages", {})
    for _, p in pages.items():
        img_url = None
        if "thumbnail" in p and p["thumbnail"].get("source"):
            img_url = p["thumbnail"]["source"]
        elif "original" in p and p["original"].get("source"):
            img_url = p["original"]["source"]
        if not img_url:
            continue
        if img_url.lower().endswith(".svg"):
            continue
        req2 = urllib.request.Request(img_url, headers=HEADERS)
        with urllib.request.urlopen(req2, timeout=30) as r2:
            raw = r2.read()
        tmp = out_path.with_suffix(".tmp")
        tmp.write_bytes(raw)
        im = Image.open(tmp).convert("RGB")
        im.save(out_path, "JPEG", quality=93)
        tmp.unlink(missing_ok=True)
        print(f"OK {out_path.name:28s} | {im.size[0]}x{im.size[1]} | {title}")
        return True
    print(f"MISS {out_path.name} ({title})")
    return False


def make_grid(files: list[Path], out_path: Path, cols: int = 4, cell_w: int = 400, cell_h: int = 300):
    rows = (len(files) + cols - 1) // cols
    grid = Image.new("RGB", (cols * cell_w, rows * cell_h), (16, 16, 20))
    draw = ImageDraw.Draw(grid)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except Exception:
        font = ImageFont.load_default()
    for idx, f in enumerate(files):
        r, c = divmod(idx, cols)
        im = Image.open(f).convert("RGB")
        im.thumbnail((cell_w - 16, cell_h - 44), Image.LANCZOS)
        x = c * cell_w + (cell_w - im.width) // 2
        y = r * cell_h + 8
        grid.paste(im, (x, y))
        draw.rectangle([c * cell_w, (r + 1) * cell_h - 32, (c + 1) * cell_w, (r + 1) * cell_h], fill=(24, 24, 30))
        draw.text((c * cell_w + 10, (r + 1) * cell_h - 27), f"{f.stem} ({im.width}x{im.height})", fill=(255, 220, 80), font=font)
    grid.save(out_path, "JPEG", quality=90)
    print(f"SAVED QA GRID: {out_path}")


def main():
    p_files = []
    for key, title in PEOPLE_WIKI.items():
        out = PEOPLE_DIR / f"{key}.jpg"
        if fetch_wiki_pageimage(title, out):
            p_files.append(out)
    make_grid(p_files, QA_DIR / "ep04_people_qa.jpg", cols=4, cell_w=400, cell_h=340)

    ph_files = []
    for key, title in PHOTOS_WIKI.items():
        out = PHOTO_DIR / f"{key}.jpg"
        if fetch_wiki_pageimage(title, out):
            ph_files.append(out)
    make_grid(ph_files, QA_DIR / "ep04_photos_qa.jpg", cols=4, cell_w=420, cell_h=280)


if __name__ == "__main__":
    main()
