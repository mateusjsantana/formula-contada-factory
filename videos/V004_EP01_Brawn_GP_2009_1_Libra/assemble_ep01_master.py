#!/usr/bin/env python3
"""Assemble EP01 Brawn GP 2009 full 6-minute 16:9 Estilo C documentary master.
Combines:
- 12 Remotion Estilo A & Estilo B hero clips (1920x1080, 30fps)
- 4 verified Wikimedia CC F1 racing B-roll clips (1920x1080, 30fps)
- Smooth sub-pixel OpenCV Ken Burns photo storytelling shots (zero jitter!)
- Master -13.8 LUFS documentary audio mix (ep01_master_mix.wav)
"""
import json, subprocess, math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path("/home/antigravity/f1-channel-factory/videos/V004_EP01_Brawn_GP_2009_1_Libra")
RAW = BASE / "03_assets_e_qa/raw"
BROLL = BASE / "03_assets_e_qa/broll"
REM = BASE / "03_assets_e_qa/remotion_clips"
TMP = Path("/tmp/ep01_segs")
TMP.mkdir(parents=True, exist_ok=True)
OUT = BASE / "04_entregaveis_16x9/EP01_Brawn_GP_2009_EstiloC_16x9.mp4"
AUDIO = BASE / "02_roteiro_e_audio/ep01_master_mix.wav"

W, H, FPS = 1920, 1080, 30

# Precompute dark cinema vignette mask
yy, xx = np.ogrid[:H, :W]
nx = (xx - W / 2.0) / (W / 2.0)
ny = (yy - H / 2.0) / (H / 2.0)
rad = np.sqrt(nx * nx + ny * ny)
VIG = np.clip(1.0 - 0.52 * np.maximum(0.0, rad - 0.45) ** 1.6, 0.28, 1.0).astype(np.float32)[..., None]

def render_badge_rgba(label: str):
    if not label:
        return None
    pil = Image.new("RGBA", (W, 140), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pil, "RGBA")
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x0, y0 = 72, 32
    draw.rectangle([x0, y0, x0 + tw + 44, y0 + th + 24], fill=(7, 8, 10, 205))
    draw.rectangle([x0, y0, x0 + 6, y0 + th + 24], fill=(217, 35, 41, 255))
    draw.text((x0 + 22, y0 + 11), label, font=font, fill=(239, 233, 220, 255))
    arr = np.array(pil, dtype=np.float32)
    bgr = arr[:, :, [2, 1, 0]]
    alpha = arr[:, :, 3:4] / 255.0
    return bgr, alpha

def make_photo_shot(img_path: Path, dur_s: float, out_path: Path, label: str = "", zoom_dir: str = "in"):
    n_frames = max(1, int(round(dur_s * FPS)))
    im = cv2.imread(str(img_path))
    ih, iw = im.shape[:2]
    scale_base = max(W / iw, H / ih) * 1.14
    sw, sh = int(iw * scale_base), int(ih * scale_base)
    im = cv2.resize(im, (sw, sh), interpolation=cv2.INTER_AREA)
    im_u8 = np.clip(im.astype(np.float32) * 1.04 - 6.0, 0, 255).astype(np.uint8)
    badge = render_badge_rgba(label)

    pipe = subprocess.Popen([
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_path)
    ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    for i in range(n_frames):
        p = i / max(1, n_frames - 1)
        if zoom_dir == "in":
            sc = 1.0 + 0.08 * p
            dx = (p - 0.5) * 40.0
        else:
            sc = 1.08 - 0.08 * p
            dx = (0.5 - p) * 40.0
        cx, cy = sw / 2.0 + dx, sh / 2.0
        M = np.array([
            [sc, 0.0, W / 2.0 - cx * sc],
            [0.0, sc, H / 2.0 - cy * sc]
        ], dtype=np.float32)
        frame = cv2.warpAffine(im_u8, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        frame = (frame.astype(np.float32) * VIG).astype(np.uint8)
        if badge is not None:
            bgr, alpha = badge
            roi = frame[H - 140:H, :, :].astype(np.float32)
            frame[H - 140:H, :, :] = (roi * (1.0 - alpha) + bgr * alpha).astype(np.uint8)
        pipe.stdin.write(frame.tobytes())

    pipe.stdin.close()
    pipe.wait()

def make_broll_shot(src_mp4: Path, ss: float, dur_s: float, out_path: Path, label: str = ""):
    vf = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30"
    if label:
        safe = label.replace(":", "\\:").replace("'", "")
        vf += f",drawbox=x=72:y=972:w=620:h=54:color=black@0.75:t=fill,drawbox=x=72:y=972:w=6:h=54:color=0xD92329:t=fill,drawtext=text='{safe}':x=94:y=986:fontsize=26:fontcolor=0xEFE9DC"
    subprocess.run([
        "ffmpeg", "-y", "-ss", f"{ss:.2f}", "-t", f"{dur_s:.3f}", "-i", str(src_mp4),
        "-an", "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_path)
    ], check=True, stderr=subprocess.DEVNULL)

def make_remotion_shot(src_mp4: Path, dur_s: float, out_path: Path):
    # Remotion clips are 5.0s; if dur_s > 5.0s, hold last frame cleanly via tpad
    extra = max(0.0, dur_s - 5.0)
    vf = f"fps=30,tpad=stop_mode=clone:stop_duration={extra:.3f}" if extra > 0.05 else "fps=30"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(src_mp4), "-t", f"{dur_s:.3f}", "-an",
        "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_path)
    ], check=True, stderr=subprocess.DEVNULL)

# Exact 364.89s Estilo C Documentary Timeline synced to block_timings.json!
TIMELINE = [
    # ATO 0: Hook + Virada (33.43s)
    ("rem",   REM / "s01_hook_noir.mp4", 6.5, ""),
    ("broll", BROLL / "broll_grid_start.mp4", 6.5, "MELBOURNE  29 MAR 2009", 1.0),
    ("photo", RAW / "brawn_bgp001_1.jpg", 6.0, "BRAWN BGP 001  CARRO BRANCO SEM PATROCINIO", "in"),
    ("rem",   REM / "s02_turn_collage.mp4", 6.0, ""),
    ("broll", BROLL / "broll_rain_race_1.mp4", 4.43, "TEMPORADA 2009  ESTILO C", 2.0),
    ("photo", RAW / "brawn_bgp001_2.jpg", 4.0, "A HISTORIA REAL DA EQUIPE DE 1 LIBRA", "out"),

    # ATO 1: Colapso da Honda & Compra por £1 (76.51s)
    ("rem",   REM / "s03_honda_2008.mp4", 7.0, ""),
    ("photo", RAW / "honda_2008.jpg", 10.0, "HONDA RA108  SAIDA IMEDIATA EM DEZ 2008", "in"),
    ("photo", RAW / "ross_brawn.jpg", 10.0, "ROSS BRAWN  ESTRATEGISTA DE BRACKLEY", "out"),
    ("broll", BROLL / "broll_pitstop.mp4", 10.0, "BRACKLEY  700 ENGENHEIROS E MECANICOS", 6.0),
    ("rem",   REM / "s04_buyout_1pound.mp4", 7.5, ""),
    ("photo", RAW / "brawn_bgp001_1.jpg", 9.0, "CHASSI PRONTO  SEM MOTOR PARA CORRER", "out"),
    ("photo", RAW / "mercedes_w01.jpg", 8.0, "ACORDO EMERGENCIAL COM A MERCEDES-BENZ", "in"),
    ("broll", BROLL / "broll_pitstop.mp4", 8.0, "ADAPTACAO DO MOTOR V8 NA GARAGEM", 8.0),
    ("photo", RAW / "brawn_bgp001_2.jpg", 7.01, "CORRIDA CONTRA O RELOGIO PARA MELBOURNE", "in"),

    # ATO 2: A Brecha de 2 Linhas — Difusor Duplo (66.26s)
    ("rem",   REM / "s05_diffuser_blueprint.mp4", 8.0, ""),
    ("photo", RAW / "brawn_bgp001_2.jpg", 10.0, "NOVO REGULAMENTO AERODINAMICO DE 2009", "in"),
    ("broll", BROLL / "broll_rain_race_1.mp4", 9.0, "DOWNFORCE EXTRA NAS CURVAS DE ALTA", 5.0),
    ("rem",   REM / "s05_diffuser_blueprint.mp4", 6.0, ""),
    ("rem",   REM / "s06_barcelona_shock.mp4", 7.5, ""),
    ("photo", RAW / "brawn_bgp001_1.jpg", 9.0, "PRE-TEMPORADA EM BARCELONA  MAR 2009", "out"),
    ("photo", RAW / "redbull_rb5.jpg", 8.76, "RIVAIS EM CHOQUE COM A TELEMETRIA", "in"),
    ("broll", BROLL / "broll_grid_start.mp4", 8.0, "RITMO REAL DE CORRIDA", 4.0),

    # ATO 3: Melbourne 1-2 & Guerra na FIA (63.52s)
    ("broll", BROLL / "broll_grid_start.mp4", 8.5, "GP DA AUSTRALIA  29 MAR 2009", 0.5),
    ("photo", RAW / "jenson_button.jpg", 7.5, "JENSON BUTTON  POLE E VITORIA NA ESTREIA", "in"),
    ("photo", RAW / "rubens_barrichello.jpg", 7.5, "RUBENS BARRICHELLO  DOBRADINHA 1-2", "out"),
    ("rem",   REM / "s07_fia_rackfocus.mp4", 8.0, ""),
    ("photo", RAW / "redbull_rb5.jpg", 8.0, "PROTESTO DE FERRARI, RED BULL E RENAULT", "out"),
    ("rem",   REM / "s07_fia_rackfocus.mp4", 6.5, ""),
    ("rem",   REM / "s08_button_6of7.mp4", 7.5, ""),
    ("photo", RAW / "brawn_bgp001_2.jpg", 5.0, "6 VITORIAS NAS PRIMEIRAS 7 CORRIDAS", "in"),
    ("broll", BROLL / "broll_rain_race_2.mp4", 5.02, "TEMPORADA 2009 EM CHAMAS", 1.0),

    # ATO 4: A Virada Brasileira — Barrichello & Interlagos (69.61s)
    ("photo", RAW / "redbull_rb5.jpg", 9.0, "RED BULL DE VETTEL SE APROXIMA NO MEIO DO ANO", "in"),
    ("broll", BROLL / "broll_pitstop.mp4", 8.0, "SEM VERBA PARA GRANDES ATUALIZACOES", 6.5),
    ("rem",   REM / "s09_barrichello_100.mp4", 7.5, ""),
    ("photo", RAW / "rubens_barrichello.jpg", 8.0, "VALENCIA 2009  100a VITORIA BRASILEIRA", "in"),
    ("photo", RAW / "brawn_bgp001_2.jpg", 8.0, "MONZA 2009  ULTIMA DOBRADINHA DA BRAWN", "out"),
    ("photo", RAW / "interlagos_2009.jpg", 6.5, "INTERLAGOS  PENULTIMA ETAPA DE 2009", "in"),
    ("broll", BROLL / "broll_rain_race_2.mp4", 9.0, "INTERLAGOS  TEMPESTADE NO CLASSIFICATORIO", 4.0),
    ("rem",   REM / "s10_interlagos_rackfocus.mp4", 7.5, ""),
    ("photo", RAW / "jenson_button.jpg", 6.11, "BUTTON DE 14o PARA 5o  CAMPEAO MUNDIAL", "out"),

    # ATO 5: Payoff £1 -> £110M + Outro CTA (55.56s)
    ("rem",   REM / "s11_payoff_110m.mp4", 8.0, ""),
    ("photo", RAW / "brawn_bgp001_1.jpg", 8.0, "8 VITORIAS  172 PONTOS  100% DE TITULOS", "in"),
    ("photo", RAW / "mercedes_w01.jpg", 9.0, "16 NOV 2009  MERCEDES COMPRA 75,1% POR 110M", "out"),
    ("photo", RAW / "ross_brawn.jpg", 8.0, "QUASE 100 MILHOES DE LUCRO EM 10 MESES", "in"),
    ("broll", BROLL / "broll_grid_start.mp4", 7.0, "O NASCIMENTO DA DINASTIA MERCEDES", 3.0),
    ("rem",   REM / "s11_payoff_110m.mp4", 6.0, ""),
    ("rem",   REM / "s12_outro_cta.mp4", 9.56, ""),
]

concat_lines = []
total_s = 0.0
for idx, item in enumerate(TIMELINE):
    seg_out = TMP / f"seg_{idx:03d}.mp4"
    kind = item[0]
    dur_s = item[2]
    total_s += dur_s
    if not (seg_out.exists() and seg_out.stat().st_size > 150000):
        if kind == "rem":
            make_remotion_shot(item[1], dur_s, seg_out)
        elif kind == "broll":
            make_broll_shot(item[1], item[4], dur_s, seg_out, item[3])
        elif kind == "photo":
            make_photo_shot(item[1], dur_s, seg_out, item[3], item[4])
    concat_lines.append(f"file '{seg_out}'")
    print(f"[{idx+1:02d}/{len(TIMELINE)}] {kind:<5} {dur_s:5.2f}s -> {seg_out.name}", flush=True)

concat_file = TMP / "concat.txt"
concat_file.write_text("\n".join(concat_lines) + "\n")

OUT.parent.mkdir(parents=True, exist_ok=True)
subprocess.run([
    "ffmpeg", "-y",
    "-f", "concat", "-safe", "0", "-i", str(concat_file),
    "-i", str(AUDIO),
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
    "-movflags", "+faststart", "-shortest",
    str(OUT)
], check=True, stderr=subprocess.DEVNULL)

print(f"\n[MASTER DONE] {OUT} | planned={total_s:.2f}s | size={OUT.stat().st_size/1024/1024:.1f} MB")
