#!/usr/bin/env python3
"""Build the 3 official 9:16 Vertical Shorts for EP01 (Sob a Viseira — Brawn GP 2009).

Design (Gold Standard 9:16 Cinema Editorial):
- 1080x1920, 30fps, H.264 CRF 18, AAC 192k (-14 LUFS inherited from master).
- Full-bleed blurred dark ambient background + subtle F1 carbon gradient.
- Adaptive Cinema Window:
    * Remotion scenes ('rem'): full 1080x608 fit (ZERO text/graphic edge cropping!)
    * Real 2009 race footage & archival photos ('vid'/'photo'): tall immersive 1080x840 crop (ZERO F1 logos!)
- Top Editorial Header: 'SOB A VISEIRA • F1' pill + high-CTR hook headline (first 3.2s highlighted in F1 Yellow/Red, then sleek persistent kicker).
- Bottom Kinetic Word-by-Word PT-BR Captions (3-word chunks from Whisper word timestamps, active word in F1 Yellow #FFD400, safely above YouTube Shorts UI).
- Last 4.5s CTA pill: '▶ DOCUMENTÁRIO COMPLETO NO CANAL'.
"""
import json
import re
import subprocess
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path("/home/antigravity/f1-channel-factory/videos/V004_EP01_Brawn_GP_2009_1_Libra")
MASTER = BASE / "04_entregaveis_16x9/EP01_Brawn_GP_2009_EstiloC_16x9.mp4"
WORDS_JSON = BASE / "02_roteiro_e_audio/whisper_v2_words.json"
OUT_DIR = BASE / "05_shorts_9x16"
QA_DIR = BASE / "03_assets_e_qa/shorts_qa"
OUT_DIR.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1080, 1920, 30

# Remotion time intervals in the EP01 master (so we NEVER crop edges of Remotion graphics!)
REMOTION_RANGES = [
    (0.00, 5.56), (26.16, 35.42), (35.42, 45.44), (86.26, 94.64),
    (144.44, 155.14), (172.40, 184.68), (223.02, 239.94), (248.82, 254.54),
    (276.18, 288.26), (305.22, 315.96), (343.14, 356.06), (364.88, 375.40),
]

SHORTS = [
    {
        "slug": "EP01_Short01_A_Brecha_do_Difusor_Duplo_9x16",
        "start": 127.62,
        "end": 172.00,
        "hook_line1": "A BRECHA DE 2 LINHAS",
        "hook_line2": "QUE A FIA PROIBIU NA F1",
        "kicker": "O SEGREDO DO DIFUSOR DUPLO (2009)",
    },
    {
        "slug": "EP01_Short02_O_Tribunal_de_Paris_e_o_Dominio_9x16",
        "start": 223.02,
        "end": 254.50,
        "hook_line1": "O DIA EM QUE A BRAWN",
        "hook_line2": "VENCEU A FERRARI NO TRIBUNAL",
        "kicker": "CORTE DA FIA • PARIS 2009",
    },
    {
        "slug": "EP01_Short03_De_1_Libra_a_110_Milhoes_9x16",
        "start": 325.80,
        "end": 364.50,
        "hook_line1": "COMO £1 VIROU £110 MILHÕES",
        "hook_line2": "EM 10 MESES NA FÓRMULA 1",
        "kicker": "O MAIOR NEGÓCIO DA HISTÓRIA DA F1",
    },
]

# Clean Whisper transcription typos for crisp PT-BR on-screen captions
SPELL_FIXES = [
    (r"\bBrown\b", "Brawn"),
    (r"\bbrown\b", "Brawn"),
    (r"\bD\.?P\.?\b", "GP"),
    (r"\bpad[óo]quio\b", "paddock"),
    (r"\bpad[óo]que\b", "paddock"),
    (r"\bronda\b", "Honda"),
    (r"\bonda\b", "Honda"),
    (r"\ba[çc]oalho\b", "assoalho"),
    (r"\btribular\b", "tribunal"),
    (r"\bJansson\b", "Jenson"),
    (r"\bBarriquell?o\b", "Barrichello"),
    (r"\bAbar\b", "Aabar"),
    (r"\bpr[ée]-temporado\b", "pré-temporada"),
    (r"\bFormula\b", "Fórmula"),
    (r"\bpor prazo\b", "por trás do"),
    (r"\bprazo\b", "trás do"),
    (r"\bFettel\b", "Vettel"),
]


def clean_word(w: str) -> str:
    s = w.strip()
    for pat, rep in SPELL_FIXES:
        s = re.sub(pat, rep, s, flags=re.IGNORECASE if pat.startswith(r"\b(pad|ronda|onda|a[çc]oalho|tribular|pr[ée])") else 0)
    return s


def is_remotion_at(t: float) -> bool:
    return any(a <= t < b for a, b in REMOTION_RANGES)


def load_font(size: int, bold: bool = True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


FONT_PILL = load_font(26, True)
FONT_HOOK = load_font(54, True)
FONT_KICKER = load_font(34, True)
FONT_CAP = load_font(56, True)
FONT_CTA = load_font(30, True)


def build_word_chunks(words, t0: float, t1: float):
    """Group Whisper words inside [t0, t1] into 3-word kinetic caption chunks."""
    sel = []
    for item in words:
        ws, we = float(item["start"]), float(item["end"])
        if we < t0 + 0.05 or ws > t1 - 0.05:
            continue
        txt = clean_word(item["word"])
        if not txt:
            continue
        sel.append({"start": max(0.0, ws - t0), "end": max(0.05, we - t0), "word": txt})

    chunks = []
    buf = []
    for w in sel:
        buf.append(w)
        chars = sum(len(x["word"]) for x in buf) + len(buf)
        ends_punct = w["word"][-1] in ".!?,;:"
        if len(buf) >= 3 or chars >= 22 or (ends_punct and len(buf) >= 2):
            chunks.append({
                "start": buf[0]["start"],
                "end": buf[-1]["end"],
                "words": buf,
            })
            buf = []
    if buf:
        chunks.append({"start": buf[0]["start"], "end": buf[-1]["end"], "words": buf})
    # Extend each chunk slightly into small gaps (up to 0.35s) for smooth reading
    for i in range(len(chunks) - 1):
        gap = chunks[i + 1]["start"] - chunks[i]["end"]
        if 0 < gap < 0.35:
            chunks[i]["end"] = chunks[i + 1]["start"]
    return chunks


def render_top_overlay(hook_l1: str, hook_l2: str, kicker: str, is_hook_phase: bool):
    """Pre-render crisp top RGBA banner (y=0..410)."""
    pil = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil, "RGBA")

    # Subtle top vignette gradient
    for y in range(420):
        a = int(215 * (1.0 - y / 420.0) ** 0.7)
        d.line([(0, y), (W, y)], fill=(7, 8, 10, a))

    # Brand pill: SOB A VISEIRA • F1
    pill = "SOB A VISEIRA  •  FÓRMULA 1"
    pb = d.textbbox((0, 0), pill, font=FONT_PILL)
    pw, ph = pb[2] - pb[0], pb[3] - pb[1]
    px0 = (W - (pw + 46)) // 2
    py0 = 96
    d.rounded_rectangle([px0, py0, px0 + pw + 46, py0 + ph + 20], radius=8, fill=(217, 35, 41, 240))
    d.text((px0 + 23, py0 + 8), pill, font=FONT_PILL, fill=(255, 255, 255, 255))

    if is_hook_phase:
        # Giant 2-line hook headline (first 3.2s)
        y_curr = 178
        for idx_line, line in enumerate((hook_l1, hook_l2)):
            bb = d.textbbox((0, 0), line, font=FONT_HOOK)
            lw, lh = bb[2] - bb[0], bb[3] - bb[1]
            lx = (W - lw) // 2
            color = (255, 212, 0, 255) if idx_line == 0 else (244, 242, 236, 255)
            d.text((lx + 3, y_curr + 3), line, font=FONT_HOOK, fill=(0, 0, 0, 220))
            d.text((lx, y_curr), line, font=FONT_HOOK, fill=color)
            y_curr += lh + 16
    else:
        # Persistent clean topic kicker
        bb = d.textbbox((0, 0), kicker, font=FONT_KICKER)
        kw, kh = bb[2] - bb[0], bb[3] - bb[1]
        kx = (W - kw) // 2
        ky = 186
        d.rectangle([kx - 22, ky - 10, kx + kw + 22, ky + kh + 14], fill=(7, 8, 10, 195))
        d.rectangle([kx - 22, ky - 10, kx - 15, ky + kh + 14], fill=(255, 212, 0, 255))
        d.text((kx, ky), kicker, font=FONT_KICKER, fill=(239, 233, 220, 255))

    arr = np.array(pil, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0


def render_cta_overlay():
    """Pre-render bottom CTA pill (last 4.5s)."""
    pil = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil, "RGBA")
    txt = "▶  DOCUMENTÁRIO COMPLETO NO CANAL"
    bb = d.textbbox((0, 0), txt, font=FONT_CTA)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x0 = (W - (tw + 52)) // 2
    y0 = 24
    d.rounded_rectangle([x0, y0, x0 + tw + 52, y0 + th + 26], radius=12, fill=(217, 35, 41, 235), outline=(255, 212, 0, 255), width=3)
    d.text((x0 + 26, y0 + 11), txt, font=FONT_CTA, fill=(255, 255, 255, 255))
    arr = np.array(pil, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0


def render_caption_overlay(chunk, rel_t: float):
    """Render kinetic 3-word caption with active word highlighted in F1 Yellow."""
    pil = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil, "RGBA")
    words = chunk["words"]

    # Measure total line width
    gap = 18
    widths = []
    for w in words:
        t_up = w["word"].upper()
        bb = d.textbbox((0, 0), t_up, font=FONT_CAP)
        widths.append((t_up, bb[2] - bb[0], bb[3] - bb[1]))
    total_w = sum(x[1] for x in widths) + gap * (len(widths) - 1)
    max_h = max(x[2] for x in widths)

    # Dark editorial backing pill behind caption
    pad_x, pad_y = 34, 22
    bx0 = max(36, (W - total_w) // 2 - pad_x)
    bx1 = min(W - 36, (W + total_w) // 2 + pad_x)
    by0 = 60
    by1 = by0 + max_h + pad_y * 2
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=(7, 8, 10, 215))

    # Draw each word, highlighting the active word in F1 Yellow
    x_cur = (W - total_w) // 2
    y_txt = by0 + pad_y - 4
    active_idx = 0
    for idx, w in enumerate(words):
        if rel_t >= w["start"] - 0.03:
            active_idx = idx
    for idx, (t_up, ww, _) in enumerate(widths):
        col = (255, 212, 0, 255) if idx == active_idx else (246, 244, 238, 255)
        d.text((x_cur + 3, y_txt + 3), t_up, font=FONT_CAP, fill=(0, 0, 0, 230))
        d.text((x_cur, y_txt), t_up, font=FONT_CAP, fill=col)
        x_cur += ww + gap

    arr = np.array(pil, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0


def alpha_blend(canvas, bgr, alpha, y0: int):
    h = bgr.shape[0]
    roi = canvas[y0:y0 + h, :, :].astype(np.float32)
    canvas[y0:y0 + h, :, :] = (roi * (1.0 - alpha) + bgr * alpha).astype(np.uint8)


def build_short(spec, all_words):
    slug = spec["slug"]
    t0, t1 = spec["start"], spec["end"]
    dur = t1 - t0
    n_frames = int(round(dur * FPS))
    out_mp4 = OUT_DIR / f"{slug}.mp4"
    tmp_vid = Path(f"/tmp/{slug}_novid.mp4")

    chunks = build_word_chunks(all_words, t0, t1)
    top_hook = render_top_overlay(spec["hook_line1"], spec["hook_line2"], spec["kicker"], True)
    top_kick = render_top_overlay(spec["hook_line1"], spec["hook_line2"], spec["kicker"], False)
    cta_ov = render_cta_overlay()

    cap = cv2.VideoCapture(str(MASTER))
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t0 * FPS)))

    pipe = subprocess.Popen([
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(FPS), "-i", "-",
        "-frames:v", str(n_frames),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(tmp_vid)
    ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    cap_cache_key = None
    cap_cache_val = None
    qa_frames = {}
    qa_targets = {int(n_frames * p) for p in (0.04, 0.25, 0.50, 0.75, 0.93)}

    for f_idx in range(n_frames):
        ok, src = cap.read()
        if not ok:
            break
        rel_t = f_idx / float(FPS)
        abs_t = t0 + rel_t

        # 1) Full-bleed blurred dark ambient background (1080x1920) — blur at small res (64x faster, smoother!)
        small = cv2.resize(src, (270, 152), interpolation=cv2.INTER_AREA)
        sw_crop = 86
        cx0 = (270 - sw_crop) // 2
        amb = cv2.GaussianBlur(small[:, cx0:cx0 + sw_crop], (15, 15), 0)
        amb = (amb.astype(np.float32) * 0.34).astype(np.uint8)
        bg = cv2.resize(amb, (W, H), interpolation=cv2.INTER_LINEAR)

        # 2) Adaptive Center Cinema Window
        if is_remotion_at(abs_t):
            # Full 16:9 Remotion fit -> 1080x608 centered at y=580 (ZERO cropped text/numbers!)
            fw, fh = W, 608
            fg = cv2.resize(src, (fw, fh), interpolation=cv2.INTER_AREA)
            y_fg = 580
        else:
            # Immersive tall 1080x840 crop of real 2009 video/photo, cropping bottom 115px to remove 16:9 lower-third cleanly!
            cw = 1240
            x0 = (1920 - cw) // 2
            fg = cv2.resize(src[0:965, x0:x0 + cw], (W, 840), interpolation=cv2.INTER_AREA)
            y_fg = 455
            fh = 840

        bg[y_fg:y_fg + fh, :, :] = fg
        # Crisp 3px F1 red/gold cinema framing rules above & below window
        bg[y_fg - 3:y_fg, :, :] = (41, 35, 217)       # BGR F1 Red
        bg[y_fg + fh:y_fg + fh + 3, :, :] = (41, 35, 217)

        # 3) Top Editorial Header (Hook for first 3.2s, then persistent Kicker)
        tbgr, ta = top_hook if rel_t < 3.2 else top_kick
        alpha_blend(bg, tbgr, ta, 0)

        # 4) Bottom Kinetic Word-by-Word Caption (y=1375)
        active_chunk = None
        for ci, ch in enumerate(chunks):
            if ch["start"] <= rel_t <= ch["end"]:
                active_chunk = (ci, ch)
                break
        if active_chunk is not None:
            ci, ch = active_chunk
            w_idx = 0
            for wi, w in enumerate(ch["words"]):
                if rel_t >= w["start"] - 0.03:
                    w_idx = wi
            key = (ci, w_idx)
            if key != cap_cache_key:
                cap_cache_key = key
                cap_cache_val = render_caption_overlay(ch, rel_t)
            alpha_blend(bg, cap_cache_val[0], cap_cache_val[1], 1375)

        # 5) Last 4.5s CTA pill (y=1640)
        if rel_t >= dur - 4.5:
            alpha_blend(bg, cta_ov[0], cta_ov[1], 1640)

        if f_idx in qa_targets:
            qa_frames[f_idx] = bg.copy()

        pipe.stdin.write(bg.tobytes())

    cap.release()
    pipe.stdin.close()
    pipe.wait()

    # Mux exact audio slice from EP01 master (with smooth 0.08s fade-in / 0.25s fade-out)
    af = f"afade=t=in:st=0:d=0.08,afade=t=out:st={max(0.1, dur - 0.25):.2f}:d=0.25"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(tmp_vid),
        "-ss", f"{t0:.2f}", "-t", f"{dur:.2f}", "-i", str(MASTER),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest", str(out_mp4)
    ], check=True, stderr=subprocess.DEVNULL)
    tmp_vid.unlink(missing_ok=True)

    # Save 5-frame QA strip for this Short
    ordered = [qa_frames[k] for k in sorted(qa_frames.keys())]
    tw, th = 270, 480
    strip = Image.new("RGB", (tw * len(ordered), th), (10, 10, 10))
    for i, fr in enumerate(ordered):
        rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
        strip.paste(Image.fromarray(rgb).resize((tw, th), Image.Resampling.LANCZOS), (i * tw, 0))
    qa_path = QA_DIR / f"{slug}_qa.jpg"
    strip.save(qa_path, quality=88)

    mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[SHORT DONE] {out_mp4.name} | dur={dur:.2f}s | {mb:.1f} MB | QA={qa_path.name}", flush=True)


def _worker(args):
    build_short(*args)


def main():
    from concurrent.futures import ProcessPoolExecutor
    data = json.loads(WORDS_JSON.read_text(encoding="utf-8"))
    words = data["words"]
    with ProcessPoolExecutor(max_workers=2) as ex:
        list(ex.map(_worker, [(spec, words) for spec in SHORTS]))


if __name__ == "__main__":
    main()
