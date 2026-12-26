#!/usr/bin/env python3
"""Generic reusable audio builder for Sob a Viseira episodes (EP07+).

Synthesizes clean PT-BR narration via Gemini 3.8 Flash TTS (voice: Algenib),
builds an FOM-free 4-act procedural documentary BGM bed, mixes with FFmpeg
sidechaincompress ducking, and masters via two-pass linear loudnorm (-14 LUFS).

Usage:
  .venv/bin/python scripts/build_episode_audio.py \
    --episode-dir videos/V010_EP07_Fim_De_Ano_Pilotos_F1_2026 \
    --script videos/V010_EP07_Fim_De_Ano_Pilotos_F1_2026/02_roteiro_e_audio/roteiro_ep07.md \
    --blocks 4
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any

import numpy as np

VOICE = "Algenib"
MODELS = ["gemini-3.8-flash-tts", "gemini-2.5-flash-preview-tts"]
SAMPLE_RATE = 48000

DEFAULT_PHONETICS: list[tuple[str, str]] = [
    (r"\bpadock\b|\bpaddock\b", "padóque"),
    (r"\bToto Wolff\b", "Tôto Vólf"),
    (r"\bWolff\b", "Vólf"),
    (r"\bMax Verstappen\b", "Máx Verstápen"),
    (r"\bVerstappen\b", "Verstápen"),
    (r"\bCharles Leclerc\b", "Chárls Leclér"),
    (r"\bLeclerc\b", "Leclér"),
    (r"\bLando Norris\b", "Lândo Nórris"),
    (r"\bNorris\b", "Nórris"),
    (r"\bLewis Hamilton\b", "Lúis Rêmilton"),
    (r"\bHamilton\b", "Rêmilton"),
    (r"\bGeorge Russell\b", "Djórdj Râssel"),
    (r"\bRussell\b", "Râssel"),
    (r"\bOscar Piastri\b", "Óscar Piástri"),
    (r"\bPiastri\b", "Piástri"),
    (r"\bAlex Albon\b", "Álex Álbon"),
    (r"\bCarlos Sainz\b", "Cárlos Sáinz"),
    (r"\bLiam Lawson\b", "Líam Lóson"),
    (r"\bHülkenberg\b", "Rúlkenberg"),
    (r"\bOliver Bearman\b", "Óliver Bérman"),
    (r"\bBearman\b", "Bérman"),
    (r"\bValtteri Bottas\b", "Valtéri Bótas"),
    (r"\bBottas\b", "Bótas"),
    (r"\bSergio Pérez\b", "Sérgio Péris"),
    (r"\bPérez\b", "Péris"),
    (r"\bPierre Gasly\b", "Piér Gásli"),
    (r"\bGasly\b", "Gásli"),
    (r"\bGabriel Bortoleto\b", "Gabriél Bortolêto"),
    (r"\bBortoleto\b", "Bortolêto"),
    (r"\bRafael Câmara\b", "Rafaél Câmara"),
    (r"\bFelipe Nasr\b", "Felípe Náser"),
    (r"\bNasr\b", "Náser"),
    (r"\bIsack Hadjar\b", "Ízac Radjár"),
    (r"\bHadjar\b", "Radjár"),
    (r"\bEsteban Ocon\b", "Ésteban Ocôn"),
    (r"\bOcon\b", "Ocôn"),
    (r"\bKick Sauber\b", "Quíque Sáuber"),
    (r"\bSauber\b", "Sáuber"),
    (r"\bHaas\b", "Rás"),
    (r"\bManor\b", "Mênor"),
    (r"\bAudi\b", "Áudi"),
    (r"\bA14 Management\b", "Á quatorze Ménedjment"),
    (r"\bRed Bull Ring\b", "Réd Búl Ríng"),
    (r"\bTrident\b", "Tráident"),
    (r"\bPrema\b", "Prêma"),
    (r"\bInvicta\b", "Invícta"),
    (r"\bLance Stroll\b", "Lãns Estról"),
    (r"\bFernando Alonso\b", "Fernãndo Alônso"),
    (r"\bMichael Schumacher\b", "Máicol Chumárre"),
    (r"\bMarcus Ericsson\b", "Márcus Éricsson"),
    (r"\bDassault Falcon\b", "Dassô Fálcon"),
    (r"\bUnleash The Lion\b", "Anlích Dê Láion"),
    (r"\bCap d'Ail\b", "Cáp Dái"),
    (r"\bMareterra\b", "Maretérra"),
    (r"\bLarvotto\b", "Larvôto"),
    (r"\bDolomitas\b", "Dolomítas"),
    (r"\bLugano\b", "Lugâno"),
    (r"\bDubai\b", "Dubái"),
    (r"\bFIA\b", "Fía"),
    (r"\bIPTU\b", "I Pê Tê U"),
    (r"\bF1\b", "Fórmula Um"),
]


def load_api_key() -> str:
    for var in ("GEMINI_API_KEY_V", "GEMINI_API_KEY"):
        val = os.environ.get(var, "").strip()
        if val:
            return val
    env_file = Path(__file__).resolve().parent.parent / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("GEMINI_API_KEY=") or line.startswith("GEMINI_API_KEY_V="):
                return line.split("=", 1)[1].strip()
    raise RuntimeError("Missing GEMINI_API_KEY_V / GEMINI_API_KEY")


def extract_narration_paragraphs(md_path: Path) -> list[str]:
    text = md_path.read_text(encoding="utf-8")
    m = re.search(r"##\s*2\.\s*Texto Limpo de Narração.*?\n(.*?)(?:\n---|\Z)", text, re.S | re.I)
    block = m.group(1) if m else text
    paras: list[str] = []
    for line in block.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith(">") or s.startswith("---") or s.startswith("|"):
            continue
        assert "[" not in s and "]" not in s, f"Bracket leaked in TTS line: {s[:80]}"
        paras.append(s)
    if not paras:
        raise ValueError(f"No narration paragraphs found in {md_path}")
    return paras


def apply_phonetics(text: str) -> str:
    for pat, rep in DEFAULT_PHONETICS:
        text = re.sub(pat, rep, text)
    return text


def group_into_blocks(paras: list[str], n_blocks: int) -> list[tuple[str, str]]:
    n_blocks = max(1, min(n_blocks, len(paras)))
    total_chars = sum(len(p) for p in paras)
    target = total_chars / n_blocks
    blocks: list[list[str]] = [[]]
    cur = 0
    for p in paras:
        if blocks[-1] and len(blocks) < n_blocks and (cur + len(p) * 0.5) > target:
            blocks.append([])
            cur = 0
        blocks[-1].append(p)
        cur += len(p)
    return [(f"block_{i+1:02d}", apply_phonetics(" ".join(ps))) for i, ps in enumerate(blocks)]


def ffprobe_dur(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)]
    ).decode().strip()
    return float(out)


def synth_block(out_dir: Path, name: str, text: str, api_key: str) -> tuple[Path, str]:
    raw_f = out_dir / f"{name}.raw"
    wav = out_dir / f"{name}.wav"
    if wav.exists() and wav.stat().st_size > 100_000:
        return wav, "cached"

    last_err = None
    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        payload = {
            "contents": [{"parts": [{"text": text}]}],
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
            with urllib.request.urlopen(req, timeout=240) as resp:
                res = json.loads(resp.read().decode("utf-8"))
            raw_bytes = base64.b64decode(res["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            raw_f.write_bytes(raw_bytes)
            in_args = ["-i", str(raw_f)] if raw_bytes[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw_f)]
            # Leading/trailing trim ONLY (-50dB); zero mid-speech silenceremove
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error", "-nostats", *in_args,
                    "-af", (
                        "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,"
                        "areverse,silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,"
                        "areverse,apad=pad_dur=0.35,loudnorm=I=-16:TP=-1.5:LRA=6"
                    ),
                    "-ar", str(SAMPLE_RATE), "-ac", "2", str(wav),
                ],
                check=True,
            )
            raw_f.unlink(missing_ok=True)
            return wav, model
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="ignore")[:220]
            last_err = f"{model} HTTP {e.code}: {body}"
            if e.code in (401, 403):
                raise RuntimeError(last_err)
    raise RuntimeError(f"All TTS models failed for {name}: {last_err}")


def build_procedural_bgm(dur_sec: float, act_cuts: list[float], out_wav: Path) -> None:
    sr = SAMPLE_RATE
    n = int(np.ceil((dur_sec + 3.0) * sr))
    t = np.arange(n, dtype=np.float32) / sr
    c1, c2, c3 = act_cuts[0], act_cuts[1], act_cuts[2]

    env1 = np.clip((c1 + 1.2 - t) / 1.5, 0, 1)
    env2 = np.clip((t - (c1 - 0.8)) / 1.5, 0, 1) * np.clip((c2 + 1.2 - t) / 1.5, 0, 1)
    env3 = np.clip((t - (c2 - 0.8)) / 1.5, 0, 1) * np.clip((c3 + 1.2 - t) / 1.5, 0, 1)
    env4 = np.clip((t - (c3 - 0.8)) / 1.5, 0, 1)

    pad1 = env1 * (0.45 * np.sin(2 * np.pi * 55.0 * t) + 0.22 * np.sin(2 * np.pi * 82.41 * t) + 0.14 * np.sin(2 * np.pi * 110.0 * t))
    pad2 = env2 * (0.42 * np.sin(2 * np.pi * 43.65 * t) + 0.20 * np.sin(2 * np.pi * 65.41 * t) + 0.14 * np.sin(2 * np.pi * 103.83 * t))
    pad3 = env3 * (0.40 * np.sin(2 * np.pi * 73.42 * t) + 0.20 * np.sin(2 * np.pi * 110.0 * t) + 0.12 * np.sin(2 * np.pi * 146.83 * t))
    pad4 = env4 * (0.46 * np.sin(2 * np.pi * 55.0 * t) + 0.24 * np.sin(2 * np.pi * 130.81 * t) + 0.16 * np.sin(2 * np.pi * 164.81 * t))

    pulse1 = env1 * (0.5 + 0.5 * np.sin(2 * np.pi * (98 / 60) * t)) ** 4 * 0.22 * np.sin(2 * np.pi * 110.0 * t)
    pulse2 = env2 * (0.5 + 0.5 * np.sin(2 * np.pi * (92 / 60) * t)) ** 6 * 0.20 * np.sin(2 * np.pi * 130.81 * t)
    pulse3 = env3 * (0.5 + 0.5 * np.sin(2 * np.pi * (114 / 60) * t)) ** 6 * 0.25 * np.sin(2 * np.pi * 146.83 * t)
    pulse4 = env4 * (0.5 + 0.5 * np.sin(2 * np.pi * (96 / 60) * t)) ** 4 * 0.18 * np.sin(2 * np.pi * 110.0 * t)

    lfo_l = 0.85 + 0.15 * np.sin(2 * np.pi * 0.13 * t)
    lfo_r = 0.85 + 0.15 * np.cos(2 * np.pi * 0.17 * t)
    mono = (pad1 + pad2 + pad3 + pad4 + pulse1 + pulse2 + pulse3 + pulse4) * 0.35

    fi, fo = int(1.5 * sr), int(3.0 * sr)
    mono[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
    mono[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)

    stereo = np.stack([mono * lfo_l, mono * lfo_r], axis=1)
    peak = float(np.max(np.abs(stereo))) or 1.0
    pcm16 = np.clip((stereo / peak) * 0.65 * 32767.0, -32768, 32767).astype("<i2")
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def two_pass_loudnorm(in_wav: Path, out_wav: Path) -> dict[str, Any]:
    p1 = subprocess.run(
        [
            "ffmpeg", "-y", "-nostats", "-threads", "2", "-i", str(in_wav),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-",
        ],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    if not m:
        raise RuntimeError("Could not parse loudnorm pass 1 JSON")
    stats = json.loads(m.group(0))
    af = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=summary"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2", "-i", str(in_wav),
            "-af", af, "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
        ],
        check=True,
    )
    p2 = subprocess.run(
        [
            "ffmpeg", "-nostats", "-threads", "2", "-i", str(out_wav),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-",
        ],
        capture_output=True, text=True, check=True,
    )
    m2 = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p2.stderr, re.S)
    return json.loads(m2.group(0)) if m2 else {}


def main() -> int:
    ap = argparse.ArgumentParser(description="Generic reusable Sob a Viseira audio builder.")
    ap.add_argument("--episode-dir", type=Path, required=True)
    ap.add_argument("--script", type=Path, required=True)
    ap.add_argument("--blocks", type=int, default=4)
    ap.add_argument("--out-name", default="master", help="Prefix for output WAVs in 02_roteiro_e_audio/")
    args = ap.parse_args()

    aud_dir = args.episode_dir / "02_roteiro_e_audio"
    blocks_dir = aud_dir / "_tts_blocks"
    blocks_dir.mkdir(parents=True, exist_ok=True)

    api_key = load_api_key()
    paras = extract_narration_paragraphs(args.script)
    blocks = group_into_blocks(paras, args.blocks)

    wavs: list[Path] = []
    act_cuts: list[float] = []
    elapsed = 0.0
    models_used: list[str] = []
    for name, txt in blocks:
        wav, model = synth_block(blocks_dir, name, txt, api_key)
        dur = ffprobe_dur(wav)
        wavs.append(wav)
        models_used.append(f"{name}:{model}({dur:.2f}s)")
        elapsed += dur
        act_cuts.append(elapsed)

    concat_txt = blocks_dir / "concat.txt"
    concat_txt.write_text("".join(f"file '{w.resolve()}'\n" for w in wavs), encoding="utf-8")

    voice_clean = aud_dir / f"{args.out_name}_voice_clean.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-f", "concat", "-safe", "0",
            "-i", str(concat_txt), "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le", str(voice_clean),
        ],
        check=True,
    )
    voice_dur = ffprobe_dur(voice_clean)

    while len(act_cuts) < 3:
        act_cuts.append(voice_dur * (len(act_cuts) + 1) / 4.0)
    bgm_wav = aud_dir / f"{args.out_name}_bgm_bed.wav"
    build_procedural_bgm(voice_dur, act_cuts[:3], bgm_wav)

    premaster = blocks_dir / "premaster_mix.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2",
            "-i", str(voice_clean), "-i", str(bgm_wav),
            "-filter_complex",
            (
                "[0:a]highpass=f=80,asplit=2[vm][vsc];"
                "[1:a]volume=-18dB[bb];"
                "[bb][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=25:release=400:knee=2.82843:makeup=1[bd];"
                "[vm][bd]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[out]"
            ),
            "-map", "[out]", "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le", str(premaster),
        ],
        check=True,
    )

    master_mix = aud_dir / f"{args.out_name}_master_mix.wav"
    ln_stats = two_pass_loudnorm(premaster, master_mix)

    meta = {
        "voice": VOICE,
        "models": models_used,
        "voice_dur_sec": round(voice_dur, 3),
        "act_cuts_sec": [round(x, 3) for x in act_cuts[:3]],
        "loudnorm": {
            "input_i": ln_stats.get("input_i"),
            "input_tp": ln_stats.get("input_tp"),
            "input_lra": ln_stats.get("input_lra"),
        },
        "voice_clean": str(voice_clean),
        "bgm_bed": str(bgm_wav),
        "master_mix": str(master_mix),
    }
    (aud_dir / f"{args.out_name}_audio_meta.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(meta, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
