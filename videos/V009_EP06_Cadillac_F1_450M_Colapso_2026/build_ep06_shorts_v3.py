#!/usr/bin/env python3
"""EP06 Shorts V3 — Mobile-Native 9:16 + midcaptions y=1260 + float64 warpAffine anti-tremor + Gemini 3.8 TTS."""
import base64
import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/antigravity/mateusjsantana/formula-contada-factory")
BASE = ROOT / "videos/V009_EP06_Cadillac_F1_450M_Colapso_2026"
AUDIO_DIR = BASE / "05_shorts_9x16/audio_v3_g38"
OUT_DIR = BASE / "05_shorts_9x16"
QA_DIR = BASE / "03_assets_e_qa/shorts_v3_qa"
REM = BASE / "03_assets_e_qa/remotion"
PH = BASE / "03_assets_e_qa/photos"
PEO = BASE / "03_assets_e_qa/people"
BGM = BASE / "02_roteiro_e_audio/ep06_bgm_bed.wav"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

for d in (AUDIO_DIR, OUT_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1080, 1920, 30
VOICE = "Algenib"
MODELS = ["gemini-3.8-flash-tts", "gemini-2.5-flash-tts"]

# PT-BR phonetic tweaks strictly for natural TTS pronunciation
PHONETICS = [
    (r"\bpadock\b|\bpaddock\b", "padóque"),
    (r"\bToto Wolff\b", "Tôto Vólf"),
    (r"\bWolff\b", "Vólf"),
    (r"\bValtteri Bottas\b", "Valtéri Bótas"),
    (r"\bBottas\b", "Bótas"),
    (r"\bSergio Pérez\b", "Sérgio Péris"),
    (r"\bPérez\b", "Péris"),
    (r"\bMarc Hynes\b", "Marc Ráines"),
    (r"\bHynes\b", "Ráines"),
    (r"\bPat Symonds\b", "Pét Sáimonds"),
    (r"\bSymonds\b", "Sáimonds"),
    (r"\bGraeme Lowdon\b", "Grêiem Láudon"),
    (r"\bLowdon\b", "Láudon"),
    (r"\bMark Walter\b", "Marc Uólter"),
    (r"\bWalter\b", "Uólter"),
    (r"\bZak Brown\b", "Zék Bráun"),
    (r"\bLos Angeles Lakers\b", "Los Ângeles Lêikers"),
    (r"\bFIA\b", "Fía"),
    (r"\bF1\b", "Fórmula Um"),
]

# Comprehensive Whisper spelling cleanup for crisp PT-BR midcaptions
SPELL_FIXES = [
    (r"\b2016\b", "2026"),
    (r"\b2019\b", "2029"),
    (r"\b2006\b", "2026"),
    (r"\b2007\b", "2027"),
    (r"\b2017\b", "2027"),
    (r"\bCadila[ck]s?\b|\bCadilaque\b", "Cadillac"),
    (r"\bT[ôo]to\s+[VW][óo]lf+\b", "Toto Wolff"),
    (r"\b[VW][óo]lf+\b", "Wolff"),
    (r"\bMar[ck]\s+U[óo]lter\b", "Mark Walter"),
    (r"\bU[óo]lter\b", "Walter"),
    (r"\bZ[eéa]c?k?\s+Br[áa]u?n\b", "Zak Brown"),
    (r"\bS[ée]rgio\s+P[ée]ri[sz]\b", "Sergio Pérez"),
    (r"\bP[ée]ri[sz]\b", "Pérez"),
    (r"\bValt[ée]ri\s+B[óo]t+as\b|\bWalter\s+B[óo]t+as\b", "Valtteri Bottas"),
    (r"\bB[óo]t+as\b", "Bottas"),
    (r"\bGr[êe]i?[eh]?[anm]*\s+L[áa]l?u?do[nm]?\b", "Graeme Lowdon"),
    (r"\bL[áa]l?u?do[nm]?\b", "Lowdon"),
    (r"\bP[ée]t\s+S[áa]?i?monds?'?s?\b|\bPet\s+Simon'?s?\b", "Pat Symonds"),
    (r"\bS[áa]?i?monds?'?s?\b|\bSimon'?s?\b", "Symonds"),
    (r"\bMar[ck]\s+R[áa]i?nes\b|\bMark\s+Reins\b|\bMark\s+Haynes\b", "Marc Hynes"),
    (r"\bR[áa]i?nes\b|\bHines\b|\bHaynes\b", "Hynes"),
    (r"\bL[êe]ikers\b", "Lakers"),
    (r"\bF[íi]a\b", "FIA"),
    (r"\bQatar\b", "Catar"),
    (r"\bsugiram\b", "surgiram"),
    (r"\b[ÉE]sp[ée]cula[çc][ãa]o\b", "Especulação"),
    (r"\bBadcovas\b", "Budkowski"),
    (r"\bfiland[êe]s\b", "finlandês"),
    (r"\bSesc\b", "SEC"),
]

PHRASE_FIXES = [
    (["toto", "wolf"], ["Toto", "Wolff"]),
    (["tôto", "vólf"], ["Toto", "Wolff"]),
    (["marc", "uólter"], ["Mark", "Walter"]),
    (["mark", "walter"], ["Mark", "Walter"]),
    (["zak", "brown"], ["Zak", "Brown"]),
    (["zach", "brown"], ["Zak", "Brown"]),
    (["zék", "bráun"], ["Zak", "Brown"]),
    (["sergio", "péris"], ["Sergio", "Pérez"]),
    (["sérgio", "péris"], ["Sergio", "Pérez"]),
    (["sérgio", "pérez"], ["Sergio", "Pérez"]),
    (["sergio", "pérez"], ["Sergio", "Pérez"]),
    (["walter", "ibotas"], ["Valtteri", "Bottas"]),
    (["walter", "botas"], ["Valtteri", "Bottas"]),
    (["valtéri", "bótas"], ["Valtteri", "Bottas"]),
    (["valteri", "botas"], ["Valtteri", "Bottas"]),
    (["greyhann", "laldon"], ["Graeme", "Lowdon"]),
    (["greyhound", "lawdo"], ["Graeme", "Lowdon"]),
    (["grêiem", "láudon"], ["Graeme", "Lowdon"]),
    (["graham", "lowdon"], ["Graeme", "Lowdon"]),
    (["pet", "simon"], ["Pat", "Symonds"]),
    (["pet", "simons"], ["Pat", "Symonds"]),
    (["pét", "sáimonds"], ["Pat", "Symonds"]),
    (["mark", "reins"], ["Marc", "Hynes"]),
    (["mark", "haynes"], ["Marc", "Hynes"]),
    (["marc", "ráines"], ["Marc", "Hynes"]),
    (["marc", "hines"], ["Marc", "Hynes"]),
    (["de", "neuromotors"], ["General", "Motors"]),
    (["los", "angeles"], ["Los", "Angeles"]),
    (["fórmula", "um"], ["F1", ""]),
    (["fórmula", "1"], ["F1", ""]),
    (["tê", "dáblio"], ["TWG", ""]),
]

SHORTS_V3 = [
    {
        "slug": "EP06_V3_Short01_Cadillac_450M_Zero_Pontos_9x16",
        "title": "A Cadillac Pagou US$ 450M Pra Fazer Zero Pontos na F1",
        "on_screen_hook": "US$ 450M → ZERO PONTOS",
        "kicker": "A CONTA REAL DA 11ª VAGA NA F1",
        "bgm_offset": 15.0,
        "raw_text": (
            "Você sabe como a Cadillac pagou 450 milhões, fez zero pontos em 2026 e ainda vale 3 bilhões? "
            "Para comprar a décima primeira vaga, a conta já passou de 600 milhões de dólares com a fábrica de motores nos Estados Unidos. "
            "Mesmo com Sergio Pérez e Valtteri Bottas, a equipe terminou em último e perdeu três líderes no topo em um ano — "
            "mas segue blindada por um mercado de franquias bilionárias. "
            "O dinheiro da F1 já vale mais do que a pista? Comenta aqui."
        ),
        "beats": [
            (0.00, 0.24, "photo_wide", (PH / "cadillac_2026_launch.jpg", True)),
            (0.24, 0.50, "rem", (REM / "ep06_s04_concorde_split.mp4", 6.5)),
            (0.50, 0.76, "rem", (REM / "ep06_s03_bigwords_450m.mp4", 0.0)),
            (0.76, 1.00, "photo_wide", (PH / "cadillac_emblem.jpg", False)),
        ],
    },
    {
        "slug": "EP06_V3_Short02_Por_Que_Toto_Wolff_Detonou_Cadillac_9x16",
        "title": "Por Que Toto Wolff Detonou a Cadillac na F1",
        "on_screen_hook": "ESPETÁCULO SEM SUBSTÂNCIA",
        "kicker": "GUERRA NO PADDOCK: WOLFF VS. CADILLAC",
        "bgm_offset": 165.0,
        "raw_text": (
            "Você viu por que Toto Wolff perdeu a paciência no Catar e detonou o plano de 3 bilhões da Cadillac? "
            "Sem marcar um único ponto em 2026, surgiram relatos de que o controlador Mark Walter já avaliava vender parte da equipe por 3 bilhões de dólares — "
            "logo depois de lucrar bilhões virando o Los Angeles Lakers. "
            "Zak Brown apoiou a crítica, e a FIA pressionou a General Motors. "
            "Wolff tem razão ou está com medo de perder dinheiro? Comenta aí."
        ),
        "beats": [
            (0.00, 0.25, "photo_framed", (PEO / "toto_wolff.jpg", 0.12, True)),
            (0.25, 0.52, "native_bars", {
                "tag": "SPORTICO & WSJ · NOV 2026",
                "headline": "CAIXA DE MARK WALTER",
                "bars": [
                    ("LA LAKERS (VENDIDO)", "US$ 12,5 BI", 1.00, (16, 185, 129), (110, 231, 183)),
                    ("MERCEDES F1 (5%)", "US$ 6,0 BI", 0.52, (148, 163, 184), (241, 245, 249)),
                    ("CADILLAC F1 (RUMOR)", "US$ 3,0 BI?", 0.30, (247, 223, 30), (247, 223, 30)),
                    ("LA SPARKS (À VENDA)", "US$ 700M", 0.16, (255, 107, 107), (255, 150, 150)),
                ],
                "footer": "7 interessados (incl. Fenway) · TWG nega venda",
            }),
            (0.52, 0.78, "native_trio", {
                "tag": "GP DO CATAR & ABU DHABI 2026",
                "cards": [
                    (PEO / "toto_wolff.jpg", "TOTO WOLFF", "CRÍTICA", (225, 6, 0), (255, 255, 255), 0.14),
                    (PEO / "zak_brown.jpg", "ZAK BROWN", "APOIOU", (247, 223, 30), (13, 14, 18), 0.12),
                    (PEO / "mohammed_ben_sulayem.jpg", "BEN SULAYEM", "PRESSÃO GM", (59, 130, 246), (255, 255, 255), 0.12),
                ],
                "quote_l1": "“ESPETÁCULO SEM",
                "quote_l2": "SUBSTÂNCIA”",
                "sub": "Cadillac rebate: Towriss fala em especulação\nBudkowski classifica as falas como ruído",
            }),
            (0.78, 1.00, "photo_portrait", (PH / "cadillac_gm_hq.jpg", 0.48, False)),
        ],
    },
    {
        "slug": "EP06_V3_Short03_Colapso_Cadillac_Bottas_Expurgo_2026_9x16",
        "title": "10 Abandonos e 3 Chefes Fora: O Desastre da Cadillac",
        "on_screen_hook": "10 ABANDONOS · 3 FORA",
        "kicker": "O COLAPSO DA CADILLAC EM 2026",
        "bgm_offset": 280.0,
        "raw_text": (
            "Você viu como 10 abandonos, freios em chamas e 3 chefes fora destruíram a Cadillac em 2026? "
            "A equipe contratou Sergio Pérez e Valtteri Bottas para evitar erros de iniciante, mas sofreu com superaquecimento, falhas hidráulicas e uma quebra de suspensão no México. "
            "Bottas somou dez abandonos e a equipe zerou o campeonato. "
            "Em doze meses, caíram Graeme Lowdon, Pat Symonds e Marc Hynes. "
            "A Cadillac vira o jogo em 2027 ou segue na lanterna? Responde aqui."
        ),
        "beats": [
            (0.00, 0.24, "photo_wide", (PH / "seq2_f1_pit_crisis.jpg", True)),
            (0.24, 0.50, "native_duo", {
                "tag": "ESTREIA 2026 · DUPLA DE VETERANOS",
                "cards": [
                    (PEO / "sergio_perez.jpg", "SERGIO PÉREZ", "17 VIT. H2H", (4, 120, 87), (255, 255, 255), 0.14),
                    (PEO / "valtteri_bottas.jpg", "VALTTERI BOTTAS", "13º CHINA", (225, 6, 0), (255, 255, 255), 0.12),
                ],
                "headline": "0 PONTOS EM 2026",
                "sub": "11º e último lugar nos Construtores · Única zerada",
            }),
            (0.50, 0.76, "native_quad", {
                "tag": "AGOSTO → DEZEMBRO 2026",
                "cards": [
                    (PEO / "graeme_lowdon.jpg", "GRAEME LOWDON", "OUT · AGO", (225, 6, 0), (255, 255, 255), 0.10),
                    (PEO / "marcin_budkowski.jpg", "MARCIN BUDKOWSKI", "IN · CHEFE", (4, 120, 87), (255, 255, 255), 0.16),
                    (PEO / "pat_symonds.jpg", "PAT SYMONDS", "OUT · DEZ", (225, 6, 0), (255, 255, 255), 0.18),
                    (PEO / "marc_hynes.jpg", "MARC HYNES", "OUT · DEZ", (225, 6, 0), (255, 255, 255), 0.58),
                ],
                "headline": "3 LÍDERES FORA EM 1 ANO",
                "sub": "2027: Craig Skinner · Eric Blandin · Tim Lean",
            }),
            (0.76, 1.00, "photo_portrait", (PEO / "valtteri_bottas.jpg", 0.34, True)),
        ],
    },
]


def load_key() -> str:
    key = os.environ.get("GEMINI_API_KEY_V", "").strip()
    if key and len(key) < 100:
        return key
    env_path = ROOT / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("GEMINI_API_KEY_V="):
                val = line.split("=", 1)[1].strip()
                if val:
                    return val
    raise RuntimeError("GEMINI_API_KEY_V not found or invalid")


def to_tts_text(raw_text: str) -> str:
    assert "[" not in raw_text and "]" not in raw_text, f"Bracket leaked in TTS text: {raw_text}"
    txt = raw_text
    for pat, rep in PHONETICS:
        txt = re.sub(pat, rep, txt)
    return txt


def ffprobe_dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)]
        ).decode().strip()
    )


def ffprobe_stream_info(path: Path) -> dict:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,width,height,r_frame_rate,duration:format=duration",
            "-of", "json", str(path),
        ]
    ).decode()
    return json.loads(out)


def synth_audio(spec: dict, api_key: str):
    slug = spec["slug"]
    raw_f = AUDIO_DIR / f"{slug}.raw"
    vwav = AUDIO_DIR / f"{slug}_voice.wav"
    mwav = AUDIO_DIR / f"{slug}_mix.wav"
    tts_text = to_tts_text(spec["raw_text"])

    if not mwav.exists() or mwav.stat().st_size < 50_000:
        last_err = None
        if not vwav.exists() or vwav.stat().st_size < 50_000:
            raw_bytes = None
            used_model = None
            for model in MODELS:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                payload = {
                    "contents": [{"parts": [{"text": tts_text}]}],
                    "generationConfig": {
                        "responseModalities": ["AUDIO"],
                        "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
                    },
                }
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
                )
                try:
                    with urllib.request.urlopen(req, timeout=180) as resp:
                        res = json.loads(resp.read().decode("utf-8"))
                    raw_bytes = base64.b64decode(res["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
                    used_model = model
                    break
                except urllib.error.HTTPError as e:
                    last_err = f"{model} HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')[:240]}"
                    print(f"[TTS RETRY] {slug} {last_err}", flush=True)
                    if e.code in (401, 403):
                        raise RuntimeError(last_err)
            if raw_bytes is None:
                raise RuntimeError(f"All TTS models failed for {slug}: {last_err}")
            raw_f.write_bytes(raw_bytes)
            in_args = ["-i", str(raw_f)] if raw_bytes[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw_f)]
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error", "-nostats", *in_args,
                "-af", "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,apad=pad_dur=0.25,loudnorm=I=-16:TP=-1.5:LRA=5",
                "-ar", "48000", "-ac", "2", str(vwav),
            ], check=True)
            print(f"[TTS OK] {slug} | model={used_model}", flush=True)

        assert BGM.exists(), f"Missing BGM bed: {BGM}"
        vdur = ffprobe_dur(vwav)
        bgm_dur = ffprobe_dur(BGM)
        start_off = spec["bgm_offset"] % max(1.0, bgm_dur - vdur - 2.0)
        fc = (
            f"[0:a]asplit=2[vo_sc][vo_main];"
            f"[1:a]atrim=start={start_off:.2f}:duration={vdur + 0.4:.2f},asetpts=PTS-STARTPTS,"
            f"volume=0.20,afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.5, vdur - 1.0):.2f}:d=1.1[bg];"
            f"[bg][vo_sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=350[bg_duck];"
            f"[vo_main][bg_duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=5[out]"
        )
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-nostats",
            "-i", str(vwav), "-i", str(BGM),
            "-filter_complex", fc, "-map", "[out]",
            "-ar", "48000", "-ac", "2", str(mwav),
        ], check=True)

    dur = ffprobe_dur(mwav)
    print(f"[AUDIO OK] {slug} | dur={dur:.2f}s | bgm_offset={spec['bgm_offset']:.1f}s", flush=True)
    return vwav, mwav, dur


def clean_word(w: str) -> str:
    for pat, rep in SPELL_FIXES:
        w = re.sub(pat, rep, w, flags=re.IGNORECASE)
    return w


def apply_phrase_fixes(words: list[dict]) -> list[dict]:
    out = []
    i = 0
    while i < len(words):
        matched = False
        if i + 1 < len(words):
            a_raw = words[i]["word"]
            b_raw = words[i + 1]["word"]
            a_core = re.sub(r"[^\wáéíóúâêôãõç]", "", a_raw.lower())
            b_core = re.sub(r"[^\wáéíóúâêôãõç]", "", b_raw.lower())
            b_trail = re.sub(r"^[\wáéíóúâêôãõç]+", "", b_raw)
            for pat_pair, rep_pair in PHRASE_FIXES:
                if a_core == pat_pair[0] and b_core == pat_pair[1]:
                    if rep_pair[1] == "":
                        out.append({
                            "word": rep_pair[0] + b_trail,
                            "start": words[i]["start"],
                            "end": words[i + 1]["end"],
                        })
                    else:
                        out.append({"word": rep_pair[0], "start": words[i]["start"], "end": words[i]["end"]})
                        out.append({"word": rep_pair[1] + b_trail, "start": words[i + 1]["start"], "end": words[i + 1]["end"]})
                    i += 2
                    matched = True
                    break
        if not matched:
            out.append(words[i])
            i += 1
    return out


def align_words(vwav: Path, slug: str) -> list[dict]:
    wjson = AUDIO_DIR / f"{slug}_words.json"
    if wjson.exists():
        raw_words = json.loads(wjson.read_text(encoding="utf-8"))
    else:
        raw = subprocess.check_output(
            ["ffmpeg", "-y", "-loglevel", "error", "-nostats", "-i", str(vwav), "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:1"]
        )
        audio_np = np.frombuffer(raw, dtype=np.float32)
        from faster_whisper import WhisperModel
        wm = WhisperModel("small", device="cpu", compute_type="int8")
        segs, _ = wm.transcribe(audio_np, language="pt", word_timestamps=True)
        raw_words = []
        for s in segs:
            for w in (s.words or []):
                tok = w.word.strip()
                if tok:
                    raw_words.append({"word": tok, "start": round(w.start, 3), "end": round(w.end, 3)})
        wjson.write_text(json.dumps(raw_words, ensure_ascii=False, indent=2), encoding="utf-8")

    cleaned = []
    for w in raw_words:
        tok = clean_word(w["word"].strip())
        if not tok:
            continue
        if cleaned and re.fullmatch(r"[,.;:!?\-–—]+", tok):
            cleaned[-1]["word"] += tok
            cleaned[-1]["end"] = w["end"]
        else:
            cleaned.append({"word": tok, "start": w["start"], "end": w["end"]})
    return apply_phrase_fixes(cleaned)


def build_groups(words: list[dict], max_w: int = 2) -> list[dict]:
    """Group 1-2 words cleanly, never bridging across sentence-ending punctuation (. ? !)."""
    groups = []
    i = 0
    while i < len(words):
        chunk = [words[i]]
        if len(chunk) < max_w and i + 1 < len(words):
            if not re.search(r"[.?!]$", words[i]["word"]):
                chunk.append(words[i + 1])
                i += 1
        groups.append({"start": chunk[0]["start"], "end": chunk[-1]["end"], "words": chunk})
        i += 1
    return groups


def fit_font(draw: ImageDraw.ImageDraw, text: str, start_size: int, max_width: int, min_size: int = 18) -> ImageFont.FreeTypeFont:
    size = start_size
    while size > min_size:
        f = ImageFont.truetype(FONT_BOLD, size)
        bb = draw.textbbox((0, 0), text, font=f)
        if (bb[2] - bb[0]) <= max_width:
            return f
        size -= 2
    return ImageFont.truetype(FONT_BOLD, min_size)


def make_dark_vox_bg() -> Image.Image:
    """Clean dark editorial VOX canvas with subtle grid & crimson accent glow."""
    arr = np.full((H, W, 3), (12, 14, 18), dtype=np.float32)
    yy, xx = np.ogrid[:H, :W]
    dist = np.sqrt(((xx - W * 0.5) / 620.0) ** 2 + ((yy - H * 0.42) / 680.0) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 2.0
    arr[:, :, 0] += glow * 42.0  # R (crimson tint)
    arr[:, :, 1] += glow * 10.0
    arr[:, :, 2] += glow * 12.0
    # Subtle grid lines
    arr[::64, :, :] += 7.0
    arr[:, ::64, :] += 7.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


def cover_crop_pil(path: Path, tw: int, th: int, y_bias: float = 0.14) -> Image.Image:
    """Clean head-safe cover crop filling the exact card slot (ZERO empty dark top bands!)."""
    im = Image.open(path).convert("RGB")
    scale = max(tw / float(im.width), th / float(im.height))
    nw, nh = int(round(im.width * scale)), int(round(im.height * scale))
    im_r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = int(round((nh - th) * y_bias))
    y0 = max(0, min(nh - th, y0))
    return im_r.crop((x0, y0, x0 + tw, y0 + th))


def draw_rounded_photo_card(
    canvas: Image.Image,
    photo_path: Path,
    x: int,
    y: int,
    cw: int,
    ch: int,
    label: str,
    badge: str,
    badge_bg: tuple,
    badge_fg: tuple,
    y_bias: float = 0.14,
    border_col: tuple = (247, 223, 30),
    label_font_size: int = 24,
    badge_font_size: int = 20,
    radius: int = 16,
):
    """Draw a sharp mobile-native portrait card with zero dark-band misalignment."""
    d = ImageDraw.Draw(canvas)
    # Outer frame
    d.rounded_rectangle([x - 3, y - 3, x + cw + 3, y + ch + 3], radius=radius + 2, fill=border_col)
    # Photo area above nameplate strip (leaves full head room inside!)
    label_h = 54
    ph = ch - label_h
    cropped = cover_crop_pil(photo_path, cw, ph, y_bias=y_bias).convert("RGBA")
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw, ch], radius=radius, fill=255)

    card = Image.new("RGBA", (cw, ch), (14, 16, 22, 255))
    card.paste(cropped, (0, 0))
    cd = ImageDraw.Draw(card)

    # Bottom gradient + crisp nameplate
    cd.rectangle([0, ph, cw, ch], fill=(10, 12, 18, 255))
    cd.line([(0, ph), (cw, ph)], fill=(*border_col, 255), width=2)
    lf = fit_font(cd, label, label_font_size, cw - 18, min_size=16)
    lb = cd.textbbox((0, 0), label, font=lf)
    lw, lh = lb[2] - lb[0], lb[3] - lb[1]
    cd.text(((cw - lw) // 2, ph + (label_h - lh) // 2 - lb[1]), label, font=lf, fill=(247, 223, 30, 255))

    # Top-right status badge
    if badge:
        bf = fit_font(cd, badge, badge_font_size, cw - 24, min_size=14)
        bb = cd.textbbox((0, 0), badge, font=bf)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        bx2 = cw - 10
        bx1 = bx2 - bw - 20
        cd.rounded_rectangle([bx1, 10, bx2, 10 + bh + 14], radius=7, fill=(*badge_bg, 245))
        cd.text((bx1 + 10, 10 + 7 - bb[1]), badge, font=bf, fill=(*badge_fg, 255))

    canvas.paste(card, (x, y), mask)


def draw_tag_pill(d: ImageDraw.ImageDraw, text: str, y: int, bg=(247, 223, 30), fg=(13, 14, 18), start_size=24):
    tf = fit_font(d, text, start_size, W - 120)
    tb = d.textbbox((0, 0), text, font=tf)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    x1 = (W - tw) // 2 - 22
    x2 = (W + tw) // 2 + 22
    d.rounded_rectangle([x1, y, x2, y + th + 18], radius=8, fill=(*bg, 245))
    d.text(((W - tw) // 2, y + 9 - tb[1]), text, font=tf, fill=(*fg, 255))


class BeatSource:
    def __init__(self, kind: str, src):
        self.kind = kind
        self.src = src
        self.cap = None
        self.im = None
        self.bg = None
        self.static_rgba = None
        self.base_bg = None
        self.cy_anchor = 0.40
        self.zoom_in = True
        self.last_frame = None

        if kind == "photo_portrait":
            path, cy_anchor, zoom_in = src
            self.im = cv2.imread(str(path))
            assert self.im is not None, f"Failed to load portrait: {path}"
            self.cy_anchor = float(cy_anchor)
            self.zoom_in = bool(zoom_in)

        elif kind in ("photo_wide", "photo_framed"):
            path = src[0]
            self.zoom_in = bool(src[-1])
            if kind == "photo_framed":
                self.cy_anchor = float(src[1])
            self.im = cv2.imread(str(path))
            assert self.im is not None, f"Failed to load photo: {path}"
            ih, iw = self.im.shape[:2]
            sc_bg = max(W / float(iw), H / float(ih))
            nw, nh = int(round(iw * sc_bg)), int(round(ih * sc_bg))
            bg_r = cv2.resize(self.im, (nw, nh), interpolation=cv2.INTER_AREA)
            x0, y0 = max(0, (nw - W) // 2), max(0, (nh - H) // 2)
            bg_c = bg_r[y0:y0 + H, x0:x0 + W]
            self.bg = (cv2.GaussianBlur(bg_c, (65, 65), 0).astype(np.float32) * 0.30).astype(np.uint8)

        elif kind == "rem":
            path, start_sec = src
            self.cap = cv2.VideoCapture(str(path))
            assert self.cap.isOpened(), f"Failed to open Remotion video: {path}"
            fps_v = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, int(round(start_sec * fps_v))))

        elif kind == "native_bars":
            self.base_bg = make_dark_vox_bg()

        elif kind == "native_trio":
            self.static_rgba = self._build_native_trio(src)

        elif kind == "native_duo":
            self.static_rgba = self._build_native_duo(src)

        elif kind == "native_quad":
            self.static_rgba = self._build_native_quad(src)

    def _build_native_trio(self, spec: dict) -> np.ndarray:
        cv_img = make_dark_vox_bg()
        d = ImageDraw.Draw(cv_img)
        draw_tag_pill(d, spec["tag"], 280, bg=(247, 223, 30), fg=(13, 14, 18), start_size=24)

        cw, ch, gap = 318, 440, 21
        x_start = (W - (3 * cw + 2 * gap)) // 2
        for i, (pp, name, badge, b_bg, b_fg, yb) in enumerate(spec["cards"]):
            draw_rounded_photo_card(
                cv_img, pp, x_start + i * (cw + gap), 360, cw, ch,
                label=name, badge=badge, badge_bg=b_bg, badge_fg=b_fg,
                y_bias=yb, border_col=b_bg if b_bg != (13, 14, 18) else (247, 223, 30),
                label_font_size=21, badge_font_size=18,
            )

        q1 = fit_font(d, spec["quote_l1"], 66, W - 100)
        b1 = d.textbbox((0, 0), spec["quote_l1"], font=q1)
        d.text(((W - (b1[2] - b1[0])) // 2, 855 - b1[1]), spec["quote_l1"], font=q1, fill=(247, 223, 30, 255))

        q2 = fit_font(d, spec["quote_l2"], 66, W - 100)
        b2 = d.textbbox((0, 0), spec["quote_l2"], font=q2)
        d.text(((W - (b2[2] - b2[0])) // 2, 938 - b2[1]), spec["quote_l2"], font=q2, fill=(247, 223, 30, 255))

        sub_lines = spec["sub"].splitlines()
        sy = 1042
        for line in sub_lines:
            sf = fit_font(d, line, 29, W - 100)
            sb = d.textbbox((0, 0), line, font=sf)
            d.text(((W - (sb[2] - sb[0])) // 2, sy - sb[1]), line, font=sf, fill=(226, 232, 240, 255))
            sy += 44

        return cv2.cvtColor(np.array(cv_img.convert("RGB")), cv2.COLOR_RGB2BGR)

    def _build_native_duo(self, spec: dict) -> np.ndarray:
        cv_img = make_dark_vox_bg()
        d = ImageDraw.Draw(cv_img)
        draw_tag_pill(d, spec["tag"], 278, bg=(225, 6, 0), fg=(255, 255, 255), start_size=24)

        cw, ch, gap = 472, 595, 36
        x_start = (W - (2 * cw + gap)) // 2
        for i, (pp, name, badge, b_bg, b_fg, yb) in enumerate(spec["cards"]):
            draw_rounded_photo_card(
                cv_img, pp, x_start + i * (cw + gap), 352, cw, ch,
                label=name, badge=badge, badge_bg=b_bg, badge_fg=b_fg,
                y_bias=yb, border_col=b_bg, label_font_size=25, badge_font_size=22,
            )

        hf = fit_font(d, spec["headline"], 64, W - 90)
        hb = d.textbbox((0, 0), spec["headline"], font=hf)
        d.text(((W - (hb[2] - hb[0])) // 2, 992 - hb[1]), spec["headline"], font=hf, fill=(247, 223, 30, 255))

        sf = fit_font(d, spec["sub"], 30, W - 90)
        sb = d.textbbox((0, 0), spec["sub"], font=sf)
        d.text(((W - (sb[2] - sb[0])) // 2, 1084 - sb[1]), spec["sub"], font=sf, fill=(226, 232, 240, 255))

        return cv2.cvtColor(np.array(cv_img.convert("RGB")), cv2.COLOR_RGB2BGR)

    def _build_native_quad(self, spec: dict) -> np.ndarray:
        cv_img = make_dark_vox_bg()
        d = ImageDraw.Draw(cv_img)
        draw_tag_pill(d, spec["tag"], 266, bg=(225, 6, 0), fg=(255, 255, 255), start_size=24)

        cw, ch, gx, gy = 472, 310, 32, 22
        x_start = (W - (2 * cw + gx)) // 2
        y_start = 334
        for i, (pp, name, badge, b_bg, b_fg, yb) in enumerate(spec["cards"]):
            col = i % 2
            row = i // 2
            draw_rounded_photo_card(
                cv_img, pp, x_start + col * (cw + gx), y_start + row * (ch + gy), cw, ch,
                label=name, badge=badge, badge_bg=b_bg, badge_fg=b_fg,
                y_bias=yb, border_col=b_bg, label_font_size=23, badge_font_size=19,
            )

        hf = fit_font(d, spec["headline"], 56, W - 90)
        hb = d.textbbox((0, 0), spec["headline"], font=hf)
        d.text(((W - (hb[2] - hb[0])) // 2, 1004 - hb[1]), spec["headline"], font=hf, fill=(247, 223, 30, 255))

        sf = fit_font(d, spec["sub"], 28, W - 90)
        sb = d.textbbox((0, 0), spec["sub"], font=sf)
        d.text(((W - (sb[2] - sb[0])) // 2, 1086 - sb[1]), spec["sub"], font=sf, fill=(226, 232, 240, 255))

        return cv2.cvtColor(np.array(cv_img.convert("RGB")), cv2.COLOR_RGB2BGR)

    def _render_native_bars_frame(self, local_t: float) -> np.ndarray:
        spec = self.src
        cv_img = self.base_bg.copy()
        d = ImageDraw.Draw(cv_img)
        draw_tag_pill(d, spec["tag"], 286, bg=(247, 223, 30), fg=(13, 14, 18), start_size=24)

        hf = fit_font(d, spec["headline"], 56, W - 90)
        hb = d.textbbox((0, 0), spec["headline"], font=hf)
        d.text(((W - (hb[2] - hb[0])) // 2, 360 - hb[1]), spec["headline"], font=hf, fill=(255, 255, 255, 255))

        y = 468
        bar_x, bar_w, bar_h = 64, W - 128, 62
        for i, (label, val_txt, pct, bar_col, txt_col) in enumerate(spec["bars"]):
            t0 = i * 0.11
            prog = float(np.clip((local_t - t0) / 0.34, 0.0, 1.0))
            ease = 1.0 - (1.0 - prog) ** 3

            lf = fit_font(d, label, 28, 620)
            vf = fit_font(d, val_txt, 38, 360)
            lb = d.textbbox((0, 0), label, font=lf)
            vb = d.textbbox((0, 0), val_txt, font=vf)
            d.text((bar_x, y - lb[1] + 6), label, font=lf, fill=(241, 245, 249, 255))
            d.text((bar_x + bar_w - (vb[2] - vb[0]), y - vb[1]), val_txt, font=vf, fill=(*txt_col, 255))

            by = y + 48
            d.rounded_rectangle([bar_x, by, bar_x + bar_w, by + bar_h], radius=12, fill=(255, 255, 255, 26))
            fill_w = int(round(bar_w * pct * ease))
            if fill_w > 12:
                d.rounded_rectangle([bar_x, by, bar_x + fill_w, by + bar_h], radius=12, fill=(*bar_col, 255))
            y += 148

        ff = fit_font(d, spec["footer"], 27, W - 90)
        fb = d.textbbox((0, 0), spec["footer"], font=ff)
        d.text(((W - (fb[2] - fb[0])) // 2, 1084 - fb[1]), spec["footer"], font=ff, fill=(226, 232, 240, 255))

        return cv2.cvtColor(np.array(cv_img.convert("RGB")), cv2.COLOR_RGB2BGR)

    def get_frame(self, local_t: float) -> np.ndarray:
        local_t = float(np.clip(local_t, 0.0, 1.0))

        if self.kind == "photo_portrait":
            ih, iw = self.im.shape[:2]
            base_scale = max(W / float(iw), H / float(ih))
            z = (1.00 + 0.05 * local_t) if self.zoom_in else (1.05 - 0.05 * local_t)
            s = base_scale * z
            min_cx, max_cx = (W * 0.5) / s, iw - (W * 0.5) / s
            min_cy, max_cy = (H * 0.5) / s, ih - (H * 0.5) / s
            raw_cx = iw * (0.495 + 0.01 * local_t)
            raw_cy = ih * self.cy_anchor
            cx_src = float(np.clip(raw_cx, min_cx, max_cx)) if max_cx >= min_cx else iw * 0.5
            cy_src = float(np.clip(raw_cy, min_cy, max_cy)) if max_cy >= min_cy else ih * 0.5
            M = np.array([
                [s, 0.0, W * 0.5 - s * cx_src],
                [0.0, s, H * 0.5 - s * cy_src],
            ], dtype=np.float64)
            return cv2.warpAffine(self.im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)

        elif self.kind == "photo_wide":
            # Exact 16:9 documentary framing (ZERO clipped wings/nose, ZERO reflection padding!)
            FW, FH, Y0 = 1080, 608, 446
            ih, iw = self.im.shape[:2]
            base_scale = max(FW / float(iw), FH / float(ih))
            z = (1.00 + 0.04 * local_t) if self.zoom_in else (1.04 - 0.04 * local_t)
            s = base_scale * z
            min_cx, max_cx = (FW * 0.5) / s, iw - (FW * 0.5) / s
            min_cy, max_cy = (FH * 0.5) / s, ih - (FH * 0.5) / s
            cx_src = float(np.clip(iw * (0.495 + 0.01 * local_t), min_cx, max_cx)) if max_cx >= min_cx else iw * 0.5
            cy_src = float(np.clip(ih * 0.50, min_cy, max_cy)) if max_cy >= min_cy else ih * 0.5
            M = np.array([
                [s, 0.0, FW * 0.5 - s * cx_src],
                [0.0, s, FH * 0.5 - s * cy_src],
            ], dtype=np.float64)
            fg = cv2.warpAffine(self.im, M, (FW, FH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
            canvas = self.bg.copy()
            canvas[Y0:Y0 + FH, 0:FW] = fg
            cv2.line(canvas, (0, Y0), (W, Y0), (0, 6, 225), 4)
            cv2.line(canvas, (0, Y0 + FH), (W, Y0 + FH), (0, 6, 225), 4)
            return canvas

        elif self.kind == "photo_framed":
            # Head-safe framed portrait cleanly BELOW top hook banner (y=282..1162)
            FW, FH, X0, Y0 = 960, 880, 60, 282
            ih, iw = self.im.shape[:2]
            base_scale = max(FW / float(iw), FH / float(ih))
            z = (1.00 + 0.04 * local_t) if self.zoom_in else (1.04 - 0.04 * local_t)
            s = base_scale * z
            min_cx, max_cx = (FW * 0.5) / s, iw - (FW * 0.5) / s
            min_cy, max_cy = (FH * 0.5) / s, ih - (FH * 0.5) / s
            raw_cx = iw * (0.495 + 0.01 * local_t)
            raw_cy = ih * self.cy_anchor
            cx_src = float(np.clip(raw_cx, min_cx, max_cx)) if max_cx >= min_cx else iw * 0.5
            cy_src = float(np.clip(raw_cy, min_cy, max_cy)) if max_cy >= min_cy else ih * 0.5
            M = np.array([
                [s, 0.0, FW * 0.5 - s * cx_src],
                [0.0, s, FH * 0.5 - s * cy_src],
            ], dtype=np.float64)
            fg = cv2.warpAffine(self.im, M, (FW, FH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
            canvas = self.bg.copy()
            cv2.rectangle(canvas, (X0 - 4, Y0 - 4), (X0 + FW + 4, Y0 + FH + 4), (30, 223, 247), -1)
            canvas[Y0:Y0 + FH, X0:X0 + FW] = fg
            return canvas

        elif self.kind == "native_bars":
            return self._render_native_bars_frame(local_t)

        elif self.kind in ("native_trio", "native_duo", "native_quad"):
            return self.static_rgba.copy()

        else:  # rem (16:9 VOX BigWords/Concorde cleanly framed)
            ok, fr = self.cap.read()
            if ok and fr is not None:
                self.last_frame = fr
            fr = self.last_frame if self.last_frame is not None else np.zeros((1080, 1920, 3), dtype=np.uint8)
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


def audit_short_jitter(out_mp4: Path, spec: dict, n_frames: int) -> list[dict]:
    cap = cv2.VideoCapture(str(out_mp4))
    results = []
    for idx, (s0, s1, kind, src) in enumerate(spec["beats"]):
        if kind not in ("photo_portrait", "photo_wide", "photo_framed"):
            continue
        f0 = int(round(s0 * n_frames))
        f1 = int(round(s1 * n_frames))
        mid = f0 + max(0, (f1 - f0) // 2 - 12)
        cap.set(cv2.CAP_PROP_POS_FRAMES, mid)
        grays = []
        if kind == "photo_wide":
            y_a, y_b, x_a, x_b = 450, 1050, 40, 1040
        elif kind == "photo_framed":
            y_a, y_b, x_a, x_b = 300, 1140, 80, 1000
        else:
            y_a, y_b, x_a, x_b = 280, 1120, 80, 1000
        for _ in range(min(25, max(2, f1 - mid))):
            ok, fr = cap.read()
            if not ok:
                break
            grays.append(cv2.cvtColor(fr[y_a:y_b, x_a:x_b], cv2.COLOR_BGR2GRAY))
        d1s, dxs = [], []
        for i in range(1, len(grays)):
            a, b = grays[i - 1], grays[i]
            d1s.append(float(np.mean(np.abs(b.astype(np.float32) - a.astype(np.float32)))))
            shift, _ = cv2.phaseCorrelate(np.float32(a), np.float32(b))
            dxs.append(shift[0])
        arr = np.array(d1s)
        mean_d1 = float(arr.mean())
        max_d1 = float(arr.max())
        jr = float(arr.std() / mean_d1) if mean_d1 > 1e-4 else 0.0
        nz = [x for x in dxs if abs(x) > 0.05]
        dx_rev = sum(1 for i in range(1, len(nz)) if nz[i] * nz[i - 1] < 0)
        ok_flag = (dx_rev == 0 and jr < 0.20)
        res = {
            "beat": idx,
            "kind": kind,
            "asset": Path(src[0]).name,
            "mean_d1": round(mean_d1, 3),
            "max_d1": round(max_d1, 3),
            "jr": round(jr, 3),
            "dx_rev": dx_rev,
            "pass": ok_flag,
        }
        results.append(res)
        print(
            f"  [JITTER] {spec['slug']} beat#{idx} {res['asset']:28s} | "
            f"mean={res['mean_d1']:.3f} max={res['max_d1']:.3f} jr={res['jr']:.3f} dx_rev={dx_rev} | "
            f"{'PASS' if ok_flag else 'FAIL'}",
            flush=True,
        )
    cap.release()
    return results


def render_short(spec: dict, mwav: Path, dur: float, words: list[dict]) -> tuple[Path, list[dict], Image.Image]:
    slug = spec["slug"]
    out_mp4 = OUT_DIR / f"{slug}.mp4"
    n_frames = int(round(dur * FPS))
    groups = build_groups(words, max_w=2)

    sources = [BeatSource(k, s) for (_, _, k, s) in spec["beats"]]
    tmp_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp_ov)
    f_badge = fit_font(td, "SOB A VISEIRA • FÓRMULA 1", 26, W - 140)
    # Generous horizontal padding (>= 90px each side!)
    f_hook = fit_font(td, spec["on_screen_hook"], 52, W - 180)
    f_kick = fit_font(td, spec["kicker"], 29, W - 160)
    f_cta = fit_font(td, "► VÍDEO COMPLETO NO LINK ABAIXO", 28, W - 140)

    grad_top = np.linspace(0.75, 0.0, 340).reshape(340, 1, 1)
    grad_bot = np.linspace(0.0, 0.85, 740).reshape(740, 1, 1)

    tmp_vid = Path(f"/tmp/{slug}_v.mp4")
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-nostats",
        "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(tmp_vid),
    ], stdin=subprocess.PIPE)

    qa_indices = [int(n_frames * p) for p in (0.06, 0.28, 0.52, 0.76, 0.93)]
    qa_frames = {}

    for fi in range(n_frames):
        t = fi / float(FPS)
        prog = t / max(0.01, dur)
        b_idx = len(spec["beats"]) - 1
        for idx, (s0, s1, _, _) in enumerate(spec["beats"]):
            if s0 <= prog < s1:
                b_idx = idx
                break
        s0, s1, _, _ = spec["beats"][b_idx]
        local_t = (prog - s0) / max(0.01, s1 - s0)
        fr = sources[b_idx].get_frame(local_t)

        # Readability scrims top & bottom
        fr[:340] = (fr[:340].astype(np.float32) * (1.0 - grad_top)).astype(np.uint8)
        fr[H - 740:] = (fr[H - 740:].astype(np.float32) * (1.0 - grad_bot)).astype(np.uint8)

        pil = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Top brand pill
        brand = "SOB A VISEIRA • FÓRMULA 1"
        bb = d.textbbox((0, 0), brand, font=f_badge)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        d.rounded_rectangle([(W - bw) // 2 - 22, 92, (W + bw) // 2 + 22, 138], radius=8, fill=(225, 6, 0, 235))
        d.text(((W - bw) // 2, 115 - bh // 2 - bb[1]), brand, font=f_badge, fill=(255, 255, 255, 255))

        # Shock Hook banner (0-3.2s) or clean kicker
        if t < 3.2:
            hk = spec["on_screen_hook"]
            hb = d.textbbox((0, 0), hk, font=f_hook)
            hw, hh = hb[2] - hb[0], hb[3] - hb[1]
            d.rounded_rectangle([(W - hw) // 2 - 28, 162, (W + hw) // 2 + 28, 250], radius=12, fill=(247, 223, 30, 248))
            d.text(((W - hw) // 2, 206 - hh // 2 - hb[1]), hk, font=f_hook, fill=(13, 14, 18, 255))
        else:
            kk = spec["kicker"]
            kb = d.textbbox((0, 0), kk, font=f_kick)
            kw, kh = kb[2] - kb[0], kb[3] - kb[1]
            d.rounded_rectangle([(W - kw) // 2 - 24, 168, (W + kw) // 2 + 24, 222], radius=8, fill=(14, 15, 20, 215))
            d.rectangle([(W - kw) // 2 - 24, 168, (W - kw) // 2 - 16, 222], fill=(247, 223, 30, 255))
            d.text(((W - kw) // 2, 195 - kh // 2 - kb[1]), kk, font=f_kick, fill=(255, 255, 255, 255))

        # Midcaptions Cookbook + Safe Zone y=1260 (1-2 bold uppercase words, auto-fit width guard)
        active = None
        for g in groups:
            if g["start"] - 0.06 <= t <= g["end"] + 0.10:
                active = g
                break
        if active:
            full_line = " ".join(w["word"].upper() for w in active["words"])
            f_cap = fit_font(d, full_line, 58, W - 120)
            lb = d.textbbox((0, 0), full_line, font=f_cap)
            lw, lh = lb[2] - lb[0], lb[3] - lb[1]
            cx = (W - lw) // 2
            cy = 1260
            d.rounded_rectangle([cx - 28, cy - 16, cx + lw + 28, cy + lh + 24], radius=14, fill=(10, 11, 15, 225))
            prefix = ""
            for wi, wobj in enumerate(active["words"]):
                tok = wobj["word"].upper()
                pb = d.textbbox((0, 0), prefix, font=f_cap) if prefix else (0, 0, 0, 0)
                x_cur = cx + (pb[2] - pb[0]) if prefix else cx
                is_now = (wobj["start"] - 0.06 <= t <= wobj["end"] + 0.08)
                col = (247, 223, 30, 255) if is_now else (255, 255, 255, 255)
                d.text((x_cur, cy - lb[1]), tok, font=f_cap, fill=col)
                prefix += tok + (" " if wi < len(active["words"]) - 1 else "")

        # Clean CTA pill in final 4.0s (y=1430 — well above mobile Shorts UI!)
        if t >= dur - 4.0:
            cta = "► VÍDEO COMPLETO NO LINK ABAIXO"
            cb = d.textbbox((0, 0), cta, font=f_cta)
            cw, ch = cb[2] - cb[0], cb[3] - cb[1]
            d.rounded_rectangle([(W - cw) // 2 - 26, 1430, (W + cw) // 2 + 26, 1492], radius=10, fill=(225, 6, 0, 240), outline=(247, 223, 30, 255), width=3)
            d.text(((W - cw) // 2, 1461 - ch // 2 - cb[1]), cta, font=f_cta, fill=(255, 255, 255, 255))

        comp = cv2.cvtColor(np.array(Image.alpha_composite(pil, ov).convert("RGB")), cv2.COLOR_RGB2BGR)
        proc.stdin.write(comp.tobytes())
        if fi in qa_indices:
            qa_frames[fi] = comp.copy()

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg encode failed for {slug}")
    for s in sources:
        s.close()

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-nostats",
        "-i", str(tmp_vid), "-i", str(mwav),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(out_mp4),
    ], check=True)
    tmp_vid.unlink(missing_ok=True)

    info = ffprobe_stream_info(out_mp4)
    v_dur = next(float(s["duration"]) for s in info["streams"] if s["codec_type"] == "video")
    a_dur = next(float(s["duration"]) for s in info["streams"] if s["codec_type"] == "audio")
    vw = next(int(s["width"]) for s in info["streams"] if s["codec_type"] == "video")
    vh = next(int(s["height"]) for s in info["streams"] if s["codec_type"] == "video")
    drift = abs(v_dur - a_dur)
    print(
        f"[SHORT DONE] {out_mp4.name} | {vw}x{vh} | v={v_dur:.3f}s a={a_dur:.3f}s drift={drift:.3f}s | "
        f"{out_mp4.stat().st_size / 1024 / 1024:.1f} MB",
        flush=True,
    )
    assert vw == W and vh == H, f"Bad resolution {vw}x{vh}"
    assert drift <= 0.05, f"Drift too high: {drift:.3f}s"

    jitter_res = audit_short_jitter(out_mp4, spec, n_frames)

    tw, th = 256, 455
    strip = Image.new("RGB", (5 * tw, th), (10, 10, 12))
    for i, fi in enumerate(qa_indices):
        fr = qa_frames.get(fi)
        if fr is not None:
            tile = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((tw, th), Image.Resampling.LANCZOS)
            strip.paste(tile, (i * tw, 0))
    strip.save(QA_DIR / f"{slug}_qa.jpg", "JPEG", quality=75, optimize=True)

    return out_mp4, jitter_res, strip


def main():
    api_key = load_key()
    all_jitter = []
    strips = []
    for spec in SHORTS_V3:
        vwav, mwav, dur = synth_audio(spec, api_key)
        words = align_words(vwav, spec["slug"])
        print(f"[TRANSCRIPT] {spec['slug']}: {' '.join(w['word'] for w in words)}", flush=True)
        _, jres, strip = render_short(spec, mwav, dur, words)
        all_jitter.extend(jres)
        strips.append(strip)

    comb = Image.new("RGB", (1280, 3 * 455), (10, 10, 12))
    for r, st in enumerate(strips):
        comb.paste(st, (0, r * 455))
    comb_path = QA_DIR / "ep06_shorts_15frames_qa.jpg"
    comb.save(comb_path, "JPEG", quality=75, optimize=True)
    print(f"[QA SHEET] {comb_path} | {comb.size} | {comb_path.stat().st_size / 1024:.1f} KB", flush=True)

    failed = [x for x in all_jitter if not x["pass"]]
    print(f"[SUMMARY] jitter_checks={len(all_jitter)} failed={len(failed)}", flush=True)
    if failed:
        raise RuntimeError(f"Anti-tremor FAILED on: {failed}")


if __name__ == "__main__":
    main()
