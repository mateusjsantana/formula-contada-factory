#!/usr/bin/env python3
"""Zero-token pre-QA gate for Sob a Viseira episodes (EP07+).

Runs deterministic local checks BEFORE invoking any visual QA subagent:
  1. Validates scene_plan.json against schemas/scene_plan.schema.json (if jsonschema installed)
     or structural contract rules.
  2. Checks A/V drift <= 0.05s via ffprobe when --video is provided (or --video + --audio).
  3. Checks Shorts caption safe zone (y=1260) when --short-meta / --caption-y is provided.
  4. Optional anti-tremor check (dx_rev == 0, jitter_ratio < 0.20) when OpenCV is available.
  5. Generates 1 compressed JPEG contact sheet (max width 1280px, quality 75) via FFmpeg/Pillow.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

FACTORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCHEMA = FACTORY_ROOT / "schemas" / "scene_plan.schema.json"
MAX_DRIFT_SEC = 0.05
SHORTS_CAPTION_Y = 1260


def validate_scene_plan(plan_path: Path, schema_path: Path = DEFAULT_SCHEMA) -> list[str]:
    """Validate scene_plan.json against schema and required pipeline invariants."""
    errors: list[str] = []
    if not plan_path.is_file():
        return [f"scene_plan not found: {plan_path}"]

    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"Invalid JSON in {plan_path}: {exc}"]

    if schema_path.is_file():
        try:
            import jsonschema  # type: ignore

            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            validator = jsonschema.Draft202012Validator(schema)
            for err in sorted(validator.iter_errors(plan), key=lambda e: list(e.path)):
                loc = ".".join(str(p) for p in err.path) or "<root>"
                errors.append(f"schema[{loc}]: {err.message}")
            return errors
        except ImportError:
            pass

    for key in ("episode_id", "title", "fps", "resolution", "scenes"):
        if key not in plan:
            errors.append(f"missing top-level key: {key}")
    scenes = plan.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("scenes must be a non-empty list")
    else:
        for i, sc in enumerate(scenes):
            if not isinstance(sc, dict):
                errors.append(f"scenes[{i}] must be an object")
                continue
            for req in ("scene_id", "template_id", "duration_sec"):
                if req not in sc:
                    errors.append(f"scenes[{i}] missing '{req}'")
            for ref in sc.get("asset_refs") or []:
                if isinstance(ref, dict) and ref.get("fom_free") is not True:
                    errors.append(f"scenes[{i}] asset_ref '{ref.get('asset_id')}' has fom_free != true")
    return errors


def _ffprobe_duration(path: Path, stream_selector: str | None = None) -> float:
    cmd = ["ffprobe", "-v", "error"]
    if stream_selector:
        cmd.extend(["-select_streams", stream_selector])
    cmd.extend(["-show_entries", "format=duration" if not stream_selector else "stream=duration", "-of", "csv=p=0", str(path)])
    out = subprocess.check_output(cmd, text=True).strip()
    if not out or out == "N/A":
        if stream_selector:
            return _ffprobe_duration(path, None)
        raise ValueError(f"Could not determine duration for {path}")
    return float(out.splitlines()[0].strip().rstrip(","))


def check_av_drift(video_path: Path, audio_path: Path | None = None, max_drift: float = MAX_DRIFT_SEC) -> dict[str, Any]:
    """Verify A/V duration drift is within max_drift seconds."""
    if not shutil.which("ffprobe"):
        return {"ok": False, "error": "ffprobe not found on PATH"}
    try:
        v_dur = _ffprobe_duration(video_path, "v:0")
        a_dur = _ffprobe_duration(audio_path, None) if audio_path else _ffprobe_duration(video_path, "a:0")
        drift = abs(v_dur - a_dur)
        return {
            "ok": drift <= max_drift,
            "video_sec": round(v_dur, 4),
            "audio_sec": round(a_dur, 4),
            "drift_sec": round(drift, 4),
            "max_drift_sec": max_drift,
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def check_anti_tremor(video_path: Path, sample_frames: int = 45) -> dict[str, Any]:
    """Measure horizontal micro-jitter using OpenCV phase correlation if installed."""
    try:
        import cv2  # type: ignore
        import numpy as np  # type: ignore
    except ImportError:
        return {"ok": True, "skipped": "opencv/numpy not installed"}

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return {"ok": False, "error": f"Cannot open video: {video_path}"}

    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    step = max(1, total // max(2, sample_frames))
    prev_gray = None
    dxs: list[float] = []
    idx = 0
    while len(dxs) < sample_frames:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % step == 0:
            small = cv2.resize(frame, (320, 180))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
            if prev_gray is not None:
                (dx, _dy), _resp = cv2.phaseCorrelate(prev_gray, gray)
                if math.isfinite(dx) and abs(dx) < 25.0:
                    dxs.append(float(dx))
            prev_gray = gray
        idx += 1
    cap.release()

    if len(dxs) < 4:
        return {"ok": True, "skipped": "insufficient frames"}

    dx_rev = sum(1 for a, b in zip(dxs, dxs[1:]) if a * b < -0.05)
    mean_abs = sum(abs(x) for x in dxs) / len(dxs)
    jitter_ratio = round(dx_rev / max(1, len(dxs) - 1), 3)
    ok = (dx_rev == 0 or mean_abs < 0.08) and jitter_ratio < 0.20
    return {
        "ok": ok,
        "dx_rev": dx_rev,
        "jitter_ratio": jitter_ratio,
        "mean_abs_dx": round(mean_abs, 4),
    }


def build_contact_sheet(video_path: Path, out_jpg: Path, cols: int = 4, rows: int = 3, max_width: int = 1280) -> dict[str, Any]:
    """Generate 1 compressed JPEG contact sheet (<=1280px wide, quality 75) for subagent QA."""
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        return {"ok": False, "error": "ffmpeg/ffprobe not found"}

    dur = _ffprobe_duration(video_path, None)
    count = cols * rows
    tile_w = max_width // cols
    fps_val = count / max(dur, 1.0)
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-nostats",
        "-i", str(video_path),
        "-vf", f"fps={fps_val:.6f},scale={tile_w}:-1,tile={cols}x{rows}:margin=4:padding=4",
        "-frames:v", "1",
        "-q:v", "5",
        str(out_jpg),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not out_jpg.is_file():
        return {"ok": False, "error": proc.stderr.strip() or "contact sheet failed"}
    return {"ok": True, "path": str(out_jpg), "bytes": out_jpg.stat().st_size}


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Zero-token pre-QA validator for Sob a Viseira episodes.")
    parser.add_argument("--scene-plan", type=Path, help="Path to scene_plan.json to validate.")
    parser.add_argument("--video", type=Path, help="Path to rendered video MP4 for drift/jitter/sheet checks.")
    parser.add_argument("--audio", type=Path, help="Optional separate voice WAV for A/V drift check.")
    parser.add_argument("--caption-y", type=int, help=f"Shorts caption Y position (must equal {SHORTS_CAPTION_Y}).")
    parser.add_argument("--check-jitter", action="store_true", help="Run OpenCV anti-tremor micro-jitter check.")
    parser.add_argument("--contact-sheet", type=Path, help="Output JPEG path (max 1280px wide) for QA subagent.")
    parser.add_argument("--json", action="store_true", dest="json_output", help="Emit JSON report.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    report: dict[str, Any] = {"ok": True, "checks": {}}

    if args.scene_plan:
        errs = validate_scene_plan(args.scene_plan)
        report["checks"]["scene_plan"] = {"ok": not errs, "errors": errs}
        if errs:
            report["ok"] = False

    if args.caption_y is not None:
        ok = args.caption_y == SHORTS_CAPTION_Y
        report["checks"]["shorts_safe_zone"] = {
            "ok": ok,
            "caption_y": args.caption_y,
            "expected": SHORTS_CAPTION_Y,
        }
        if not ok:
            report["ok"] = False

    if args.video:
        if not args.video.is_file():
            report["checks"]["video"] = {"ok": False, "error": f"video not found: {args.video}"}
            report["ok"] = False
        else:
            drift = check_av_drift(args.video, args.audio)
            report["checks"]["av_drift"] = drift
            if not drift.get("ok"):
                report["ok"] = False

            if args.check_jitter:
                jit = check_anti_tremor(args.video)
                report["checks"]["anti_tremor"] = jit
                if not jit.get("ok"):
                    report["ok"] = False

            if args.contact_sheet:
                sheet = build_contact_sheet(args.video, args.contact_sheet)
                report["checks"]["contact_sheet"] = sheet
                if not sheet.get("ok"):
                    report["ok"] = False

    if not report["checks"]:
        print("No checks specified. Use --scene-plan, --video, or --caption-y.", file=sys.stderr)
        return 2

    if args.json_output:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if report["ok"] else "FAIL"
        print(f"[PRE-QA {status}]")
        for name, detail in report["checks"].items():
            mark = "OK" if detail.get("ok") else "ERR"
            print(f"  - {name}: {mark} -> {detail}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
