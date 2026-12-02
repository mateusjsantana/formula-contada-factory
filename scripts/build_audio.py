#!/usr/bin/env python3
"""
Fórmula Contada — M4 Audio Pipeline
Generates per-scene PT-BR narration via edge-tts (with WordBoundary timestamps),
trims dead air, runs deadair.py audit, synthesizes copyright-free procedural BGM & SFX,
and outputs voice_raw.wav, voice_clean.wav, timestamps.json, subtitles.srt, and audio_manifest.json.
"""

from __future__ import annotations

import asyncio
import json
import math
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import edge_tts
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_RATE = 48000
VOICE = "pt-BR-AntonioNeural"
VOICE_RATE = "+2%"
SCENE_GAP_SEC = 0.25


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\n{res.stderr}")
    return res


def ffprobe_duration(path: Path) -> float:
    res = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ])
    return float(res.stdout.strip())


def write_wav_stereo(path: Path, stereo: np.ndarray, sr: int = SAMPLE_RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(stereo, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


async def synth_scene(
    scene: dict[str, Any],
    scenes_dir: Path,
    sem: asyncio.Semaphore,
) -> dict[str, Any]:
    scene_id = scene["scene_id"]
    text = scene["narration_text"].strip()
    mp3_path = scenes_dir / f"{scene_id}_raw.mp3"
    raw_wav = scenes_dir / f"{scene_id}_raw.wav"
    clean_wav = scenes_dir / f"{scene_id}_clean.wav"

    words: list[dict[str, Any]] = []
    async with sem:
        comm = edge_tts.Communicate(
            text,
            voice=VOICE,
            rate=VOICE_RATE,
            boundary="WordBoundary",
        )
        audio_bytes = bytearray()
        async for chunk in comm.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                audio_bytes.extend(chunk["data"])
            elif ctype == "WordBoundary":
                start = chunk["offset"] / 10_000_000.0
                dur = chunk["duration"] / 10_000_000.0
                w = chunk.get("text", "").strip()
                if w:
                    words.append({
                        "word": w,
                        "start": round(start, 4),
                        "end": round(start + dur, 4),
                        "scene_id": scene_id,
                    })
        mp3_path.write_bytes(bytes(audio_bytes))

    # Convert raw mp3 to 48kHz stereo WAV
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-i", str(mp3_path),
        "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
        str(raw_wav),
    ])
    raw_dur = ffprobe_duration(raw_wav)

    # Detect leading trim offset (first word start minus small 0.06s breath margin)
    lead_trim = 0.0
    if words and words[0]["start"] > 0.12:
        lead_trim = round(max(0.0, words[0]["start"] - 0.06), 4)

    # Trim leading & trailing silence while preserving natural cadence, then pad SCENE_GAP_SEC
    tail_end = raw_dur
    if words:
        tail_end = min(raw_dur, max(words[-1]["end"] + 0.18, lead_trim + 0.5))

    trim_dur = max(0.5, tail_end - lead_trim)
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-i", str(raw_wav),
        "-af", f"atrim=start={lead_trim}:duration={trim_dur},asetpts=PTS-STARTPTS,apad=pad_dur={SCENE_GAP_SEC}",
        "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
        str(clean_wav),
    ])
    clean_dur = ffprobe_duration(clean_wav)

    # Shift word timestamps by lead_trim
    shifted_words = []
    for w in words:
        s = max(0.0, round(w["start"] - lead_trim, 4))
        e = max(s + 0.02, round(w["end"] - lead_trim, 4))
        shifted_words.append({
            "word": w["word"],
            "start": s,
            "end": min(round(clean_dur - 0.02, 4), e),
            "scene_id": scene_id,
        })

    return {
        "scene_id": scene_id,
        "chunk_index": scene["chunk_index"],
        "raw_wav": raw_wav,
        "clean_wav": clean_wav,
        "raw_dur": raw_dur,
        "clean_dur": clean_dur,
        "words": shifted_words,
    }


def concat_wavs(wav_paths: list[Path], out_path: Path) -> float:
    list_file = out_path.parent / f".concat_{out_path.stem}.txt"
    list_file.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in wav_paths) + "\n",
        encoding="utf-8",
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
        str(out_path),
    ])
    list_file.unlink(missing_ok=True)
    return ffprobe_duration(out_path)


def format_srt_time(sec: float) -> str:
    ms_total = int(round(max(0.0, sec) * 1000))
    hrs = ms_total // 3_600_000
    rem = ms_total % 3_600_000
    mins = rem // 60_000
    rem %= 60_000
    secs = rem // 1000
    ms = rem % 1000
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def build_srt(words: list[dict[str, Any]], out_srt: Path) -> None:
    blocks = []
    idx = 1
    i = 0
    while i < len(words):
        chunk = words[i : i + 6]
        start = chunk[0]["start"]
        end = max(start + 0.35, chunk[-1]["end"])
        text = " ".join(w["word"] for w in chunk)
        blocks.append(f"{idx}\n{format_srt_time(start)} --> {format_srt_time(end)}\n{text}\n")
        idx += 1
        i += 6
    out_srt.write_text("\n".join(blocks), encoding="utf-8")


def synth_bgm_track(track_name: str, duration_sec: float, out_path: Path) -> None:
    """Synthesize clean dark documentary ambient BGM bed (100% original, copyright-free)."""
    n = int(math.ceil(duration_sec * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE

    configs = {
        "bgm_investigation_dark": (55.0, 82.41, 110.0, 0.45),     # A1 dark drone
        "bgm_financial_tension": (61.74, 92.50, 123.47, 0.65),    # B1 tense pulse
        "bgm_telemetry_drive": (65.41, 98.00, 130.81, 1.25),      # C2 rhythmic pulse
        "bgm_irony_climax": (58.27, 87.31, 116.54, 0.80),         # Bb1 dramatic swell
    }
    f0, f1, f2, pulse_hz = configs.get(track_name, (55.0, 82.41, 110.0, 0.5))

    # Sub-bass + fifth + octave warm drone with slow LFO
    lfo = 0.72 + 0.28 * np.sin(2.0 * np.pi * 0.12 * t)
    pulse = 0.80 + 0.20 * (0.5 + 0.5 * np.sin(2.0 * np.pi * pulse_hz * t)) ** 2

    left = (
        0.34 * np.sin(2.0 * np.pi * f0 * t)
        + 0.18 * np.sin(2.0 * np.pi * f1 * t + 0.4) * lfo
        + 0.10 * np.sin(2.0 * np.pi * f2 * t) * pulse
        + 0.04 * np.sin(2.0 * np.pi * (f2 * 1.5) * t) * pulse
    )
    right = (
        0.34 * np.sin(2.0 * np.pi * (f0 * 1.002) * t + 0.2)
        + 0.18 * np.sin(2.0 * np.pi * (f1 * 0.998) * t + 1.1) * lfo
        + 0.10 * np.sin(2.0 * np.pi * f2 * t + 0.7) * pulse
        + 0.04 * np.sin(2.0 * np.pi * (f2 * 1.5) * t + 0.5) * pulse
    )

    # Smooth fade in/out (1.5s)
    fade_samples = min(int(1.5 * SAMPLE_RATE), n // 4)
    if fade_samples > 0:
        env = np.ones(n, dtype=np.float32)
        env[:fade_samples] = np.linspace(0.0, 1.0, fade_samples, dtype=np.float32)
        env[-fade_samples:] = np.linspace(1.0, 0.0, fade_samples, dtype=np.float32)
        left *= env
        right *= env

    stereo = np.stack([left, right], axis=1) * 0.45
    write_wav_stereo(out_path, stereo)


def synth_sfx(sfx_dir: Path) -> dict[str, Path]:
    sfx_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    paths: dict[str, Path] = {}

    def save(name: str, sig: np.ndarray) -> None:
        p = sfx_dir / f"{name}.wav"
        stereo = np.stack([sig, sig], axis=1)
        write_wav_stereo(p, stereo)
        paths[name] = p

    # 1. stamp_impact: deep punchy thud
    t = np.arange(int(0.45 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
    freq = 135.0 * np.exp(-9.0 * t) + 38.0
    phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    thud = np.sin(phase) * np.exp(-7.5 * t)
    click = rng.normal(0, 0.25, len(t)).astype(np.float32) * np.exp(-45.0 * t)
    save("stamp_impact", 0.75 * thud + click)

    # 2. cash_document_sting: crisp metallic double chime
    t = np.arange(int(0.55 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
    s = (
        0.45 * np.sin(2.0 * np.pi * 1174.66 * t) * np.exp(-10.0 * t)
        + 0.35 * np.sin(2.0 * np.pi * 1760.0 * t) * np.exp(-8.0 * t)
        + 0.15 * np.sin(2.0 * np.pi * 2349.32 * t) * np.exp(-12.0 * t)
    )
    save("cash_document_sting", s)

    # 3. telemetry_tick: clean short digital blip
    t = np.arange(int(0.18 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
    s = 0.50 * np.sin(2.0 * np.pi * 1480.0 * t) * np.exp(-26.0 * t)
    save("telemetry_tick", s)

    # 4. whoosh_transition: filtered noise sweep
    t = np.arange(int(0.60 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
    noise = rng.normal(0, 1.0, len(t)).astype(np.float32)
    # Simple moving-average lowpass for warm whoosh
    kernel = np.ones(24, dtype=np.float32) / 24.0
    smooth = np.convolve(noise, kernel, mode="same")
    env = np.sin(np.pi * t / 0.60) ** 2
    save("whoosh_transition", 0.70 * smooth * env)

    # 5. team_radio_beep: F1 pit-wall two-tone beep
    t = np.arange(int(0.32 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
    mask1 = (t >= 0.0) & (t < 0.11)
    mask2 = (t >= 0.14) & (t < 0.25)
    s = np.zeros_like(t)
    s[mask1] = 0.45 * np.sin(2.0 * np.pi * 1050.0 * t[mask1])
    s[mask2] = 0.45 * np.sin(2.0 * np.pi * 1320.0 * t[mask2])
    save("team_radio_beep", s)

    # 6. riser_tension: rising sub-to-mid tension swell
    t = np.arange(int(1.8 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
    freq = 65.0 + 180.0 * (t / 1.8) ** 2
    phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    env = (t / 1.8) ** 1.6 * np.exp(-np.maximum(0.0, t - 1.65) * 20.0)
    save("riser_tension", 0.55 * np.sin(phase) * env)

    # 7. engine_bed_subtle: soft harmonic rumble
    t = np.arange(int(2.2 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
    freq = 92.0 + 38.0 * np.sin(np.pi * t / 2.2)
    phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    env = np.sin(np.pi * t / 2.2) ** 1.5
    s = (0.35 * np.sin(phase) + 0.18 * np.sin(2.0 * phase) + 0.10 * np.sin(3.0 * phase)) * env
    save("engine_bed_subtle", s)

    return paths


async def main() -> int:
    episode_id = sys.argv[1] if len(sys.argv) > 1 else "EP01"
    ep_dir = ROOT / "episodes" / episode_id
    plan_path = ep_dir / "02_script" / "scene_plan.json"
    audio_dir = ep_dir / "03_audio"
    scenes_dir = audio_dir / "scenes"
    bgm_dir = audio_dir / "bgm"
    sfx_dir = audio_dir / "sfx"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    bgm_dir.mkdir(parents=True, exist_ok=True)
    sfx_dir.mkdir(parents=True, exist_ok=True)

    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    scenes = plan["scenes"]
    print(f"[M4] Synthesizing {len(scenes)} scenes via edge-tts ({VOICE}, rate={VOICE_RATE})...")

    sem = asyncio.Semaphore(4)
    results = await asyncio.gather(*(synth_scene(s, scenes_dir, sem) for s in scenes))
    results.sort(key=lambda r: r["chunk_index"])

    raw_wavs = [r["raw_wav"] for r in results]
    clean_wavs = [r["clean_wav"] for r in results]

    voice_raw_path = audio_dir / "voice_raw.wav"
    voice_clean_path = audio_dir / "voice_clean.wav"
    raw_total = concat_wavs(raw_wavs, voice_raw_path)
    clean_total = concat_wavs(clean_wavs, voice_clean_path)

    print(f"[M4] voice_raw.wav: {raw_total:.2f}s | voice_clean.wav: {clean_total:.2f}s")

    # Build post-trim scene_timings & words
    all_words: list[dict[str, Any]] = []
    scene_timings: list[dict[str, Any]] = []
    cursor = 0.0
    scene_start_map: dict[str, float] = {}
    scene_end_map: dict[str, float] = {}

    for r in results:
        dur = r["clean_dur"]
        start_sec = round(cursor, 4)
        end_sec = round(cursor + dur, 4)
        scene_start_map[r["scene_id"]] = start_sec
        scene_end_map[r["scene_id"]] = end_sec
        scene_timings.append({
            "scene_id": r["scene_id"],
            "chunk_index": r["chunk_index"],
            "start_sec": start_sec,
            "end_sec": end_sec,
            "duration_sec": round(dur, 4),
        })
        for w in r["words"]:
            all_words.append({
                "word": w["word"],
                "start": round(cursor + w["start"], 4),
                "end": round(cursor + w["end"], 4),
                "scene_id": w["scene_id"],
            })
        cursor += dur

    # Write timestamps.json
    timestamps_payload = {
        "episode_id": episode_id,
        "duration_sec": round(clean_total, 4),
        "language": "pt-BR",
        "post_trim": True,
        "words": all_words,
        "scene_timings": scene_timings,
    }
    timestamps_path = audio_dir / "timestamps.json"
    timestamps_path.write_text(
        json.dumps(timestamps_payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Write subtitles.srt
    srt_path = audio_dir / "subtitles.srt"
    build_srt(all_words, srt_path)

    # Run youtube-agent-skill deadair.py audit on subtitles.srt (non-fatal audit report)
    deadair_script = ROOT / "skills" / "youtube-agent-skill" / "skills" / "yt-edit" / "deadair.py"
    if deadair_script.exists():
        audit = subprocess.run(
            [sys.executable, str(deadair_script), str(srt_path)],
            capture_output=True,
            text=True,
        )
        (audio_dir / "deadair_report.txt").write_text(
            audit.stdout + ("\n" + audit.stderr if audit.stderr else ""),
            encoding="utf-8",
        )

    # Synthesize contiguous BGM stems matching scene_plan bgm_track spans
    bgm_spans: list[tuple[str, float, float]] = []
    for s in scenes:
        track = s["bgm_track"]
        st = scene_start_map[s["scene_id"]]
        en = scene_end_map[s["scene_id"]]
        if bgm_spans and bgm_spans[-1][0] == track:
            bgm_spans[-1] = (track, bgm_spans[-1][1], en)
        else:
            bgm_spans.append((track, st, en))

    bgm_stems = []
    for idx, (track, st, en) in enumerate(bgm_spans, start=1):
        dur = max(1.0, en - st)
        stem_path = bgm_dir / f"{idx:02d}_{track}.wav"
        synth_bgm_track(track, dur, stem_path)
        bgm_stems.append({
            "id": f"bgm_{idx:02d}_{track}",
            "path": str(stem_path.relative_to(ROOT)),
            "start_sec": round(st, 4),
            "end_sec": round(en, 4),
            "base_gain_db": -16.0,
            "license": "Original Procedural Synthesis (CC0 / Royalty-Free)",
            "fom_free": True,
        })

    # Synthesize procedural SFX library & map timed sfx_events
    sfx_lib = synth_sfx(sfx_dir)
    sfx_events = []
    sfx_counter = 1
    for s in scenes:
        st = scene_start_map[s["scene_id"]]
        en = scene_end_map[s["scene_id"]]
        dur = en - st
        orig_dur = max(1.0, float(s.get("duration_sec", dur)))
        for cue in s.get("sfx_cues", []):
            sfx_type = cue["sfx_type"]
            if sfx_type not in sfx_lib:
                continue
            # Proportionally map offset to actual post-trim scene duration
            rel_offset = float(cue.get("offset_sec", 0.5)) * (dur / orig_dur)
            at_sec = round(min(en - 0.1, st + max(0.0, rel_offset)), 4)
            sfx_events.append({
                "id": f"sfx_{sfx_counter:03d}_{sfx_type}",
                "sfx_type": sfx_type,
                "path": str(sfx_lib[sfx_type].relative_to(ROOT)),
                "at_sec": at_sec,
                "gain_db": float(cue.get("gain_db", -10.0)),
                "license": "Original Procedural Synthesis (CC0 / Royalty-Free)",
                "fom_free": True,
            })
            sfx_counter += 1

    removed_sec = max(0.0, round(raw_total - clean_total, 4))
    audio_manifest = {
        "episode_id": episode_id,
        "voice_clean": str(voice_clean_path.relative_to(ROOT)),
        "voice_raw": str(voice_raw_path.relative_to(ROOT)),
        "timestamps_path": str(timestamps_path.relative_to(ROOT)),
        "sample_rate_hz": SAMPLE_RATE,
        "bgm_stems": bgm_stems,
        "sfx_events": sfx_events,
        "deadair_stats": {
            "raw_duration_sec": round(raw_total, 4),
            "clean_duration_sec": round(clean_total, 4),
            "removed_sec": removed_sec,
            "cuts_count": len(scenes),
            "floor_sec": SCENE_GAP_SEC,
        },
        "target_lufs": -14.0,
        "true_peak_dbtp": -1.5,
    }
    manifest_path = audio_dir / "audio_manifest.json"
    manifest_path.write_text(
        json.dumps(audio_manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"[M4] Wrote {timestamps_path.name}, {manifest_path.name}, {srt_path.name} ({len(all_words)} words, {len(sfx_events)} SFX, {len(bgm_stems)} BGM stems)")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
