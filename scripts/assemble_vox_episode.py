#!/usr/bin/env python3
"""Generic reusable data-driven video assembler for Sob a Viseira (EP07+).

Renders any episode defined by scene_plan.json via the single Remotion composition
VoxEpisodeEngine (zero per-episode .tsx files), caches per-scene segments, enforces
exact integer frame counts (round(end*30) - round(start*30)) for zero drift, and
muxes with the mastered -14 LUFS audio track.

Usage:
  .venv/bin/python scripts/assemble_vox_episode.py \
    --scene-plan videos/V010_EP07_.../02_roteiro_e_audio/scene_plan.json \
    --audio videos/V010_EP07_.../02_roteiro_e_audio/ep07_master_mix.wav \
    --photos-dir videos/V010_EP07_.../03_assets_e_qa/real_photos \
    --out videos/V010_EP07_.../04_entregaveis_16x9/EP07_master_16x9_1080p.mp4
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

FACTORY_ROOT = Path(__file__).resolve().parent.parent
REMOTION_DIR = FACTORY_ROOT / "templates" / "remotion"
FPS = 30


def ffprobe_dur(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)]
    ).decode().strip()
    return float(out)


def stage_assets(photos_dir: Path, stage_name: str) -> Path:
    dst = REMOTION_DIR / "public" / stage_name
    dst.mkdir(parents=True, exist_ok=True)
    for src in photos_dir.iterdir():
        if src.is_file() and src.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            target = dst / src.name
            if not target.exists() or target.stat().st_size != src.stat().st_size:
                shutil.copy2(src, target)
    return dst


def ensure_bundle(bundle_dir: Path, remotion_log: Path = Path("/tmp/remotion.log")) -> Path:
    if (bundle_dir / "index.html").is_file():
        return bundle_dir
    bundle_dir.parent.mkdir(parents=True, exist_ok=True)
    with remotion_log.open("a", encoding="utf-8") as logf:
        logf.write(f"\n=== BUNDLE -> {bundle_dir} ===\n")
        logf.flush()
        proc = subprocess.run(
            ["npx", "remotion", "bundle", "src/index.ts", f"--out-dir={bundle_dir.resolve()}", "--log=error"],
            cwd=str(REMOTION_DIR),
            stdout=logf,
            stderr=subprocess.STDOUT,
            check=False,
        )
    if proc.returncode != 0 or not (bundle_dir / "index.html").is_file():
        tail = remotion_log.read_text(encoding="utf-8", errors="ignore")[-1200:]
        raise RuntimeError(f"Remotion bundle failed (exit={proc.returncode}):\n{tail}")
    return bundle_dir


def render_remotion_scene(
    scene: dict[str, Any],
    frames: int,
    out_mp4: Path,
    cache_dir: Path,
    bundle_dir: Path,
    concurrency: int = 2,
    remotion_log: Path = Path("/tmp/remotion.log"),
) -> Path:
    props = dict(scene.get("template_props") or {})
    props["scene_id"] = scene["scene_id"]
    props["template_id"] = scene["template_id"]
    props["duration_sec"] = frames / FPS
    if scene.get("lower_third") and "lower_third" not in props:
        props["lower_third"] = scene["lower_third"]

    sig = hashlib.sha1(json.dumps({"props": props, "frames": frames}, sort_keys=True).encode()).hexdigest()[:12]
    cached = cache_dir / f"{scene['scene_id']}_{sig}.mp4"
    if cached.exists() and cached.stat().st_size > 20_000:
        return cached

    raw_mp4 = cache_dir / f"{scene['scene_id']}_{sig}_raw.mp4"
    props_file = cache_dir / f"{scene['scene_id']}_{sig}_props.json"
    props_file.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")

    cmd = [
        "npx", "remotion", "render", str(bundle_dir.resolve()), "VoxEpisodeEngine", str(raw_mp4.resolve()),
        f"--props={props_file.resolve()}",
        "--codec=h264",
        f"--concurrency={concurrency}",
        "--log=error",
    ]
    with remotion_log.open("a", encoding="utf-8") as logf:
        logf.write(f"\n=== RENDER {scene['scene_id']} ({frames}f) ===\n")
        logf.flush()
        proc = subprocess.run(cmd, cwd=str(REMOTION_DIR), stdout=logf, stderr=subprocess.STDOUT, check=False)
    if proc.returncode != 0 or not raw_mp4.exists():
        tail = remotion_log.read_text(encoding="utf-8", errors="ignore")[-1200:]
        raise RuntimeError(f"Remotion render failed for {scene['scene_id']} (exit={proc.returncode}):\n{tail}")

    # Normalize exact frame count, CFR 30fps, yuv420p, no audio stream
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2",
            "-i", str(raw_mp4),
            "-vf", f"scale=1920:1080,fps={FPS},format=yuv420p",
            "-frames:v", str(frames),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an",
            "-video_track_timescale", "30000",
            str(cached),
        ],
        check=True,
    )
    raw_mp4.unlink(missing_ok=True)
    return cached


def main() -> int:
    ap = argparse.ArgumentParser(description="Generic VoxEpisodeEngine assembler (EP07+).")
    ap.add_argument("--scene-plan", type=Path, required=True)
    ap.add_argument("--audio", type=Path, required=True)
    ap.add_argument("--photos-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--stage-name", default="vox_ep_assets")
    ap.add_argument("--concurrency", type=int, default=1)
    ap.add_argument("--cache-dir", type=Path, default=Path("/tmp/vox_ep_cache"))
    args = ap.parse_args()

    plan = json.loads(args.scene_plan.read_text(encoding="utf-8"))
    scenes = plan["scenes"]
    audio_dur = ffprobe_dur(args.audio)
    total_audio_frames = round(audio_dur * FPS)

    stage_assets(args.photos_dir, args.stage_name)
    args.cache_dir.mkdir(parents=True, exist_ok=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)

    bundle_dir = ensure_bundle(args.cache_dir / "bundle")

    seg_paths: list[Path] = []
    frame_cursor = 0
    for idx, sc in enumerate(scenes):
        if idx == len(scenes) - 1:
            end_frame = total_audio_frames
        else:
            end_frame = round(float(sc["target_end_sec"]) * FPS)
        frames = max(30, end_frame - frame_cursor)
        seg = render_remotion_scene(
            sc,
            frames=frames,
            out_mp4=args.out,
            cache_dir=args.cache_dir,
            bundle_dir=bundle_dir,
            concurrency=args.concurrency,
        )
        seg_paths.append(seg)
        frame_cursor += frames
        print(f"[SCENE {idx+1:02d}/{len(scenes):02d}] {sc['scene_id']} -> {frames}f ({frames/FPS:.2f}s)", flush=True)

    concat_txt = args.cache_dir / f"{plan['episode_id']}_concat.txt"
    concat_txt.write_text("".join(f"file '{p.resolve()}'\n" for p in seg_paths), encoding="utf-8")

    # Concat video stream + mux with mastered audio (shortest=false, exact frame-lock)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-i", str(args.audio),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            "-t", f"{audio_dur:.4f}",
            str(args.out),
        ],
        check=True,
    )
    out_dur = ffprobe_dur(args.out)
    print(f"[DONE] {args.out} | size={args.out.stat().st_size//1024//1024}MB | video={out_dur:.3f}s | audio={audio_dur:.3f}s | drift={abs(out_dur-audio_dur):.4f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
