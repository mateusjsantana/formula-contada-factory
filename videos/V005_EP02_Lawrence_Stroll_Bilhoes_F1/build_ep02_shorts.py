#!/usr/bin/env python3
"""Build the 3 Skill-Validated (yt-shorts + hookscore + title.py 100/100) Standalone 9:16 Shorts for EP02 (Lawrence Stroll)."""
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
BASE = ROOT / "videos/V005_EP02_Lawrence_Stroll_Bilhoes_F1"
AUDIO_DIR = BASE / "05_shorts_9x16/audio_v1"
OUT_DIR = BASE / "05_shorts_9x16"
QA_DIR = BASE / "03_assets_e_qa/shorts_qa"
REM = BASE / "03_assets_e_qa/remotion_clips"
PH = BASE / "03_assets_e_qa/real_photos"
SEGS = Path("/tmp/ep02_segs")
BGM = ROOT / "videos/V004_EP01_Brawn_GP_2009_1_Libra/02_roteiro_e_audio/ep01_bgm_bed.wav"

for d in (AUDIO_DIR, OUT_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1080, 1920, 30
VOICE = "Algenib"
MODEL = "gemini-2.5-flash-preview-tts"
DIRECTOR = (
    "Narre em português do Brasil com tom grave, envolvente e ritmo ágil de documentário investigativo de Fórmula 1 "
    "para vídeo curto vertical, com dicção clara 100% brasileira e sem sotaque inglês: "
)

SHORTS = [
    {
        "slug": "EP02_Short01_Quanto_Custou_Colocar_Stroll_na_F1_9x16",
        "title": "Quanto Custou Colocar Stroll na F1?",
        "on_screen_hook": "US$ 80 MILHÕES",
        "kicker": "A CONTA DE LANCE STROLL NA F1",
        "bgm_offset": 120.0,
        "tts_text": (
            "Você pagaria 80 milhões de dólares para colocar seu filho na Fórmula Um aos 18 anos? "
            "Foi exatamente essa a aposta de Lórens Stról. Para preparar Lânce Stról, ele investiu diretamente na Prêma, a equipe mais forte da Fórmula Três europeia, "
            "contratou engenheiros exclusivos e bancou testes privados com carros antigos de Fórmula Um pelo mundo inteiro. "
            "Quando Lânce estreou na Uíliams em 2017, a conta já passava de 80 milhões de dólares. "
            "Mas quando a Uíliams afundou em 2018, Lórens parou de alugar assentos — e comprou uma equipe inteira da Fórmula Um. "
            "Agora me responde..."
        ),
        "beats": [
            (0.00, 0.20, "photo", PH / "25_lance_stroll_face.jpg"),
            (0.20, 0.42, "photo", PH / "09_lance_stroll_williams_2017.jpg"),
            (0.42, 0.70, "rem",   REM / "e04_lance_80m_bill.mp4"),
            (0.70, 0.85, "photo", PH / "10_lance_stroll_williams_2018.jpg"),
            (0.85, 1.00, "seg",   SEGS / "seg_003.mp4"),
        ],
    },
    {
        "slug": "EP02_Short02_O_Iate_de_200M_de_Lawrence_Stroll_9x16",
        "title": "O Iate de US$ 200M do Dono da Aston",
        "on_screen_hook": "20M POR ANO",
        "kicker": "O LUXO DO DONO DA ASTON MARTIN F1",
        "bgm_offset": 60.0,
        "tts_text": (
            "Você sabe quanto custa por ano manter o superiate de 200 milhões de dólares do dono da Éston Mártin na Fórmula Um? "
            "Antes de comprar uma escuderia, o canadense Lórens Stról fez bilhões levando a Tómi Rilfíguer e a Máicol Córs ao topo da moda mundial. "
            "Ele teve até circuito próprio no Canadá, uma lendária Ferrari 250 Gê Tê Ó e circula no superiate Fêith, de 80 metros, entregue em 2025. "
            "Só para manter esse barco navegando, a conta chega a 20 milhões de dólares por ano. "
            "Detalhe curioso: o Fêith anterior dele foi vendido para outro pai bilionário do grid, Máicol Latífi. "
            "E é por isso que eu te pergunto..."
        ),
        "beats": [
            (0.00, 0.22, "seg",   SEGS / "seg_012.mp4"),
            (0.22, 0.44, "rem",   REM / "e02_fashion_fortune.mp4"),
            (0.44, 0.62, "photo", PH / "06_ferrari_250_gto.jpg"),
            (0.62, 0.86, "rem",   REM / "e03_faith_yacht_stats.mp4"),
            (0.86, 1.00, "photo", PH / "08_monaco_superyachts.jpg"),
        ],
    },
    {
        "slug": "EP02_Short03_Como_90M_Viraram_3_2_Bilhoes_na_F1_9x16",
        "title": "Como £90M Viraram US$ 3,2 Bi na F1",
        "on_screen_hook": "ELE LUCROU TUDO",
        "kicker": "O GOLPE BILIONÁRIO DE LAWRENCE STROLL",
        "bgm_offset": 240.0,
        "tts_text": (
            "Como uma equipe falida de 90 milhões de libras virou um império de 3,2 bilhões de dólares na Fórmula Um? "
            "Em agosto de 2018, Lórens Stról comprou a Fórce Índia em falência exatamente seis meses antes de Dráive tu Surváive estrear na Netflix. "
            "Depois rebatizou a equipe como Éston Mártin, ergueu uma fábrica de 200 milhões em Sílverstone e contratou Fernando Alonso e Êidrian Níui. "
            "Resultado: em 2024 o consórcio levantou 632 milhões de libras vendendo fatias da equipe, e a Forbes avaliou a Éston Mártin em 3,2 bilhões de dólares. "
            "A fortuna pessoal de Stról saltou de 2,4 para 3,8 bilhões. "
            "A piada do padóque virou lucro bilionário — e agora você já sabe..."
        ),
        "beats": [
            (0.00, 0.22, "rem",   REM / "e05_force_india_90m.mp4"),
            (0.22, 0.40, "seg",   SEGS / "seg_025.mp4"),
            (0.40, 0.58, "rem",   REM / "e08_adrian_newey_30m.mp4"),
            (0.58, 0.82, "rem",   REM / "e09_valuation_32b.mp4"),
            (0.82, 1.00, "seg",   SEGS / "seg_031.mp4"),
        ],
    },
]

SPELL_FIXES = [
    (r"\bL[óo]rens\b", "Lawrence"),
    (r"\bLaurenz\b", "Lawrence"),
    (r"\bStr[óo]l\b", "Stroll"),
    (r"\bStral\b", "Stroll"),
    (r"\bStraw\b", "Stroll"),
    (r"\bL[âa]nce\b", "Lance"),
    (r"\b[ÉE]ston\s+M[áa]rtin\b", "Aston Martin"),
    (r"\bF[óo]rce\s+[ÍI]ndia\b", "Force India"),
    (r"\bU[íi]liams\b", "Williams"),
    (r"\bPr[êe]ma\b", "Prema"),
    (r"\bprima\b", "Prema"),
    (r"\bT[óo]mi\s+Rilf[íi]guer\b", "Tommy Hilfiger"),
    (r"\bM[áa]icol\s+C[óo]rs\b", "Michael Kors"),
    (r"\bM[áa]icol\s+Lat[íi]fi\b", "Michael Latifi"),
    (r"\bF[êe]ith\b", "Faith"),
    (r"\b[ÊE]idrian\s+N[íi]ui\b", "Adrian Newey"),
    (r"\bAdrian\s+New[eyl]+\b", "Adrian Newey"),
    (r"\bDr[áa]ive\s+tu\s+Surv[áa]ive\b", "Drive to Survive"),
    (r"\bS[íi]lverstone\b", "Silverstone"),
    (r"\b250\s+G[êe]\s+T[êe]\s+[ÓO]\b", "250 GTO"),
    (r"\bF[óo]rmula\s+Um\b", "F1"),
    (r"\bF[óo]rmula\s+Tr[êe]s\b", "F3"),
    (r"\bpad[óo]qu?io?\b", "paddock"),
]


def load_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("GEMINI_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("GEMINI_API_KEY not found")


def synth_audio(spec, api_key: str):
    slug = spec["slug"]
    pcm = AUDIO_DIR / f"{slug}.pcm"
    vwav = AUDIO_DIR / f"{slug}_voice.wav"
    mwav = AUDIO_DIR / f"{slug}_mix.wav"
    if not mwav.exists() or mwav.stat().st_size < 50_000:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": DIRECTOR + spec["tts_text"]}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
            },
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=90) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        pcm.write_bytes(base64.b64decode(res["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]))
        subprocess.run([
            "ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(pcm),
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
    print(f"[SHORT AUDIO OK] {slug} | {dur:.2f}s", flush=True)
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
FONT_HOOK = load_font(78)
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
    pil = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil, "RGBA")
    for y in range(420):
        d.line([(0, y), (W, y)], fill=(7, 8, 10, int(218 * (1.0 - y / 420.0) ** 0.72)))
    pill = "SOB A VISEIRA  •  FÓRMULA 1"
    pb = d.textbbox((0, 0), pill, font=FONT_PILL)
    px0 = (W - (pb[2] - pb[0] + 46)) // 2
    d.rounded_rectangle([px0, 92, px0 + pb[2] - pb[0] + 46, 92 + pb[3] - pb[1] + 20], radius=8, fill=(217, 35, 41, 240))
    d.text((px0 + 23, 100), pill, font=FONT_PILL, fill=(255, 255, 255, 255))
    if is_hook:
        bb = d.textbbox((0, 0), hook, font=FONT_HOOK)
        lw, lh = bb[2] - bb[0], bb[3] - bb[1]
        lx, ly = (W - lw) // 2, 188
        d.rounded_rectangle([lx - 34, ly - 16, lx + lw + 34, ly + lh + 24], radius=12, fill=(7, 8, 10, 225), outline=(255, 212, 0, 255), width=4)
        d.text((lx + 3, ly + 3), hook, font=FONT_HOOK, fill=(0, 0, 0, 220))
        d.text((lx, ly), hook, font=FONT_HOOK, fill=(255, 212, 0, 255))
    else:
        bb = d.textbbox((0, 0), kicker, font=FONT_KICK)
        kw, kh = bb[2] - bb[0], bb[3] - bb[1]
        kx, ky = (W - kw) // 2, 192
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

        if bk == "rem":
            fg, y_fg, fh = cv2.resize(src, (W, 608), interpolation=cv2.INTER_AREA), 580, 608
        else:
            fg, y_fg, fh = cv2.resize(src[0:965, 340:1580], (W, 840), interpolation=cv2.INTER_AREA), 455, 840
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
                blend(bg, cv_ov[0], cv_ov[1], 1375)
                break
        if rt >= dur - 3.8:
            blend(bg, cta[0], cta[1], 1640)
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
    print(f"[EP02 SHORT DONE] {out_mp4.name} | {dur:.2f}s | {out_mp4.stat().st_size/1024/1024:.1f} MB", flush=True)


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
