#!/usr/bin/env python3
"""Sob a Viseira — Free YouTube Research Engine (yt-dlp + Pillow).
Replaces TubeLab MCP data calls for our adapted MIT research skills:
- title-formulas, thumbnail-concepts, trend-report, video-ideation, comment-mining.

Usage:
  .venv/bin/python scripts/yt_research.py outliers --preset f1 --min 2.0 --thumbs /tmp/f1_thumbs.jpg
  .venv/bin/python scripts/yt_research.py comments --url "https://www.youtube.com/watch?v=..." --max 30
"""
import argparse, json, statistics, subprocess, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

YTDLP = str(Path(__file__).resolve().parent.parent / ".venv/bin/yt-dlp")

PRESETS = {
    "f1": [
        ("Driver61", "https://www.youtube.com/@Driver61/videos"),
        ("AidanMillward", "https://www.youtube.com/@AidanMillward/videos"),
        ("ProjetoMotor", "https://www.youtube.com/@ProjetoMotor/videos"),
        ("SplashAndGo", "https://www.youtube.com/@SplashandGo/videos"),
        ("TheRace", "https://www.youtube.com/@WeAreTheRace/videos"),
    ],
    "neighbouring": [
        ("MagnatesMedia", "https://www.youtube.com/@MagnatesMedia/videos"),
        ("Donut", "https://www.youtube.com/@Donut/videos"),
    ],
}

def fetch_outliers(channels, per_channel=35, min_ratio=2.0, out_json=None, thumbs_grid=None):
    rows = []
    for name, url in channels:
        try:
            r = subprocess.run(
                [YTDLP, "--flat-playlist", "--playlist-end", str(per_channel), "-J", url],
                capture_output=True, text=True, timeout=40
            )
            if r.returncode != 0:
                print(f"[SKIP] {name}")
                continue
            data = json.loads(r.stdout)
            for e in data.get("entries", []):
                v = e.get("view_count")
                if v and v > 0:
                    vid = e.get("id", "")
                    rows.append({
                        "channel": name,
                        "channel_url": url.replace("/videos", ""),
                        "id": vid,
                        "title": e.get("title", ""),
                        "views": int(v),
                        "url": f"https://www.youtube.com/watch?v={vid}",
                        "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                        "duration": e.get("duration") or 0,
                    })
        except Exception as ex:
            print(f"[ERR] {name}: {ex}")

    by = {}
    for row in rows:
        by.setdefault(row["channel"], []).append(row)

    outliers = []
    for ch, vids in by.items():
        if len(vids) < 4:
            continue
        med = statistics.median([v["views"] for v in vids])
        for v in vids:
            ratio = round(v["views"] / med, 2) if med else 0
            if ratio >= min_ratio:
                outliers.append({**v, "median": int(med), "ratio": ratio})

    outliers.sort(key=lambda x: -x["ratio"])
    if out_json:
        Path(out_json).write_text(json.dumps({"total_scanned": len(rows), "outliers": outliers}, indent=2, ensure_ascii=False))

    print(f"\nScanned {len(rows)} videos across {len(by)} channels | {len(outliers)} outliers >= {min_ratio}x\n")
    for o in outliers[:25]:
        print(f"  {o['ratio']:5.2f}x | {o['views']:>9,} vs {o['median']:>8,} med | {o['channel']:<14} | {o['title']} | {o['url']}")

    if thumbs_grid and outliers:
        top = outliers[:12]
        w, h, cols = 360, 202, 4
        rows_n = (len(top) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * w, rows_n * h), (12, 12, 12))
        for i, o in enumerate(top):
            try:
                tmp = f"/tmp/th_{o['id']}.jpg"
                urllib.request.urlretrieve(o["thumb"], tmp)
                im = Image.open(tmp).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
                d = ImageDraw.Draw(im)
                d.rectangle([4, 4, 145, 28], fill=(0, 0, 0))
                d.text((8, 8), f"{o['ratio']}x {o['channel'][:10]}", fill=(255, 212, 0))
                r_i, c_i = divmod(i, cols)
                sheet.paste(im, (c_i * w, r_i * h))
            except Exception:
                pass
        sheet.save(thumbs_grid, quality=88)
        print(f"\nSaved outlier thumbnails QA sheet: {thumbs_grid}")

def fetch_comments(url, max_comments=25):
    r = subprocess.run(
        [YTDLP, "--skip-download", "--write-comments", "--extractor-args", f"youtube:max_comments={max_comments},all,0,0", "-J", url],
        capture_output=True, text=True, timeout=60
    )
    if r.returncode != 0:
        print("Error fetching comments:", r.stderr[-200:])
        return
    data = json.loads(r.stdout)
    comments = sorted(data.get("comments", []), key=lambda c: -(c.get("like_count") or 0))
    for c in comments[:max_comments]:
        txt = (c.get("text") or "").replace("\n", " ")[:160]
        print(f"  [{c.get('like_count',0):>5} likes] {c.get('author','?')}: {txt}")

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("outliers")
    p1.add_argument("--preset", choices=["f1", "neighbouring", "all"], default="f1")
    p1.add_argument("--min", type=float, default=2.0)
    p1.add_argument("--per-channel", type=int, default=35)
    p1.add_argument("--out-json", default="/tmp/yt_outliers.json")
    p1.add_argument("--thumbs", default=None)

    p2 = sub.add_parser("comments")
    p2.add_argument("--url", required=True)
    p2.add_argument("--max", type=int, default=25)

    args = p.parse_args()
    if args.cmd == "outliers":
        ch = PRESETS["f1"] + PRESETS["neighbouring"] if args.preset == "all" else PRESETS[args.preset]
        fetch_outliers(ch, args.per_channel, args.min, args.out_json, args.thumbs)
    elif args.cmd == "comments":
        fetch_comments(args.url, args.max)

if __name__ == "__main__":
    main()
