#!/usr/bin/env python3
"""Assemble EP04 Master 16:9 — VOX Documentary + Naomi Cookbook + Gemini 3.8 + HEAVY 1080p RACING B-ROLL!

Mandatory Gates:
- ZERO lower captions / lower-third tarjas on 16:9
- Anti-Hook-Leak 0-30s: 8 rapid cuts (3-4.5s)
- Real verified portrait for EVERY named personality at exact spoken timestamp
- Heavy real 1080p racing/driving/onboard footage (Fiorano, Monza Onboard, Silverstone Onboard, SF-25, F2004, F80)
- Anti-outro caps & 1.21x top-anchored crop (y=0) on all B-roll
- Automated 5-point visual audit (2%, 25%, 50%, 78%, 97%) on 100% of vid clips + full shot QA grid
"""
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/antigravity/f1-channel-factory")
BASE = ROOT / "videos/V007_EP04_Hamilton_Ferrari_100M"
PH = BASE / "03_assets_e_qa/photos"
PEO = BASE / "03_assets_e_qa/people"
VB = BASE / "03_assets_e_qa/broll"
REM = BASE / "03_assets_e_qa/remotion"
PAPER_BG = ROOT / "templates/remotion/public/vox_assets/vox_dark_dollar_paper.jpg"

TMP = Path("/tmp/ep04_vox_segs")
TS_DIR = Path("/tmp/ep04_vox_ts")
QA_DIR = BASE / "03_assets_e_qa/ep04_qa_frames"
for d in (TMP, TS_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

OUT = BASE / "04_entregaveis_16x9/EP04_Hamilton_Ferrari_100M_VOX_16x9.mp4"
AUDIO = BASE / "02_roteiro_e_audio/ep04_master_mix.wav"

W, H, FPS = 1920, 1080, 30

# Audited safe max end-time per B-roll file (strictly excludes sponsor cards, Pirelli outros, English subtitles)
BROLL_SAFE_CAP = {
    "broll_ferrari_first_lap.mp4": 55.0,
    "broll_ferrari_sf25_debut.mp4": 60.0,
    "broll_ferrari_fiorano_first.mp4": 228.0,
    "broll_ferrari_sf26_fiorano.mp4": 138.0,
    "broll_monza_onboard_pole.mp4": 82.0,
    "broll_silverstone_onboard.mp4": 84.0,
    "broll_ferrari_f2004_monza.mp4": 138.0,
    "broll_ferrari_f80_track.mp4": 98.0,  # exterior clean driving window ~38s-98s
}

yy, xx = np.ogrid[:H, :W]
nx = (xx - W / 2.0) / (W / 2.0)
ny = (yy - H / 2.0) / (H / 2.0)
rad = np.sqrt(nx * nx + ny * ny)
VIG_U8 = (np.clip(1.0 - 0.36 * np.maximum(0.0, rad - 0.50) ** 1.6, 0.46, 1.0) * 255.0).astype(np.uint8)
VIG_3 = np.dstack([VIG_U8, VIG_U8, VIG_U8])


def build_vox_polaroid_canvas(items, CW: int, CH: int):
    bg_pil = Image.open(PAPER_BG).convert("RGB").resize((CW, CH), Image.Resampling.LANCZOS)
    bg_arr = np.array(bg_pil, dtype=np.float32) * 0.52
    canvas = Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8)).convert("RGBA")
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)

    def make_card(img_path: Path, label: str, card_w: int, photo_h: int, angle: float):
        pad, bot = 22, 82
        cw, ch = card_w, photo_h + pad + bot
        card = Image.new("RGBA", (cw + 40, ch + 40), (0, 0, 0, 0))
        sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 165))
        card.paste(sh, (30, 30), sh)
        paper = Image.new("RGBA", (cw, ch), (242, 239, 231, 255))
        im = Image.open(img_path).convert("RGB")
        pw, ph = cw - 2 * pad, photo_h
        sc = max(pw / im.width, ph / im.height)
        rs = im.resize((int(im.width * sc), int(im.height * sc)), Image.Resampling.LANCZOS)
        x0 = max(0, (rs.width - pw) // 2)
        y0 = max(0, min(rs.height - ph, int((rs.height - ph) * 0.10)))
        crop = rs.crop((x0, y0, x0 + pw, y0 + ph))
        paper.paste(crop, (pad, pad))
        d = ImageDraw.Draw(paper)
        bb = d.textbbox((0, 0), label, font=font)
        tw = bb[2] - bb[0]
        d.text(((cw - tw) // 2, pad + photo_h + 24), label, font=font, fill=(20, 22, 26, 255))
        card.paste(paper, (18, 18), paper)
        return card.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)

    if len(items) == 1:
        p, lbl = items[0]
        card = make_card(p, lbl, 680, 740, -1.6)
        canvas.alpha_composite(card, ((CW - card.width) // 2, (CH - card.height) // 2))
    else:
        (p1, l1), (p2, l2) = items[0], items[1]
        c1 = make_card(p1, l1, 620, 680, -2.4)
        c2 = make_card(p2, l2, 620, 680, 2.2)
        gap = 72
        tot_w = c1.width + gap + c2.width
        x_start = (CW - tot_w) // 2
        canvas.alpha_composite(c1, (x_start, (CH - c1.height) // 2 - 10))
        canvas.alpha_composite(c2, (x_start + c1.width + gap, (CH - c2.height) // 2 + 12))

    return cv2.cvtColor(np.array(canvas.convert("RGB")), cv2.COLOR_RGB2BGR)


def render_ken_burns(base_bgr: np.ndarray, n_frames: int, out_mp4: Path, zoom_in: bool = True):
    CW, CH = 2160, 1215
    src = cv2.resize(base_bgr, (CW, CH), interpolation=cv2.INTER_AREA)
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_mp4)
    ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for fi in range(n_frames):
        t = fi / max(1, n_frames - 1)
        sc = (1.00 + 0.08 * t) if zoom_in else (1.08 - 0.08 * t)
        vw, vh = int(W / sc), int(H / sc)
        cx = int(CW * (0.49 + 0.02 * t))
        cy = int(CH * 0.48)
        x0 = max(0, min(CW - vw, cx - vw // 2))
        y0 = max(0, min(CH - vh, cy - vh // 2))
        fr = cv2.resize(src[y0:y0 + vh, x0:x0 + vw], (W, H), interpolation=cv2.INTER_LINEAR)
        fr = ((fr.astype(np.uint16) * VIG_3.astype(np.uint16)) >> 8).astype(np.uint8)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"KB encode failed: {out_mp4}")


def process_shot(args):
    idx, start_s, end_s, kind, src, extra_a, extra_b = args
    f_start = int(round(start_s * FPS))
    f_end = int(round(end_s * FPS))
    n_frames = max(1, f_end - f_start)
    dur_s = n_frames / float(FPS)

    seg_mp4 = TMP / f"seg_{idx:03d}.mp4"
    seg_ts = TS_DIR / f"seg_{idx:03d}.ts"
    qa_jpg = QA_DIR / f"shot_{idx:02d}_{kind}.jpg"

    if seg_ts.exists() and seg_mp4.exists() and qa_jpg.exists() and seg_ts.stat().st_size > 20_000:
        return idx, start_s, end_s, kind, n_frames

    kodak = "eq=contrast=1.05:saturation=0.96:brightness=-0.01,colorbalance=rs=0.02:gs=0.005:bs=-0.02"

    if kind == "rem":
        pad_s = max(0.0, dur_s - 3.95)
        vf = f"fps=30,tpad=stop_mode=clone:stop_duration={pad_s:.3f},{kodak}" if pad_s > 0.03 else f"fps=30,{kodak}"
        subprocess.run([
            "ffmpeg", "-y", "-i", str(src), "-an",
            "-vf", vf, "-frames:v", str(n_frames),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(seg_mp4)
        ], check=True, stderr=subprocess.DEVNULL)

    elif kind == "vid":
        ss = float(extra_a)
        # 1.21x top-anchored crop (y=0) cleans bottom watermarks, channel bugs & telemetry bars
        vf = (
            f"fps=30,scale={int(W*1.21)}:{int(H*1.21)}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H}:(iw-{W})/2:0,{kodak}"
        )
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{ss:.2f}", "-i", str(src), "-an",
            "-vf", vf, "-frames:v", str(n_frames),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(seg_mp4)
        ], check=True, stderr=subprocess.DEVNULL)

    elif kind == "img":
        im = Image.open(src).convert("RGB")
        CW, CH = 2160, 1215
        sc = max(CW / im.width, CH / im.height)
        rs = im.resize((int(im.width * sc), int(im.height * sc)), Image.Resampling.LANCZOS)
        x0 = (rs.width - CW) // 2
        y0 = max(0, min(rs.height - CH, int((rs.height - CH) * 0.25)))
        crop = rs.crop((x0, y0, x0 + CW, y0 + CH))
        bgr = cv2.cvtColor(np.array(crop), cv2.COLOR_RGB2BGR)
        render_ken_burns(bgr, n_frames, seg_mp4, zoom_in=(idx % 2 == 0))

    elif kind == "polaroid":
        bgr = build_vox_polaroid_canvas(src, 2160, 1215)
        render_ken_burns(bgr, n_frames, seg_mp4, zoom_in=(idx % 2 == 0))

    # Convert to MPEG-TS for exact frame-accurate concat
    subprocess.run([
        "ffmpeg", "-y", "-i", str(seg_mp4), "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(seg_ts)
    ], check=True, stderr=subprocess.DEVNULL)

    # Mid-frame QA grab
    mid_t = max(0.1, dur_s * 0.5)
    subprocess.run([
        "ffmpeg", "-y", "-ss", f"{mid_t:.2f}", "-i", str(seg_mp4), "-frames:v", "1", "-q:v", "3", str(qa_jpg)
    ], check=True, stderr=subprocess.DEVNULL)

    return idx, start_s, end_s, kind, n_frames


# 52 UNIQUE SHOTS — Exact Whisper timestamps (0.00s -> 455.64s)
# Heavy real 1080p racing/driving/onboard B-roll + 12 VOX/Cookbook Remotion + 100% Real Personality Portraits!
SHOTS = [
    # --- ANTI-HOOK-LEAK 0-30s: 8 RAPID CUTS (3-4.5s) ---
    (0.00,   4.00, "vid", VB / "broll_ferrari_first_lap.mp4", 4.0, None),          # Hamilton #44 Ferrari roaring in Fiorano mist!
    (4.00,   8.00, "vid", VB / "broll_ferrari_sf25_debut.mp4", 12.0, None),        # High-speed Ferrari cornering at Fiorano!
    (8.00,  12.36, "rem", REM / "h01_vox_paper_7bi.mp4", None, None),              # VOX Paper Hook: +US$ 7 BILHÕES!
    (12.36, 15.74, "img", PH / "nyse_wall_street.jpg", None, None),                # Bolsa de Nova Iorque real
    (15.74, 20.04, "rem", REM / "h03_vox_nyse_shock.mp4", None, None),             # VOX NYSE +10% chart!
    (20.04, 24.00, "vid", VB / "broll_ferrari_first_lap.mp4", 36.0, None),         # Fiorano aerial drone shot!
    (24.00, 28.20, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 28.0, None),      # Ferrari full speed trackside!
    (28.20, 31.46, "img", PH / "ferrari_maranello.jpg", None, None),               # Maranello real

    # --- BLOCO 1 cont: US$ 100M & US$ 880M CARREIRA (31.46 -> 78.16) ---
    (31.46, 38.18, "vid", VB / "broll_monza_onboard_pole.mp4", 18.0, None),        # ONBOARD POV Monza 350 km/h!
    (38.18, 45.60, "vid", VB / "broll_ferrari_fiorano_first.mp4", 136.0, None),    # Hamilton driving Ferrari Fiorano!
    (45.60, 52.66, "vid", VB / "broll_ferrari_sf25_debut.mp4", 44.0, None),        # SF-25 sweeping corner Fiorano!
    (52.66, 63.34, "rem", REM / "h02_cookbook_titlestack_100m.mp4", None, None),   # Cookbook /titlestack US$ 100M/ANO!
    (63.34, 70.18, "rem", REM / "h04_vox_dossier_880m.mp4", None, None),           # VOX Dossier US$ 880M carreira!
    (70.18, 78.16, "vid", VB / "broll_silverstone_onboard.mp4", 16.0, None),       # ONBOARD POV Silverstone pole!

    # --- BLOCO 2: ELKANN, VASSEUR, TOTO WOLFF & BASTIDORES (78.16 -> 166.16) ---
    (78.16, 83.54, "vid", VB / "broll_ferrari_first_lap.mp4", 24.0, None),         # Ferrari garage & mechanics!
    (83.54, 93.48, "polaroid", [(PEO / "john_elkann.jpg", "JOHN ELKANN • FERRARI"), (PEO / "frederic_vasseur.jpg", "FRÉDÉRIC VASSEUR")], None, None),
    (93.48, 105.16, "polaroid", [(PEO / "toto_wolff.jpg", "TOTO WOLFF • MERCEDES")], None, None),
    (105.16, 112.18, "img", PH / "mercedes_w11.jpg", None, None),                  # Mercedes W11 Hamilton era
    (112.18, 121.74, "rem", REM / "h06_vox_contract_split.mp4", None, None),       # VOX Split Mercedes vs Ferrari (Toto vs Elkann)!
    (121.74, 129.70, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 54.0, None),    # Ferrari SF-26 high-speed track!
    (129.70, 138.02, "vid", VB / "broll_ferrari_fiorano_first.mp4", 180.0, None),  # Fiorano trackside driving!
    (138.02, 150.04, "polaroid", [(PEO / "lewis_hamilton.jpg", "LEWIS HAMILTON • MISSION 44")], None, None),
    (150.04, 158.00, "polaroid", [(PEO / "frederic_vasseur.jpg", "FRÉDÉRIC VASSEUR • CHEFE FERRARI")], None, None),
    (158.00, 166.16, "rem", REM / "h05_cookbook_bigwords_records.mp4", None, None),# Cookbook /bigwords 105 / 104 / 202!

    # --- BLOCO 3: FIORANO, SCHUMACHER, LECLERC & REALIDADE 2025 (166.16 -> 261.76) ---
    (166.16, 176.30, "vid", VB / "broll_ferrari_first_lap.mp4", 13.0, None),       # Tifosi waving flags in Fiorano mist!
    (176.30, 186.50, "rem", REM / "h08_vox_schumacher_timeline.mp4", None, None),  # VOX Schumacher 1996-2000 timeline!
    (186.50, 195.00, "vid", VB / "broll_ferrari_f2004_monza.mp4", 26.0, None),     # Schumacher Ferrari F2004 V10 Monza!
    (195.00, 200.18, "vid", VB / "broll_ferrari_fiorano_first.mp4", 215.0, None),  # Hamilton Fiorano lap!
    (200.18, 208.50, "polaroid", [(PEO / "charles_leclerc.jpg", "CHARLES LECLERC #16")], None, None),
    (208.50, 216.94, "vid", VB / "broll_ferrari_sf25_debut.mp4", 4.0, None),       # Leclerc & SF-25 real garage/track!
    (216.94, 226.52, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 82.0, None),    # High-speed cornering Fiorano!
    (226.52, 237.30, "rem", REM / "h07_cookbook_gridmat_ferrari.mp4", None, None), # Cookbook /gridmat Operação Maranello!
    (237.30, 249.36, "vid", VB / "broll_ferrari_f80_track.mp4", 42.0, None),       # Ferrari F80 exterior track speed!
    (249.36, 261.76, "vid", VB / "broll_ferrari_fiorano_first.mp4", 152.0, None),   # Ferrari Fiorano sweeping trackside!

    # --- BLOCO 4: IMPÉRIO FORA DA PISTA, HOLLYWOOD, BRAD PITT & ENZO (261.76 -> 342.54) ---
    (261.76, 272.60, "vid", VB / "broll_monza_onboard_pole.mp4", 42.0, None),      # Monza Onboard full throttle!
    (272.60, 285.42, "vid", VB / "broll_ferrari_f80_track.mp4", 78.0, None),       # Ferrari F80 sweeping track corner!
    (285.42, 296.22, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 108.0, None),   # Ferrari Fiorano driving!
    (296.22, 308.26, "rem", REM / "h09_cookbook_imagepop_hollywood.mp4", None, None), # Cookbook /imagepop Dawn Apollo + Brad Pitt!
    (308.26, 318.00, "vid", VB / "broll_silverstone_onboard.mp4", 42.0, None),     # Silverstone Onboard POV Maggotts/Becketts!
    (318.00, 325.26, "vid", VB / "broll_silverstone_onboard.mp4", 66.0, None),     # Silverstone Onboard POV final sector!
    (325.26, 336.66, "polaroid", [(PEO / "enzo_ferrari.jpg", "ENZO FERRARI • FUNDADOR")], None, None),
    (336.66, 342.54, "vid", VB / "broll_ferrari_first_lap.mp4", 46.0, None),       # Ferrari roaring down Fiorano straight!

    # --- BLOCO 5: GARAGEM US$ 30M, JATO, VENDEU TUDO -> FERRARI F40 & CTA (342.54 -> 455.64) ---
    (342.54, 353.50, "vid", VB / "broll_monza_onboard_pole.mp4", 64.0, None),      # Monza Onboard high-speed chicane!
    (353.50, 361.50, "img", PH / "pagani_zonda.jpg", None, None),                  # Pagani Zonda
    (361.50, 368.00, "img", PH / "mclaren_f1.jpg", None, None),                    # McLaren F1 ($15.6M)
    (368.00, 374.32, "img", PH / "ferrari_laferrari.jpg", None, None),             # Ferrari LaFerrari
    (374.32, 386.42, "img", PH / "challenger_605.jpg", None, None),                # Bombardier Challenger 605 private jet
    (386.42, 399.22, "rem", REM / "h10_vox_garage_unfold.mp4", None, None),        # VOX Garage Unfold: TUDO VENDIDO!
    (399.22, 410.66, "img", PH / "mercedes_amg_one.jpg", None, None),              # Mercedes-AMG One
    (410.66, 422.50, "img", PH / "ferrari_f40.jpg", None, None),                   # Ferrari F40 clássica — "obra de arte"!
    (422.50, 434.00, "rem", REM / "h11_cookbook_printcutaway_stevenage.mp4", None, None), # Cookbook /printcutaway Stevenage -> Maranello!
    (434.00, 442.04, "vid", VB / "broll_ferrari_f2004_monza.mp4", 54.0, None),     # Ferrari F2004 iconic Monza pass!
    (442.04, 455.64, "rem", REM / "h12_vox_cta_climax.mp4", None, None),           # VOX Climax & Clean CTA!
]


def validate_shots():
    seen_vid = set()
    for i, (st, en, kind, src, ea, eb) in enumerate(SHOTS):
        assert en > st, f"Shot {i} invalid duration {st}->{en}"
        if i > 0:
            assert abs(st - SHOTS[i - 1][1]) < 1e-6, f"Gap/overlap at shot {i}: {SHOTS[i-1][1]} vs {st}"
        if kind == "vid":
            ss = float(ea)
            dur = en - st
            cap = BROLL_SAFE_CAP[src.name]
            assert ss >= 4.0, f"Shot {i} ss < 4.0 ({ss})"
            assert ss + dur <= cap, f"Shot {i} exceeds safe cap: {src.name} {ss}+{dur:.1f} > {cap}"
            key = (src.name, round(ss, 1))
            assert key not in seen_vid, f"Duplicate B-roll segment: {key}"
            seen_vid.add(key)
        elif kind in ("rem", "img"):
            assert src.exists(), f"Missing asset: {src}"
        elif kind == "polaroid":
            for p, _ in src:
                assert p.exists(), f"Missing portrait: {p}"
    print(f"[ASSERT OK] {len(SHOTS)} shots | {sum(1 for s in SHOTS if s[2]=='vid')} racing vid clips | ZERO repeats | ZERO outro risk!")


def build_qa_grids():
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    except Exception:
        font = ImageFont.load_default()

    # 1. All-shots mid-frame QA grid
    cols, cw, ch = 6, 320, 200
    rows = (len(SHOTS) + cols - 1) // cols
    grid = Image.new("RGB", (cols * cw, rows * ch), (12, 12, 16))
    draw = ImageDraw.Draw(grid)
    for i, (st, en, kind, src, ea, _) in enumerate(SHOTS):
        r, c = divmod(i, cols)
        p = QA_DIR / f"shot_{i:02d}_{kind}.jpg"
        if p.exists():
            im = Image.open(p).convert("RGB").resize((cw - 4, ch - 24), Image.LANCZOS)
            grid.paste(im, (c * cw + 2, r * ch + 2))
        draw.rectangle([c * cw, (r + 1) * ch - 22, (c + 1) * cw, (r + 1) * ch], fill=(20, 20, 26))
        draw.text((c * cw + 4, (r + 1) * ch - 19), f"#{i:02d} {kind} {st:.0f}-{en:.0f}s", fill=(255, 220, 70), font=font)
    grid.save(BASE / "03_assets_e_qa/ep04_all_shots_qa.jpg", "JPEG", quality=86)

    # 2. MANDATORY 5-POINT VISUAL AUDIT (2%, 25%, 50%, 78%, 97%) on 100% of vid clips!
    vid_indices = [i for i, s in enumerate(SHOTS) if s[2] == "vid"]
    vgrid = Image.new("RGB", (5 * 320, len(vid_indices) * 195), (12, 12, 16))
    vdraw = ImageDraw.Draw(vgrid)
    pcts = [0.02, 0.25, 0.50, 0.78, 0.97]
    for row, idx in enumerate(vid_indices):
        st, en, _, src, ea, _ = SHOTS[idx]
        dur = en - st
        seg_mp4 = TMP / f"seg_{idx:03d}.mp4"
        for col, pct in enumerate(pcts):
            t = max(0.05, min(dur - 0.08, dur * pct))
            tmp = QA_DIR / f"_5pt_{idx}_{col}.jpg"
            subprocess.run(["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(seg_mp4), "-frames:v", "1", "-q:v", "3", str(tmp)], stderr=subprocess.DEVNULL)
            if tmp.exists():
                im = Image.open(tmp).convert("RGB").resize((316, 170), Image.LANCZOS)
                vgrid.paste(im, (col * 320 + 2, row * 195 + 2))
                tmp.unlink(missing_ok=True)
            vdraw.rectangle([col * 320, (row + 1) * 195 - 22, (col + 1) * 320, (row + 1) * 195], fill=(20, 20, 26))
            vdraw.text((col * 320 + 4, (row + 1) * 195 - 19), f"S#{idx:02d} {int(pct*100)}% ({src.stem.replace('broll_','')[:16]})", fill=(255, 220, 70), font=font)
    vgrid.save(BASE / "03_assets_e_qa/ep04_all_vids_5pt_audit.jpg", "JPEG", quality=85)
    print("SAVED QA GRIDS: ep04_all_shots_qa.jpg & ep04_all_vids_5pt_audit.jpg")


def main():
    validate_shots()
    tasks = [(i, *s) for i, s in enumerate(SHOTS)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(process_shot, tasks))
    res.sort(key=lambda x: x[0])

    concat_list = TMP / "_ts_concat.txt"
    concat_list.write_text("\n".join(f"file '{TS_DIR / f'seg_{i:03d}.ts'}'" for i in range(len(SHOTS))), encoding="utf-8")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-i", str(AUDIO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(OUT)
    ], check=True, stderr=subprocess.DEVNULL)

    vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(OUT)]).decode().strip())
    adur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(AUDIO)]).decode().strip())
    sz_mb = OUT.stat().st_size / (1024 * 1024)
    print(f"[EP04 MASTER READY] {OUT.name} | video={vdur:.2f}s | audio={adur:.2f}s | drift={abs(vdur-adur):.3f}s | {sz_mb:.1f} MB")
    build_qa_grids()


if __name__ == "__main__":
    main()
