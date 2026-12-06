#!/usr/bin/env python3
"""Assemble EP03 Max Verstappen (Como Verstappen Gasta R$ 400M por Ano) — 8m 30s GOLD STANDARD.

Gold Standard Guarantees (MANUAL_PRODUCAO_ESTILO_C.md):
1. ZERO repeated photos, ZERO repeated Remotion scenes, ZERO repeated/overlapping video slices (hard assert!).
2. Hard 12.0s anti-outro assert on ALL real video slices + 1.21x top-anchored anti-logo/anti-watermark crop.
3. Top-biased portrait framing (bias=0.0 on people) -> ZERO cropped heads/faces.
4. Exact integer Whisper frame counts (round(end*30) - round(start*30)) -> 0.000s drift!
5. Automated Remotion flicker check + 44-shot QA contact sheet + MANDATORY 5-point start-to-end audit (2%,25%,50%,78%,97%) on 100% of vid clips!
"""
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path("/home/antigravity/f1-channel-factory/videos/V006_EP03_Max_Verstappen_400M_Ano")
PH = BASE / "03_assets_e_qa/real_photos"
VB = BASE / "03_assets_e_qa/real_broll"
REM = BASE / "03_assets_e_qa/remotion_scenes"

TMP = Path("/tmp/ep03_segs")
TS_DIR = Path("/tmp/ep03_ts")
QA_DIR = BASE / "03_assets_e_qa/v1_qa_frames"
for d in (TMP, TS_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

OUT = BASE / "04_entregaveis_16x9/EP03_Max_Verstappen_400M_Ano_EstiloC_16x9.mp4"
AUDIO = BASE / "02_roteiro_e_audio/ep03_master_mix.wav"

W, H, FPS = 1920, 1080, 30

yy, xx = np.ogrid[:H, :W]
nx = (xx - W / 2.0) / (W / 2.0)
ny = (yy - H / 2.0) / (H / 2.0)
rad = np.sqrt(nx * nx + ny * ny)
VIG_U8 = (np.clip(1.0 - 0.40 * np.maximum(0.0, rad - 0.50) ** 1.6, 0.42, 1.0) * 255.0).astype(np.uint8)
VIG_3 = np.dstack([VIG_U8, VIG_U8, VIG_U8])


def render_badge_rgba(label: str):
    if not label:
        return None
    pil = Image.new("RGBA", (W, 124), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pil, "RGBA")
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 27)
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x0, y0 = 72, 24
    draw.rectangle([x0, y0, x0 + tw + 44, y0 + th + 24], fill=(7, 8, 10, 218))
    draw.rectangle([x0, y0, x0 + 6, y0 + th + 24], fill=(217, 35, 41, 255))
    draw.text((x0 + 22, y0 + 11), label, font=font, fill=(239, 233, 220, 255))
    arr = np.array(pil, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0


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

    if kind == "rem":
        pad_s = max(0.0, dur_s - 3.95)
        vf = f"fps=30,tpad=stop_mode=clone:stop_duration={pad_s:.3f}" if pad_s > 0.03 else "fps=30"
        subprocess.run([
            "ffmpeg", "-y", "-i", str(src), "-an",
            "-vf", vf, "-frames:v", str(n_frames),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(seg_mp4)
        ], check=True, stderr=subprocess.DEVNULL)

    elif kind == "vid":
        ss, label = float(extra_a), extra_b
        vf = (
            "scale=2320:1306:force_original_aspect_ratio=increase,"
            "crop=1920:1080:(iw-1920)/2:0,"
            "fps=30,eq=contrast=1.06:saturation=0.98,vignette=PI/5"
        )
        if label:
            safe = label.replace(":", "\\:").replace("'", "").replace("%", " POR CENTO")
            box_w = min(1760, max(540, len(safe) * 16 + 76))
            vf += f",drawbox=x=72:y=978:w={box_w}:h=52:color=black@0.82:t=fill,drawbox=x=72:y=978:w=6:h=52:color=0xD92329:t=fill,drawtext=text='{safe}':x=94:y=992:fontsize=25:fontcolor=0xEFE9DC"
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{ss:.2f}", "-i", str(src), "-an",
            "-vf", vf, "-frames:v", str(n_frames),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(seg_mp4)
        ], check=True, stderr=subprocess.DEVNULL)

    elif kind == "photo":
        label, zoom_dir = extra_a, extra_b
        im = cv2.imread(str(src))
        ih, iw = im.shape[:2]
        CW, CH = int(W * 1.12), int(H * 1.12)
        sc = max(CW / iw, CH / ih)
        sw, sh = int(iw * sc), int(ih * sc)
        bg = cv2.resize(im, (sw, sh), interpolation=cv2.INTER_AREA)
        is_person = any(k in str(src).lower() for k in ("portrait", "piquet", "jos_verstappen", "podium", "hamilton"))
        bias = 0.0 if is_person else 0.25
        by0 = max(0, min(sh - CH, int((sh - CH) * bias)))
        bx0 = max(0, (sw - CW) // 2)
        canvas = bg[by0:by0 + CH, bx0:bx0 + CW]
        canvas = np.clip(canvas.astype(np.float32) * 1.04 - 5.0, 0, 255).astype(np.uint8)
        badge = render_badge_rgba(label)

        pipe = subprocess.Popen([
            "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(FPS), "-i", "-",
            "-frames:v", str(n_frames),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(seg_mp4)
        ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

        for i in range(n_frames):
            p = i / max(1, n_frames - 1)
            if zoom_dir == "in":
                z = (1.0 / 1.12) * (1.0 + 0.08 * p)
                dx = (p - 0.5) * 32.0
            else:
                z = (1.0 / 1.12) * (1.0 + 0.08 * (1.0 - p))
                dx = (0.5 - p) * 32.0
            cx, cy = CW / 2.0 + dx, CH / 2.0
            M = np.array([[z, 0.0, W / 2.0 - cx * z], [0.0, z, H / 2.0 - cy * z]], dtype=np.float32)
            frame = cv2.warpAffine(canvas, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            frame = cv2.multiply(frame, VIG_3, scale=1.0 / 255.0)
            if badge is not None:
                bgr, alpha = badge
                roi = frame[H - 124:H, :, :].astype(np.float32)
                frame[H - 124:H, :, :] = (roi * (1.0 - alpha) + bgr * alpha).astype(np.uint8)
            pipe.stdin.write(frame.tobytes())
        pipe.stdin.close()
        pipe.wait()

    mid_s = dur_s * 0.5
    subprocess.run([
        "ffmpeg", "-y", "-ss", f"{mid_s:.2f}", "-i", str(seg_mp4),
        "-frames:v", "1", "-q:v", "4", str(QA_DIR / f"shot_{idx:02d}_{kind}.jpg")
    ], stderr=subprocess.DEVNULL)

    subprocess.run([
        "ffmpeg", "-y", "-i", str(seg_mp4), "-c:v", "copy", "-bsf:v", "h264_mp4toannexb",
        "-f", "mpegts", str(seg_ts)
    ], check=True, stderr=subprocess.DEVNULL)
    return idx, start_s, end_s, kind, n_frames


# ==============================================================================
# 44 UNIQUE SHOTS — 100% WHISPER EXACT SYNC (0.00s -> 509.69s = 8m 29.7s)
# 10 unique Remotion | 15 unique real video slices | 19 unique real 16:9 HD photos
# ==============================================================================
SHOTS = [
    # ATO 0: HOOK & PROMESSA (0.00 -> 64.90)
    (0.00,  16.50, "rem",   REM / "v01_hook_76m_ano.mp4", None, None),
    (16.50, 23.96, "vid",   VB / "falcon_8x.mp4", 10.00, "DASSAULT FALCON 8X  US 50 MILHOES"),
    (23.96, 31.40, "vid",   VB / "mangusta_33.mp4", 120.50, "SUPERIATE MANGUSTA 33  US 15 MILHOES"),
    (31.40, 42.76, "vid",   VB / "monaco_4k.mp4", 10.00, "PRINCIPADO DE MONACO  FORTUNA DE US 250M"),
    (42.76, 53.18, "photo", PH / "03_verstappen_portrait.jpg", "MAX VERSTAPPEN  LONGE DOS HOLOFOTES DE CELEBRIDADE", "in"),
    (53.18, 64.90, "photo", PH / "01_verstappen_rb19.jpg", "A CONTA REAL DO TETRACAMPEAO MUNDIAL", "out"),

    # ATO 1: SALARIO FORBES & CUSTO POR PONTO (64.90 -> 110.52)
    (64.90, 76.26, "vid",   VB / "redbull_hq.mp4", 20.00, "CONTRATO HISTORICO NA RED BULL ATE 2028"),
    (76.26, 87.16, "photo", PH / "02_verstappen_rb20.jpg", "US 65M DE BASE + US 11M EM BONUS  FORBES 2025", "in"),
    (87.16, 98.88, "photo", PH / "04_hamilton_ferrari_f1.jpg", "VERSTAPPEN vs HAMILTON  CUSTO POR PONTO NA F1", "out"),
    (98.88, 110.52,"rem",   REM / "v02_forbes_custo_ponto.mp4", None, None),

    # ATO 2: MONACO 0% IMPOSTO & PODER COMERCIAL (110.52 -> 203.06)
    (110.52,120.28,"vid",   VB / "monaco_4k.mp4", 48.00, "O MULTIPLICADOR SILENCIOSO DA FORTUNA"),
    (120.28,132.90,"photo", PH / "06_monaco_fontvieille.jpg", "FONTVIEILLE, MONACO  APARTAMENTO COM VISTA AO MAR", "in"),
    (132.90,146.38,"vid",   VB / "monaco_4k.mp4", 102.00, "RESIDENCIA FISCAL LEGAL NO PRINCIPADO"),
    (146.38,160.80,"rem",   REM / "v03_monaco_zero_imposto.mp4", None, None),
    (160.80,174.60,"photo", PH / "08_monaco_gp_track.jpg", "ECOSSISTEMA COMERCIAL  HEINEKEN, EA SPORTS E TAG HEUER", "out"),
    (174.60,184.24,"photo", PH / "25_verstappen_podium.jpg", "MARCA GLOBAL E LEGIAO LARANJA PELO MUNDO", "in"),
    (184.24,193.38,"vid",   VB / "redbull_hq.mp4", 78.00, "PODER POLITICO E CLAUSULAS DE DESEMPENHO ATE 2028"),
    (193.38,203.06,"vid",   VB / "redbull_hq.mp4", 98.00, "MERCEDES E ASTON MARTIN DE OLHO NO CONTRATO"),

    # ATO 3: JATO DASSAULT FALCON 8X (203.06 -> 301.50)
    (203.06,213.30,"vid",   VB / "falcon_8x.mp4", 42.00, "O MAIOR GASTO INDIVIDUAL TEM TRES TURBINAS"),
    (213.30,225.82,"photo", PH / "11_falcon_900ex_jet.jpg", "FALCON 900EX (2020)  EX-JATO DE RICHARD BRANSON", "in"),
    (225.82,236.16,"photo", PH / "12_private_jet_cabin.jpg", "CARONAS NO GRID PARA NORRIS E RICCIARDO", "out"),
    (236.16,252.96,"rem",   REM / "v04_falcon_8x_50m.mp4", None, None),
    (252.96,265.34,"photo", PH / "10_falcon_8x_jet.jpg", "FALCON 8X PH-UTL  AUTONOMIA DE 11.945 KM", "in"),
    (265.34,278.88,"vid",   VB / "falcon_8x.mp4", 62.00, "VOOS DIRETOS EUROPA-JAPAO E EUROPA-BRASIL"),
    (278.88,290.88,"vid",   VB / "falcon_8x.mp4", 82.50, "US 14 MIL POR HORA DE VOO + HANGAR E TRIPULACAO"),
    (290.88,301.50,"vid",   VB / "monaco_4k.mp4", 155.00, "FERRAMENTA PARA VOLTAR PARA CASA EM MONACO"),

    # ATO 4: SUPERIATE MANGUSTA 33, GARAGEM & BRASIL (301.50 -> 390.68)
    (301.50,317.58,"rem",   REM / "v05_mangusta_unleash_lion.mp4", None, None),
    (317.58,328.64,"vid",   VB / "mangusta_33.mp4", 15.00, "33 METROS  5 CABINES E 4 MOTORES VOLVO PENTA"),
    (328.64,339.98,"vid",   VB / "mangusta_33.mp4", 29.00, "MANUTENCAO ACIMA DE US 1 MILHAO POR ANO"),
    (339.98,354.08,"photo", PH / "14_monaco_yachts_harbor.jpg", "PORTO DE MONACO  ESPORTIVO, RAPIDO E DISCRETO", "out"),
    (354.08,364.08,"rem",   REM / "v06_garagem_supercarros.mp4", None, None),
    (364.08,371.88,"photo", PH / "15_aston_martin_valkyrie.jpg", "ASTON MARTIN VALKYRIE  DESENHADO POR ADRIAN NEWEY", "in"),
    (371.88,380.62,"photo", PH / "16_ferrari_monza_sp2.jpg", "FERRARI MONZA SP2  RARIDADE DE US 1,8 MILHAO", "out"),
    (380.62,390.68,"photo", PH / "19_nelson_piquet.jpg", "CONEXAO COM O BRASIL E A FAMILIA PIQUET", "in"),

    # ATO 5: VERSTAPPEN.COM RACING, SIMULADOR, SARNO 2012 & PAYOFF (390.68 -> 509.69)
    (390.68,403.88,"rem",   REM / "v07_gt3_team_redline.mp4", None, None),
    (403.88,415.50,"photo", PH / "20_gt3_race_car.jpg", "VERSTAPPEN.COM RACING  CARROS DE GT3 NA EUROPA", "out"),
    (415.50,426.54,"vid",   VB / "redbull_hq.mp4", 136.00, "SIMULADOR EM MONACO E EQUIPE TEAM REDLINE"),
    (426.54,435.70,"photo", PH / "17_porsche_911_gt3_rs.jpg", "24 HORAS VIRTUAIS NO IRACING NA MESMA SEMANA DA F1", "in"),
    (435.70,445.28,"photo", PH / "24_verstappen_toro_rosso.jpg", "ESTREIA NA F1 AOS 17 ANOS  OBSESSAO POR PILOTAR", "out"),
    (445.28,457.32,"rem",   REM / "v08_sarno_2012_noir.mp4", None, None),
    (457.32,467.98,"photo", PH / "23_jos_verstappen.jpg", "JOS VERSTAPPEN  O METODO EXTREMO NA BASE DO KART", "in"),
    (467.98,475.14,"photo", PH / "22_karting_race_italy.jpg", "A ORIGEM DO PILOTO FRIO E IMUNE AO BRILHO DA F1", "out"),
    (475.14,492.16,"rem",   REM / "v09_patrimonio_250m.mp4", None, None),
    (492.16,509.69,"rem",   REM / "v10_outro_cta.mp4", None, None),
]


def main():
    seen_photos, seen_rems = set(), set()
    vid_ranges = {}
    for i, (s, e, k, src, a, b) in enumerate(SHOTS):
        assert e > s, f"Shot {i} invalid range"
        if i > 0:
            assert abs(s - SHOTS[i - 1][1]) < 1e-6, f"Gap/overlap before shot {i}"
        assert src.exists(), f"Missing asset for shot {i}: {src}"
        if k == "vid":
            src_dur = float(subprocess.check_output([
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=nw=1:nk=1", str(src)
            ]).decode().strip())
            ss = float(a)
            dur = e - s
            assert ss >= 4.0, f"ANTI-INTRO FAIL on shot {i}: {src.name} ss={ss}"
            assert ss + dur <= src_dur - 12.0, f"ANTI-OUTRO FAIL on shot {i}: {src.name} ends at {ss+dur:.2f}s > {src_dur-12.0:.2f}s"
            for ps, pe in vid_ranges.get(src, []):
                assert ss >= pe or (ss + dur) <= ps, f"OVERLAPPING VIDEO SLICE on shot {i}: {src.name}"
            vid_ranges.setdefault(src, []).append((ss, ss + dur))
        if k == "photo":
            assert src not in seen_photos, f"DUPLICATE PHOTO DETECTED: {src}"
            seen_photos.add(src)
        if k == "rem":
            assert src not in seen_rems, f"DUPLICATE REMOTION DETECTED: {src}"
            seen_rems.add(src)
            cap = cv2.VideoCapture(str(src))
            cap.set(cv2.CAP_PROP_POS_FRAMES, 60)
            _, f1 = cap.read(); _, f2 = cap.read(); _, f3 = cap.read()
            cap.release()
            d12 = float(np.mean(np.abs(f1.astype(np.float32) - f2.astype(np.float32))))
            d13 = float(np.mean(np.abs(f1.astype(np.float32) - f3.astype(np.float32))))
            assert not (d12 > 2.5 and d13 < 1.0), f"FLICKER DETECTED in {src.name}: d12={d12:.2f} d13={d13:.2f}"

    print(f"[AUDIT PASS] {len(SHOTS)} shots | {len(seen_photos)} unique photos | {len(seen_rems)} unique Remotion (ZERO flicker!) | {len(SHOTS)-len(seen_photos)-len(seen_rems)} unique video slices | 0.00s gaps!", flush=True)

    tasks = [(i, *row) for i, row in enumerate(SHOTS)]
    with ProcessPoolExecutor(max_workers=2) as ex:
        for idx, s, e, k, nf in ex.map(process_shot, tasks):
            print(f"[{idx+1:02d}/{len(SHOTS)}] {s:6.2f}->{e:6.2f} ({nf:3d}f) {k:<5} OK", flush=True)

    # 1. Full 44-shot QA contact sheet
    qa_files = sorted(QA_DIR.glob("shot_*.jpg"))
    cols, tw, th = 5, 360, 202
    rows = (len(qa_files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (10, 10, 10))
    for i, p in enumerate(qa_files):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    sheet.save(BASE / "03_assets_e_qa/ep03_all_shots_qa.jpg", quality=88)

    # 2. MANDATORY 5-POINT START-TO-END VISUAL AUDIT ON 100% OF VID CLIPS (2%, 25%, 50%, 78%, 97%)
    vid_indices = [i for i, row in enumerate(SHOTS) if row[2] == "vid"]
    vtw, vth = 320, 180
    audit = Image.new("RGB", (5 * vtw, len(vid_indices) * vth), (12, 12, 14))
    for r, idx in enumerate(vid_indices):
        seg_mp4 = TMP / f"seg_{idx:03d}.mp4"
        dur_s = SHOTS[idx][1] - SHOTS[idx][0]
        for c, pct in enumerate([0.02, 0.25, 0.50, 0.78, 0.97]):
            t = max(0.05, min(dur_s - 0.05, dur_s * pct))
            tmp_jpg = f"/tmp/ep03_audit_{idx}_{c}.jpg"
            subprocess.run([
                "ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(seg_mp4),
                "-frames:v", "1", "-vf", f"scale={vtw}:{vth},drawtext=text='seg{idx:02d} {int(pct*100)}%%':x=8:y=8:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.75",
                tmp_jpg
            ], stderr=subprocess.DEVNULL)
            im = Image.open(tmp_jpg).convert("RGB")
            audit.paste(im, (c * vtw, r * vth))
    audit.save(BASE / "03_assets_e_qa/all_vids_5pt_audit.jpg", quality=86)
    print(f"[5-POINT AUDIT SAVED] {len(vid_indices)} vid clips x 5 points = {len(vid_indices)*5} frames!", flush=True)

    # 3. Concat TS + mux master audio
    concat_str = "concat:" + "|".join(str(TS_DIR / f"seg_{i:03d}.ts") for i in range(len(SHOTS)))
    subprocess.run([
        "ffmpeg", "-y", "-i", concat_str, "-i", str(AUDIO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest", str(OUT)
    ], check=True, stderr=subprocess.DEVNULL)

    dur = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(OUT)
    ]).decode().strip()
    mb = OUT.stat().st_size / (1024 * 1024)
    print(f"[FINAL MASTER OK] {OUT} | dur={dur}s | {mb:.1f} MB", flush=True)


if __name__ == "__main__":
    main()
