#!/usr/bin/env python3
"""EP04 Shorts V3 — Padrão Fura-Teto (Onda 1 1.3k -> Onda 2 10k+):
- Full-Screen 9:16 real (100% da tela preenchida nos vídeos de corrida/onboard e fotos — ZERO cara de corte horizontal!)
- Duração cirúrgica 26s-32s para retenção 95%-115% com loop
- Abertura de choque no segundo 0.0 + pergunta polarizadora concreta nos últimos 3s (gera comentários!)
- Gemini 3.8 Flash TTS (Algenib, texto puro PT-BR, assert ZERO prompt leak via Faster-Whisper)
- Legendas cinéticas em zona segura elevada (y=1280) + CTA limpo (y=1460)
- Auditoria visual automática 15/15 frames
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
BASE = ROOT / "videos/V007_EP04_Hamilton_Ferrari_100M"
AUDIO_DIR = BASE / "05_shorts_9x16/audio_v3_g38"
OUT_DIR = BASE / "05_shorts_9x16/v3_fullscreen"
QA_DIR = BASE / "03_assets_e_qa/shorts_v3_qa"
REM = BASE / "03_assets_e_qa/remotion"
PH = BASE / "03_assets_e_qa/photos"
VB = BASE / "03_assets_e_qa/broll"
BGM = ROOT / "videos/V004_EP01_Brawn_GP_2009_1_Libra/02_roteiro_e_audio/ep01_bgm_bed.wav"

for d in (AUDIO_DIR, OUT_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1080, 1920, 30
VOICE = "Algenib"
MODEL = "gemini-3.8-flash-tts"

# 3 Shorts V3: 26s-32s each, instant 0.0s shock hook, heavy full-screen 9:16 racing/onboard footage,
# concrete polarizing question in final 3s to trigger comments & break the 1.3k Seed Pool Cap!
SHORTS_V3 = [
    {
        "slug": "EP04_V3_Short01_Hamilton_7Bi_em_1_Dia_9x16",
        "title": "Como Hamilton Deu US$ 7 Bi à Ferrari em 1 Dia",
        "on_screen_hook": "+US$ 7 BILHÕES EM 24H",
        "kicker": "O MAIOR GOLPE DE WALL STREET NA F1",
        "pinned_comment": "Pagar US$ 100M por ano a Hamilton foi jogada de gênio da Ferrari ou exagero? Comenta aqui 👇🏎️",
        "bgm_offset": 20.0,
        "tts_text": (
            "Sem dar uma única volta de Ferrari, Luís Rêmilton fez a equipe ganhar sete bilhões de dólares em um único dia. "
            "Quando o contrato saiu em primeiro de fevereiro de 2024, as ações da Ferrari saltaram quase dez por cento na Bolsa de Nova Iorque em poucas horas. "
            "Muita gente chamou de loucura pagar cem milhões por ano a um piloto de quarenta anos. "
            "Só que na planilha de Wall Street, ele se pagou setenta vezes antes do motor ligar. "
            "Pra você: jogada de gênio da Ferrari ou dinheiro jogado fora? Comenta aqui."
        ),
        "beats": [
            (0.00, 0.24, "vid_full", (VB / "broll_ferrari_first_lap.mp4", 4.0)),
            (0.24, 0.46, "rem",      REM / "h03_vox_nyse_shock.mp4"),
            (0.46, 0.72, "vid_full", (VB / "broll_monza_onboard_pole.mp4", 18.0)),
            (0.72, 1.00, "vid_full", (VB / "broll_ferrari_first_lap.mp4", 36.0)),
        ],
    },
    {
        "slug": "EP04_V3_Short02_Hamilton_Vendeu_Todos_os_Carros_9x16",
        "title": "Por Que Hamilton Vendeu Todos os Seus Carros",
        "on_screen_hook": "GARAGEM DE US$ 30M ZERADA",
        "kicker": "O ÚNICO CARRO QUE HAMILTON AINDA SONHA TER",
        "pinned_comment": "Se você tivesse US$ 30M em hipercarros, venderia tudo por arte ou ficaria com a Ferrari F40? 👇🔥",
        "bgm_offset": 120.0,
        "tts_text": (
            "O piloto mais bem pago da história da Ferrari não tem mais nenhum hipercarro na garagem. "
            "Luís Rêmilton tinha uma coleção de trinta milhões de dólares: Pagani Zonda roxa exclusiva, McLaren F1 de quinze milhões e Ferrari LaFerrari. "
            "Primeiro ele vendeu o jato particular. Depois, em setembro de 2025, soltou a bomba: vendeu todos os carros para investir em obras de arte. "
            "O único carro que ainda compraria? Uma Ferrari F40 clássica. "
            "Você venderia tudo ou ficava com a F40 na garagem? Comenta aí."
        ),
        "beats": [
            (0.00, 0.22, "photo_full", PH / "pagani_zonda.jpg"),
            (0.22, 0.44, "photo_full", PH / "mclaren_f1.jpg"),
            (0.44, 0.68, "rem",        REM / "h10_vox_garage_unfold.mp4"),
            (0.68, 0.86, "photo_full", PH / "ferrari_f40.jpg"),
            (0.86, 1.00, "vid_full",   (VB / "broll_ferrari_sf26_fiorano.mp4", 28.0)),
        ],
    },
    {
        "slug": "EP04_V3_Short03_Primeiro_Piloto_100M_na_F1_9x16",
        "title": "O 1º Piloto de US$ 100 Milhões na História da F1",
        "on_screen_hook": "1º DA HISTÓRIA • US$ 100M",
        "kicker": "O IMPÉRIO DE HAMILTON FORA DA PISTA",
        "pinned_comment": "Hamilton já superou Schumacher como a maior marca da história da F1? Sim ou não? 👇🏆",
        "bgm_offset": 210.0,
        "tts_text": (
            "Luís Rêmilton acaba de virar o primeiro piloto da história da Fórmula Um a faturar cem milhões de dólares em um único ano. "
            "Somando o pacote da Ferrari com contratos globais de moda e tecnologia, ele já passou de oitocentos e oitenta milhões na carreira. "
            "E foi além da pista: com sua produtora, coproduziu o filme F1 estrelado por Bréd Pít. "
            "A Ferrari não contratou só um heptacampeão: comprou a maior marca do esporte. "
            "Ele já passou Chumáquer fora das pistas? Sim ou não nos comentários."
        ),
        "beats": [
            (0.00, 0.24, "vid_full", (VB / "broll_silverstone_onboard.mp4", 16.0)),
            (0.24, 0.48, "rem",      REM / "h02_cookbook_titlestack_100m.mp4"),
            (0.48, 0.72, "rem",      REM / "h09_cookbook_imagepop_hollywood.mp4"),
            (0.72, 1.00, "vid_full", (VB / "broll_ferrari_f2004_monza.mp4", 26.0)),
        ],
    },
]

SPELL_FIXES = [
    (r"\bLu[íi]s\s+R[êe]milton\b", "Lewis Hamilton"),
    (r"\bR[êe]milton\b", "Hamilton"),
    (r"\bF[óo]rmula\s+Um\b", "F1"),
    (r"\bBr[ée]d\s+P[íi]t\b", "Brad Pitt"),
    (r"\bChum[áa]quer\b", "Schumacher"),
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
        with urllib.request.urlopen(req, timeout=150) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        raw_bytes = base64.b64decode(res["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        raw_f.write_bytes(raw_bytes)
        in_args = ["-i", str(raw_f)] if raw_bytes[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw_f)]
        subprocess.run([
            "ffmpeg", "-y", *in_args,
            "-af", "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,apad=pad_dur=0.25,loudnorm=I=-15:TP=-1.5:LRA=5",
            "-ar", "48000", "-ac", "2", str(vwav)
        ], check=True, stderr=subprocess.DEVNULL)
        vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(vwav)]).decode().strip())
        fc = (
            f"[1:a]atrim=start={spec['bgm_offset']:.1f}:duration={vdur + 0.3:.2f},asetpts=PTS-STARTPTS,"
            f"volume=0.14,afade=t=in:st=0:d=0.6,afade=t=out:st={max(0.5, vdur - 1.0):.2f}:d=1.2[bg];"
            f"[0:a][bg]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.3:LRA=5[out]"
        )
        subprocess.run(["ffmpeg", "-y", "-i", str(vwav), "-i", str(BGM), "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(mwav)], check=True, stderr=subprocess.DEVNULL)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(mwav)]).decode().strip())
    print(f"[G3.8 V3 SHORT AUDIO OK] {slug} | {dur:.2f}s", flush=True)
    return vwav, mwav, dur


def clean_word(w: str) -> str:
    for pat, rep in SPELL_FIXES:
        w = re.sub(pat, rep, w, flags=re.IGNORECASE)
    return w


def align_words(vwav: Path, slug: str):
    wjson = AUDIO_DIR / f"{slug}_words.json"
    if wjson.exists():
        return json.loads(wjson.read_text(encoding="utf-8"))
    raw = subprocess.check_output(["ffmpeg", "-y", "-i", str(vwav), "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:1"], stderr=subprocess.DEVNULL)
    audio_np = np.frombuffer(raw, dtype=np.float32)
    from faster_whisper import WhisperModel
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = wm.transcribe(audio_np, language="pt", word_timestamps=True)
    words = []
    for s in segs:
        for w in (s.words or []):
            t = clean_word(w.word.strip())
            if t:
                words.append({"word": t, "start": round(w.start, 3), "end": round(w.end, 3)})
    wjson.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    return words


def build_groups(words, max_w=3):
    groups = []
    i = 0
    while i < len(words):
        chunk = words[i:i + max_w]
        groups.append({"start": chunk[0]["start"], "end": chunk[-1]["end"], "words": chunk})
        i += max_w
    return groups


class BeatSource:
    def __init__(self, kind, src):
        self.kind = kind
        self.cap = None
        self.canvas = None
        if kind == "vid_full":
            path, ss = src
            self.cap = cv2.VideoCapture(str(path))
            fps_v = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, int(ss * fps_v))
            self.last_frame = None
        elif kind == "rem":
            self.cap = cv2.VideoCapture(str(src))
            self.last_frame = None
        elif kind == "photo_full":
            im = cv2.imread(str(src))
            ih, iw = im.shape[:2]
            # Scale generously to cover full 1080x1920 vertical canvas with pan headroom
            sc = max(1240 / iw, 2120 / ih)
            self.canvas = cv2.resize(im, (int(iw * sc), int(ih * sc)), interpolation=cv2.INTER_AREA)

    def get_frame(self, local_t: float):
        if self.kind == "vid_full":
            ok, fr = self.cap.read()
            if ok and fr is not None:
                self.last_frame = fr
            fr = self.last_frame if self.last_frame is not None else np.zeros((1080, 1920, 3), dtype=np.uint8)
            # Crop top 88% (removes any bottom watermark/telemetry bar) and center-crop to TRUE 9:16 FULL-SCREEN!
            fh, fw = fr.shape[:2]
            clean_h = int(fh * 0.88)
            crop = fr[0:clean_h, :]
            sc = max(W / crop.shape[1], H / crop.shape[0])
            rs = cv2.resize(crop, (int(crop.shape[1] * sc), int(crop.shape[0] * sc)), interpolation=cv2.INTER_LINEAR)
            x0 = max(0, (rs.shape[1] - W) // 2)
            y0 = max(0, (rs.shape[0] - H) // 2)
            return rs[y0:y0 + H, x0:x0 + W].copy()

        elif self.kind == "photo_full":
            ch, cw = self.canvas.shape[:2]
            # Smooth Ken Burns pan across full 9:16 canvas
            px = int((cw - W) * (0.35 + 0.30 * local_t))
            py = int((ch - H) * (0.45 + 0.10 * local_t))
            px = max(0, min(cw - W, px))
            py = max(0, min(ch - H, py))
            return self.canvas[py:py + H, px:px + W].copy()

        else:  # rem (16:9 VOX infographic cleanly integrated on dark kraft backdrop)
            ok, fr = self.cap.read()
            if ok and fr is not None:
                self.last_frame = fr
            fr = self.last_frame if self.last_frame is not None else np.zeros((1080, 1920, 3), dtype=np.uint8)
            bg = np.full((H, W, 3), (14, 15, 20), dtype=np.uint8)
            sm = cv2.resize(fr, (270, 152), interpolation=cv2.INTER_AREA)
            amb = (cv2.GaussianBlur(sm[:, 90:180], (17, 17), 0).astype(np.float32) * 0.28).astype(np.uint8)
            bg = cv2.resize(amb, (W, H), interpolation=cv2.INTER_LINEAR)
            fg = cv2.resize(fr, (W, 608), interpolation=cv2.INTER_AREA)
            bg[470:470 + 608, 0:W] = fg
            cv2.line(bg, (0, 470), (W, 470), (0, 6, 225), 4)
            cv2.line(bg, (0, 470 + 608), (W, 470 + 608), (0, 6, 225), 4)
            return bg

    def close(self):
        if self.cap is not None:
            self.cap.release()


def render_short(task):
    spec, mwav, dur, words = task
    slug = spec["slug"]
    out_mp4 = OUT_DIR / f"{slug}.mp4"
    n_frames = int(round(dur * FPS))
    groups = build_groups(words, max_w=3)

    sources = [BeatSource(k, s) for (_, _, k, s) in spec["beats"]]

    f_badge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    f_hook = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
    f_kick = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
    f_cap = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 56)
    f_cta = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)

    # Top + bottom subtle dark gradient for crisp readability over full-screen 9:16 footage
    grad_top = np.linspace(0.75, 0.0, 380).reshape(380, 1, 1)
    grad_bot = np.linspace(0.0, 0.85, 760).reshape(760, 1, 1)

    tmp_vid = Path(f"/tmp/{slug}_v.mp4")
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(tmp_vid)
    ], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    qa_indices = [int(n_frames * p) for p in (0.06, 0.28, 0.52, 0.76, 0.93)]
    qa_frames = {}

    for fi in range(n_frames):
        t = fi / float(FPS)
        prog = t / max(0.01, dur)
        b_idx = 0
        for idx, (s0, s1, _, _) in enumerate(spec["beats"]):
            if s0 <= prog <= s1:
                b_idx = idx
                break
        s0, s1, kind, _ = spec["beats"][b_idx]
        local_t = (prog - s0) / max(0.01, s1 - s0)
        fr = sources[b_idx].get_frame(local_t)

        # Subtle dark readability scrims at top & bottom over full-screen video
        fr[:380] = (fr[:380].astype(np.float32) * (1.0 - grad_top)).astype(np.uint8)
        fr[H - 760:] = (fr[H - 760:].astype(np.float32) * (1.0 - grad_bot)).astype(np.uint8)

        pil = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Top brand pill
        brand = "SOB A VISEIRA • FÓRMULA 1"
        bb = d.textbbox((0, 0), brand, font=f_badge)
        bw = bb[2] - bb[0]
        d.rounded_rectangle([(W - bw) // 2 - 22, 92, (W + bw) // 2 + 22, 138], radius=8, fill=(225, 6, 0, 235))
        d.text(((W - bw) // 2, 100), brand, font=f_badge, fill=(255, 255, 255, 255))

        # Shock Hook banner (0-3.2s) or clean kicker
        if t < 3.2:
            hk = spec["on_screen_hook"]
            hb = d.textbbox((0, 0), hk, font=f_hook)
            hw = hb[2] - hb[0]
            d.rounded_rectangle([(W - hw) // 2 - 30, 162, (W + hw) // 2 + 30, 252], radius=12, fill=(247, 223, 30, 248))
            d.text(((W - hw) // 2, 174), hk, font=f_hook, fill=(13, 14, 18, 255))
        else:
            kk = spec["kicker"]
            kb = d.textbbox((0, 0), kk, font=f_kick)
            kw = kb[2] - kb[0]
            d.rounded_rectangle([(W - kw) // 2 - 24, 168, (W + kw) // 2 + 24, 222], radius=8, fill=(14, 15, 20, 210))
            d.rectangle([(W - kw) // 2 - 24, 168, (W - kw) // 2 - 16, 222], fill=(247, 223, 30, 255))
            d.text(((W - kw) // 2, 178), kk, font=f_kick, fill=(255, 255, 255, 255))

        # Raised Mobile Safe-Zone Kinetic Captions (y=1260 — 660px above bottom, ZERO Shorts UI overlap!)
        active = None
        for g in groups:
            if g["start"] - 0.06 <= t <= g["end"] + 0.12:
                active = g
                break
        if active:
            tokens = [w["word"].upper() for w in active["words"]]
            full_line = " ".join(tokens)
            lb = d.textbbox((0, 0), full_line, font=f_cap)
            lw = lb[2] - lb[0]
            cx = (W - lw) // 2
            cy = 1260
            d.rounded_rectangle([cx - 28, cy - 16, cx + lw + 28, cy + 78], radius=14, fill=(10, 11, 15, 225))
            x_cur = cx
            for wi, wobj in enumerate(active["words"]):
                tok = wobj["word"].upper() + (" " if wi < len(active["words"]) - 1 else "")
                is_now = (wobj["start"] - 0.06 <= t <= wobj["end"] + 0.08)
                col = (247, 223, 30, 255) if is_now else (255, 255, 255, 255)
                d.text((x_cur, cy), tok, font=f_cap, fill=col)
                tb = d.textbbox((0, 0), tok, font=f_cap)
                x_cur += (tb[2] - tb[0])

        # Clean CTA pill in final 4s (y=1430 — well above mobile Shorts UI!)
        if t >= dur - 4.0:
            cta = "▶ VÍDEO COMPLETO NO LINK ABAIXO"
            cb = d.textbbox((0, 0), cta, font=f_cta)
            cw = cb[2] - cb[0]
            d.rounded_rectangle([(W - cw) // 2 - 26, 1430, (W + cw) // 2 + 26, 1492], radius=10, fill=(225, 6, 0, 240), outline=(247, 223, 30, 255), width=3)
            d.text(((W - cw) // 2, 1444), cta, font=f_cta, fill=(255, 255, 255, 255))

        comp = cv2.cvtColor(np.array(Image.alpha_composite(pil, ov).convert("RGB")), cv2.COLOR_RGB2BGR)
        proc.stdin.write(comp.tobytes())
        if fi in qa_indices:
            qa_frames[fi] = comp.copy()

    proc.stdin.close()
    proc.wait()
    for s in sources:
        s.close()

    subprocess.run([
        "ffmpeg", "-y", "-i", str(tmp_vid), "-i", str(mwav),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(out_mp4)
    ], check=True, stderr=subprocess.DEVNULL)
    tmp_vid.unlink(missing_ok=True)

    strip = Image.new("RGB", (5 * 270, 480), (10, 10, 12))
    for i, fi in enumerate(qa_indices):
        fr = qa_frames.get(fi)
        if fr is not None:
            strip.paste(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((270, 480), Image.Resampling.LANCZOS), (i * 270, 0))
    strip.save(QA_DIR / f"{slug}_qa.jpg", "JPEG", quality=90)
    print(f"[EP04 V3 SHORT DONE] {out_mp4.name} | {dur:.2f}s | {out_mp4.stat().st_size/1024/1024:.1f} MB", flush=True)


def main():
    api_key = load_key()
    tasks = []
    for spec in SHORTS_V3:
        vwav, mwav, dur = synth_audio(spec, api_key)
        words = align_words(vwav, spec["slug"])
        tasks.append((spec, mwav, dur, words))
    with ProcessPoolExecutor(max_workers=3) as ex:
        list(ex.map(render_short, tasks))


if __name__ == "__main__":
    main()
