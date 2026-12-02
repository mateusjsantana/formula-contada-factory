"""Real FFmpeg/FFprobe media, loudness, visual, PNG, and sidechain ducking probes.

Pure Python 3.12 stdlib + external ffmpeg/ffprobe binaries. Zero third-party Python deps.
"""

from __future__ import annotations

import array
import json
import math
import re
import shutil
import struct
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Optional


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_LOUDNORM_RE = re.compile(r'\{\s*"input_i"\s*:.*?\}', re.DOTALL)
_BLACKDETECT_RE = re.compile(
    r"black_start:(?P<start>[0-9.]+)\s+black_end:(?P<end>[0-9.]+)\s+black_duration:(?P<dur>[0-9.]+)"
)
_MEAN_VOL_RE = re.compile(r"mean_volume:\s*([+-]?[0-9.]+)\s*dB")
_MAX_VOL_RE = re.compile(r"max_volume:\s*([+-]?[0-9.]+)\s*dB")


def require_ffmpeg_tools() -> tuple[str, str]:
    """Verify ffmpeg and ffprobe are installed; raise RuntimeError if absent."""
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    if not ffmpeg_bin or not ffprobe_bin:
        missing = [
            name
            for name, path in (("ffmpeg", ffmpeg_bin), ("ffprobe", ffprobe_bin))
            if not path
        ]
        raise RuntimeError(
            f"Required media tool(s) missing from PATH: {', '.join(missing)}. "
            "Install via: sudo apt-get update && sudo apt-get install -y ffmpeg"
        )
    return ffmpeg_bin, ffprobe_bin


def probe_media(path: Path, timeout_sec: int = 30) -> dict:
    """Run ffprobe and return normalized metadata, streams, and duration."""
    _, ffprobe_bin = require_ffmpeg_tools()
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Media file not found: {target}")

    proc = subprocess.run(
        [
            ffprobe_bin,
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(target),
        ],
        capture_output=True,
        text=True,
        timeout=timeout_sec,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"ffprobe failed on {target} (rc={proc.returncode}): {proc.stderr.strip()}"
        )
    raw = json.loads(proc.stdout)
    streams = raw.get("streams", [])
    fmt = raw.get("format", {})
    video_streams = [s for s in streams if s.get("codec_type") == "video"]
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]

    duration = 0.0
    if fmt.get("duration") not in (None, "N/A"):
        duration = float(fmt["duration"])
    elif video_streams and video_streams[0].get("duration") not in (None, "N/A"):
        duration = float(video_streams[0]["duration"])
    elif audio_streams and audio_streams[0].get("duration") not in (None, "N/A"):
        duration = float(audio_streams[0]["duration"])

    return {
        "path": str(target),
        "format": fmt,
        "streams": streams,
        "video_streams": video_streams,
        "audio_streams": audio_streams,
        "duration": duration,
        "size_bytes": target.stat().st_size,
    }


def parse_fps(rate_str: str) -> float:
    """Parse ffprobe rational frame rate string (e.g. '30/1', '30000/1001')."""
    if not rate_str or rate_str in {"0/0", "N/A"}:
        return 0.0
    return float(Fraction(rate_str))


def check_cfr(
    video_stream: dict, target_fps: float = 30.0, tol: float = 0.1
) -> tuple[bool, float, float]:
    """Verify constant frame rate (CFR) near target_fps."""
    r_fps = parse_fps(str(video_stream.get("r_frame_rate", "0/0")))
    avg_fps = parse_fps(str(video_stream.get("avg_frame_rate", "0/0")))
    ok = (
        abs(r_fps - target_fps) <= tol
        and abs(avg_fps - target_fps) <= tol
        and abs(r_fps - avg_fps) <= tol
    )
    return ok, r_fps, avg_fps


def probe_loudness(path: Path, timeout_sec: int = 60) -> dict:
    """Measure integrated LUFS & True Peak via fast audio-only (-vn) loudnorm JSON."""
    ffmpeg_bin, _ = require_ffmpeg_tools()
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Audio/video file not found: {target}")

    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-nostats",
            "-vn",
            "-i",
            str(target),
            "-af",
            "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        timeout=timeout_sec,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"ffmpeg loudnorm probe failed on {target} (rc={proc.returncode}): "
            f"{proc.stderr.strip()[-400:]}"
        )
    match = _LOUDNORM_RE.search(proc.stderr)
    if not match:
        raise RuntimeError(
            f"Could not parse loudnorm JSON from ffmpeg stderr for {target}"
        )
    parsed = json.loads(match.group(0))

    def _to_float(val: object) -> float:
        s = str(val).strip().lower()
        if s in {"-inf", "-infinity"}:
            return float("-inf")
        if s in {"inf", "infinity"}:
            return float("inf")
        return float(s)

    return {
        "input_i": _to_float(parsed["input_i"]),
        "input_tp": _to_float(parsed["input_tp"]),
        "input_lra": _to_float(parsed.get("input_lra", 0.0)),
        "input_thresh": _to_float(parsed.get("input_thresh", -70.0)),
    }


def probe_mean_volume(path: Path, timeout_sec: int = 45) -> dict:
    """Measure mean_volume and max_volume in dBFS via ffmpeg volumedetect."""
    ffmpeg_bin, _ = require_ffmpeg_tools()
    target = Path(path)
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-nostats",
            "-vn",
            "-i",
            str(target),
            "-af",
            "volumedetect",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        timeout=timeout_sec,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"ffmpeg volumedetect failed on {target} (rc={proc.returncode}): {proc.stderr[-300:]}"
        )
    mean_m = _MEAN_VOL_RE.search(proc.stderr)
    max_m = _MAX_VOL_RE.search(proc.stderr)
    return {
        "mean_volume_db": float(mean_m.group(1)) if mean_m else float("-inf"),
        "max_volume_db": float(max_m.group(1)) if max_m else float("-inf"),
    }


def detect_black_segments(
    path: Path,
    min_duration: float = 1.0,
    pix_th: float = 0.08,
    subsample_fps: Optional[int] = None,
    timeout_sec: int = 90,
) -> list[dict]:
    """Detect solid-black video intervals using ffmpeg blackdetect."""
    ffmpeg_bin, _ = require_ffmpeg_tools()
    target = Path(path)
    vf = f"blackdetect=d={min_duration}:pix_th={pix_th}"
    if subsample_fps is not None and subsample_fps > 0:
        vf = f"fps={subsample_fps},{vf}"

    cmd = [ffmpeg_bin, "-hide_banner", "-nostats"]
    if subsample_fps is not None and subsample_fps > 0:
        cmd.extend(["-skip_frame", "nokey"])
    cmd.extend(
        [
            "-i",
            str(target),
            "-vf",
            vf,
            "-an",
            "-f",
            "null",
            "-",
        ]
    )
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout_sec,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"ffmpeg blackdetect failed on {target} (rc={proc.returncode}): {proc.stderr[-300:]}"
        )
    segments = []
    for match in _BLACKDETECT_RE.finditer(proc.stderr):
        segments.append(
            {
                "start": float(match.group("start")),
                "end": float(match.group("end")),
                "duration": float(match.group("dur")),
            }
        )
    return segments


def _sample_png_luma_fast(path: Path) -> Optional[dict]:
    """Optional fast-path using PIL if present in the interpreter; falls back to ffmpeg."""
    try:
        from PIL import Image  # type: ignore
    except Exception:
        return None
    try:
        with Image.open(path) as img:
            gray = img.convert("L").resize((160, 90))
            pixels = gray.tobytes()
    except Exception:
        return None
    n = len(pixels)
    if n == 0:
        return None
    sum_y = float(sum(pixels))
    mean_y = sum_y / n
    var = sum((p - mean_y) ** 2 for p in pixels) / n
    return {
        "mean_luma": mean_y,
        "std_luma": math.sqrt(max(0.0, var)),
        "min_luma": float(min(pixels)),
        "max_luma": float(max(pixels)),
    }


def sample_frame_luma_stats(
    path: Path,
    timestamp_sec: Optional[float] = None,
    width: int = 160,
    height: int = 90,
    timeout_sec: int = 30,
) -> dict:
    """Decode one downscaled RGB frame (video or PNG) and compute luma mean & std-dev."""
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Image/video file not found: {target}")

    if timestamp_sec is None and target.suffix.lower() == ".png":
        fast = _sample_png_luma_fast(target)
        if fast is not None:
            return fast

    ffmpeg_bin, _ = require_ffmpeg_tools()

    cmd = [ffmpeg_bin, "-hide_banner", "-loglevel", "error"]
    if timestamp_sec is not None:
        cmd.extend(["-ss", f"{timestamp_sec:.3f}"])
    cmd.extend(
        [
            "-i",
            str(target),
            "-frames:v",
            "1",
            "-vf",
            f"scale={width}:{height}",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
    )
    proc = subprocess.run(cmd, capture_output=True, timeout=timeout_sec, check=False)
    expected_bytes = width * height * 3
    if proc.returncode != 0 or len(proc.stdout) < expected_bytes:
        raise RuntimeError(
            f"Failed to sample frame from {target} at t={timestamp_sec}: "
            f"rc={proc.returncode}, bytes={len(proc.stdout)}/{expected_bytes}, "
            f"stderr={proc.stderr.decode('utf-8', errors='replace').strip()}"
        )

    buf = proc.stdout[:expected_bytes]
    n_pixels = width * height
    sum_y = 0.0
    sum_y2 = 0.0
    min_y = 255.0
    max_y = 0.0
    for i in range(0, expected_bytes, 3):
        y = 0.299 * buf[i] + 0.587 * buf[i + 1] + 0.114 * buf[i + 2]
        sum_y += y
        sum_y2 += y * y
        if y < min_y:
            min_y = y
        if y > max_y:
            max_y = y
    mean_y = sum_y / n_pixels
    variance = max(0.0, (sum_y2 / n_pixels) - (mean_y * mean_y))
    return {
        "mean_luma": mean_y,
        "std_luma": math.sqrt(variance),
        "min_luma": min_y,
        "max_luma": max_y,
    }


def parse_png_dimensions(path: Path) -> tuple[int, int]:
    """Read PNG signature and IHDR width/height using pure stdlib struct."""
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"PNG file not found: {target}")
    with target.open("rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
        raise ValueError(f"Invalid PNG header: {target}")
    width, height = struct.unpack(">II", header[16:24])
    if width <= 0 or height <= 0:
        raise ValueError(f"Invalid PNG dimensions ({width}x{height}): {target}")
    return int(width), int(height)


def decode_mono_pcm16(
    path: Path, sample_rate: int = 16000, timeout_sec: int = 60
) -> array.array:
    """Decode audio stream to mono signed 16-bit PCM array('h')."""
    ffmpeg_bin, _ = require_ffmpeg_tools()
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-loglevel",
            "error",
            "-vn",
            "-i",
            str(path),
            "-ac",
            "1",
            "-ar",
            str(sample_rate),
            "-f",
            "s16le",
            "-",
        ],
        capture_output=True,
        timeout=timeout_sec,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout:
        raise RuntimeError(
            f"Failed to decode PCM from {path} (rc={proc.returncode}): "
            f"{proc.stderr.decode('utf-8', errors='replace')[:300]}"
        )
    # Trim trailing odd byte if any
    raw = proc.stdout[: len(proc.stdout) - (len(proc.stdout) % 2)]
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()
    return samples


def _rms_db_from_slices(
    samples: array.array, intervals: list[tuple[float, float]], sr: int
) -> float:
    total_sq = 0.0
    total_n = 0
    n_samples = len(samples)
    for start_s, end_s in intervals:
        i0 = max(0, int(start_s * sr))
        i1 = min(n_samples, int(end_s * sr))
        if i1 <= i0:
            continue
        seg = samples[i0:i1]
        for s in seg:
            total_sq += float(s) * float(s)
        total_n += len(seg)
    if total_n == 0 or total_sq <= 0.0:
        return -120.0
    rms = math.sqrt(total_sq / total_n) / 32768.0
    return 20.0 * math.log10(max(rms, 1e-9))


def _merge_speech_intervals(
    words: list[dict], merge_gap_sec: float = 0.15
) -> list[tuple[float, float]]:
    raw = sorted(
        (float(w["start"]), float(w["end"]))
        for w in words
        if "start" in w and "end" in w and float(w["end"]) > float(w["start"])
    )
    if not raw:
        return []
    merged: list[tuple[float, float]] = [raw[0]]
    for s, e in raw[1:]:
        ps, pe = merged[-1]
        if s <= pe + merge_gap_sec:
            merged[-1] = (ps, max(pe, e))
        else:
            merged.append((s, e))
    return merged


def _pause_intervals(
    speech: list[tuple[float, float]], total_dur: float, min_pause_sec: float = 0.5
) -> list[tuple[float, float]]:
    pauses: list[tuple[float, float]] = []
    prev_end = 0.0
    for s, e in speech:
        if s - prev_end >= min_pause_sec:
            pauses.append((prev_end, s))
        prev_end = max(prev_end, e)
    if total_dur - prev_end >= min_pause_sec:
        pauses.append((prev_end, total_dur))
    return pauses


def verify_sidechain_ducking(
    master_path: Path,
    voice_clean_path: Optional[Path],
    timestamps_data: dict,
    sample_rate: int = 8000,
) -> dict:
    """Opaque-box acoustic verification of voice+BGM mix & sidechain ducking.

    Uses 8 kHz mono PCM (fast in pure Python) and evaluates:
    1. Speech RMS > -26.0 dBFS in master (voice audible).
    2. Pause RMS in [-42.0, -14.0] dBFS in master (BGM present in pauses).
    3. Ducking dynamics (passes if EITHER holds):
       (a) Voice-subtracted residual attenuation >= 2.0 dB during speech vs pauses
           (when voice_clean_path is available and aligned), OR
       (b) Pause-release recovery >= 1.5 dB comparing early (+0.05..0.20s) vs
           settled (+0.45..0.80s) pause windows.
    """
    master_pcm = decode_mono_pcm16(master_path, sample_rate=sample_rate)
    total_dur = len(master_pcm) / float(sample_rate)
    words = timestamps_data.get("words", [])
    speech = _merge_speech_intervals(words)
    pauses = _pause_intervals(speech, total_dur, min_pause_sec=0.5)

    # Cap sampled intervals to keep pure-Python runtime < 1s on 10-min audio
    speech_sample = speech[:40]
    pause_sample = pauses[:40]

    speech_rms_db = _rms_db_from_slices(master_pcm, speech_sample, sample_rate)
    pause_rms_db = _rms_db_from_slices(master_pcm, pause_sample, sample_rate)

    # Check (b): Pause-release rise in master (skip first 0.08s after speech end for word-tail/AAC delay)
    early_windows = [
        (s + 0.08, s + 0.22) for s, e in pause_sample[:8] if (e - s) >= 1.0
    ]
    settled_windows = [
        (s + 0.65, min(e - 0.10, s + 1.25))
        for s, e in pause_sample[:8]
        if (e - s) >= 1.0
    ]
    release_rise_db: Optional[float] = None
    if early_windows and settled_windows:
        early_db = _rms_db_from_slices(master_pcm, early_windows, sample_rate)
        settled_db = _rms_db_from_slices(master_pcm, settled_windows, sample_rate)
        release_rise_db = settled_db - early_db

    # Check (a): Voice-subtracted residual when voice_clean_path is available
    # Includes small lag search (±45ms) to compensate for AAC encoder priming delay.
    residual_attenuation_db: Optional[float] = None
    if voice_clean_path is not None and Path(voice_clean_path).is_file():
        voice_pcm = decode_mono_pcm16(Path(voice_clean_path), sample_rate=sample_rate)
        n = min(len(master_pcm), len(voice_pcm))
        if abs(len(master_pcm) - len(voice_pcm)) / float(sample_rate) <= 5.0 and n > sample_rate and speech_sample:
            max_lag = int(0.045 * sample_rate)  # ±45ms
            s0, e0 = speech_sample[0]
            ref_i0 = max(max_lag, int((s0 + 0.2) * sample_rate))
            ref_i1 = min(n - max_lag, int(min(e0 - 0.1, s0 + 0.7) * sample_rate))
            best_lag = 0
            best_corr = -1.0
            if ref_i1 > ref_i0 + 100:
                for lag in range(-max_lag, max_lag + 1, 1):
                    c = 0.0
                    for idx in range(ref_i0, ref_i1, 2):
                        c += float(master_pcm[idx + lag]) * float(voice_pcm[idx])
                    if c > best_corr:
                        best_corr = c
                        best_lag = lag

            dot_mv = 0.0
            dot_vv = 0.0
            for start_s, end_s in speech_sample[:5]:
                i0 = max(max_lag, int((start_s + 0.15) * sample_rate))
                i1 = min(n - max_lag, int((end_s - 0.20) * sample_rate))
                for idx in range(i0, i1):
                    mv = float(master_pcm[idx + best_lag])
                    vv = float(voice_pcm[idx])
                    dot_mv += mv * vv
                    dot_vv += vv * vv
            if dot_vv > 1e-6:
                g = dot_mv / dot_vv

                def _resid_rms_db(intervals: list[tuple[float, float]]) -> float:
                    sq = 0.0
                    cnt = 0
                    for start_s, end_s in intervals[:5]:
                        i0 = max(max_lag, int((start_s + 0.15) * sample_rate))
                        i1 = min(n - max_lag, int((end_s - 0.20) * sample_rate))
                        for idx in range(i0, i1):
                            r = float(master_pcm[idx + best_lag]) - g * float(voice_pcm[idx])
                            sq += r * r
                        cnt += max(0, i1 - i0)
                    if cnt == 0 or sq <= 0.0:
                        return -120.0
                    return 20.0 * math.log10(max(math.sqrt(sq / cnt) / 32768.0, 1e-9))

                resid_speech_db = _resid_rms_db(speech_sample)
                resid_pause_db = _resid_rms_db(pause_sample)
                residual_attenuation_db = resid_pause_db - resid_speech_db

    voice_present = speech_rms_db > -26.0
    bgm_present = -42.0 <= pause_rms_db <= -14.0
    ducking_by_residual = (
        residual_attenuation_db is not None and residual_attenuation_db >= 2.0
    )
    ducking_by_release = release_rise_db is not None and release_rise_db >= 1.5
    passed = voice_present and bgm_present and (ducking_by_residual or ducking_by_release)

    return {
        "passed": passed,
        "voice_present": voice_present,
        "bgm_present": bgm_present,
        "speech_rms_db": round(speech_rms_db, 2),
        "pause_rms_db": round(pause_rms_db, 2),
        "residual_attenuation_db": (
            round(residual_attenuation_db, 2)
            if residual_attenuation_db is not None
            else None
        ),
        "release_rise_db": (
            round(release_rise_db, 2) if release_rise_db is not None else None
        ),
        "speech_intervals_count": len(speech),
        "pause_intervals_count": len(pauses),
    }
