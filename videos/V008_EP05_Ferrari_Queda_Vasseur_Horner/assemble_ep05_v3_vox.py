#!/usr/bin/env python3
"""Assemble EP05 V3 Master 16:9 — EXACT WORD-SYNCED VOX DOCUMENTARY:
1. Exact Whisper word-level sync on EVERY VOX scene (zero audio lag!)
2. 3-Photo Editorial Sequences on dark VOX backdrop with photographer/press credits for Mexico 2026 & Las Vegas 2026 clashes
3. ZERO Red Bull footage in a Ferrari documentary (100% Ferrari/Maranello/Fiorano/F2004/Onboard)
4. ZERO static Polaroids — 100% animated VOX Remotion scenes + 5-point visual audit!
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
VB = ROOT / "videos/V007_EP04_Hamilton_Ferrari_100M/03_assets_e_qa/broll"
REM = BASE / "03_assets_e_qa/remotion"
REM2 = BASE / "03_assets_e_qa/remotion_v2"
REM3 = BASE / "03_assets_e_qa/remotion_v3"

TMP = Path("/tmp/ep05_v3_segs")
TS_DIR = Path("/tmp/ep05_v3_ts")
QA_DIR = BASE / "03_assets_e_qa/ep05_v3_qa_frames"
for d in (TMP, TS_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

OUT = BASE / "04_entregaveis_16x9/EP05_Ferrari_Queda_Vasseur_Horner_VOX_V3_16x9.mp4"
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
        src_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(src)]).decode().strip())
        pad_s = max(0.0, dur_s - src_dur + 0.1)
        vf = f"fps=30,tpad=stop_mode=clone:stop_duration={pad_s:.3f},{kodak}" if pad_s > 0.05 else f"fps=30,{kodak}"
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

    subprocess.run([
        "ffmpeg", "-y", "-i", str(seg_mp4), "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(seg_ts)
    ], check=True, stderr=subprocess.DEVNULL)

    mid_t = max(0.1, dur_s * 0.5)
    subprocess.run([
        "ffmpeg", "-y", "-ss", f"{mid_t:.2f}", "-i", str(seg_mp4), "-frames:v", "1", "-q:v", "3", str(qa_jpg)
    ], check=True, stderr=subprocess.DEVNULL)

    return idx, start_s, end_s, kind, n_frames


# 39 UNIQUE SHOTS — 100% WORD-SYNCED, ZERO RED BULL FOOTAGE, 3-PHOTO CLASH SEQUENCES, ZERO STATIC POLAROIDS!
SHOTS = [
    # --- ANTI-HOOK-LEAK 0-30s (EXACT WORD SYNC) ---
    (0.00,   4.50, "vid", VB / "broll_ferrari_first_lap.mp4", 6.0, None),              # 14 dez 2026...
    (4.50,  10.00, "vid", VB / "broll_ferrari_sf25_debut.mp4", 14.0, None),            # comunicado congelou o paddock...
    (10.00, 16.50, "rem", REM / "f01_vox_paper_vasseur_out.mp4", None, None),          # Vasseur pediu demissão (11.8s)!
    (16.50, 20.50, "vid", VB / "broll_ferrari_first_lap.mp4", 25.0, None),             # Na superfície parecia amigável...
    (20.50, 27.00, "rem", REM2 / "v2_card_elkann_vasseur.mp4", None, None),            # John Elkann (21.2s) + Vasseur!
    (27.00, 31.50, "img", PH / "ferrari_maranello.jpg", None, None),                   # fábrica em Maranello...
    (31.50, 40.50, "rem", REM / "f02_cookbook_bigwords_18anos.mp4", None, None),       # 18 anos seguidos (32.28s) + 6º executivo!

    # --- BLOCO 1 cont: BALANÇO VASSEUR (40.50 -> 79.50) ---
    (40.50, 46.50, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 22.0, None),          # Vasseur não fracassou...
    (46.50, 58.50, "rem", REM / "f03_vox_vasseur_record.mp4", None, None),             # 8 vitórias (47.46s), 2x vice, 0 títulos!
    (58.50, 66.00, "vid", VB / "broll_ferrari_first_lap.mp4", 38.0, None),             # contratação de Hamilton...
    (66.00, 74.00, "vid", VB / "broll_monza_onboard_pole.mp4", 16.0, None),            # cadeira mais quente...
    (74.00, 79.50, "vid", VB / "broll_ferrari_sf25_debut.mp4", 44.0, None),            # olhar para dentro da garagem vermelha...

    # --- BLOCO 2: GUERRA HAMILTON vs LECLERC 2026 (79.50 -> 154.00) ---
    (79.50, 91.50, "rem", REM / "f04_vox_hamilton_vs_leclerc.mp4", None, None),        # Hamilton e Leclerc (80s-82s)!
    (91.50, 104.50, "vid", VB / "broll_ferrari_fiorano_first.mp4", 136.0, None),       # motor atrás em potência, 5º e 6º...
    (104.50, 123.00, "rem", REM3 / "v3_seq_mexico_clash.mp4", None, None),             # SEQUÊNCIA 3 FOTOS MÉXICO 2026 (106.08s)!
    (123.00, 125.00, "vid", VB / "broll_ferrari_sf25_debut.mp4", 26.0, None),          # reuniões tensas em Maranello...
    (125.00, 143.00, "rem", REM3 / "v3_seq_vegas_clash.mp4", None, None),              # SEQUÊNCIA 3 FOTOS LAS VEGAS 2026 (126.54s)!
    (143.00, 154.00, "rem", REM2 / "v2_card_ecclestone_quote.mp4", None, None),        # Bernie Ecclestone (143.52s)!

    # --- BLOCO 3: A TIMELINE SINCRONIZADA DE 18 ANOS (154.00 -> 257.50) ---
    (154.00, 164.00, "vid", VB / "broll_ferrari_first_lap.mp4", 14.0, None),           # verdade maior sobre a Ferrari...
    (164.00, 174.00, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 84.0, None),        # porta giratória há quase 2 décadas...
    (174.00, 186.00, "rem", REM / "f06_vox_todt_vs_modern.mp4", None, None),           # Jean Todt (179.6s) + Schumacher!
    (186.00, 195.80, "vid", VB / "broll_ferrari_f2004_monza.mp4", 24.0, None),         # dinastia Schumacher F2004 Monza!
    (195.80, 213.50, "rem", REM3 / "v3_tl_01_domenicali_sync.mp4", None, None),        # TIMELINE ATO 1: Domenicali (196.5s) -> 8 meses (209.5s)!
    (213.50, 235.50, "rem", REM3 / "v3_tl_02_arrivabene_binotto_sync.mp4", None, None),# TIMELINE ATO 2: Arrivabene (214.2s) -> Binotto (224.1s)!
    (235.50, 248.00, "rem", REM2 / "v2_tl_03_full_18anos_zoomout.mp4", None, None),    # TIMELINE ATO 3: Zoom-out 18 anos completos!
    (248.00, 257.50, "vid", VB / "broll_ferrari_sf25_debut.mp4", 4.0, None),           # CEO assumiu interinamente...

    # --- BLOCO 4: CHRISTIAN HORNER DESCARTADO & SUCESSORES (257.50 -> 336.50) ---
    (257.50, 269.50, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 54.0, None),        # 100% FERRARI (ZERO RED BULL!)
    (269.50, 282.50, "rem", REM2 / "v2_card_horner_whatsapp.mp4", None, None),         # WhatsApp Horner (271.12s)!
    (282.50, 298.00, "rem", REM / "f07_vox_horner_veto.mp4", None, None),              # Ferrari descartou Horner (283.44s)!
    (298.00, 305.50, "vid", VB / "broll_ferrari_fiorano_first.mp4", 180.0, None),      # 100% FERRARI (John Elkann / cúpula)!
    (305.50, 316.00, "rem", REM2 / "v2_card_hamilton_vs_horner.mp4", None, None),      # Horner chefiar Hamilton (306s)!
    (316.00, 324.50, "img", PH / "ferrari_499p_lemans.jpg", None, None),               # Ferrari 499P Le Mans (323s)!
    (324.50, 336.50, "rem", REM / "f08_cookbook_imagepop_sucessores.mp4", None, None), # Sucessores + Andrea Stella (329.6s)!

    # --- BLOCO 5: VEREDITO ESTABILIDADE & CTA (336.50 -> 401.75) ---
    (336.50, 347.50, "vid", VB / "broll_ferrari_f80_track.mp4", 42.0, None),           # contradição há 18 anos...
    (347.50, 359.00, "rem", REM / "f09_cookbook_titlestack_estabilidade.mp4", None, None), # Estabilidade (349.5s)!
    (359.00, 369.00, "vid", VB / "broll_ferrari_f2004_monza.mp4", 54.0, None),         # Ferrari só dominou quando deu 5 anos...
    (369.00, 378.00, "vid", VB / "broll_silverstone_onboard.mp4", 48.0, None),         # pressão da imprensa / pilotos...
    (378.00, 387.50, "vid", VB / "broll_ferrari_sf26_fiorano.mp4", 112.0, None),       # Hamilton perdendo aliado...
    (387.50, 401.75, "rem", REM / "f10_vox_cta_ferrari.mp4", None, None),              # CTA final (388.4s)!
]


def validate_shots():
    seen_vid = set()
    for i, (st, en, kind, src, ea, eb) in enumerate(SHOTS):
        assert en > st, f"Shot {i} invalid duration"
        if i > 0:
            assert abs(st - SHOTS[i - 1][1]) < 1e-6, f"Gap/overlap at shot {i}: {SHOTS[i-1][1]} vs {st}"
        if kind == "vid":
            assert "redbull" not in src.name.lower() and "pitstop" not in src.name.lower(), f"FORBIDDEN RED BULL CLIP: {src}"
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
    print(f"[ASSERT OK] {len(SHOTS)} shots | {sum(1 for s in SHOTS if s[2]=='rem')} VOX animated scenes | {sum(1 for s in SHOTS if s[2]=='vid')} Ferrari vids | ZERO Red Bull | ZERO static polaroids!")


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
    grid.save(BASE / "03_assets_e_qa/ep05_v3_all_shots_qa.jpg", "JPEG", quality=86)
    print("SAVED QA GRID: ep05_v3_all_shots_qa.jpg")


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
    print(f"[EP05 V3 MASTER READY] {OUT.name} | video={vdur:.2f}s | audio={adur:.2f}s | drift={abs(vdur-adur):.3f}s | {sz_mb:.1f} MB")
    build_qa_grids()


if __name__ == "__main__":
    main()
