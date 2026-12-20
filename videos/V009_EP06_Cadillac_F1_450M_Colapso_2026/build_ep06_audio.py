#!/usr/bin/env python3
"""Build EP06 audio: Gemini 3.8 Flash TTS (Algenib) + 4-act procedural BGM + sidechain ducking + 2-pass loudnorm + Whisper word sync."""
import base64
import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
import numpy as np
import wave

ROOT = Path("/home/antigravity/mateusjsantana/formula-contada-factory")
BASE = ROOT / "videos/V009_EP06_Cadillac_F1_450M_Colapso_2026"
ROTEIRO = BASE / "02_roteiro_e_audio/roteiro_ep06.md"
AUD = BASE / "02_roteiro_e_audio"
AUD.mkdir(parents=True, exist_ok=True)

VOICE = "Algenib"
MODELS = ["gemini-3.8-flash-tts", "gemini-2.5-flash-tts"]

# PT-BR phonetic tweaks strictly for natural TTS pronunciation (never leak instructions!)
PHONETICS = [
    (r"\bpadock\b|\bpaddock\b", "padóque"),
    (r"\bToto Wolff\b", "Tôto Vólf"),
    (r"\bWolff\b", "Vólf"),
    (r"\bGuggenheim Partners\b", "Guguenráim Pártners"),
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
    (r"\bMarcin Budkowski\b", "Mártin Budkóvski"),
    (r"\bBudkowski\b", "Budkóvski"),
    (r"\bDan Towriss\b", "Dén Tôuris"),
    (r"\bTowriss\b", "Tôuris"),
    (r"\bMark Walter\b", "Marc Uólter"),
    (r"\bWalter\b", "Uólter"),
    (r"\bMichael Andretti\b", "Máicol Andrêti"),
    (r"\bAndretti\b", "Andrêti"),
    (r"\bZak Brown\b", "Zék Bráun"),
    (r"\bMohammed Ben Sulayem\b", "Morraméd Bén Sulaiêm"),
    (r"\bLewis Hamilton\b", "Lúis Rêmilton"),
    (r"\bCraig Skinner\b", "Crêig Esquinér"),
    (r"\bEric Blandin\b", "Éric Blandãn"),
    (r"\bTim Lean\b", "Tim Lin"),
    (r"\bTWG Global\b", "Tê Dáblio Gê Glôubal"),
    (r"\bTWG Motorsports\b", "Tê Dáblio Gê Môtorsports"),
    (r"\bTWG\b", "Tê Dáblio Gê"),
    (r"\bBBC Sport\b", "Bê Bê Cê Espórt"),
    (r"\bWall Street Journal\b", "Uól Estrít Djôrnal"),
    (r"\bFenway Sports Group\b", "Fênuei Espórts Grúp"),
    (r"\bLos Angeles Lakers\b", "Los Ângeles Lêikers"),
    (r"\bLos Angeles Sparks\b", "Los Ângeles Espárks"),
    (r"\bChelsea\b", "Chélsi"),
    (r"\bBloomberg\b", "Blúmberg"),
    (r"\bCompanies House\b", "Câmpanis Ráuz"),
    (r"\bGM Performance Power Units\b", "Gê Ême Perfórmance Páuer Iúnits"),
    (r"\bSportico\b", "Espórtico"),
    (r"\bThe Race\b", "Dê Rêis"),
    (r"\bRacer\b", "Rêisser"),
    (r"\bMotorsport Week\b", "Môtorsport Uíc"),
    (r"\bFishers\b", "Fíchers"),
    (r"\bSilverstone\b", "Sílverston"),
    (r"\bDelaware Life\b", "Délauér Láif"),
    (r"\bClear Spring Life\b", "Clíer Espríng Láif"),
    (r"\bGainbridge Life\b", "Guêinbridj Láif"),
    (r"\bGroup 1001\b", "Grúp mil e um"),
    (r"\bRed Bull\b", "Réd Búl"),
    (r"\bRed Sox\b", "Réd Sócs"),
    (r"\bLiverpool\b", "Líverpul"),
    (r"\bMcLaren\b", "MaCláren"),
    (r"\bAston Martin\b", "Áston Mártin"),
    (r"\bSEC\b", "Ésse Ê Cê"),
    (r"\bDOJ\b", "Dê Ô Djêi"),
    (r"\bFIA\b", "Fía"),
    (r"\bF1\b", "Fórmula Um"),
]


def parse_acts(md_path: Path) -> list[tuple[str, str]]:
    acts: list[tuple[str, list[str]]] = []
    cur_name = ""
    for line in md_path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("## ATO"):
            num = len(acts) + 1
            cur_name = f"ep06_ato{num}"
            acts.append((cur_name, []))
            continue
        if not cur_name or not s or s.startswith("#") or s.startswith(">") or s.startswith("---") or s.startswith("**["):
            continue
        acts[-1][1].append(s)
    out = []
    for name, paras in acts:
        txt = " ".join(paras)
        # Ensure zero brackets inside spoken text
        assert "[" not in txt and "]" not in txt, f"Bracket leaked in {name}: {txt}"
        for pat, rep in PHONETICS:
            txt = re.sub(pat, rep, txt)
        out.append((name, txt))
    return out


def ffprobe_dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)]
        ).decode().strip()
    )


def synth_block(name: str, text: str, api_key: str) -> tuple[Path, str]:
    raw_f = AUD / f"{name}.raw"
    wav = AUD / f"{name}.wav"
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
            # Only leading/trailing silence trim (-50dB); NEVER mid-speech silenceremove!
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error", "-nostats", *in_args,
                "-af", "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-50dB:detection=peak,areverse,apad=pad_dur=0.35,loudnorm=I=-16:TP=-1.5:LRA=6",
                "-ar", "48000", "-ac", "2", str(wav),
            ], check=True)
            return wav, model
        except urllib.error.HTTPError as e:
            last_err = f"{model} HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')[:220]}"
            print(f"[TTS RETRY] {last_err}", flush=True)
            if e.code in (401, 403):
                raise RuntimeError(last_err)
    raise RuntimeError(f"All TTS models failed for {name}: {last_err}")


def build_procedural_bgm(dur_sec: float, act_cuts: list[float], out_wav: Path):
    """Synthesize FOM-free, instrumental 4-act documentary BGM bed (48kHz stereo)."""
    sr = 48000
    n = int(np.ceil((dur_sec + 3.0) * sr))
    t = np.arange(n, dtype=np.float32) / sr

    # Subtle dark harmonic drones + muted pulses evolving across the 4 acts
    c1, c2, c3 = act_cuts[0], act_cuts[1], act_cuts[2]

    # Root notes in Hz (A minor -> F minor -> D minor -> E minor/A resolution)
    env1 = np.clip((c1 + 1.2 - t) / 1.5, 0, 1)
    env2 = np.clip((t - (c1 - 0.8)) / 1.5, 0, 1) * np.clip((c2 + 1.2 - t) / 1.5, 0, 1)
    env3 = np.clip((t - (c2 - 0.8)) / 1.5, 0, 1) * np.clip((c3 + 1.2 - t) / 1.5, 0, 1)
    env4 = np.clip((t - (c3 - 0.8)) / 1.5, 0, 1)

    # Low sub-bass drones (pure, warm, zero harsh highs in 1-4kHz speech band)
    pad1 = env1 * (0.45 * np.sin(2 * np.pi * 55.0 * t) + 0.22 * np.sin(2 * np.pi * 82.41 * t) + 0.14 * np.sin(2 * np.pi * 110.0 * t))
    pad2 = env2 * (0.42 * np.sin(2 * np.pi * 43.65 * t) + 0.20 * np.sin(2 * np.pi * 65.41 * t) + 0.14 * np.sin(2 * np.pi * 103.83 * t))
    pad3 = env3 * (0.40 * np.sin(2 * np.pi * 73.42 * t) + 0.20 * np.sin(2 * np.pi * 110.0 * t) + 0.12 * np.sin(2 * np.pi * 146.83 * t))
    pad4 = env4 * (0.46 * np.sin(2 * np.pi * 55.0 * t) + 0.24 * np.sin(2 * np.pi * 130.81 * t) + 0.16 * np.sin(2 * np.pi * 164.81 * t))

    # Muted rhythmic pulse (different BPM per act per sfx-bgm-rules.md)
    pulse1 = env1 * (0.5 + 0.5 * np.sin(2 * np.pi * (98 / 60) * t)) ** 4 * 0.22 * np.sin(2 * np.pi * 110.0 * t)
    pulse2 = env2 * (0.5 + 0.5 * np.sin(2 * np.pi * (92 / 60) * t)) ** 6 * 0.20 * np.sin(2 * np.pi * 130.81 * t)
    pulse3 = env3 * (0.5 + 0.5 * np.sin(2 * np.pi * (114 / 60) * t)) ** 6 * 0.25 * np.sin(2 * np.pi * 146.83 * t)
    pulse4 = env4 * (0.5 + 0.5 * np.sin(2 * np.pi * (96 / 60) * t)) ** 4 * 0.18 * np.sin(2 * np.pi * 110.0 * t)

    # Subtle stereo shimmer (very low level)
    lfo_l = 0.85 + 0.15 * np.sin(2 * np.pi * 0.13 * t)
    lfo_r = 0.85 + 0.15 * np.cos(2 * np.pi * 0.17 * t)
    mono = (pad1 + pad2 + pad3 + pad4 + pulse1 + pulse2 + pulse3 + pulse4) * 0.35

    # Soft fade in & fade out
    fi = int(1.5 * sr)
    fo = int(3.0 * sr)
    mono[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
    mono[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)

    stereo = np.stack([mono * lfo_l, mono * lfo_r], axis=1)
    # Soft clip safety
    peak = np.max(np.abs(stereo)) or 1.0
    stereo = (stereo / peak) * 0.65
    pcm16 = np.clip(stereo * 32767.0, -32768, 32767).astype("<i2")
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def two_pass_loudnorm(in_wav: Path, out_wav: Path):
    p1 = subprocess.run([
        "ffmpeg", "-y", "-nostats", "-threads", "2", "-i", str(in_wav),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
        "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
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
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2", "-i", str(in_wav),
        "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
    ], check=True)
    # Verify pass
    p2 = subprocess.run([
        "ffmpeg", "-nostats", "-threads", "2", "-i", str(out_wav),
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    m2 = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p2.stderr, re.S)
    return json.loads(m2.group(0)) if m2 else {}


def run_whisper(voice_wav: Path):
    from faster_whisper import WhisperModel
    pcm = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(voice_wav),
        "-f", "f32le", "-ac", "1", "-ar", "16000", "-",
    ])
    audio_np = np.frombuffer(pcm, dtype=np.float32)
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments_gen, _ = model.transcribe(audio_np, language="pt", word_timestamps=True, vad_filter=False)
    segs_out = []
    words_out = []
    for seg in segments_gen:
        segs_out.append({"start": round(seg.start, 3), "end": round(seg.end, 3), "text": seg.text.strip()})
        for w in (seg.words or []):
            words_out.append({"start": round(w.start, 3), "end": round(w.end, 3), "word": w.word.strip()})
    (AUD / "whisper_ep06_segments.json").write_text(json.dumps(segs_out, ensure_ascii=False, indent=2), encoding="utf-8")
    (AUD / "whisper_ep06_words.json").write_text(json.dumps(words_out, ensure_ascii=False, indent=2), encoding="utf-8")

    joined = " ".join(s["text"] for s in segs_out).lower()
    for bad in ["narre em português", "voice over", "read this aloud", "system instruction"]:
        assert bad not in joined, f"Prompt leak detected in Whisper: {bad}"
    return len(segs_out), len(words_out)


def main():
    api_key = (os.environ.get("GEMINI_API_KEY_V") or os.environ.get("GEMINI_TTS_API_KEY") or os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY_V missing in env")

    acts = parse_acts(ROTEIRO)
    print(f"Parsed {len(acts)} acts from {ROTEIRO.name}", flush=True)
    wavs = []
    act_cuts = []
    cum = 0.0
    models_used = []
    for name, txt in acts:
        w, mod = synth_block(name, txt, api_key)
        d = ffprobe_dur(w)
        cum += d
        act_cuts.append(cum)
        wavs.append(w)
        models_used.append(f"{name}:{mod}")
        print(f"[TTS OK] {name} | {mod} | {d:.2f}s (cum {cum:.2f}s)", flush=True)

    concat_txt = AUD / "concat_ep06.txt"
    concat_txt.write_text("\n".join(f"file '{w}'" for w in wavs) + "\n", encoding="utf-8")
    voice_clean = AUD / "ep06_voice_clean.wav"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(voice_clean),
    ], check=True)
    voice_dur = ffprobe_dur(voice_clean)
    (AUD / "ep06_act_boundaries.json").write_text(json.dumps({"voice_dur": voice_dur, "act_ends": act_cuts, "models": models_used}, indent=2), encoding="utf-8")

    bgm_wav = AUD / "ep06_bgm_bed.wav"
    build_procedural_bgm(voice_dur, act_cuts, bgm_wav)

    premaster = AUD / "ep06_premaster.wav"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2",
        "-i", str(voice_clean), "-i", str(bgm_wav),
        "-filter_complex",
        "[0:a]highpass=f=80,equalizer=f=3500:width_type=h:width=1800:g=2,asplit=2[voice_main][voice_sc];"
        "[1:a]volume=-18dB[bgm_base];"
        "[bgm_base][voice_sc]sidechaincompress=threshold=0.02:ratio=8:attack=25:release=400:knee=2.82843:makeup=1[bgm_ducked];"
        "[voice_main][bgm_ducked]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[mix_vb]",
        "-map", "[mix_vb]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(premaster),
    ], check=True)

    master_wav = AUD / "ep06_master_mix.wav"
    final_stats = two_pass_loudnorm(premaster, master_wav)
    final_dur = ffprobe_dur(master_wav)

    n_seg, n_w = run_whisper(voice_clean)
    print(
        f"[MASTER OK] dur={final_dur:.2f}s | I={final_stats.get('input_i')} LUFS | "
        f"TP={final_stats.get('input_tp')} dBTP | LRA={final_stats.get('input_lra')} LU | "
        f"whisper_segs={n_seg} words={n_w}",
        flush=True,
    )


if __name__ == "__main__":
    main()
