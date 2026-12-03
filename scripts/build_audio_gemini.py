#!/usr/bin/env python3
"""
Fórmula Contada v3 — Gemini 2.5 Flash TTS Audio Pipeline (Voice: Algenib)
Synthesizes all 36 scenes of EP01 with natural documentary narration via Gemini TTS,
trims silence, updates post-trim scene_timings, mixes procedural BGM + SFX with
FFmpeg sidechain ducking, and loudnorm-masters to -14 LUFS / -1.5 dBTP.
"""

from __future__ import annotations

import base64
import concurrent.futures
import json
import math
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_RATE = 48000
VOICE = "Algenib"
MODEL = "gemini-2.5-flash-preview-tts"
SCENE_GAP_SEC = 0.25

DIRECTOR_PROMPT = (
    "Narre em português do Brasil com tom grave, envolvente e ritmo de documentário investigativo de Fórmula 1, "
    "como um contador de histórias natural, com pausas dramáticas curtas e sem parecer locutor comercial: "
)


def load_api_key() -> str:
    env_path = ROOT / ".env"
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("GEMINI_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("GEMINI_API_KEY not found in .env")


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {res.stderr[-1000:]}")
    return res


def ffprobe_duration(path: Path) -> float:
    res = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ])
    return float(res.stdout.strip())


def synth_scene_gemini(
    scene: dict[str, Any],
    scenes_dir: Path,
    api_key: str,
) -> dict[str, Any]:
    sid = scene["scene_id"]
    idx = scene["chunk_index"]
    clean_wav = scenes_dir / f"{sid}_algenib_clean.wav"
    pcm_path = scenes_dir / f"{sid}_algenib.pcm"

    if clean_wav.exists() and clean_wav.stat().st_size > 20_000:
        dur = ffprobe_duration(clean_wav)
        return {"scene_id": sid, "chunk_index": idx, "clean_wav": clean_wav, "clean_dur": dur}

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": DIRECTOR_PROMPT + scene["narration_text"].strip()}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": VOICE}
                }
            },
        },
    }
    body = json.dumps(payload).encode("utf-8")

    raw_pcm: bytes | None = None
    last_err = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(
                url,
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            parts = data["candidates"][0]["content"]["parts"]
            for p in parts:
                if "inlineData" in p:
                    raw_pcm = base64.b64decode(p["inlineData"]["data"])
                    break
            if raw_pcm:
                break
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")
            last_err = f"HTTP {e.code}: {err_body[:300]}"
            wait = 4.0 * (attempt + 1)
            time.sleep(wait)
        except Exception as e:
            last_err = str(e)
            time.sleep(3.0 * (attempt + 1))

    if not raw_pcm:
        raise RuntimeError(f"Gemini TTS failed for {sid}: {last_err}")

    pcm_path.write_bytes(raw_pcm)
    # Convert 24kHz mono s16le -> 48kHz stereo WAV, trim dead silence at edges, pad clean 0.25s gap
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(pcm_path),
        "-af", (
            "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-45dB,"
            "areverse,silenceremove=start_periods=1:start_duration=0.05:start_threshold=-45dB,areverse,"
            f"apad=pad_dur={SCENE_GAP_SEC}"
        ),
        "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
        str(clean_wav),
    ])
    pcm_path.unlink(missing_ok=True)
    dur = ffprobe_duration(clean_wav)
    return {"scene_id": sid, "chunk_index": idx, "clean_wav": clean_wav, "clean_dur": dur}


def read_wav_float(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        n = wf.getnframes()
        raw = wf.readframes(n)
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch == 1:
        return np.stack([data, data], axis=1)
    return data.reshape(-1, ch)[:, :2]


def write_wav_float(path: Path, stereo: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(stereo, -0.98, 0.98) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def main() -> int:
    episode_id = sys.argv[1] if len(sys.argv) > 1 else "EP01"
    api_key = load_api_key()
    ep_dir = ROOT / "episodes" / episode_id
    plan = json.loads((ep_dir / "02_script" / "scene_plan.json").read_text(encoding="utf-8"))
    audio_dir = ep_dir / "03_audio"
    scenes_dir = audio_dir / "scenes_gemini"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    scenes = sorted(plan["scenes"], key=lambda s: s["chunk_index"])
    print(f"[TTS-V3] Synthesizing {len(scenes)} scenes via Gemini TTS ({MODEL}, voice={VOICE})...", flush=True)

    results = []
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(synth_scene_gemini, sc, scenes_dir, api_key) for sc in scenes]
        for fut in concurrent.futures.as_completed(futs):
            results.append(fut.result())
            done += 1
            if done % 6 == 0 or done == len(scenes):
                print(f"[TTS-V3] Progress: {done}/{len(scenes)} scenes ({int(round(100*done/len(scenes)))}%)", flush=True)

    results.sort(key=lambda r: r["chunk_index"])

    # Concat clean voiceover
    concat_txt = scenes_dir / ".concat_v3.txt"
    concat_txt.write_text(
        "\n".join(f"file '{r['clean_wav'].resolve().as_posix()}'" for r in results) + "\n",
        encoding="utf-8",
    )
    voice_clean_v3 = audio_dir / "voice_clean_v3.wav"
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
        str(voice_clean_v3),
    ])
    concat_txt.unlink(missing_ok=True)
    total_dur = ffprobe_duration(voice_clean_v3)

    # Save exact scene_timings_v3.json
    scene_timings = []
    cursor = 0.0
    for r in results:
        st = round(cursor, 4)
        en = round(cursor + r["clean_dur"], 4)
        scene_timings.append({
            "scene_id": r["scene_id"],
            "chunk_index": r["chunk_index"],
            "start_sec": st,
            "end_sec": en,
            "duration_sec": round(r["clean_dur"], 4),
        })
        cursor += r["clean_dur"]

    (audio_dir / "scene_timings_v3.json").write_text(
        json.dumps({"episode_id": episode_id, "voice": VOICE, "duration_sec": round(total_dur, 4), "scene_timings": scene_timings}, indent=2) + "\n",
        encoding="utf-8",
    )

    # Mix subtle BGM (ducked under Algenib) + SFX + loudnorm -14 LUFS -> master_mix_v3.wav
    audio_manifest = json.loads((audio_dir / "audio_manifest.json").read_text(encoding="utf-8"))
    total_samples = int(math.ceil(total_dur * SAMPLE_RATE))

    bgm_buf = np.zeros((total_samples, 2), dtype=np.float32)
    # Loop existing dark BGM stems cleanly across full v3 duration
    bgm_files = [ROOT / st["path"] for st in audio_manifest["bgm_stems"] if (ROOT / st["path"]).exists()]
    pos = 0
    bi = 0
    while pos < total_samples and bgm_files:
        data = read_wav_float(bgm_files[bi % len(bgm_files)]) * (10.0 ** (-18.0 / 20.0))
        take = min(len(data), total_samples - pos)
        bgm_buf[pos : pos + take] += data[:take]
        pos += take
        bi += 1
    bgm_v3 = scenes_dir / "bgm_bed_v3.wav"
    write_wav_float(bgm_v3, bgm_buf)

    # Map SFX cues proportionally to v3 scene timings
    sfx_buf = np.zeros((total_samples, 2), dtype=np.float32)
    sfx_dir = audio_dir / "sfx"
    sfx_cache: dict[str, np.ndarray] = {}
    timing_map = {t["scene_id"]: t for t in scene_timings}
    for s in scenes:
        tm = timing_map[s["scene_id"]]
        orig_dur = max(1.0, float(s.get("duration_sec", tm["duration_sec"])))
        for cue in s.get("sfx_cues", []):
            stype = cue["sfx_type"]
            sp = sfx_dir / f"{stype}.wav"
            if not sp.exists():
                continue
            if stype not in sfx_cache:
                sfx_cache[stype] = read_wav_float(sp)
            data = sfx_cache[stype] * (10.0 ** (float(cue.get("gain_db", -11.0)) / 20.0))
            rel = float(cue.get("offset_sec", 0.5)) * (tm["duration_sec"] / orig_dur)
            at_idx = int(round((tm["start_sec"] + max(0.0, rel)) * SAMPLE_RATE))
            end_idx = min(total_samples, at_idx + len(data))
            if end_idx > at_idx:
                sfx_buf[at_idx:end_idx] += data[: end_idx - at_idx]
    sfx_v3 = scenes_dir / "sfx_bus_v3.wav"
    write_wav_float(sfx_v3, sfx_buf)

    master_mix_v3 = audio_dir / "master_mix_v3.wav"
    filter_complex = (
        "[0:a]asplit=2[voice_main][voice_sc];"
        "[1:a][voice_sc]sidechaincompress=threshold=0.015:ratio=6:attack=20:release=350:makeup=1[bgm_ducked];"
        "[voice_main][bgm_ducked][2:a]amix=inputs=3:duration=first:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11[outa]"
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-i", str(voice_clean_v3),
        "-i", str(bgm_v3),
        "-i", str(sfx_v3),
        "-filter_complex", filter_complex,
        "-map", "[outa]",
        "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
        str(master_mix_v3),
    ])
    print(f"[TTS-V3] DONE! voice_clean_v3.wav ({total_dur:.2f}s) + master_mix_v3.wav ready!", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
