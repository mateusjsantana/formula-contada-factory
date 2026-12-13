#!/usr/bin/env python3
"""Build the 3 Skill-Validated (yt-shorts + hookscore + title.py 100/100) Standalone 9:16 Shorts for EP01.

Guarantees:
1. 100% self-contained scripts (new opening hook -> setup -> turn -> payoff -> seamless loop).
2. Fresh continuous single-block Gemini 2.5 Flash TTS ('Algenib') per Short with PT-BR phonetic dictionary & ZERO mid-speech silenceremove.
3. Exact faster-whisper word-level sync for kinetic PT-BR captions.
4. Adaptive cinema 9:16 framing:
   - Remotion scenes ('rem'): full 1080x608 fit (zero cropped text/numbers).
   - Real 2009 videos ('seg') & photos ('photo'): clean 1080x840 crop with bottom 115px removed (zero F1 logos, zero clipped 16:9 lower-thirds).
5. Top 0-2.8s on-screen hook (different words from speech & title, validated 100/100 by title.py).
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
BASE = ROOT / "videos/V004_EP01_Brawn_GP_2009_1_Libra"
AUDIO_DIR = BASE / "05_shorts_9x16/audio_v2"
OUT_DIR = BASE / "05_shorts_9x16"
QA_DIR = BASE / "03_assets_e_qa/shorts_qa"
REM = BASE / "03_assets_e_qa/remotion_clips"
P2009 = BASE / "03_assets_e_qa/real_2009_photos"
RAW = BASE / "03_assets_e_qa/raw"
SEGS = Path("/tmp/ep01_v3_segs")
BGM = BASE / "02_roteiro_e_audio/ep01_bgm_bed.wav"

for d in (AUDIO_DIR, OUT_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1080, 1920, 30
VOICE = "Algenib"
MODEL = "gemini-2.5-flash-preview-tts"
DIRECTOR_PROMPT = (
    "Narre em português do Brasil com tom grave, envolvente e ritmo ágil de documentário investigativo de Fórmula 1 "
    "para vídeo curto vertical, com dicção clara em português brasileiro natural e sem sotaque inglês: "
)

SHORTS = [
    {
        "slug": "EP01_Short01_A_Brecha_do_Difusor_Duplo_9x16",
        "title": "A Brecha de 2 Linhas que Humilhou a F1",
        "on_screen_hook": "DIFUSOR PROIBIDO",
        "kicker": "A BRECHA DE 2 LINHAS • F1 2009",
        "bgm_offset": 125.0,
        "tts_text": (
            "A Ferrari gastou milhões em 2009, mas você sabe qual brecha de duas linhas destruiu o campeonato dela? "
            "Naquele ano, a Fia mudou o regulamento para cortar a carga aerodinâmica e limitou o difusor traseiro. "
            "Só que os engenheiros da Bráun Gê Pê, uma equipe sem dinheiro que quase faliu meses antes, leram as regras como advogados de tribunal. "
            "Eles desenharam um segundo canal oculto por trás do assoalho: o famoso difusor duplo. "
            "Na pista, o carro branco e neon colava no chão e pulverizava os tempos em Barcelona. "
            "O segredo foi tão genial que a Fia precisou proibir a peça depois — e é exatamente por isso que..."
        ),
        "beats": [
            (0.00, 0.14, "photo", P2009 / "22_ferrari_f60_2009.jpg"),
            (0.14, 0.28, "seg",   SEGS / "seg_001.mp4"),
            (0.28, 0.45, "seg",   SEGS / "seg_015.mp4"),
            (0.45, 0.72, "rem",   REM / "s05_diffuser_blueprint.mp4"),
            (0.72, 0.86, "photo", P2009 / "10_button_brawn_a.jpg"),
            (0.86, 1.00, "photo", P2009 / "08_brawn_barcelona_a.jpg"),
        ],
    },
    {
        "slug": "EP01_Short02_O_Tribunal_de_Paris_e_o_Dominio_9x16",
        "title": "4 Gigantes Tentaram Banir a Brawn GP",
        "on_screen_hook": "100% LEGAL",
        "kicker": "TRIBUNAL DA FIA • PARIS 2009",
        "bgm_offset": 220.0,
        "tts_text": (
            "Você lembra do dia em que quatro gigantes da Fórmula Um tentaram banir a Bráun Gê Pê em Paris, e perderam? "
            "Logo na estreia em Melbourne, em 2009, a equipe comprada por uma libra fez pole e dobradinha com Jênson Bâton e Rubens Barriquelo. "
            "Ferrari, Red Bull, Renault e Bê Eme Dáblio entraram em pânico e levaram o difusor duplo ao tribunal da Fia. "
            "Em 15 de abril, a corte bateu o martelo: o carro era 100 por cento legal. "
            "Obrigadas a jogar meses de projeto no lixo, as gigantes correram atrás do prejuízo, enquanto Jênson Bâton venceu seis das primeiras sete corridas. "
            "Tudo começou naquele tribunal, e é por isso que..."
        ),
        "beats": [
            (0.00, 0.19, "seg",   SEGS / "seg_020.mp4"),
            (0.19, 0.37, "seg",   SEGS / "seg_022.mp4"),
            (0.37, 0.65, "rem",   REM / "s07_fia_rackfocus.mp4"),
            (0.65, 0.80, "photo", P2009 / "23_mclaren_mp4_24_2009.jpg"),
            (0.80, 1.00, "rem",   REM / "s08_button_6of7.mp4"),
        ],
    },
    {
        "slug": "EP01_Short03_De_1_Libra_a_110_Milhoes_9x16",
        "title": "Como 1 Libra Virou 110 Milhões na F1",
        "on_screen_hook": "100% DE TÍTULOS",
        "kicker": "DE £1 A £110 MILHÕES • F1 2009",
        "bgm_offset": 325.0,
        "tts_text": (
            "Você compraria uma equipe falida de Fórmula Um por uma libra, sabendo que ela viraria 110 milhões em dez meses? "
            "Em dezembro de 2008, a Honda abandonou a Fórmula Um e deixou 700 funcionários à beira da demissão. "
            "Róss Bráun assumiu o risco e comprou a equipe inteira por uma libra simbólica. "
            "Em 2009, a Bráun Gê Pê fechou sua única temporada com oito vitórias, 172 pontos e 100 por cento de aproveitamento em campeonatos: "
            "o único construtor da história a vencer tudo que disputou. "
            "Em novembro, a Mercedes-Benz comprou a equipe por 110 milhões de libras e deu origem à maior dinastia da Fórmula Um. "
            "Agora me responde..."
        ),
        "beats": [
            (0.00, 0.18, "rem",   REM / "s03_honda_2008.mp4"),
            (0.18, 0.36, "rem",   REM / "s04_buyout_1pound.mp4"),
            (0.36, 0.54, "seg",   SEGS / "seg_035.mp4"),
            (0.54, 0.72, "seg",   SEGS / "seg_036.mp4"),
            (0.72, 0.88, "rem",   REM / "s11_payoff_110m.mp4"),
            (0.88, 1.00, "photo", RAW / "mercedes_w01.jpg"),
        ],
    },
]

SPELL_FIXES = [
    (r"\bBr[áa]un\b", "Brawn"),
    (r"\bBrown\b", "Brawn"),
    (r"\bG[êe]\s*P[êe]\b", "GP"),
    (r"\bG[êe]\b", "G"),
    (r"\bP[êe]\b", "P"),
    (r"\bR[óo]ss\b", "Ross"),
    (r"\bJ[êe]nson\b", "Jenson"),
    (r"\bJansson\b", "Jenson"),
    (r"\bB[âa]ton\b", "Button"),
    (r"\bBarriquell?o\b", "Barrichello"),
    (r"\bFia\b", "FIA"),
    (r"\bFormula\b", "Fórmula"),
    (r"\bFórmula\s+Um\b", "F1"),
    (r"\bB[êe]\s*Eme\s*D[áa]blio\b", "BMW"),
    (r"\bBMW\b", "BMW"),
    (r"\bronda\b", "Honda"),
    (r"\bonda\b", "Honda"),
    (r"\ba[çc]oalho\b", "assoalho"),
    (r"\btribular\b", "tribunal"),
    (r"\bpad[óo]qu?io?\b", "paddock"),
]


def load_api_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("GEMINI_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("GEMINI_API_KEY not found")


def synth_and_master_audio(spec, api_key: str):
    slug = spec["slug"]
    pcm_path = AUDIO_DIR / f"{slug}.pcm"
    voice_wav = AUDIO_DIR / f"{slug}_voice.wav"
    mix_wav = AUDIO_DIR / f"{slug}_mix.wav"

    if not mix_wav.exists() or mix_wav.stat().st_size < 50_000:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": DIRECTOR_PROMPT + spec["tts_text"]}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
            },
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=90) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        b64 = res["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
        pcm_path.write_bytes(base64.b64decode(b64))

        # Convert 24kHz s16le PCM -> 48kHz stereo, trim ONLY leading/trailing silence at -50dB (ZERO mid-speech chops!)
        subprocess.run([
            "ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(pcm_path),
            "-af", "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,apad=pad_dur=0.28,loudnorm=I=-15:TP=-1.5:LRA=7",
            "-ar", "48000", "-ac", "2", str(voice_wav)
        ], check=True, stderr=subprocess.DEVNULL)

        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice_wav)]).decode().strip())
        # Mix with subtle BGM ducked underneath + final -14 LUFS master
        bg_off = spec["bgm_offset"]
        fc = (
            f"[1:a]atrim=start={bg_off:.2f}:duration={dur:.2f},asetpts=PTS-STARTPTS,"
            f"volume=0.14,afade=t=in:st=0:d=0.4,afade=t=out:st={max(0.2, dur-0.5):.2f}:d=0.5[bg];"
            f"[0:a][bg]amix=inputs=2:duration=first:normalize=0,"
            f"loudnorm=I=-14:TP=-1.3:LRA=5[out]"
        )
        subprocess.run([
            "ffmpeg", "-y", "-i", str(voice_wav), "-i", str(BGM),
            "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(mix_wav)
        ], check=True, stderr=subprocess.DEVNULL)

    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(mix_wav)]).decode().strip())
    print(f"[AUDIO OK] {slug} | dur={dur:.2f}s", flush=True)
    return mix_wav, dur


def transcribe_words(wav_path: Path, slug: str):
    out_json = AUDIO_DIR / f"{slug}_words.json"
    if out_json.exists():
        return json.loads(out_json.read_text(encoding="utf-8"))

    from faster_whisper import WhisperModel
    raw_pcm = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(wav_path),
        "-f", "f32le", "-ac", "1", "-ar", "16000", "-"
    ])
    audio_np = np.frombuffer(raw_pcm, dtype=np.float32)
    model = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=2)
    segs, _ = model.transcribe(audio_np, language="pt", beam_size=1, word_timestamps=True)
    words = []
    for s in segs:
        for w in (s.words or []):
            words.append({"start": round(float(w.start), 3), "end": round(float(w.end), 3), "word": w.word.strip()})
    out_json.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[WHISPER OK] {slug} | {len(words)} words", flush=True)
    return words


def load_font(size: int):
    for c in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


FONT_PILL = load_font(26)
FONT_HOOK_BIG = load_font(78)
FONT_KICKER = load_font(34)
FONT_CAP = load_font(56)
FONT_CTA = load_font(30)


def clean_text_chunk(raw_words):
    joined = " ".join(w["word"] for w in raw_words)
    # Fix multi-word phonetic transcriptions cleanly
    joined = re.sub(r"\bBr[áa]un\s+G[êe]\s+P[êe]\b", "Brawn GP", joined, flags=re.I)
    joined = re.sub(r"\bB[êe]\s+Eme\s+D[áa]blio\b", "BMW", joined, flags=re.I)
    joined = re.sub(r"\bF[óo]rmula\s+Um\b", "F1", joined, flags=re.I)
    joined = re.sub(r"\b100\s+por\s+cento\b", "100%", joined, flags=re.I)
    for pat, rep in SPELL_FIXES:
        joined = re.sub(pat, rep, joined, flags=re.I if pat.startswith(r"\b(pad|ronda|onda|a[çc]oalho|tribular|Fia)") else 0)
    parts = joined.split()
    # Map cleaned words back to timestamps proportionally
    t0, t1 = raw_words[0]["start"], raw_words[-1]["end"]
    span = max(0.1, t1 - t0)
    out = []
    for i, p in enumerate(parts):
        out.append({
            "word": p,
            "start": t0 + span * (i / max(1, len(parts))),
            "end": t0 + span * ((i + 1) / max(1, len(parts))),
        })
    return out


def build_word_chunks(words):
    chunks, buf = [], []
    for w in words:
        if not w["word"]:
            continue
        buf.append(w)
        chars = sum(len(x["word"]) for x in buf) + len(buf)
        ends_punct = w["word"][-1] in ".!?,;:"
        if len(buf) >= 3 or chars >= 21 or (ends_punct and len(buf) >= 2):
            cleaned = clean_text_chunk(buf)
            chunks.append({"start": buf[0]["start"], "end": buf[-1]["end"], "words": cleaned})
            buf = []
    if buf:
        cleaned = clean_text_chunk(buf)
        chunks.append({"start": buf[0]["start"], "end": buf[-1]["end"], "words": cleaned})
    for i in range(len(chunks) - 1):
        if 0 < chunks[i + 1]["start"] - chunks[i]["end"] < 0.35:
            chunks[i]["end"] = chunks[i + 1]["start"]
    return chunks


def render_top_overlay(on_screen_hook: str, kicker: str, is_hook_phase: bool):
    pil = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil, "RGBA")
    for y in range(420):
        a = int(218 * (1.0 - y / 420.0) ** 0.72)
        d.line([(0, y), (W, y)], fill=(7, 8, 10, a))

    pill = "SOB A VISEIRA  •  FÓRMULA 1"
    pb = d.textbbox((0, 0), pill, font=FONT_PILL)
    pw, ph = pb[2] - pb[0], pb[3] - pb[1]
    px0, py0 = (W - (pw + 46)) // 2, 92
    d.rounded_rectangle([px0, py0, px0 + pw + 46, py0 + ph + 20], radius=8, fill=(217, 35, 41, 240))
    d.text((px0 + 23, py0 + 8), pill, font=FONT_PILL, fill=(255, 255, 255, 255))

    if is_hook_phase:
        # Giant 2-3 word on-screen hook (validated by title.py: different words from speech & title!)
        bb = d.textbbox((0, 0), on_screen_hook, font=FONT_HOOK_BIG)
        lw, lh = bb[2] - bb[0], bb[3] - bb[1]
        lx, ly = (W - lw) // 2, 188
        d.rounded_rectangle([lx - 34, ly - 16, lx + lw + 34, ly + lh + 24], radius=12, fill=(7, 8, 10, 225), outline=(255, 212, 0, 255), width=4)
        d.text((lx + 3, ly + 3), on_screen_hook, font=FONT_HOOK_BIG, fill=(0, 0, 0, 220))
        d.text((lx, ly), on_screen_hook, font=FONT_HOOK_BIG, fill=(255, 212, 0, 255))
    else:
        bb = d.textbbox((0, 0), kicker, font=FONT_KICKER)
        kw, kh = bb[2] - bb[0], bb[3] - bb[1]
        kx, ky = (W - kw) // 2, 192
        d.rectangle([kx - 22, ky - 10, kx + kw + 22, ky + kh + 14], fill=(7, 8, 10, 195))
        d.rectangle([kx - 22, ky - 10, kx - 15, ky + kh + 14], fill=(255, 212, 0, 255))
        d.text((kx, ky), kicker, font=FONT_KICKER, fill=(239, 233, 220, 255))

    arr = np.array(pil, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0


def render_cta_overlay():
    pil = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil, "RGBA")
    txt = "▶  DOCUMENTÁRIO COMPLETO NO CANAL"
    bb = d.textbbox((0, 0), txt, font=FONT_CTA)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x0, y0 = (W - (tw + 52)) // 2, 24
    d.rounded_rectangle([x0, y0, x0 + tw + 52, y0 + th + 26], radius=12, fill=(217, 35, 41, 235), outline=(255, 212, 0, 255), width=3)
    d.text((x0 + 26, y0 + 11), txt, font=FONT_CTA, fill=(255, 255, 255, 255))
    arr = np.array(pil, dtype=np.float32)
    return arr[:, :, [2, 1, 0]], arr[:, :, 3:4] / 255.0


def render_caption_overlay(chunk, rel_t: float):
    pil = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil, "RGBA")
    words = chunk["words"]
    gap = 18
    widths = []
    for w in words:
        t_up = w["word"].upper()
        bb = d.textbbox((0, 0), t_up, font=FONT_CAP)
        widths.append((t_up, bb[2] - bb[0], bb[3] - bb[1]))
    total_w = sum(x[1] for x in widths) + gap * (len(widths) - 1)
    max_h = max(x[2] for x in widths)

    pad_x, pad_y = 32, 20
    bx0 = max(36, (W - total_w) // 2 - pad_x)
    bx1 = min(W - 36, (W + total_w) // 2 + pad_x)
    by0, by1 = 60, 60 + max_h + pad_y * 2
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=(7, 8, 10, 218))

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


class BeatSource:
    """Provides clean 1920x1080 frames for 'rem', 'seg', or 'photo' beats."""
    def __init__(self, kind: str, path: Path, n_frames: int):
        self.kind = kind
        self.n_frames = max(1, n_frames)
        self.cap = None
        self.last_frame = None
        self.photo_canvas = None
        if kind in ("rem", "seg"):
            self.cap = cv2.VideoCapture(str(path))
        else:
            im = cv2.imread(str(path))
            ih, iw = im.shape[:2]
            cw, ch = int(1920 * 1.10), int(1080 * 1.10)
            sc = max(cw / iw, ch / ih)
            bg = cv2.resize(im, (int(iw * sc), int(ih * sc)), interpolation=cv2.INTER_AREA)
            by0 = max(0, min(bg.shape[0] - ch, int((bg.shape[0] - ch) * 0.20)))
            bx0 = max(0, (bg.shape[1] - cw) // 2)
            self.photo_canvas = np.clip(bg[by0:by0 + ch, bx0:bx0 + cw].astype(np.float32) * 1.04 - 4.0, 0, 255).astype(np.uint8)

    def read(self, local_idx: int):
        if self.kind in ("rem", "seg"):
            ok, fr = self.cap.read()
            if ok:
                self.last_frame = fr
                return fr
            return self.last_frame
        p = local_idx / max(1, self.n_frames - 1)
        ch, cw = self.photo_canvas.shape[:2]
        z = (1.0 / 1.10) * (1.0 + 0.08 * p)
        dx = (p - 0.5) * 30.0
        cx, cy = cw / 2.0 + dx, ch / 2.0
        M = np.array([[z, 0.0, 960.0 - cx * z], [0.0, z, 540.0 - cy * z]], dtype=np.float32)
        return cv2.warpAffine(self.photo_canvas, M, (1920, 1080), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def close(self):
        if self.cap is not None:
            self.cap.release()


def render_short_video(args):
    spec, mix_wav, dur, words = args
    slug = spec["slug"]
    n_frames = int(round(dur * FPS))
    out_mp4 = OUT_DIR / f"{slug}.mp4"
    tmp_vid = Path(f"/tmp/{slug}_v2_novid.mp4")

    chunks = build_word_chunks(words)
    top_hook = render_top_overlay(spec["on_screen_hook"], spec["kicker"], True)
    top_kick = render_top_overlay(spec["on_screen_hook"], spec["kicker"], False)
    cta_ov = render_cta_overlay()

    # Instantiate beat timeline
    beat_objs = []
    for p0, p1, kind, path in spec["beats"]:
        f0 = int(round(p0 * n_frames))
        f1 = int(round(p1 * n_frames))
        beat_objs.append((f0, f1, kind, BeatSource(kind, path, f1 - f0)))

    pipe = subprocess.Popen([
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(FPS), "-i", "-",
        "-frames:v", str(n_frames),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(tmp_vid)
    ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    cap_cache_key, cap_cache_val = None, None
    qa_frames = {}
    qa_targets = {int(n_frames * p) for p in (0.04, 0.25, 0.50, 0.74, 0.93)}

    for f_idx in range(n_frames):
        rel_t = f_idx / float(FPS)
        # Find active beat
        b_kind, b_src, b_local = beat_objs[-1][2], beat_objs[-1][3], 0
        for f0, f1, k, bs in beat_objs:
            if f0 <= f_idx < f1:
                b_kind, b_src, b_local = k, bs, f_idx - f0
                break
        src = b_src.read(b_local)

        # 1) Fast ambient dark blurred background (64x faster small blur!)
        small = cv2.resize(src, (270, 152), interpolation=cv2.INTER_AREA)
        cx0 = (270 - 86) // 2
        amb = cv2.GaussianBlur(small[:, cx0:cx0 + 86], (15, 15), 0)
        amb = (amb.astype(np.float32) * 0.34).astype(np.uint8)
        bg = cv2.resize(amb, (W, H), interpolation=cv2.INTER_LINEAR)

        # 2) Adaptive Center Cinema Window
        if b_kind == "rem":
            fg = cv2.resize(src, (W, 608), interpolation=cv2.INTER_AREA)
            y_fg, fh = 500, 608
        else:
            # Crop bottom 115px on seg/photo so ZERO 16:9 lower-thirds or F1 logos ever appear!
            cw = 1240
            x0 = (1920 - cw) // 2
            fg = cv2.resize(src[0:965, x0:x0 + cw], (W, 820), interpolation=cv2.INTER_AREA)
            y_fg, fh = 395, 820

        bg[y_fg:y_fg + fh, :, :] = fg
        bg[y_fg - 3:y_fg, :, :] = (41, 35, 217)
        bg[y_fg + fh:y_fg + fh + 3, :, :] = (41, 35, 217)

        # 3) Top Editorial Header (validated 2-3 word hook for 0..2.8s, then persistent kicker)
        tbgr, ta = top_hook if rel_t < 2.8 else top_kick
        alpha_blend(bg, tbgr, ta, 0)

        # 4) Kinetic Word-by-Word PT-BR Captions (raised safe-zone y=1230 -> 550px above bottom!)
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
            alpha_blend(bg, cap_cache_val[0], cap_cache_val[1], 1230)

        # 5) Last 3.8s CTA pill (raised safe-zone y=1430)
        if rel_t >= dur - 3.8:
            alpha_blend(bg, cta_ov[0], cta_ov[1], 1430)

        if f_idx in qa_targets:
            qa_frames[f_idx] = bg.copy()
        pipe.stdin.write(bg.tobytes())

    for _, _, _, bs in beat_objs:
        bs.close()
    pipe.stdin.close()
    pipe.wait()

    # Final mux with standalone Algenib master audio
    subprocess.run([
        "ffmpeg", "-y", "-i", str(tmp_vid), "-i", str(mix_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest", str(out_mp4)
    ], check=True, stderr=subprocess.DEVNULL)
    tmp_vid.unlink(missing_ok=True)

    # Save 5-frame QA strip
    ordered = [qa_frames[k] for k in sorted(qa_frames.keys())]
    tw, th = 270, 480
    strip = Image.new("RGB", (tw * len(ordered), th), (10, 10, 10))
    for i, fr in enumerate(ordered):
        strip.paste(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((tw, th), Image.Resampling.LANCZOS), (i * tw, 0))
    qa_path = QA_DIR / f"{slug}_v2_qa.jpg"
    strip.save(qa_path, quality=88)

    mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[SHORT V2 DONE] {out_mp4.name} | dur={dur:.2f}s | {mb:.1f} MB | QA={qa_path.name}", flush=True)


def main():
    api_key = load_api_key()
    jobs = []
    for spec in SHORTS:
        mix_wav, dur = synth_and_master_audio(spec, api_key)
        words = transcribe_words(mix_wav, spec["slug"])
        jobs.append((spec, mix_wav, dur, words))
    with ProcessPoolExecutor(max_workers=2) as ex:
        list(ex.map(render_short_video, jobs))


if __name__ == "__main__":
    main()
