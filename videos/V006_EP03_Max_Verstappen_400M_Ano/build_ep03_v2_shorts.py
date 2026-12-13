#!/usr/bin/env python3
"""Build the 3 Revised EP03 V2 Standalone 9:16 Shorts:
- Gemini 3.8 Flash TTS (Algenib, pure PT-BR text — ZERO director prompt leak!)
- Raised Mobile Safe-Zone Captions (y=1230, CTA y=1430 — zero YouTube Shorts UI clipping!)
- Brand-new VOX + Naomi Cookbook Remotion scenes + clean 0:965 cropped B-rolls/photos
"""
import base64
import json
import re
import subprocess
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/antigravity/f1-channel-factory")
BASE = ROOT / "videos/V006_EP03_Max_Verstappen_400M_Ano"
AUDIO_DIR = BASE / "05_shorts_9x16/audio_v2_g38"
OUT_DIR = BASE / "05_shorts_9x16/v2_vox_g38"
QA_DIR = BASE / "03_assets_e_qa/shorts_qa_v2"
REM = BASE / "03_assets_e_qa/remotion_vox_v2"
PH = BASE / "03_assets_e_qa/real_photos"
SEGS = Path("/tmp/ep03_v2_segs")
BGM = ROOT / "videos/V004_EP01_Brawn_GP_2009_1_Libra/02_roteiro_e_audio/ep01_bgm_bed.wav"

for d in (AUDIO_DIR, OUT_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1080, 1920, 30
VOICE = "Algenib"
MODEL = "gemini-3.8-flash-tts"

SHORTS = [
    {
        "slug": "EP03_V2_Short01_O_Jato_de_50M_de_Max_Verstappen_9x16",
        "title": "O Jato de US$ 50M de Max Verstappen",
        "on_screen_hook": "FALCON 8X • US$ 50M",
        "kicker": "O JATO PARTICULAR DE MAX VERSTAPPEN",
        "bgm_offset": 40.0,
        "tts_text": (
            "Você gastaria 270 milhões de reais em um jato particular só para não dormir em hotel? "
            "Foi exatamente o que Max Ferstápen fez em fevereiro de 2025. "
            "Ele vendeu o antigo Fálcon 900 que já havia pertencido ao bilionário Ríchard Brênson e comprou um Dassô Fálcon 8 Xis avaliado em 50 milhões de dólares. "
            "O jato tem três turbinas, autonomia de quase 12 mil quilômetros sem escalas e leva a matrícula Pê Agá Ú Tê Éle, em referência ao lema dele, Anlísh de Láion. "
            "Só para manter essa máquina no ar, o custo chega a 14 mil dólares por hora de voo. "
            "Para Ferstápen, não é luxo: é a forma mais rápida de dormir na própria cama em Mônaco depois da bandeirada. "
            "Agora me diz..."
        ),
        "beats": [
            (0.00, 0.22, "seg",   SEGS / "seg_002.mp4"),
            (0.22, 0.42, "photo", PH / "11_falcon_900ex_jet.jpg"),
            (0.42, 0.68, "rem",   REM / "vx06_cookbook_gridmat_falcon.mp4"),
            (0.68, 0.86, "rem",   REM / "vx07_cookbook_bigwords_flight.mp4"),
            (0.86, 1.00, "seg",   SEGS / "seg_028.mp4"),
        ],
    },
    {
        "slug": "EP03_V2_Short02_Por_Que_Verstappen_Paga_Zero_Imposto_9x16",
        "title": "Por Que Verstappen Paga 0% de Imposto",
        "on_screen_hook": "MÔNACO LEGAL",
        "kicker": "COMO FUNCIONA O IMPOSTO ZERO EM MÔNACO",
        "bgm_offset": 110.0,
        "tts_text": (
            "Como Max Ferstápen ganha 400 milhões de reais por ano na Fórmula Um e paga zero por cento de imposto de renda? "
            "Segundo a Forbes, ele recebeu 76 milhões de dólares em uma única temporada pela Red Bull, somando salário base e bônus. "
            "Se morasse na Holanda, quase metade desse valor iria embora em impostos. "
            "Mas desde os 18 anos, Ferstápen vive legalmente em Fontviêie, no Principado de Mônaco. "
            "Diferente de cidadãos franceses, estrangeiros residentes em Mônaco não pagam imposto de renda pessoal. "
            "Na prática, o endereço deixa dezenas de milhões de dólares extras no bolso dele todo ano — tudo dentro da lei. "
            "E é por isso que eu te pergunto..."
        ),
        "beats": [
            (0.00, 0.22, "rem",   REM / "vx01_vox_paper_hook.mp4"),
            (0.22, 0.44, "seg",   SEGS / "seg_011.mp4"),
            (0.44, 0.64, "photo", PH / "06_monaco_fontvieille.jpg"),
            (0.64, 0.86, "rem",   REM / "vx04_vox_monaco_map.mp4"),
            (0.86, 1.00, "seg",   SEGS / "seg_015.mp4"),
        ],
    },
    {
        "slug": "EP03_V2_Short03_Em_2012_Jos_Deixou_Max_num_Posto_9x16",
        "title": "Em 2012, Jos Deixou Max num Posto",
        "on_screen_hook": "14 ANOS • SARNO",
        "kicker": "A INFÂNCIA QUE MOLDOU MAX VERSTAPPEN",
        "bgm_offset": 200.0,
        "tts_text": (
            "Você sabia que o pai de Max Ferstápen deixou o próprio filho em um posto de gasolina na Itália depois de uma batida no kart? "
            "Aconteceu em 2012, em Sarno, quando Max era apenas um adolescente. "
            "Ele tentou uma ultrapassagem precipitada, bateu e jogou fora uma corrida que estava ganha. "
            "Furioso, Jos Ferstápen parou a van em um posto na beira da estrada, mandou Max descer e ficou uma semana inteira sem falar com ele. "
            "Anos depois, o próprio Max confirmou a história e disse que aquele choque mudou sua cabeça pra sempre. "
            "Hoje, com patrimônio de 250 milhões de dólares, ele continua vivendo focado apenas na próxima volta rápida. "
            "Agora me responde..."
        ),
        "beats": [
            (0.00, 0.26, "rem",   REM / "vx11_cookbook_printcutaway_sarno.mp4"),
            (0.26, 0.46, "photo", PH / "22_karting_race_italy.jpg"),
            (0.46, 0.64, "photo", BASE / "03_assets_e_qa/real_photos_people/jos_commons_2.jpg"),
            (0.64, 0.82, "photo", PH / "24_verstappen_toro_rosso.jpg"),
            (0.82, 1.00, "rem",   REM / "vx02_cookbook_titlestack.mp4"),
        ],
    },
]

SPELL_FIXES = [
    (r"\bF[áa]lcon\b", "Falcon"),
    (r"\bDass[ôo]\b", "Dassault"),
    (r"\b8\s+Xis\b", "8X"),
    (r"\bR[íi]chard\s+Br[êe]nson\b", "Richard Branson"),
    (r"\bAnl[íi]sh\s+de\s+L[áa]ion\b", "Unleash the Lion"),
    (r"\bP[êe]\s+Ag[áa]\s+[ÚU]\s+T[êe]\s+[ÉE]le\b", "PH-UTL"),
    (r"\bFontvi[êe]ie\b", "Fontvieille"),
    (r"\bF[óo]rmula\s+Um\b", "F1"),
    (r"\bRed\s+B[ou]ll?\b", "Red Bull"),
    (r"\bFerst[áa]pp?en\b", "Verstappen"),
    (r"\bVerst[áa]ppen\b", "Verstappen"),
    (r"\bJ[óo]ss?\b", "Jos"),
    (r"\bIM[ÔO]NICO\b", "em Mônaco"),
    (r"\bAVANHO\b", "a van"),
    (r"\buma\s+dolecente\b", "um adolescente"),
]


def load_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("GEMINI_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("GEMINI_API_KEY not found")


def synth_audio(spec, api_key: str):
    slug = spec["slug"]
    raw_f = AUDIO_DIR / f"{slug}.raw"
    vwav = AUDIO_DIR / f"{slug}_voice.wav"
    mwav = AUDIO_DIR / f"{slug}_mix.wav"
    if not mwav.exists() or mwav.stat().st_size < 50_000:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": spec["tts_text"]}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
            },
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        raw_bytes = base64.b64decode(res["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        raw_f.write_bytes(raw_bytes)
        in_args = ["-i", str(raw_f)] if raw_bytes[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw_f)]
        subprocess.run([
            "ffmpeg", "-y", *in_args,
            "-af", "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,apad=pad_dur=0.28,loudnorm=I=-15:TP=-1.5:LRA=7",
            "-ar", "48000", "-ac", "2", str(vwav)
        ], check=True, stderr=subprocess.DEVNULL)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(vwav)]).decode().strip())
        fc = (
            f"[1:a]atrim=start={spec['bgm_offset']:.2f}:duration={dur:.2f},asetpts=PTS-STARTPTS,"
            f"volume=0.14,afade=t=in:st=0:d=0.4,afade=t=out:st={max(0.2, dur-0.5):.2f}:d=0.5[bg];"
            f"[0:a][bg]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.3:LRA=5[out]"
        )
        subprocess.run(["ffmpeg", "-y", "-i", str(vwav), "-i", str(BGM), "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(mwav)], check=True, stderr=subprocess.DEVNULL)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(mwav)]).decode().strip())
    print(f"[G3.8 SHORT AUDIO OK] {slug} | {dur:.2f}s", flush=True)
    return mwav, dur


def transcribe(wav: Path, slug: str):
    out = AUDIO_DIR / f"{slug}_words.json"
    if out.exists():
        return json.loads(out.read_text(encoding="utf-8"))
    from faster_whisper import WhisperModel
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
    model = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=2)
    segs, _ = model.transcribe(np.frombuffer(raw, dtype=np.float32), language="pt", beam_size=1, word_timestamps=True)
    words = [{"start": round(float(w.start), 3), "end": round(float(w.end), 3), "word": w.word.strip()} for s in segs for w in (s.words or [])]
    out.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    return words


def load_font(sz: int):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", sz)


FONT_PILL = load_font(26)
FONT_HOOK = load_font(74)
FONT_KICK = load_font(34)
FONT_CAP = load_font(56)
FONT_CTA = load_font(30)


def clean_chunk(raw_words):
    joined = " ".join(w["word"] for w in raw_words)
    for pat, rep in SPELL_FIXES:
        joined = re.sub(pat, rep, joined, flags=re.I)
    parts = joined.split()
    t0, t1 = raw_words[0]["start"], raw_words[-1]["end"]
    span = max(0.1, t1 - t0)
    return [{"word": p, "start": t0 + span * (i / max(1, len(parts))), "end": t0 + span * ((i + 1) / max(1, len(parts)))} for i, p in enumerate(parts)]


def build_chunks(words):
    chunks, buf = [], []
    for w in words:
        if not w["word"]:
            continue
        buf.append(w)
        if len(buf) >= 3 or (sum(len(x["word"]) for x in buf) + len(buf)) >= 21 or (w["word"][-1] in ".!?,;:" and len(buf) >= 2):
            chunks.append({"start": buf[0]["start"], "end": buf[-1]["end"], "words": clean_chunk(buf)})
            buf = []
    if buf:
        chunks.append({"start": buf[0]["start"], "end": buf[-1]["end"], "words": clean_chunk(buf)})
    for i in range(len(chunks) - 1):
        if 0 < chunks[i + 1]["start"] - chunks[i]["end"] < 0.35:
            chunks[i]["end"] = chunks[i + 1]["start"]
    return chunks


def render_top(hook: str, kicker: str, is_hook: bool):
    pil = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil, "RGBA")
    for y in range(400):
        d.line([(0, y), (W, y)], fill=(7, 8, 10, int(218 * (1.0 - y / 400.0) ** 0.72)))
    pill = "SOB A VISEIRA  •  FÓRMULA 1"
    pb = d.textbbox((0, 0), pill, font=FONT_PILL)
    px0 = (W - (pb[2] - pb[0] + 46)) // 2
    d.rounded_rectangle([px0, 88, px0 + pb[2] - pb[0] + 46, 88 + pb[3] - pb[1] + 20], radius=8, fill=(217, 35, 41, 240))
    d.text((px0 + 23, 96), pill, font=FONT_PILL, fill=(255, 255, 255, 255))
    if is_hook:
        bb = d.textbbox((0, 0), hook, font=FONT_HOOK)
        lw, lh = bb[2] - bb[0], bb[3] - bb[1]
        lx, ly = (W - lw) // 2, 180
        d.rounded_rectangle([lx - 34, ly - 16, lx + lw + 34, ly + lh + 24], radius=12, fill=(7, 8, 10, 225), outline=(255, 212, 0, 255), width=4)
        d.text((lx + 3, ly + 3), hook, font=FONT_HOOK, fill=(0, 0, 0, 220))
        d.text((lx, ly), hook, font=FONT_HOOK, fill=(255, 212, 0, 255))
    else:
        bb = d.textbbox((0, 0), kicker, font=FONT_KICK)
        kw, kh = bb[2] - bb[0], bb[3] - bb[1]
        kx, ky = (W - kw) // 2, 186
        d.rectangle([kx - 22, ky - 10, kx + kw + 22, ky + kh + 14], fill=(7, 8, 10, 195))
        d.rectangle([kx - 22, ky - 10, kx - 15, ky + kh + 14], fill=(255, 212, 0, 255))
        d.text((kx, ky), kicker, font=FONT_KICK, fill=(239, 233, 220, 255))
    arr = np.array(pil, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0


def render_cta():
    pil = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil, "RGBA")
    txt = "▶  DOCUMENTÁRIO COMPLETO NO CANAL"
    bb = d.textbbox((0, 0), txt, font=FONT_CTA)
    x0 = (W - (bb[2] - bb[0] + 52)) // 2
    d.rounded_rectangle([x0, 24, x0 + bb[2] - bb[0] + 52, 24 + bb[3] - bb[1] + 26], radius=12, fill=(217, 35, 41, 235), outline=(255, 212, 0, 255), width=3)
    d.text((x0 + 26, 35), txt, font=FONT_CTA, fill=(255, 255, 255, 255))
    arr = np.array(pil, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0


def render_cap(chunk, rel_t: float):
    pil = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil, "RGBA")
    words, gap, widths = chunk["words"], 18, []
    for w in words:
        t_up = w["word"].upper()
        bb = d.textbbox((0, 0), t_up, font=FONT_CAP)
        widths.append((t_up, bb[2] - bb[0], bb[3] - bb[1]))
    tot = sum(x[1] for x in widths) + gap * (len(widths) - 1)
    mh = max(x[2] for x in widths)
    bx0, bx1 = max(36, (W - tot) // 2 - 32), min(W - 36, (W + tot) // 2 + 32)
    d.rounded_rectangle([bx0, 60, bx1, 60 + mh + 40], radius=14, fill=(7, 8, 10, 218))
    xc, yt = (W - tot) // 2, 76
    ai = max([i for i, w in enumerate(words) if rel_t >= w["start"] - 0.03] or [0])
    for idx, (t_up, ww, _) in enumerate(widths):
        col = (255, 212, 0, 255) if idx == ai else (246, 244, 238, 255)
        d.text((xc + 3, yt + 3), t_up, font=FONT_CAP, fill=(0, 0, 0, 230))
        d.text((xc, yt), t_up, font=FONT_CAP, fill=col)
        xc += ww + gap
    arr = np.array(pil, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0


def blend(canvas, bgr, alpha, y0: int):
    h = bgr.shape[0]
    roi = canvas[y0:y0 + h, :, :].astype(np.float32)
    canvas[y0:y0 + h, :, :] = (roi * (1.0 - alpha) + bgr * alpha).astype(np.uint8)


class BeatSrc:
    def __init__(self, kind: str, path: Path, nf: int):
        self.kind, self.nf, self.cap, self.last, self.canvas = kind, max(1, nf), None, None, None
        if kind in ("rem", "seg"):
            self.cap = cv2.VideoCapture(str(path))
        else:
            im = cv2.imread(str(path))
            ih, iw = im.shape[:2]
            cw, ch = int(1920 * 1.10), int(1080 * 1.10)
            sc = max(cw / iw, ch / ih)
            bg = cv2.resize(im, (int(iw * sc), int(ih * sc)), interpolation=cv2.INTER_AREA)
            by0 = max(0, min(bg.shape[0] - ch, int((bg.shape[0] - ch) * 0.15)))
            bx0 = max(0, (bg.shape[1] - cw) // 2)
            self.canvas = np.clip(bg[by0:by0 + ch, bx0:bx0 + cw].astype(np.float32) * 1.04 - 4.0, 0, 255).astype(np.uint8)

    def read(self, i: int):
        if self.kind in ("rem", "seg"):
            ok, fr = self.cap.read()
            if ok:
                self.last = fr
                return fr
            return self.last
        p = i / max(1, self.nf - 1)
        ch, cw = self.canvas.shape[:2]
        z = (1.0 / 1.10) * (1.0 + 0.08 * p)
        M = np.array([[z, 0.0, 960.0 - (cw / 2.0 + (p - 0.5) * 28.0) * z], [0.0, z, 540.0 - (ch / 2.0) * z]], dtype=np.float32)
        return cv2.warpAffine(self.canvas, M, (1920, 1080), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def close(self):
        if self.cap:
            self.cap.release()


def render_short(args):
    spec, mwav, dur, words = args
    slug = spec["slug"]
    nf = int(round(dur * FPS))
    out_mp4 = OUT_DIR / f"{slug}.mp4"
    tmp_vid = Path(f"/tmp/{slug}_novid.mp4")

    chunks = build_chunks(words)
    t_hook = render_top(spec["on_screen_hook"], spec["kicker"], True)
    t_kick = render_top(spec["on_screen_hook"], spec["kicker"], False)
    cta = render_cta()

    beats = [(int(round(p0 * nf)), int(round(p1 * nf)), k, BeatSrc(k, path, int(round((p1 - p0) * nf)))) for p0, p1, k, path in spec["beats"]]
    pipe = subprocess.Popen([
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(FPS), "-i", "-",
        "-frames:v", str(nf), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(tmp_vid)
    ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    ck, cv_ov, qaf = None, None, {}
    qtargets = {int(nf * p) for p in (0.04, 0.25, 0.50, 0.74, 0.93)}
    for fi in range(nf):
        rt = fi / float(FPS)
        bk, bs, bl = beats[-1][2], beats[-1][3], 0
        for f0, f1, k, bobj in beats:
            if f0 <= fi < f1:
                bk, bs, bl = k, bobj, fi - f0
                break
        src = bs.read(bl)
        sm = cv2.resize(src, (270, 152), interpolation=cv2.INTER_AREA)
        amb = (cv2.GaussianBlur(sm[:, 92:178], (15, 15), 0).astype(np.float32) * 0.34).astype(np.uint8)
        bg = cv2.resize(amb, (W, H), interpolation=cv2.INTER_LINEAR)

        # RAISED SAFE-ZONE GEOMETRY (zero YouTube Shorts UI clipping!)
        if bk == "rem":
            fg, y_fg, fh = cv2.resize(src, (W, 608), interpolation=cv2.INTER_AREA), 500, 608
        else:
            fg, y_fg, fh = cv2.resize(src[0:965, 340:1580], (W, 820), interpolation=cv2.INTER_AREA), 395, 820
        bg[y_fg:y_fg + fh, :, :] = fg
        bg[y_fg - 3:y_fg, :, :] = (41, 35, 217)
        bg[y_fg + fh:y_fg + fh + 3, :, :] = (41, 35, 217)

        tb, ta = t_hook if rt < 2.8 else t_kick
        blend(bg, tb, ta, 0)
        for ci, ch in enumerate(chunks):
            if ch["start"] <= rt <= ch["end"]:
                wi = max([i for i, w in enumerate(ch["words"]) if rt >= w["start"] - 0.03] or [0])
                if (ci, wi) != ck:
                    ck, cv_ov = (ci, wi), render_cap(ch, rt)
                blend(bg, cv_ov[0], cv_ov[1], 1230)
                break
        if rt >= dur - 3.8:
            blend(bg, cta[0], cta[1], 1430)
        if fi in qtargets:
            qaf[fi] = bg.copy()
        pipe.stdin.write(bg.tobytes())

    for _, _, _, bobj in beats:
        bobj.close()
    pipe.stdin.close()
    pipe.wait()

    subprocess.run([
        "ffmpeg", "-y", "-i", str(tmp_vid), "-i", str(mwav), "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(out_mp4)
    ], check=True, stderr=subprocess.DEVNULL)
    tmp_vid.unlink(missing_ok=True)

    ordered = [qaf[k] for k in sorted(qaf.keys())]
    strip = Image.new("RGB", (270 * len(ordered), 480), (10, 10, 10))
    for i, fr in enumerate(ordered):
        strip.paste(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((270, 480), Image.Resampling.LANCZOS), (i * 270, 0))
    strip.save(QA_DIR / f"{slug}_qa.jpg", quality=88)
    print(f"[EP03 V2 SHORT DONE] {out_mp4.name} | {dur:.2f}s | {out_mp4.stat().st_size/1024/1024:.1f} MB", flush=True)


def main():
    api_key = load_key()
    jobs = []
    for spec in SHORTS:
        mwav, dur = synth_audio(spec, api_key)
        words = transcribe(mwav, spec["slug"])
        jobs.append((spec, mwav, dur, words))
    with ProcessPoolExecutor(max_workers=2) as ex:
        list(ex.map(render_short, jobs))


if __name__ == "__main__":
    main()
