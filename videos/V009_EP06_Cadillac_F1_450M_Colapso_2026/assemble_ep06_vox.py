#!/usr/bin/env python3
"""Assemble EP06 Master 16:9 (ZERO subtitles, exact frame-locked sync, 0 repeated assets, compressed QA sheets)."""
import json
import re
import subprocess
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/antigravity/mateusjsantana/formula-contada-factory")
BASE = ROOT / "videos/V009_EP06_Cadillac_F1_450M_Colapso_2026"
PH = BASE / "03_assets_e_qa/photos"
REM = BASE / "03_assets_e_qa/remotion"
AUDIO = BASE / "02_roteiro_e_audio/ep06_master_mix.wav"
OUT = BASE / "04_entregaveis_16x9/EP06_Cadillac_F1_450M_Colapso_2026_16x9.mp4"
QA_DIR = BASE / "03_assets_e_qa"
TMP = Path("/tmp/ep06_segs")
TS_DIR = Path("/tmp/ep06_ts")
for d in (TMP, TS_DIR, OUT.parent):
    d.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1920, 1080, 30

# Exact Whisper-locked shot plan (0.00s -> 390.68s, ZERO repeated assets!)
SHOTS = [
    (0.00, 11.50, "rem", "ep06_s01_hook_titlestack.mp4", True),
    (11.50, 19.00, "rem", "ep06_s03_bigwords_450m.mp4", True),
    (19.00, 28.60, "img", "cadillac_2026_launch.jpg", True),
    (28.60, 42.98, "rem", "ep06_s02_andretti_rejection.mp4", True),
    (42.98, 50.24, "img", "cadillac_emblem.jpg", False),
    (50.24, 61.32, "img", "cadillac_gm_hq.jpg", True),
    (61.32, 82.54, "rem", "ep06_s04_concorde_split.mp4", True),
    (82.54, 119.12, "rem", "ep06_s05_companies_house.mp4", True),
    (119.12, 127.36, "img", "silverstone_circuit.jpg", True),
    (127.36, 137.96, "img", "indianapolis_hq.jpg", False),
    (137.96, 159.16, "rem", "ep06_s06_map_bases.mp4", True),
    (159.16, 184.52, "rem", "ep06_s07_drivers_topimages.mp4", True),
    (184.52, 193.26, "img", "zandvoort_circuit.jpg", True),
    (193.26, 209.20, "rem", "ep06_s08_seq1_grid_zero.mp4", True),
    (209.20, 220.58, "rem", "ep06_s09_seq2_mexico_dnf.mp4", True),
    (220.58, 263.88, "rem", "ep06_s10_purge_topimages.mp4", True),
    (263.88, 288.54, "rem", "ep06_s11_walter_flips.mp4", True),
    (288.54, 302.06, "img", "lakers_arena.jpg", True),
    (302.06, 313.42, "img", "chelsea_stadium.jpg", False),
    (313.42, 321.94, "rem", "ep06_s12b_seq3_paddock_clash.mp4", True),
    (321.94, 339.28, "rem", "ep06_s12_paddock_quotes.mp4", True),
    (339.28, 371.10, "rem", "ep06_s13_doj_letter.mp4", True),
    (371.10, 390.68, "rem", "ep06_s14_climax_cta.mp4", True),
]

# Assert ZERO repeated assets
seen = [s[3] for s in SHOTS]
assert len(seen) == len(set(seen)), f"Repeated assets found: {seen}"

yy, xx = np.ogrid[:H, :W]
nx = (xx - W / 2.0) / (W / 2.0)
ny = (yy - H / 2.0) / (H / 2.0)
rad = np.sqrt(nx * nx + ny * ny)
VIG_U8 = (np.clip(1.0 - 0.34 * np.maximum(0.0, rad - 0.52) ** 1.6, 0.50, 1.0) * 255.0).astype(np.uint8)
VIG_3 = np.dstack([VIG_U8, VIG_U8, VIG_U8])


def fit_photo_bgr(path: Path) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    tw, th = 2160, 1215
    aspect = im.width / float(im.height)
    if aspect < 1.28:
        # Documentary studio portrait framing (blurred background + full portrait, zero crop!)
        bg = im.resize((tw, th), Image.LANCZOS)
        bg_np = cv2.GaussianBlur(cv2.cvtColor(np.array(bg), cv2.COLOR_RGB2BGR), (99, 99), 0)
        bg_np = (bg_np.astype(np.float32) * 0.42).astype(np.uint8)
        fg = im.copy()
        fg.thumbnail((tw - 160, th - 80), Image.LANCZOS)
        fg_bgr = cv2.cvtColor(np.array(fg), cv2.COLOR_RGB2BGR)
        x0 = (tw - fg.width) // 2
        y0 = (th - fg.height) // 2
        bg_np[y0:y0 + fg.height, x0:x0 + fg.width] = fg_bgr
        return bg_np
    # Landscape cover crop anchored slightly high (bias=0.18) to avoid cutting tops/faces
    scale = max(tw / im.width, th / im.height)
    nw, nh = int(round(im.width * scale)), int(round(im.height * scale))
    im_r = im.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = int((nh - th) * 0.18)
    crop = im_r.crop((x0, y0, x0 + tw, y0 + th))
    return cv2.cvtColor(np.array(crop), cv2.COLOR_RGB2BGR)


def render_ken_burns(src_bgr: np.ndarray, n_frames: int, out_mp4: Path, zoom_in: bool):
    """Jitter-free floating-point sub-pixel Ken Burns via cv2.warpAffine (float64, INTER_CUBIC)."""
    CW, CH = src_bgr.shape[1], src_bgr.shape[0]
    base_scale = W / float(CW)
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-nostats",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ], stdin=subprocess.PIPE)
    for fi in range(n_frames):
        t = fi / float(max(1, n_frames - 1))
        z = (1.00 + 0.06 * t) if zoom_in else (1.06 - 0.06 * t)
        s = base_scale * z
        cx_src = CW * (0.495 + 0.01 * t)
        cy_src = CH * 0.50
        tx = W * 0.5 - s * cx_src
        ty = H * 0.5 - s * cy_src
        M = np.array([[s, 0.0, tx], [0.0, s, ty]], dtype=np.float64)
        fr = cv2.warpAffine(
            src_bgr,
            M,
            (W, H),
            flags=cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REFLECT_101,
        )
        fr = ((fr.astype(np.uint16) * VIG_3.astype(np.uint16)) >> 8).astype(np.uint8)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"KB encode failed: {out_mp4}")


def audit_img_jitter(mp4: Path):
    """Verify every img shot has smooth sub-pixel motion (dx_rev == 0 and jitter_ratio < 0.20)."""
    cap = cv2.VideoCapture(str(mp4))
    failed = []
    print("\n[ANTI-TREMOR AUDIT — IMG SHOTS]", flush=True)
    for idx, (s_s, e_s, kind, fname, _) in enumerate(SHOTS):
        if kind != "img":
            continue
        mid_f = max(int(s_s * FPS) + 15, int(((s_s + e_s) * 0.5) * FPS) - 15)
        cap.set(cv2.CAP_PROP_POS_FRAMES, mid_f)
        frs = []
        for _ in range(30):
            ok, fr = cap.read()
            if not ok:
                break
            frs.append(cv2.cvtColor(cv2.resize(fr, (480, 270)), cv2.COLOR_BGR2GRAY).astype(np.float32))
        d1 = [float(np.mean(np.abs(frs[i + 1] - frs[i]))) for i in range(len(frs) - 1)]
        dxs = [float(cv2.phaseCorrelate(frs[i], frs[i + 1])[0][0]) for i in range(len(frs) - 1)]
        dx_rev = sum(1 for i in range(len(dxs) - 1) if abs(dxs[i]) > 0.05 and abs(dxs[i + 1]) > 0.05 and dxs[i] * dxs[i + 1] < 0)
        mean_d1 = float(np.mean(d1))
        jr = float(np.std(d1) / (mean_d1 + 1e-6))
        max_d1 = float(np.max(d1))
        status = "PASS" if (dx_rev == 0 and jr < 0.20) else "FAIL"
        if status == "FAIL":
            failed.append((idx, fname, jr, dx_rev))
        print(f"  #{idx:02d} {fname:26s} | mean_d1={mean_d1:.3f} max_d1={max_d1:.3f} jr={jr:.3f} dx_rev={dx_rev} | {status}", flush=True)
    cap.release()
    assert not failed, f"Anti-tremor audit FAILED on img shots: {failed}"


def ffprobe_dur(p: Path) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(p)
    ]).decode().strip())


def extract_mid_frame(mp4: Path, frac: float = 0.5) -> Image.Image:
    cap = cv2.VideoCapture(str(mp4))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    cap.set(cv2.CAP_PROP_POS_FRAMES, min(total - 1, max(0, int(total * frac))))
    ok, fr = cap.read()
    cap.release()
    if not ok:
        return Image.new("RGB", (640, 360), (20, 0, 0))
    return Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))


def save_sheet(items: list[tuple[str, Image.Image]], out_path: Path, cols: int = 4, cw: int = 320, ch: int = 206):
    rows = max(1, (len(items) + cols - 1) // cols)
    grid = Image.new("RGB", (cols * cw, rows * ch), (12, 14, 18))
    draw = ImageDraw.Draw(grid)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
    except Exception:
        font = ImageFont.load_default()
    for i, (lbl, im) in enumerate(items):
        r, c = divmod(i, cols)
        im_c = im.copy()
        im_c.thumbnail((cw - 8, ch - 28), Image.LANCZOS)
        grid.paste(im_c, (c * cw + (cw - im_c.width) // 2, r * ch + 4))
        draw.rectangle([c * cw, (r + 1) * ch - 22, (c + 1) * cw, (r + 1) * ch], fill=(24, 28, 36))
        draw.text((c * cw + 6, (r + 1) * ch - 19), lbl[:38], fill=(255, 220, 80), font=font)
    # Cap final width at 1280px
    if grid.width > 1280:
        nh = int(grid.height * 1280 / grid.width)
        grid = grid.resize((1280, nh), Image.LANCZOS)
    grid.save(out_path, "JPEG", quality=75)
    print(f"QA SHEET: {out_path} ({grid.size})", flush=True)


def main():
    audio_dur = ffprobe_dur(AUDIO)
    ts_files = []
    all_thumbs = []
    rem_thumbs = []

    for idx, (s_s, e_s, kind, fname, zoom_in) in enumerate(SHOTS):
        f0, f1 = int(round(s_s * FPS)), int(round(e_s * FPS))
        n_frames = max(1, f1 - f0)
        dur_s = n_frames / float(FPS)
        seg_mp4 = TMP / f"seg_{idx:02d}.mp4"
        seg_ts = TS_DIR / f"seg_{idx:02d}.ts"

        if kind == "rem":
            src = REM / fname
            assert src.exists(), f"Missing Remotion clip: {src}"
            src_dur = ffprobe_dur(src)
            pad_s = max(0.0, dur_s - src_dur + 0.15)
            vf = f"fps=30,tpad=stop_mode=clone:stop_duration={pad_s:.3f}" if pad_s > 0.05 else "fps=30"
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-i", str(src), "-an",
                "-vf", vf, "-frames:v", str(n_frames),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                str(seg_mp4),
            ], check=True)
            # Capture key frames for Remotion text/credit QA sheet
            for frac, tag in [(0.18, "A"), (0.55, "B"), (0.85, "C")]:
                if fname.startswith(("ep06_s08", "ep06_s09", "ep06_s12b", "ep06_s05", "ep06_s10", "ep06_s13")) or tag == "B":
                    rem_thumbs.append((f"S{idx:02d} {fname[5:22]} [{tag}]", extract_mid_frame(seg_mp4, frac)))
        else:
            src = PH / fname
            assert src.exists(), f"Missing photo: {src}"
            bgr = fit_photo_bgr(src)
            render_ken_burns(bgr, n_frames, seg_mp4, zoom_in=zoom_in)

        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-i", str(seg_mp4),
            "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(seg_ts),
        ], check=True)
        ts_files.append(seg_ts)
        all_thumbs.append((f"#{idx:02d} [{s_s:.0f}s] {fname[:22]}", extract_mid_frame(seg_mp4, 0.55)))
        print(f"SEG {idx:02d} OK | {kind} | {fname} | {n_frames}f ({dur_s:.2f}s)", flush=True)

    concat_list = "concat:" + "|".join(str(p) for p in ts_files)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-nostats",
        "-i", concat_list, "-i", str(AUDIO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart", str(OUT),
    ], check=True)

    vid_dur = ffprobe_dur(OUT)
    size_mb = OUT.stat().st_size / (1024 * 1024)
    drift = abs(vid_dur - audio_dur)
    print(f"\n[MASTER FINAL] {OUT} | dur={vid_dur:.2f}s (audio={audio_dur:.2f}s, drift={drift:.3f}s) | size={size_mb:.1f} MB", flush=True)
    audit_img_jitter(OUT)

    save_sheet(all_thumbs, QA_DIR / "ep06_all_shots_qa_sheet.jpg", cols=4, cw=320, ch=204)
    save_sheet(rem_thumbs[:28], QA_DIR / "ep06_remotion_text_qa_sheet.jpg", cols=4, cw=320, ch=204)


if __name__ == "__main__":
    main()
