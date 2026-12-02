#!/usr/bin/env python3
"""
Fórmula Contada v2 — Documentary Visual Engine (Otto Histórias / Vox Style)
Replaces slow corporate slide-deck blocks with ~140 fast-cut documentary shots (3.5-5s each):
  - fullbleed      (~62%): Full-screen real CC photography with smooth Ken Burns & optional minimalist label
  - archival_frame (~16%): Blurred dark photo backdrop + crisp white-bordered archival frame floating in center
  - quote_card     (~12%): Blurred photo backdrop + off-white editorial paper card with portrait + yellow highlighter
  - split_compare  (~8%):  Side-by-side real photo split screen for rivalries/comparisons
  - data_climax    (~2%):  Real Remotion ChartRace & OpenF1 Telemetry clips only at the 2 climax beats
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FPS = 30
WIDTH = 1920
HEIGHT = 1080

FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_MONO = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"


def run_cmd(cmd: list[str]) -> None:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed ({res.returncode}): {res.stderr[-1200:]}")


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def open_rgb(path: Path) -> Image.Image:
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    return img.convert("RGB")


def fit_cover(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Smart cover crop biased slightly upward (0.35) so human faces/heads are never cut off."""
    return ImageOps.fit(img, (target_w, target_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.32))


def add_cinematic_grade(img: Image.Image, vignette_strength: float = 0.42) -> Image.Image:
    """Subtle documentary contrast + soft cinematic vignette."""
    img = ImageEnhance.Contrast(img).enhance(1.08)
    img = ImageEnhance.Color(img).enhance(1.05)
    w, h = img.size
    # Soft bottom & edge vignette
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    # Bottom gentle darkening for readability if label exists
    for y in range(int(h * 0.68), h):
        ratio = max(0.0, (y - h * 0.68) / (h * 0.32))
        alpha = int(255 * vignette_strength * (ratio ** 1.6))
        draw.line([(0, y), (w, y)], fill=(8, 10, 14, alpha))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def compose_fullbleed_frame(photo_path: Path, label: str = "") -> Image.Image:
    """Compose 2160x1215 high-res frame for smooth Ken Burns + optional minimalist white corner label."""
    img = open_rgb(photo_path)
    canvas = fit_cover(img, 2160, 1215)
    canvas = add_cinematic_grade(canvas, vignette_strength=0.45 if label else 0.28)
    if label:
        draw = ImageDraw.Draw(canvas)
        font = load_font(FONT_BOLD, 42)
        text = label.upper()
        x, y = 110, 1085
        # Subtle crisp shadow like Otto Histórias' NÜRBURGRING / VALTTERI BOTTAS
        draw.text((x + 3, y + 3), text, font=font, fill=(0, 0, 0))
        draw.text((x, y), text, font=font, fill=(246, 247, 249))
    return canvas


def compose_archival_frame(photo_path: Path, label: str = "") -> Image.Image:
    """Otto-style archival framed photo floating over dark blurred version of itself."""
    img = open_rgb(photo_path)
    bg = fit_cover(img, WIDTH, HEIGHT)
    bg = bg.filter(ImageFilter.GaussianBlur(radius=28))
    bg = ImageEnhance.Brightness(bg).enhance(0.32)

    # Fit foreground photo cleanly inside max 1280x780 preserving natural aspect ratio
    max_w, max_h = 1280, 780
    fg = img.copy()
    fg.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    fg = ImageEnhance.Contrast(fg).enhance(1.06)

    fw, fh = fg.size
    border = 6
    x = (WIDTH - fw) // 2
    y = (HEIGHT - fh) // 2 - (18 if label else 0)

    # Drop shadow
    shadow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow_layer)
    sdraw.rectangle(
        [x - border + 10, y - border + 14, x + fw + border + 10, y + fh + border + 14],
        fill=(0, 0, 0, 175),
    )
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=22))
    out = Image.alpha_composite(bg.convert("RGBA"), shadow_layer)

    # Crisp white archival border + photo
    draw = ImageDraw.Draw(out)
    draw.rectangle([x - border, y - border, x + fw + border, y + fh + border], fill=(242, 242, 240, 255))
    out.paste(fg, (x, y))

    if label:
        font = load_font(FONT_BOLD, 34)
        text = label.upper()
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        tx = (WIDTH - tw) // 2
        ty = y + fh + border + 26
        draw.text((tx + 2, ty + 2), text, font=font, fill=(0, 0, 0, 220))
        draw.text((tx, ty), text, font=font, fill=(244, 245, 247, 255))

    return out.convert("RGB")


def compose_quote_card(
    bg_photo: Path,
    portrait_photo: Path,
    quote_text: str,
    highlight_phrase: str,
    attribution: str,
) -> Image.Image:
    """Otto Histórias signature floating off-white paper card with portrait + yellow highlighter."""
    bg = fit_cover(open_rgb(bg_photo), WIDTH, HEIGHT)
    bg = bg.filter(ImageFilter.GaussianBlur(radius=26))
    bg = ImageEnhance.Brightness(bg).enhance(0.28)
    out = bg.convert("RGBA")

    card_w, card_h = 1380, 520
    cx = (WIDTH - card_w) // 2
    cy = (HEIGHT - card_h) // 2

    # Soft floating shadow
    sh = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [cx + 12, cy + 18, cx + card_w + 12, cy + card_h + 18],
        radius=26,
        fill=(0, 0, 0, 170),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(radius=24))
    out = Image.alpha_composite(out, sh)

    # Off-white editorial paper card
    card = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(card)
    cdraw.rounded_rectangle(
        [cx, cy, cx + card_w, cy + card_h],
        radius=22,
        fill=(246, 245, 240, 255),
    )

    # Left portrait inside rounded inset
    pw, ph = 380, 440
    px, py = cx + 40, cy + 40
    portrait = fit_cover(open_rgb(portrait_photo), pw, ph)
    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw, ph], radius=14, fill=255)
    card.paste(portrait, (px, py), mask)

    # Right text block with yellow highlighter on key phrase
    tx_start = px + pw + 56
    max_text_w = (cx + card_w - 56) - tx_start
    quote_font = load_font(FONT_BOLD, 44)
    attr_font = load_font(FONT_MONO, 24)
    mark_font = load_font(FONT_BOLD, 56)

    # Subtle quote mark
    cdraw.text((tx_start, cy + 38), "“", font=mark_font, fill=(180, 180, 175, 255))

    # Word-wrap quote cleanly
    words = quote_text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if cdraw.textlength(test, font=quote_font) <= max_text_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lines = lines[:5]

    hl_lower = highlight_phrase.lower().strip()
    ty = cy + 104
    line_h = 62
    for line in lines:
        # Check if highlight phrase (or part of it) appears in this line
        if hl_lower:
            idx = line.lower().find(hl_lower)
            if idx >= 0:
                before = line[:idx]
                match = line[idx : idx + len(hl_lower)]
                bx = tx_start + cdraw.textlength(before, font=quote_font)
                mw = cdraw.textlength(match, font=quote_font)
                cdraw.rounded_rectangle(
                    [bx - 6, ty + 2, bx + mw + 6, ty + 52],
                    radius=6,
                    fill=(253, 224, 71, 245),  # Warm Otto yellow highlighter
                )
            else:
                # Highlight individual key words if phrase spans lines
                for token in [t for t in hl_lower.split() if len(t) >= 3]:
                    idx2 = line.lower().find(token)
                    if idx2 >= 0:
                        before = line[:idx2]
                        match = line[idx2 : idx2 + len(token)]
                        bx = tx_start + cdraw.textlength(before, font=quote_font)
                        mw = cdraw.textlength(match, font=quote_font)
                        cdraw.rounded_rectangle(
                            [bx - 5, ty + 2, bx + mw + 5, ty + 52],
                            radius=6,
                            fill=(253, 224, 71, 245),
                        )
        cdraw.text((tx_start, ty), line, font=quote_font, fill=(22, 24, 28, 255))
        ty += line_h

    # Attribution footer inside card
    cdraw.text((tx_start, cy + card_h - 68), attribution.upper(), font=attr_font, fill=(110, 114, 122, 255))

    out = Image.alpha_composite(out, card)
    return out.convert("RGB")


def compose_split_compare(
    left_photo: Path,
    right_photo: Path,
    left_label: str,
    left_stat: str,
    right_label: str,
    right_stat: str,
) -> Image.Image:
    """Cinematic 2-photo vertical split screen with bold stat callouts."""
    half_w = WIDTH // 2
    left = fit_cover(open_rgb(left_photo), half_w - 4, HEIGHT)
    right = fit_cover(open_rgb(right_photo), half_w - 4, HEIGHT)

    canvas = Image.new("RGB", (WIDTH, HEIGHT), (11, 13, 16))
    canvas.paste(left, (0, 0))
    canvas.paste(right, (half_w + 4, 0))
    canvas = add_cinematic_grade(canvas, vignette_strength=0.68)

    draw = ImageDraw.Draw(canvas)
    # Center crisp divider line
    draw.rectangle([half_w - 3, 0, half_w + 3, HEIGHT], fill=(225, 6, 0))

    stat_font = load_font(FONT_BOLD, 84)
    lbl_font = load_font(FONT_BOLD, 38)

    # Left overlay
    draw.text((84, 834), left_stat, font=stat_font, fill=(0, 0, 0))
    draw.text((80, 830), left_stat, font=stat_font, fill=(246, 247, 249))
    draw.text((82, 932), left_label.upper(), font=lbl_font, fill=(0, 0, 0))
    draw.text((80, 930), left_label.upper(), font=lbl_font, fill=(212, 175, 55))

    # Right overlay
    rx = half_w + 70
    draw.text((rx + 4, 834), right_stat, font=stat_font, fill=(0, 0, 0))
    draw.text((rx, 830), right_stat, font=stat_font, fill=(246, 247, 249))
    draw.text((rx + 2, 932), right_label.upper(), font=lbl_font, fill=(0, 0, 0))
    draw.text((rx, 930), right_label.upper(), font=lbl_font, fill=(225, 6, 0))

    return canvas


def render_still_with_motion(
    img: Image.Image,
    dur: float,
    out_mp4: Path,
    motion: str = "zoom_in",
) -> None:
    """Animate composed image into smooth 1920x1080 30fps MP4 with FFmpeg."""
    frames = max(1, int(round(dur * FPS)))
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tf:
        tmp_jpg = Path(tf.name)
    try:
        img.save(tmp_jpg, quality=93)
        if motion == "zoom_in":
            vf = f"zoompan=z='1.0+0.065*on/{frames}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},format=yuv420p"
        elif motion == "zoom_out":
            vf = f"zoompan=z='1.065-0.065*on/{frames}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},format=yuv420p"
        elif motion == "pan_right":
            vf = f"zoompan=z='1.06':x='(iw-iw/zoom)*on/{frames}':y='(ih-ih/zoom)/2':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},format=yuv420p"
        elif motion == "pan_left":
            vf = f"zoompan=z='1.06':x='(iw-iw/zoom)*(1-on/{frames})':y='(ih-ih/zoom)/2':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},format=yuv420p"
        else:  # gentle_push (for cards & archival frames)
            vf = f"zoompan=z='1.0+0.025*on/{frames}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},format=yuv420p"

        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-threads", "2",
            "-loop", "1", "-i", str(tmp_jpg),
            "-t", f"{dur:.4f}",
            "-vf", vf,
            "-an",
            "-c:v", "libx264", "-preset", "superfast", "-crf", "19",
            "-r", str(FPS), "-vsync", "cfr",
            "-movflags", "+faststart",
            str(out_mp4),
        ])
    finally:
        tmp_jpg.unlink(missing_ok=True)


def build_storyboard(
    scenes: list[dict[str, Any]],
    timing_by_id: dict[str, dict[str, Any]],
    media_by_cat: dict[str, list[Path]],
) -> list[dict[str, Any]]:
    """Expand 36 audio scenes into ~140 fast-cut documentary shots (3.5-5.0s each)."""
    cursors = {k: 0 for k in media_by_cat}

    def pick(cat: str) -> Path:
        pool = media_by_cat.get(cat) or media_by_cat["paddock_f1"]
        idx = cursors[cat] % len(pool)
        cursors[cat] += 1
        return pool[idx]

    def cats_for_scene(s: dict[str, Any]) -> list[str]:
        ch = s["chapter"]
        sid = s["scene_id"].lower()
        txt = s["narration_text"].lower()
        if "horner" in sid or ch == "02_horner":
            return ["horner", "redbull_car", "circuits_places", "paddock_f1"]
        if "ricciardo" in sid or "mclaren" in sid or ch == "04_ricciardo":
            return ["ricciardo", "mclaren", "paddock_f1", "circuits_places"]
        if "perez" in sid or "telemetry" in sid or "mexico" in sid or ch == "03_perez_telemetry":
            return ["perez", "verstappen", "redbull_car", "circuits_places"]
        if "verstappen" in txt:
            return ["verstappen", "redbull_car", "paddock_f1"]
        return ["horner", "perez", "ricciardo", "mclaren", "redbull_car", "paddock_f1"]

    motions = ["zoom_in", "pan_right", "zoom_out", "pan_left"]
    shots: list[dict[str, Any]] = []
    shot_num = 1

    # Key Remotion climax scenes to preserve (trimmed to punchy 12-14s surrounded by real B-roll)
    remotion_climax = {
        "s19_wcc_chart_race_2024": ROOT / "episodes/EP01/04_chunks/chunk_20_s19_wcc_chart_race_2024.mp4",
        "s21_telemetry_speed_348": ROOT / "episodes/EP01/04_chunks/chunk_22_s21_telemetry_speed_348.mp4",
    }

    for s in sorted(scenes, key=lambda x: x["chunk_index"]):
        sid = s["scene_id"]
        st = timing_by_id[sid]
        dur = float(st["duration_sec"])
        cats = cats_for_scene(s)

        # If this is one of the 2 real data climax scenes, keep the Remotion clip for middle 12s + real photo lead/outro!
        if sid in remotion_climax and remotion_climax[sid].exists() and dur >= 16.0:
            lead = 4.0
            rem_dur = min(13.0, dur - lead)
            tail = round(dur - lead - rem_dur, 4)
            shots.append({
                "shot_idx": shot_num,
                "scene_id": sid,
                "style": "fullbleed",
                "duration_sec": lead,
                "photo": str(pick(cats[0])),
                "label": "MUNDIAL DE CONSTRUTORES 2024" if "wcc" in sid else "GP DO MÉXICO 2024 • OPENF1",
                "motion": "zoom_in",
            })
            shot_num += 1
            shots.append({
                "shot_idx": shot_num,
                "scene_id": sid,
                "style": "video_clip",
                "duration_sec": rem_dur,
                "video_src": str(remotion_climax[sid]),
            })
            shot_num += 1
            if tail >= 1.5:
                shots.append({
                    "shot_idx": shot_num,
                    "scene_id": sid,
                    "style": "fullbleed",
                    "duration_sec": tail,
                    "photo": str(pick(cats[1])),
                    "label": "",
                    "motion": "zoom_out",
                })
                shot_num += 1
            continue

        # Subdivide scene into fast 3.6 - 4.8s documentary shots
        n_sub = max(2, min(6, int(round(dur / 4.1))))
        base_d = dur / n_sub
        durs = [round(base_d, 4)] * (n_sub - 1)
        durs.append(round(dur - sum(durs), 4))

        narr = s["narration_text"].strip()
        first_sent = narr.split(".")[0].strip() + "."
        if len(first_sent) > 165:
            first_sent = first_sent[:162].rsplit(" ", 1)[0].rstrip(",;—-") + "..."
        kw = s.get("cut_keyword", "")

        for sub_i, sub_d in enumerate(durs):
            cat = cats[(sub_i + s["chunk_index"]) % len(cats)]
            photo = pick(cat)

            # Decide shot style dynamically so the rhythm feels alive like Otto Histórias
            if sub_i == 1 and s["template_id"] in ("card_financeiro", "manchete") and (s["chunk_index"] % 2 == 1):
                # Otto-style paper quote/fact card with yellow highlighter!
                portrait_cat = "horner" if "horner" in cats else ("perez" if "perez" in cats else ("ricciardo" if "ricciardo" in cats else cats[0]))
                shots.append({
                    "shot_idx": shot_num,
                    "scene_id": sid,
                    "style": "quote_card",
                    "duration_sec": sub_d,
                    "bg_photo": str(pick("paddock_f1")),
                    "portrait_photo": str(pick(portrait_cat)),
                    "quote_text": first_sent,
                    "highlight_phrase": kw,
                    "attribution": "UK COMPANIES HOUSE • FÓRMULA CONTADA" if "horner" in cats else "DADOS OFICIAIS F1 • FÓRMULA CONTADA",
                    "motion": "gentle_push",
                })
            elif sub_i == 1 and ("ver_285" in sid or "vs_norris" in sid or "three_exits" in sid):
                # Dramatic side-by-side split comparison!
                if "norris" in sid:
                    lp, rp = pick("mclaren"), pick("ricciardo")
                    ll, ls, rl, rs = "Lando Norris (2022)", "122 PTS", "Daniel Ricciardo", "37 PTS"
                elif "ver_285" in sid:
                    lp, rp = pick("verstappen"), pick("perez")
                    ll, ls, rl, rs = "Max Verstappen (2024)", "437 PTS", "Sergio Pérez", "152 PTS"
                else:
                    lp, rp = pick("horner"), pick("perez")
                    ll, ls, rl, rs = "Christian Horner", "£76,03M", "Pérez + Ricciardo", "US$ 38M"
                shots.append({
                    "shot_idx": shot_num,
                    "scene_id": sid,
                    "style": "split_compare",
                    "duration_sec": sub_d,
                    "left_photo": str(lp),
                    "right_photo": str(rp),
                    "left_label": ll,
                    "left_stat": ls,
                    "right_label": rl,
                    "right_stat": rs,
                    "motion": "gentle_push",
                })
            elif (shot_num % 6 == 0):
                # Otto-style archival framed photo over dark blurred backdrop
                lbl = ""
                if cat == "horner":
                    lbl = "CHRISTIAN HORNER • RED BULL RACING"
                elif cat == "perez":
                    lbl = "SERGIO PÉREZ • RED BULL"
                elif cat == "ricciardo":
                    lbl = "DANIEL RICCIARDO • MCLAREN"
                elif cat == "mclaren":
                    lbl = "MCLAREN F1 TEAM • WOKING"
                shots.append({
                    "shot_idx": shot_num,
                    "scene_id": sid,
                    "style": "archival_frame",
                    "duration_sec": sub_d,
                    "photo": str(photo),
                    "label": lbl,
                    "motion": "gentle_push",
                })
            else:
                # Full-bleed cinematic photography with minimalist label only on scene start
                lbl = ""
                if sub_i == 0 and s["chunk_index"] in (1, 4, 10, 13, 19, 21, 26, 32, 34):
                    label_map = {
                        1: "RED BULL RACING • 2024",
                        4: "CHRISTIAN HORNER",
                        10: "MILTON KEYNES • REINO UNIDO",
                        13: "SERGIO PÉREZ",
                        19: "AUTÓDROMO HERMANOS RODRÍGUEZ",
                        21: "GP DO MÉXICO 2024",
                        26: "DANIEL RICCIARDO",
                        32: "MCLAREN • WOKING",
                        34: "MCLAREN MCL38 • CAMPEÃ 2024",
                    }
                    lbl = label_map.get(s["chunk_index"], "")
                shots.append({
                    "shot_idx": shot_num,
                    "scene_id": sid,
                    "style": "fullbleed",
                    "duration_sec": sub_d,
                    "photo": str(photo),
                    "label": lbl,
                    "motion": motions[shot_num % len(motions)],
                })
            shot_num += 1

    return shots


def render_one_shot(shot: dict[str, Any], out_dir: Path, qa_dir: Path, force: bool) -> Path:
    idx = shot["shot_idx"]
    out_mp4 = out_dir / f"shot_{idx:03d}_{shot['style']}.mp4"
    if not force and out_mp4.exists() and out_mp4.stat().st_size > 15_000:
        return out_mp4

    style = shot["style"]
    dur = float(shot["duration_sec"])

    if style == "video_clip":
        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-threads", "2",
            "-i", shot["video_src"],
            "-t", f"{dur:.4f}",
            "-an",
            "-c:v", "libx264", "-preset", "superfast", "-crf", "19",
            "-r", str(FPS), "-vsync", "cfr", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(out_mp4),
        ])
        return out_mp4

    if style == "fullbleed":
        img = compose_fullbleed_frame(Path(shot["photo"]), shot.get("label", ""))
    elif style == "archival_frame":
        img = compose_archival_frame(Path(shot["photo"]), shot.get("label", ""))
    elif style == "quote_card":
        img = compose_quote_card(
            Path(shot["bg_photo"]),
            Path(shot["portrait_photo"]),
            shot["quote_text"],
            shot["highlight_phrase"],
            shot["attribution"],
        )
    elif style == "split_compare":
        img = compose_split_compare(
            Path(shot["left_photo"]),
            Path(shot["right_photo"]),
            shot["left_label"],
            shot["left_stat"],
            shot["right_label"],
            shot["right_stat"],
        )
    else:
        raise ValueError(f"Unknown style: {style}")

    # Save QA preview for representative shots
    if idx in (1, 2, 5, 6, 12, 20, 45, 75, 110) or idx <= 8:
        qa_dir.mkdir(parents=True, exist_ok=True)
        img.resize((1280, 720), Image.Resampling.LANCZOS).save(qa_dir / f"v2_shot_{idx:03d}_{style}.jpg", quality=88)

    render_still_with_motion(img, dur, out_mp4, motion=shot.get("motion", "zoom_in"))
    return out_mp4


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("episode_id", nargs="?", default="EP01")
    parser.add_argument("--sample-only", action="store_true", help="Render only 4 representative style shots for visual QA")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()

    ep_dir = ROOT / "episodes" / args.episode_id
    plan = json.loads((ep_dir / "02_script" / "scene_plan.json").read_text(encoding="utf-8"))
    ts = json.loads((ep_dir / "03_audio" / "timestamps.json").read_text(encoding="utf-8"))
    timing_by_id = {st["scene_id"]: st for st in ts["scene_timings"]}

    media_idx = json.loads((ep_dir / "02_script" / "doc_media" / "media_index.json").read_text(encoding="utf-8"))
    media_by_cat: dict[str, list[Path]] = {}
    for it in media_idx:
        p = ROOT / it["local_path"]
        if p.exists():
            media_by_cat.setdefault(it["category"], []).append(p)

    shots = build_storyboard(plan["scenes"], timing_by_id, media_by_cat)
    shots_dir = ep_dir / "04_chunks_v2"
    qa_dir = shots_dir / "qa"
    shots_dir.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    (shots_dir / "storyboard_v2.json").write_text(
        json.dumps({"episode_id": args.episode_id, "total_shots": len(shots), "shots": shots}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    if args.sample_only:
        picked = []
        seen_styles = set()
        for sh in shots:
            if sh["style"] in ("fullbleed", "archival_frame", "quote_card", "split_compare") and sh["style"] not in seen_styles:
                seen_styles.add(sh["style"])
                picked.append(sh)
        print(f"[V2-SAMPLE] Rendering {len(picked)} style samples out of {len(shots)} total shots...", flush=True)
        for sh in picked:
            p = render_one_shot(sh, shots_dir, qa_dir, force=True)
            # Also save exact QA image for each picked sample
            print(f"[V2-SAMPLE] OK shot {sh['shot_idx']:03d} [{sh['style']}] -> {p.name}", flush=True)
        return 0

    print(f"[V2] Rendering {len(shots)} fast-cut documentary shots (jobs={args.jobs})...", flush=True)
    completed = 0
    out_paths: dict[int, Path] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = {pool.submit(render_one_shot, sh, shots_dir, qa_dir, args.force): sh["shot_idx"] for sh in shots}
        for fut in concurrent.futures.as_completed(futs):
            idx = futs[fut]
            out_paths[idx] = fut.result()
            completed += 1
            if completed % 15 == 0 or completed == len(shots):
                pct = int(round(100 * completed / len(shots)))
                print(f"[V2] Progress: {completed}/{len(shots)} shots ({pct}%)", flush=True)

    # Concatenate all ~140 shots and mux with mastered -14 LUFS audio + soft subtitles!
    ordered = [out_paths[sh["shot_idx"]] for sh in shots]
    concat_txt = shots_dir / ".v2_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in ordered) + "\n", encoding="utf-8")

    video_only = shots_dir / "ep01_v2_video_only.mp4"
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy",
        str(video_only),
    ])
    concat_txt.unlink(missing_ok=True)

    master_wav = ep_dir / "03_audio" / "master_mix.wav"
    srt_path = ep_dir / "05_final" / f"{args.episode_id}_subtitles.srt"
    out_master = ep_dir / "05_final" / f"{args.episode_id}_master_16x9_v2.mp4"

    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-i", str(video_only),
        "-i", str(master_wav),
        "-i", str(srt_path),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=por",
        "-shortest",
        "-movflags", "+faststart",
        str(out_master),
    ])
    print(f"[V2] DONE! {out_master.name} ({out_master.stat().st_size / (1024*1024):.1f} MB) with {len(shots)} cuts!", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
