#!/usr/bin/env python3
"""Compute environment detector, resource guard, FFmpeg builder, and Colab offload helper.

Runs safely on both the 2-vCPU local Google Remote VM (with strict thread/memory caps)
and Google Colab GPU/CPU runtimes. Uses Python 3.12 standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

FACTORY_ROOT = Path(__file__).resolve().parent.parent


def _read_meminfo_mb() -> dict[str, int]:
    """Parse /proc/meminfo on Linux and return memory metrics in MiB."""
    info = {"MemTotal": 0, "MemAvailable": 0, "SwapTotal": 0}
    meminfo = Path("/proc/meminfo")
    if not meminfo.is_file():
        return info
    for line in meminfo.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 2:
            key = parts[0].rstrip(":")
            if key in info:
                try:
                    info[key] = int(parts[1]) // 1024
                except ValueError:
                    pass
    return info


def _has_nvidia_gpu() -> bool:
    """Return True if nvidia-smi is available and reports a healthy GPU."""
    nvidia_smi = shutil.which("nvidia-smi")
    if not nvidia_smi:
        return False
    try:
        proc = subprocess.run(
            [nvidia_smi, "--query-gpu=name", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        return proc.returncode == 0 and bool(proc.stdout.strip())
    except OSError:
        return False


def detect_environment() -> dict[str, Any]:
    """Detect whether we are running on Google Colab or local VM and compute safe limits."""
    is_colab = bool(
        os.environ.get("COLAB_RELEASE_TAG")
        or os.environ.get("COLAB_GPU")
        or (Path("/content").exists() and importlib.util.find_spec("google.colab") is not None)
    )
    mode = "colab" if is_colab else "local_vm"

    cpu_count = os.cpu_count() or 1
    mem = _read_meminfo_mb()
    disk = shutil.disk_usage(FACTORY_ROOT if FACTORY_ROOT.exists() else Path.cwd())
    disk_free_gb = round(disk.free / (1024**3), 2)
    has_gpu = _has_nvidia_gpu()

    tools = {
        name: shutil.which(name)
        for name in ("ffmpeg", "ffprobe", "node", "npx", "google-chrome", "python3")
    }

    if mode == "colab":
        limits = {
            "ffmpeg_threads": max(2, min(cpu_count, 8)),
            "remotion_concurrency": max(1, min(cpu_count // 2, 4)),
            "hyperframes_concurrency": max(1, min(cpu_count // 2, 4)),
            "fps": 30,
        }
    else:
        limits = {
            "ffmpeg_threads": min(2, cpu_count),
            "remotion_concurrency": 1,
            "hyperframes_concurrency": 1,
            "fps": 30,
        }

    return {
        "mode": mode,
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "cpu_count": cpu_count,
        "ram_total_mb": mem["MemTotal"],
        "ram_available_mb": mem["MemAvailable"],
        "swap_total_mb": mem["SwapTotal"],
        "disk_free_gb": disk_free_gb,
        "has_gpu": has_gpu,
        "tools": tools,
        "limits": limits,
    }


def check_resources(
    min_ram_mb: int = 1024,
    min_disk_gb: float = 2.0,
    require_ffmpeg: bool = True,
) -> dict[str, Any]:
    """Check RAM, disk space, and required toolchain availability."""
    env = detect_environment()
    warnings: list[str] = []
    errors: list[str] = []

    if env["ram_available_mb"] > 0 and env["ram_available_mb"] < min_ram_mb:
        errors.append(
            f"Available RAM ({env['ram_available_mb']} MiB) is below minimum {min_ram_mb} MiB."
        )
    elif env["ram_available_mb"] > 0 and env["ram_available_mb"] < min_ram_mb * 1.5:
        warnings.append(
            f"Available RAM ({env['ram_available_mb']} MiB) is tight; keep concurrency=1."
        )

    if env["disk_free_gb"] < min_disk_gb:
        errors.append(
            f"Free disk ({env['disk_free_gb']} GiB) is below minimum {min_disk_gb} GiB."
        )

    if require_ffmpeg:
        for bin_name in ("ffmpeg", "ffprobe"):
            if not env["tools"].get(bin_name):
                errors.append(f"Required binary missing from PATH: {bin_name}")

    for opt_bin in ("node", "npx", "google-chrome"):
        if not env["tools"].get(opt_bin):
            warnings.append(f"Optional render binary not found on PATH: {opt_bin}")

    if not env["has_gpu"] and env["mode"] == "local_vm":
        warnings.append("No GPU detected on local_vm; using CPU-safe chunked 30fps limits.")

    return {
        "ok": len(errors) == 0,
        "warnings": warnings,
        "errors": errors,
        "env": env,
    }


def ffmpeg_cmd(
    inputs: list[str],
    output: str,
    filter_complex: str | None = None,
    video_args: list[str] | None = None,
    audio_args: list[str] | None = None,
    extra_args: list[str] | None = None,
    overwrite: bool = True,
    threads: int | None = None,
) -> list[str]:
    """Construct a safe FFmpeg command enforcing thread limits and clean argument ordering."""
    if not inputs:
        raise ValueError("ffmpeg_cmd requires at least one input path.")

    env = detect_environment()
    safe_threads = threads if threads is not None else int(env["limits"]["ffmpeg_threads"])

    cmd: list[str] = ["ffmpeg", "-hide_banner"]
    if overwrite:
        cmd.append("-y")
    cmd.extend(["-threads", str(safe_threads)])

    for inp in inputs:
        cmd.extend(["-i", str(inp)])

    if filter_complex:
        cmd.extend(["-filter_complex", filter_complex])

    if video_args:
        cmd.extend(video_args)
    if audio_args:
        cmd.extend(audio_args)
    if extra_args:
        cmd.extend(extra_args)

    cmd.append(str(output))
    return cmd


def run_job(
    cmd: list[str],
    cwd: str | Path | None = None,
    timeout_sec: int | None = None,
    check_memory: bool = True,
    min_ram_mb: int = 768,
    env: dict[str, str] | None = None,
    dry_run: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Execute a compute job with preflight memory checks and thread caps on local_vm."""
    detected = detect_environment()

    if check_memory and detected["mode"] == "local_vm":
        avail = detected["ram_available_mb"]
        if avail > 0 and avail < min_ram_mb:
            raise MemoryError(
                f"Preflight memory guard tripped: {avail} MiB available < {min_ram_mb} MiB required."
            )

    proc_env = os.environ.copy()
    if detected["mode"] == "local_vm":
        proc_env.setdefault("OMP_NUM_THREADS", str(detected["limits"]["ffmpeg_threads"]))
        proc_env.setdefault("UV_THREADPOOL_SIZE", "2")
    if env:
        proc_env.update(env)

    if dry_run:
        return subprocess.CompletedProcess(args=cmd, returncode=0, stdout="", stderr="")

    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd is not None else None,
        env=proc_env,
        timeout=timeout_sec,
        text=True,
        check=True,
    )


def export_colab_manifest(
    episode_id: str,
    tasks: list[dict[str, Any]],
    out_path: str | Path,
    drive_root: str = "/content/drive/MyDrive/YouTube_F1_Factory",
) -> Path:
    """Write a JSON offload manifest consumable by scripts/colab_render_offload.ipynb."""
    destination = Path(out_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": "1.0.0",
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "episode_id": episode_id,
        "drive_root": drive_root,
        "tasks": tasks,
    }
    destination.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return destination


def _default_colab_tasks(episode_id: str) -> list[dict[str, Any]]:
    return [
        {
            "task": "telemetry",
            "enabled": True,
            "output": f"episodes/{episode_id}/02_script/telemetry_data.json",
        },
        {
            "task": "whisper_align",
            "enabled": False,
            "input": f"episodes/{episode_id}/03_audio/{episode_id.lower()}_voice_clean.wav",
            "output": f"episodes/{episode_id}/03_audio/timestamps.json",
        },
        {
            "task": "render_chunks",
            "enabled": True,
            "scene_plan": f"episodes/{episode_id}/02_script/scene_plan.json",
            "output_dir": f"episodes/{episode_id}/04_chunks",
        },
        {
            "task": "master_ffmpeg",
            "enabled": True,
            "output": f"episodes/{episode_id}/05_final/{episode_id}_master_16x9_1080p.mp4",
        },
    ]


def offload_t4(
    episode_id: str,
    gpu: str = "T4",
    remote_cmd: str | None = None,
    manifest_out: str | Path | None = None,
    strict_t4: bool = False,
) -> dict[str, Any]:
    """Dispatch heavy work to Colab T4/L4 via colab_gpu_render.sh, or export a Drive manifest fallback."""
    colab_bin = shutil.which("colab") or str(Path.home() / ".local" / "bin" / "colab")
    ssh_pub = Path(os.environ.get("SSH_PUB", str(Path.home() / ".ssh" / "id_ed25519.pub")))
    runner_sh = FACTORY_ROOT / "scripts" / "colab_gpu_render.sh"

    colab_ready = Path(colab_bin).is_file() and os.access(colab_bin, os.X_OK) and ssh_pub.is_file()

    if colab_ready and runner_sh.is_file():
        cmd = ["bash", str(runner_sh), episode_id, gpu]
        if remote_cmd:
            cmd.append(remote_cmd)
        env = os.environ.copy()
        env["COLAB_BIN"] = colab_bin
        env["SSH_PUB"] = str(ssh_pub)
        proc = subprocess.run(cmd, env=env, check=False)
        return {
            "ok": proc.returncode == 0,
            "mode": "colab_ssh",
            "gpu": gpu,
            "episode_id": episode_id,
            "returncode": proc.returncode,
        }

    reasons: list[str] = []
    if not (Path(colab_bin).is_file() and os.access(colab_bin, os.X_OK)):
        reasons.append(f"colab CLI not found ({colab_bin})")
    if not ssh_pub.is_file():
        reasons.append(f"SSH public key not found ({ssh_pub})")

    if strict_t4:
        return {
            "ok": False,
            "mode": "unavailable",
            "episode_id": episode_id,
            "reasons": reasons,
        }

    target_manifest = (
        Path(manifest_out)
        if manifest_out
        else FACTORY_ROOT / "tmp" / "colab_manifests" / f"{episode_id}_colab_manifest.json"
    )
    written = export_colab_manifest(
        episode_id=episode_id,
        tasks=_default_colab_tasks(episode_id),
        out_path=target_manifest,
    )
    return {
        "ok": True,
        "mode": "drive_manifest_fallback",
        "episode_id": episode_id,
        "gpu": gpu,
        "reasons": reasons,
        "manifest_path": str(written),
        "notebook": "scripts/colab_render_offload.ipynb",
    }


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compute environment inspector, resource guard, and Colab offload helper."
    )
    parser.add_argument("--info", action="store_true", help="Print detected environment and safe limits.")
    parser.add_argument("--check", action="store_true", help="Run resource and toolchain preflight check.")
    parser.add_argument("--json", action="store_true", dest="json_output", help="Emit JSON output.")
    parser.add_argument(
        "--export-colab-manifest",
        metavar="PATH",
        help="Write a Colab offload job manifest JSON to PATH.",
    )
    parser.add_argument(
        "--offload-t4",
        action="store_true",
        help="Offload episode work to Colab T4/L4 via SSH if available, else emit Drive manifest fallback.",
    )
    parser.add_argument(
        "--gpu",
        default="T4",
        choices=("T4", "L4", "A100"),
        help="GPU tier for --offload-t4 (default: T4).",
    )
    parser.add_argument(
        "--remote-cmd",
        default=None,
        help="Optional shell command to run inside the repo on Colab.",
    )
    parser.add_argument(
        "--manifest-out",
        default=None,
        help="Custom output path for Drive fallback manifest during --offload-t4.",
    )
    parser.add_argument(
        "--strict-t4",
        action="store_true",
        help="Fail with non-zero exit code if Colab SSH is unavailable instead of falling back.",
    )
    parser.add_argument(
        "--episode",
        default="EP07",
        help="Episode ID for --export-colab-manifest / --offload-t4 (default: EP07).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)

    if not (args.info or args.check or args.export_colab_manifest or args.offload_t4):
        args.info = True

    if args.offload_t4:
        res = offload_t4(
            episode_id=args.episode,
            gpu=args.gpu,
            remote_cmd=args.remote_cmd,
            manifest_out=args.manifest_out,
            strict_t4=args.strict_t4,
        )
        if args.json_output:
            print(json.dumps(res, indent=2))
        elif res["mode"] == "colab_ssh":
            status = "OK" if res["ok"] else "FAIL"
            print(f"[{status}] Colab {res['gpu']} SSH offload finished for {res['episode_id']} (exit={res['returncode']})")
        elif res["mode"] == "drive_manifest_fallback":
            print(
                f"[FALLBACK] Colab SSH unavailable ({'; '.join(res['reasons'])}); "
                f"exported manifest to {res['manifest_path']} for {res['notebook']}."
            )
        else:
            print(f"[ERR] Colab SSH unavailable: {'; '.join(res['reasons'])}", file=sys.stderr)
        return 0 if res["ok"] else 1

    if args.export_colab_manifest:
        written = export_colab_manifest(
            episode_id=args.episode,
            tasks=_default_colab_tasks(args.episode),
            out_path=args.export_colab_manifest,
        )
        if args.json_output:
            print(json.dumps({"ok": True, "manifest_path": str(written)}, indent=2))
        else:
            print(f"[OK] Exported Colab offload manifest to {written}")
        return 0

    if args.check:
        report = check_resources()
        if args.json_output:
            print(json.dumps(report, indent=2))
        else:
            status = "PASS" if report["ok"] else "FAIL"
            env = report["env"]
            print(
                f"[{status}] mode={env['mode']} cpu={env['cpu_count']} "
                f"ram_avail={env['ram_available_mb']}MiB/{env['ram_total_mb']}MiB "
                f"disk_free={env['disk_free_gb']}GiB gpu={env['has_gpu']}"
            )
            for warn in report["warnings"]:
                print(f"  [WARN] {warn}")
            for err in report["errors"]:
                print(f"  [ERR]  {err}")
        return 0 if report["ok"] else 1

    env = detect_environment()
    if args.json_output:
        print(json.dumps(env, indent=2))
    else:
        print(f"Mode:        {env['mode']}")
        print(f"OS:          {env['os']}")
        print(f"CPUs:        {env['cpu_count']}")
        print(f"RAM:         {env['ram_available_mb']} MiB available / {env['ram_total_mb']} MiB total (swap {env['swap_total_mb']} MiB)")
        print(f"Disk Free:   {env['disk_free_gb']} GiB")
        print(f"GPU:         {env['has_gpu']}")
        print(f"Safe Limits: {json.dumps(env['limits'])}")
        print("Tools:")
        for tool, path in env["tools"].items():
            print(f"  - {tool}: {path or 'NOT FOUND'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
