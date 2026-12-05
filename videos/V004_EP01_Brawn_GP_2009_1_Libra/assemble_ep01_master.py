#!/usr/bin/env python3
"""Assemble EP01 Brawn GP 2009 — Estilo C Master v2 (100% Beat-Synced + Portrait-Safe Framing).

Permanent Channel Standards Enforced:
1. Portrait-Safe Framing: any photo with aspect ratio < 1.25 (vertical/square portraits)
   renders as a Studio Documentary Portrait (darkened Gaussian-blurred 16:9 backdrop +
   full uncropped portrait with subtle border, drop shadow, and smooth sub-pixel motion).
   NEVER crops foreheads/eyes!
2. 100% Audio-Locked Timeline: every beat duration matches exact spoken timestamps from
   v2_beats.json (voice_ep01_v2_smooth.wav, 374.41s -> 375.40s master).
3. Fast Parallel Assembly + MPEG-TS Annex-B clean mux + automatic framing QA sheet.
"""
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path("/home/antigravity/f1-channel-factory/videos/V004_EP01_Brawn_GP_2009_1_Libra")
RAW = BASE / "03_assets_e_qa/raw"
BROLL = BASE / "03_assets_e_qa/broll"
REM = BASE / "03_assets_e_qa/remotion_clips"
TMP = Path("/tmp/ep01_v2_segs")
TS_DIR = Path("/tmp/ep01_v2_ts")
TMP.mkdir(parents=True, exist_ok=True)
TS_DIR.mkdir(parents=True, exist_ok=True)

OUT = BASE / "04_entregaveis_16x9/EP01_Brawn_GP_2009_EstiloC_16x9.mp4"
AUDIO = BASE / "02_roteiro_e_audio/ep01_master_mix_v2.wav"
QA_DIR = BASE / "03_assets_e_qa/photo_qa_frames"
QA_DIR.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1920, 1080, 30

# Fast uint8 vignette LUT (applied via cv2.multiply — 8x faster than float32)
yy, xx = np.ogrid[:H, :W]
nx = (xx - W / 2.0) / (W / 2.0)
ny = (yy - H / 2.0) / (H / 2.0)
rad = np.sqrt(nx * nx + ny * ny)
VIG_U8 = (np.clip(1.0 - 0.45 * np.maximum(0.0, rad - 0.48) ** 1.6, 0.35, 1.0) * 255.0).astype(np.uint8)
VIG_3 = np.dstack([VIG_U8, VIG_U8, VIG_U8])

def render_badge_rgba(label: str):
    if not label:
        return None
    pil = Image.new("RGBA", (W, 130), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pil, "RGBA")
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x0, y0 = 72, 26
    draw.rectangle([x0, y0, x0 + tw + 44, y0 + th + 24], fill=(7, 8, 10, 215))
    draw.rectangle([x0, y0, x0 + 6, y0 + th + 24], fill=(217, 35, 41, 255))
    draw.text((x0 + 22, y0 + 11), label, font=font, fill=(239, 233, 220, 255))
    arr = np.array(pil, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0

def build_studio_canvas(img_path: Path):
    """Build a 2112x1188 (1.10x overscan) portrait-safe studio canvas so warpAffine NEVER crops faces."""
    im = cv2.imread(str(img_path))
    ih, iw = im.shape[:2]
    aspect = iw / float(ih)
    CW, CH = int(W * 1.10), int(H * 1.10)  # 2112 x 1188

    if aspect < 1.28:
        # PORTRAIT / SQUARE PHOTO -> Studio Documentary Framed Composition (100% face visible!)
        # 1. Darkened blurred full-bleed backdrop
        sc_bg = max(CW / iw, CH / ih)
        bg = cv2.resize(im, (int(iw * sc_bg), int(ih * sc_bg)), interpolation=cv2.INTER_AREA)
        by0 = (bg.shape[0] - CH) // 2
        bx0 = (bg.shape[1] - CW) // 2
        bg = bg[by0:by0 + CH, bx0:bx0 + CW]
        bg = cv2.GaussianBlur(bg, (61, 61), 0)
        bg = (bg.astype(np.float32) * 0.24).astype(np.uint8)

        # 2. Full uncropped foreground portrait centered in upper-middle safe area (leaves clean room for lower badge!)
        max_fh = int(CH * 0.80)
        max_fw = int(CW * 0.68)
        sc_fg = min(max_fw / iw, max_fh / ih)
        fw, fh = int(iw * sc_fg), int(ih * sc_fg)
        fg = cv2.resize(im, (fw, fh), interpolation=cv2.INTER_AREA)
        fg = np.clip(fg.astype(np.float32) * 1.05 - 5.0, 0, 255).astype(np.uint8)

        # Subtle warm editorial mat border + cast shadow
        pad = 10
        fx = (CW - fw) // 2
        fy = int(CH * 0.065)
        # Shadow
        sh_y0, sh_y1 = min(CH, fy + 16), min(CH, fy + fh + pad * 2 + 16)
        sh_x0, sh_x1 = min(CW, fx + 14), min(CW, fx + fw + pad * 2 + 14)
        bg[sh_y0:sh_y1, sh_x0:sh_x1] = (bg[sh_y0:sh_y1, sh_x0:sh_x1].astype(np.float32) * 0.35).astype(np.uint8)
        # Cream-grey thin editorial border
        bg[fy - pad:fy + fh + pad, fx - pad:fx + fw + pad] = (208, 222, 232)  # BGR warm cream #E8DED0
        bg[fy:fy + fh, fx:fx + fw] = fg
        return bg, True
    else:
        # LANDSCAPE PHOTO -> Full-bleed cover with slight upper vertical bias (cy=0.47)
        sc = max(CW / iw, CH / ih)
        sw, sh = int(iw * sc), int(ih * sc)
        bg = cv2.resize(im, (sw, sh), interpolation=cv2.INTER_AREA)
        by0 = max(0, min(sh - CH, int((sh - CH) * 0.38)))
        bx0 = max(0, (sw - CW) // 2)
        bg = bg[by0:by0 + CH, bx0:bx0 + CW]
        bg = np.clip(bg.astype(np.float32) * 1.04 - 5.0, 0, 255).astype(np.uint8)
        return bg, False

def process_segment(args):
    idx, item = args
    kind = item[0]
    dur_s = item[2]
    seg_mp4 = TMP / f"seg_{idx:03d}.mp4"
    seg_ts = TS_DIR / f"seg_{idx:03d}.ts"

    if kind == "rem":
        src_mp4 = item[1]
        extra = max(0.0, dur_s - 5.0)
        vf = f"fps=30,tpad=stop_mode=clone:stop_duration={extra:.3f}" if extra > 0.05 else "fps=30"
        subprocess.run([
            "ffmpeg", "-y", "-i", str(src_mp4), "-t", f"{dur_s:.3f}", "-an",
            "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(seg_mp4)
        ], check=True, stderr=subprocess.DEVNULL)

    elif kind == "broll":
        src_mp4, label, ss = item[1], item[3], item[4]
        vf = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30"
        if label:
            safe = label.replace(":", "\\:").replace("'", "")
            vf += f",drawbox=x=72:y=976:w=660:h=54:color=black@0.78:t=fill,drawbox=x=72:y=976:w=6:h=54:color=0xD92329:t=fill,drawtext=text='{safe}':x=94:y=990:fontsize=26:fontcolor=0xEFE9DC"
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{ss:.2f}", "-t", f"{dur_s:.3f}", "-i", str(src_mp4),
            "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(seg_mp4)
        ], check=True, stderr=subprocess.DEVNULL)

    elif kind == "photo":
        img_path, label, zoom_dir = item[1], item[3], item[4]
        n_frames = max(1, int(round(dur_s * FPS)))
        canvas, is_portrait = build_studio_canvas(img_path)
        ch, cw = canvas.shape[:2]
        badge = render_badge_rgba(label)

        pipe = subprocess.Popen([
            "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(seg_mp4)
        ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

        mid_i = n_frames // 2
        for i in range(n_frames):
            p = i / max(1, n_frames - 1)
            # Gentle smooth sub-pixel zoom (smaller range on portrait so borders/head always stay inside frame)
            z_span = 0.045 if is_portrait else 0.075
            pan_span = 16.0 if is_portrait else 36.0
            if zoom_dir == "in":
                sc = (1.0 / 1.10) * (1.0 + z_span * p)
                dx = (p - 0.5) * pan_span
            else:
                sc = (1.0 / 1.10) * (1.0 + z_span * (1.0 - p))
                dx = (0.5 - p) * pan_span
            cx, cy = cw / 2.0 + dx, ch / 2.0
            M = np.array([[sc, 0.0, W / 2.0 - cx * sc], [0.0, sc, H / 2.0 - cy * sc]], dtype=np.float32)
            frame = cv2.warpAffine(canvas, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            frame = cv2.multiply(frame, VIG_3, scale=1.0 / 255.0)
            if badge is not None:
                bgr, alpha = badge
                roi = frame[H - 130:H, :, :].astype(np.float32)
                frame[H - 130:H, :, :] = (roi * (1.0 - alpha) + bgr * alpha).astype(np.uint8)
            if i == mid_i:
                cv2.imwrite(str(QA_DIR / f"seg_{idx:03d}_{img_path.stem}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            pipe.stdin.write(frame.tobytes())
        pipe.stdin.close()
        pipe.wait()

    # Convert to clean MPEG-TS Annex-B
    subprocess.run([
        "ffmpeg", "-y", "-i", str(seg_mp4), "-c:v", "copy", "-bsf:v", "h264_mp4toannexb",
        "-f", "mpegts", str(seg_ts)
    ], check=True, stderr=subprocess.DEVNULL)
    return idx, kind, dur_s

# ==============================================================================
# EXACT 375.40s TIMELINE LOCKED 1:1 TO v2_beats.json SPOKEN TIMESTAMPS!
# ==============================================================================
TIMELINE = [
    # Beat 1 (0.0 -> 10.5 = 10.5s): Hook — equipe de £1 + peça banida + Ferrari
    ("rem",   REM / "s01_hook_noir.mp4", 6.5, ""),
    ("broll", BROLL / "broll_grid_start.mp4", 4.0, "TEMPORADA 2009  A BRECHA BANIDA", 1.0),

    # Beat 2 (10.5 -> 21.0 = 10.5s): Carro branco sem patrocinador em Melbourne
    ("photo", RAW / "brawn_bgp001_1.jpg", 5.5, "BRAWN BGP 001  CARRO BRANCO SEM PATROCINIO", "in"),
    ("broll", BROLL / "broll_grid_start.mp4", 5.0, "MELBOURNE  MARCO DE 2009", 6.0),

    # Beat 3 (21.0 -> 35.5 = 14.5s): Turn — brecha FIA, Barrichello, £1 -> £110M
    ("rem",   REM / "s02_turn_collage.mp4", 8.0, ""),
    ("photo", RAW / "rubens_barrichello.jpg", 6.5, "RUBENS BARRICHELLO  PECA CHAVE EM 2009", "in"),

    # Beat 4 (35.5 -> 74.0 = 38.5s): Dez 2008, crise, Honda sai, 700 empregos Brackley, carro 2009 pronto
    ("rem",   REM / "s03_honda_2008.mp4", 8.0, ""),
    ("photo", RAW / "honda_2008.jpg", 10.5, "HONDA RA108  SAIDA IMEDIATA EM DEZ 2008", "in"),
    ("broll", BROLL / "broll_pitstop.mp4", 10.0, "BRACKLEY  700 ENGENHEIROS EM RISCO", 4.0),
    ("photo", RAW / "brawn_bgp001_2.jpg", 10.0, "PROJETO DE 2009 JA ESTAVA PRONTO", "out"),

    # Beat 5 (74.0 -> 94.5 = 20.5s): Ross Brawn compra equipe por £1 -> Nasce Brawn GP
    ("photo", RAW / "ross_brawn.jpg", 10.0, "ROSS BRAWN  ESTRATEGISTA DE BRACKLEY", "in"),
    ("rem",   REM / "s04_buyout_1pound.mp4", 10.5, ""),

    # Beat 6 (94.5 -> 115.5 = 21.0s): Sem motor -> Mercedes V8 adaptado na garagem
    ("photo", RAW / "mercedes_w01.jpg", 10.5, "ACORDO EMERGENCIAL COM A MERCEDES-BENZ", "in"),
    ("broll", BROLL / "broll_pitstop.mp4", 10.5, "ADAPTACAO DO MOTOR V8 NA GARAGEM", 7.0),

    # Beat 7 (115.5 -> 163.0 = 47.5s): Regulamento 2009 -> Brecha 2 linhas -> Difusor Duplo
    ("photo", RAW / "brawn_bgp001_2.jpg", 11.5, "REVOLUCAO AERODINAMICA DA FIA EM 2009", "in"),
    ("rem",   REM / "s05_diffuser_blueprint.mp4", 13.0, ""),
    ("broll", BROLL / "broll_rain_race_1.mp4", 11.0, "ADERENCIA BRUTAL NAS CURVAS DE ALTA", 2.0),
    ("rem",   REM / "s05_diffuser_blueprint.mp4", 12.0, ""),

    # Beat 8 (163.0 -> 184.5 = 21.5s): Testes Barcelona — paddock em choque, ritmo real
    ("rem",   REM / "s06_barcelona_shock.mp4", 11.0, ""),
    ("photo", RAW / "brawn_bgp001_1.jpg", 10.5, "BARCELONA 2009  RITMO REAL DE CORRIDA", "out"),

    # Beat 9 (184.5 -> 211.0 = 26.5s): 29 Mar 2009 Melbourne — pole + dobradinha 1-2 Button & Barrichello
    ("broll", BROLL / "broll_grid_start.mp4", 9.0, "GP DA AUSTRALIA  29 MAR 2009", 0.5),
    ("photo", RAW / "jenson_button.jpg", 9.0, "JENSON BUTTON  POLE E VITORIA NA ESTREIA", "in"),
    ("photo", RAW / "rubens_barrichello.jpg", 8.5, "RUBENS BARRICHELLO  DOBRADINHA 1-2", "out"),

    # Beat 10 (211.0 -> 240.0 = 29.0s): Protesto Ferrari/Red Bull/Renault -> Tribunal Paris 15 Abr 2009 Legal (banido 2011)
    ("photo", RAW / "redbull_rb5.jpg", 9.5, "PROTESTO: FERRARI, RED BULL E RENAULT", "in"),
    ("rem",   REM / "s07_fia_rackfocus.mp4", 11.0, ""),
    ("photo", RAW / "ross_brawn.jpg", 8.5, "15 ABR 2009  FIA DECLARA DIFUSOR LEGAL", "out"),

    # Beat 11 (240.0 -> 254.5 = 14.5s): Button vence 6 das primeiras 7 corridas
    ("rem",   REM / "s08_button_6of7.mp4", 8.5, ""),
    ("photo", RAW / "brawn_bgp001_2.jpg", 6.0, "6 VITORIAS NAS PRIMEIRAS 7 CORRIDAS", "in"),

    # Beat 12 (254.5 -> 271.5 = 17.0s): Sem dinheiro -> Red Bull de Vettel encosta -> pressão na garagem
    ("photo", RAW / "redbull_rb5.jpg", 9.0, "RED BULL DE VETTEL APROXIMA NO MEIO DO ANO", "out"),
    ("broll", BROLL / "broll_pitstop.mp4", 8.0, "SEM VERBA PARA GRANDES ATUALIZACOES", 9.0),

    # Beat 13 (271.5 -> 296.5 = 25.0s): Rubens Barrichello -> Valência 100ª vitória do Brasil + Monza 1-2
    ("rem",   REM / "s09_barrichello_100.mp4", 9.5, ""),
    ("photo", RAW / "rubens_barrichello.jpg", 8.0, "VALENCIA 2009  100a VITORIA BRASILEIRA", "in"),
    ("photo", RAW / "brawn_bgp001_2.jpg", 7.5, "MONZA 2009  ULTIMA DOBRADINHA DA BRAWN", "out"),

    # Beat 14 (296.5 -> 325.5 = 29.0s): Interlagos tempestade -> pole Barrichello -> furo -> Button campeão 14º->5º
    ("photo", RAW / "interlagos_2009.jpg", 6.5, "INTERLAGOS  PENULTIMA ETAPA DE 2009", "in"),
    ("broll", BROLL / "broll_rain_race_2.mp4", 9.5, "INTERLAGOS  TEMPESTADE NO CLASSIFICATORIO", 2.0),
    ("rem",   REM / "s10_interlagos_rackfocus.mp4", 7.5, ""),
    ("photo", RAW / "jenson_button.jpg", 5.5, "BUTTON DE 14o PARA 5o  CAMPEAO MUNDIAL", "out"),

    # Beat 15 (325.5 -> 364.5 = 39.0s): Payoff — 8 vitórias, 172 pts, 100% títulos, venda Mercedes £110M
    ("rem",   REM / "s11_payoff_110m.mp4", 10.0, ""),
    ("photo", RAW / "brawn_bgp001_1.jpg", 9.5, "8 VITORIAS  172 PONTOS  100% DE TITULOS", "in"),
    ("photo", RAW / "mercedes_w01.jpg", 10.5, "16 NOV 2009  MERCEDES COMPRA 75,1% POR 110M", "out"),
    ("broll", BROLL / "broll_grid_start.mp4", 9.0, "O NASCIMENTO DA DINASTIA MERCEDES", 3.0),

    # Beat 16 (364.5 -> 375.4 = 10.9s): Outro CTA
    ("rem",   REM / "s12_outro_cta.mp4", 10.9, ""),
]

def main():
    total = sum(x[2] for x in TIMELINE)
    print(f"Building {len(TIMELINE)} beat-locked segments (total={total:.2f}s) with 2 workers...", flush=True)
    with ProcessPoolExecutor(max_workers=2) as ex:
        for idx, kind, dur_s in ex.map(process_segment, enumerate(TIMELINE)):
            print(f"[{idx+1:02d}/{len(TIMELINE)}] {kind:<5} {dur_s:5.2f}s OK", flush=True)

    # Build photo framing QA contact sheet so we visually verify ZERO cropped faces!
    qa_imgs = sorted(QA_DIR.glob("seg_*.jpg"))
    if qa_imgs:
        cols, tw, th = 4, 480, 270
        rows = (len(qa_imgs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * th), (12, 12, 12))
        for i, p in enumerate(qa_imgs):
            im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            r_i, c_i = divmod(i, cols)
            sheet.paste(im, (c_i * tw, r_i * th))
        sheet.save(BASE / "03_assets_e_qa/photo_framing_qa.jpg", quality=88)
        print(f"Saved photo_framing_qa.jpg ({len(qa_imgs)} shots)", flush=True)

    ts_list = "|".join(str(TS_DIR / f"seg_{i:03d}.ts") for i in range(len(TIMELINE)))
    subprocess.run([
        "ffmpeg", "-y", "-i", f"concat:{ts_list}", "-i", str(AUDIO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-bsf:v", "h264_metadata=aud=insert",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
        str(OUT)
    ], check=True, stderr=subprocess.DEVNULL)

    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(OUT)]).decode().strip())
    print(f"\n[MASTER V2 DONE] {OUT} | duration={dur:.2f}s | size={OUT.stat().st_size/1024/1024:.1f} MB", flush=True)

if __name__ == "__main__":
    main()
