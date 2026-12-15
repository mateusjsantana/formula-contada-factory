#!/usr/bin/env python3
"""Assemble EP05 Master 16:9 — VOX Documentary + Naomi Cookbook + Gemini 3.8 + HEAVY 1080p RACING B-ROLL!

Mandatory Gates:
- ZERO lower captions / lower-third tarjas on 16:9
- Anti-Hook-Leak 0-30s: 8 rapid cuts (3-4.5s)
- Real verified portrait for ALL 12 named personalities at exact Whisper timestamps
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
BASE = ROOT / "videos/V008_EP05_Ferrari_Queda_Vasseur_Horner"
PH = BASE / "03_assets_e_qa/photos"
PEO = BASE / "03_assets_e_qa/people"
VB = ROOT / "videos/V007_EP04_Hamilton_Ferrari_100M/03_assets_e_qa/broll"
REM = BASE / "03_assets_e_qa/remotion"
PAPER_BG = ROOT / "templates/remotion/public/vox_assets/vox_dark_dollar_paper.jpg"

TMP = Path("/tmp/ep05_vox_segs")
TS_DIR = Path("/tmp/ep05_vox_ts")
QA_DIR = BASE / "03_assets_e_qa/ep05_qa_frames"
for d in (TMP, TS_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

OUT = BASE / "04_entregaveis_16x9/EP05_Ferrari_Queda_Vasseur_Horner_VOX_16x9.mp4"
AUDIO = BASE / "02_roteiro_e_audio/ep05_master_mix.wav"

W, H, FPS = 1920, 1080, 30

BROLL_SAFE_CAP = {
    "broll_ferrari_first_lap.mp4": 55.0,
    "broll_ferrari_sf25_debut.mp4": 60.0,
    "broll_ferrari_fiorano_first.mp4": 228.0,
    "broll_ferrari_sf26_fiorano.mp4": 138.0,
    "broll_monza_onboard_pole.mp4": 82.0,
    "broll_silverstone_onboard.mp4": 84.0,
    "broll_ferrari_f2004_monza.mp4": 138.0,
    "broll_ferrari_f80_track.mp4": 98.0,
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

    subprocess.run([
        "ffmpeg", "-y", "-i", str(seg_mp4), "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(seg_ts)
    ], check=True, stderr=subprocess.DEVNULL)

    mid_t = max(0.1, dur_s * 0.5)
    subprocess.run([
        "ffmpeg", "-y", "-ss", f"{mid_t:.2f}", "-i", str(seg_mp4), "-frames:v", "1", "-q:v", "3", str(qa_jpg)
    ], check=True, stderr=subprocess.DEVNULL)

    return idx, start_s, end_s, kind, n_frames


# 44 UNIQUE SHOTS — Exact Whisper timestamps (0.00s -> 401.75s)
SHOTS = [
    # --- ANTI-HOOK-LEAK 0-30s: 8 RAPID CUTS (3-4.5s) ---
    (0.00,   4.00, "vid", VB / "broll_ferrari_first_lap.mp4", 6.0, None),
    (4.00,   8.00, "vid", VB / "broll_ferrari_sf25_debut.mp4", 14.0, None),
    (8.00,  12.30, "rem", REM / "f01_vox_paper_vasseur_out.mp4", None, None),
    (12.30, 18.00, "vid", VB / "broll_ferrari_first_lap.mp4", 25.0, None),
    (18.00, 24.00, "polaroid", [(PEO / "john_elkann.jpg", "JOHN ELKANN • FERRARI"), (PEO / "frederic_vasseur.jpg", "FRÉDÉRIC VASSEUR")], None, None),
    (24.00, 28.00, "img", PH / "ferrari_maranello.jpg", None, None),
    (28.00, 34.16, "rem", REM / "f02_cookbook_bigwords_18anos.mp4", None, None),

    # --- BLOCO 1 cont: BALANÇO VASSEUR (34.16 -> 75.16) ---
    (34.16, 40.70, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 22.0, None),
    (40.70, 51.02, "rem", REM / "f03_vox_vasseur_record.mp4", None, None),
    (51.02, 58.54, "vid", VB / "broll_ferrari_fiorano_first.mp4", 132.0, None),
    (58.54, 66.00, "vid", VB / "broll_ferrari_first_lap.mp4", 38.0, None),
    (66.00, 75.16, "vid", VB / "broll_monza_onboard_pole.mp4", 16.0, None),

    # --- BLOCO 2: GUERRA HAMILTON vs LECLERC 2026 (75.16 -> 153.76) ---
    (75.16, 86.00, "rem", REM / "f04_vox_hamilton_vs_leclerc.mp4", None, None),
    (86.00, 95.00, "vid", VB / "broll_silverstone_onboard.mp4", 20.0, None),
    (95.00, 104.04, "vid", VB / "broll_ferrari_sf25_debut.mp4", 42.0, None),
    (104.04, 114.00, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 52.0, None),
    (114.00, 122.56, "vid", VB / "broll_ferrari_fiorano_first.mp4", 168.0, None),
    (122.56, 131.40, "img", PH / "las_vegas_strip.jpg", None, None),
    (131.40, 143.36, "polaroid", [(PEO / "frederic_vasseur.jpg", "VASSEUR • 'INACEITÁVEL'")], None, None),
    (143.36, 153.76, "polaroid", [(PEO / "bernie_ecclestone.jpg", "BERNIE ECCLESTONE")], None, None),

    # --- BLOCO 3: A PORTA GIRATÓRIA DE 18 ANOS (153.76 -> 253.72) ---
    (153.76, 163.00, "vid", VB / "broll_ferrari_first_lap.mp4", 14.0, None),
    (163.00, 172.34, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 84.0, None),
    (172.34, 185.08, "rem", REM / "f06_vox_todt_vs_modern.mp4", None, None),
    (185.08, 196.02, "vid", VB / "broll_ferrari_f2004_monza.mp4", 24.0, None),
    (196.02, 207.66, "polaroid", [(PEO / "stefano_domenicali.jpg", "STEFANO DOMENICALI • 2008–2014")], None, None),
    (207.66, 212.66, "vid", VB / "broll_ferrari_fiorano_first.mp4", 195.0, None),
    (212.66, 224.12, "polaroid", [(PEO / "maurizio_arrivabene.jpg", "MAURIZIO ARRIVABENE • 2014–2019")], None, None),
    (224.12, 235.22, "polaroid", [(PEO / "mattia_binotto.jpg", "MATTIA BINOTTO • 2019–2022")], None, None),
    (235.22, 247.84, "rem", REM / "f05_cookbook_gridmat_6chefes.mp4", None, None),
    (247.84, 253.72, "vid", VB / "broll_ferrari_sf25_debut.mp4", 4.0, None),

    # --- BLOCO 4: CHRISTIAN HORNER DESCARTADO & SUCESSORES (253.72 -> 336.58) ---
    (253.72, 269.10, "polaroid", [(PEO / "christian_horner.jpg", "CHRISTIAN HORNER")], None, None),
    (269.10, 279.58, "vid", VB / "broll_monza_onboard_pole.mp4", 40.0, None),
    (279.58, 295.44, "rem", REM / "f07_vox_horner_veto.mp4", None, None),
    (295.44, 306.02, "polaroid", [(PEO / "john_elkann.jpg", "JOHN ELKANN • PRESIDENTE FERRARI")], None, None),
    (306.02, 315.78, "polaroid", [(PEO / "lewis_hamilton.jpg", "LEWIS HAMILTON"), (PEO / "christian_horner.jpg", "CHRISTIAN HORNER")], None, None),
    (315.78, 324.00, "img", PH / "ferrari_499p_lemans.jpg", None, None),
    (324.00, 336.58, "rem", REM / "f08_cookbook_imagepop_sucessores.mp4", None, None),

    # --- BLOCO 5: VEREDITO ESTABILIDADE & CTA (336.58 -> 401.75) ---
    (336.58, 347.04, "vid", VB / "broll_ferrari_f80_track.mp4", 42.0, None),
    (347.04, 358.32, "rem", REM / "f09_cookbook_titlestack_estabilidade.mp4", None, None),
    (358.32, 368.74, "vid", VB / "broll_ferrari_f2004_monza.mp4", 54.0, None),
    (368.74, 377.60, "vid", VB / "broll_silverstone_onboard.mp4", 48.0, None),
    (377.60, 386.50, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 112.0, None),
    (386.50, 401.75, "rem", REM / "f10_vox_cta_ferrari.mp4", None, None),
]


def validate_shots():
    seen_vid = set()
    for i, (st, en, kind, src, ea, eb) in enumerate(SHOTS):
        assert en > st, f"Shot {i} invalid duration"
        if i > 0:
            assert abs(st - SHOTS[i - 1][1]) < 1e-6, f"Gap/overlap at shot {i}: {SHOTS[i-1][1]} vs {st}"
        if kind == "vid":
            ss = float(ea)
            dur = en - st
            cap = BROLL_SAFE_CAP[src.name]
            assert ss >= 4.0, f"Shot {i} ss < 4.0"
            assert ss + dur <= cap, f"Shot {i} exceeds safe cap: {src.name} {ss}+{dur:.1f} > {cap}"
            key = (src.name, round(ss, 1))
            assert key not in seen_vid, f"Duplicate B-roll: {key}"
            seen_vid.add(key)
        elif kind in ("rem", "img"):
            assert src.exists(), f"Missing asset: {src}"
        elif kind == "polaroid":
            for p, _ in src:
                assert p.exists(), f"Missing portrait: {p}"
    print(f"[ASSERT OK] {len(SHOTS)} shots | {sum(1 for s in SHOTS if s[2]=='vid')} racing vid clips | ZERO repeats | ZERO outro risk!")


def build_qa_grids():
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)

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
    grid.save(BASE / "03_assets_e_qa/ep05_all_shots_qa.jpg", "JPEG", quality=86)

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
    vgrid.save(BASE / "03_assets_e_qa/ep05_all_vids_5pt_audit.jpg", "JPEG", quality=85)
    print("SAVED QA GRIDS: ep05_all_shots_qa.jpg & ep05_all_vids_5pt_audit.jpg")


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
    print(f"[EP05 MASTER READY] {OUT.name} | video={vdur:.2f}s | audio={adur:.2f}s | drift={abs(vdur-adur):.3f}s | {sz_mb:.1f} MB")
    build_qa_grids()


if __name__ == "__main__":
    main()
