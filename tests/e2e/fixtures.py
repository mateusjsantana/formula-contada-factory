"""Synthetic valid f1-channel-factory generator and 15 targeted corruption mutators.

Generates genuine FFmpeg-encoded media (1080p 30fps CFR, -14 LUFS, sidechain ducking,
495s Master, 33x 15s chunks, 3x 35s 9:16 Shorts, non-blank PNGs) in < 15s on 2 vCPUs.
"""

from __future__ import annotations

import csv
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path
from typing import Callable

_E2E_DIR = Path(__file__).resolve().parent
if str(_E2E_DIR) not in sys.path:
    sys.path.insert(0, str(_E2E_DIR))

from media_probes import require_ffmpeg_tools


def _run_ffmpeg(args: list[str], timeout_sec: int = 60) -> None:
    ffmpeg_bin, _ = require_ffmpeg_tools()
    proc = subprocess.run(
        [ffmpeg_bin, "-hide_banner", "-loglevel", "error", "-y", *args],
        capture_output=True,
        text=True,
        timeout=timeout_sec,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"ffmpeg fixture command failed (rc={proc.returncode}): {' '.join(args)}\n"
            f"stderr={proc.stderr.strip()}"
        )


def _write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _fmt_srt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    h = ms // 3_600_000
    ms %= 3_600_000
    m = ms // 60_000
    ms %= 60_000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _create_venv_fixture(root: Path) -> None:
    """Symlink real .venv if present, else create a minimal working /tmp Python shim."""
    real_venv = Path("/home/antigravity/f1-channel-factory/.venv")
    target_venv = root / ".venv"
    if (real_venv / "bin" / "python").is_file():
        target_venv.symlink_to(real_venv)
        return

    site_pkg = target_venv / "lib" / "site-packages"
    site_pkg.mkdir(parents=True, exist_ok=True)
    for mod in ("edge_tts", "yt_dlp", "requests", "numpy", "pandas", "pydub", "PIL", "jsonschema"):
        (site_pkg / f"{mod}.py").write_text(
            f'"""Synthetic fixture module stub for {mod}."""\n__version__ = "0.0.0-fixture"\n',
            encoding="utf-8",
        )
    py_bin = target_venv / "bin" / "python"
    py_bin.parent.mkdir(parents=True, exist_ok=True)
    py_bin.write_text(
        f'#!/usr/bin/env bash\nexport PYTHONPATH="{site_pkg}:${{PYTHONPATH:-}}"\nexec "{sys.executable}" "$@"\n',
        encoding="utf-8",
    )
    py_bin.chmod(py_bin.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _create_skills_fixture(root: Path) -> None:
    """Symlink real youtube-agent-skill clone if present, else create CLI fixture scripts."""
    real_skills = Path("/home/antigravity/f1-channel-factory/skills/youtube-agent-skill")
    target_skills = root / "skills" / "youtube-agent-skill"
    target_skills.parent.mkdir(parents=True, exist_ok=True)
    if real_skills.is_dir():
        target_skills.symlink_to(real_skills)
        return

    scripts_dir = target_skills / "scripts"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    script_bodies = {
        "swipe.py": """#!/usr/bin/env python3
import argparse, sys
p = argparse.ArgumentParser(description="Outlier swipe analyzer")
p.add_argument("input", help="Collected videos JSON")
args = p.parse_args()
print("swipe ok")
""",
        "title.py": """#!/usr/bin/env python3
import argparse, sys
p = argparse.ArgumentParser(description="Title & thumbnail pair linter")
p.add_argument("title", help="Candidate video title")
args = p.parse_args()
if not args.title.strip():
    print("ERROR: title cannot be empty", file=sys.stderr)
    sys.exit(2)
print("score: 88")
""",
        "hookscore.py": """#!/usr/bin/env python3
import argparse, pathlib, sys
p = argparse.ArgumentParser(description="Hook quality scorer")
p.add_argument("file", help="Path to hook/script text file")
args = p.parse_args()
fp = pathlib.Path(args.file)
if not fp.is_file():
    print(f"ERROR: file not found: {fp}", file=sys.stderr)
    sys.exit(1)
print("hook_score: 91")
""",
        "deadair.py": """#!/usr/bin/env python3
import argparse, pathlib, sys
p = argparse.ArgumentParser(description="Dead-air silence detector and EDL generator")
p.add_argument("input", help="Path to input audio or transcript")
args = p.parse_args()
fp = pathlib.Path(args.input)
if not fp.is_file():
    print(f"ERROR: input not found: {fp}", file=sys.stderr)
    sys.exit(1)
print("deadair ok")
""",
        "retention.py": """#!/usr/bin/env python3
import argparse
p = argparse.ArgumentParser(description="Audience retention CSV analyzer")
p.add_argument("csv_file", help="Retention export CSV")
p.parse_args()
print("retention ok")
""",
        "chapters.py": """#!/usr/bin/env python3
import argparse, pathlib, re, sys
p = argparse.ArgumentParser(description="YouTube chapters validator")
p.add_argument("chapters_file", help="Path to chapters.txt")
args = p.parse_args()
fp = pathlib.Path(args.chapters_file)
if not fp.is_file():
    print("ERROR: file not found", file=sys.stderr)
    sys.exit(1)
lines = [l.strip() for l in fp.read_text(encoding="utf-8").splitlines() if l.strip()]
if not lines or not lines[0].startswith(("00:00", "0:00")):
    print("ERROR: first chapter must start at 00:00", file=sys.stderr)
    sys.exit(1)
print("chapters valid")
""",
    }
    for name, body in script_bodies.items():
        sp = scripts_dir / name
        sp.write_text(body, encoding="utf-8")
        sp.chmod(sp.stat().st_mode | stat.S_IXUSR)


def build_valid_factory(root: Path) -> Path:
    """Populate a complete, valid synthetic f1-channel-factory in `root`.

    Returns the path to the generated `mock_drive.json` manifest (stored outside `root`
    at `root.parent / f"{root.name}_mock_drive.json"`).
    """
    require_ffmpeg_tools()
    root.mkdir(parents=True, exist_ok=True)
    tmp_media = root.parent / f"{root.name}_media_build"
    tmp_media.mkdir(parents=True, exist_ok=True)

    # 1. .venv and skills
    _create_venv_fixture(root)
    _create_skills_fixture(root)

    # 2. Brand foundation
    _write_text(
        root / "brand" / "voice.md",
        "# Fórmula Contada — Identidade Narrativa\n\n"
        "Canal documental investigativo de Fórmula 1 focado em engenharia de outliers, "
        "bastidores bilionários, contratos, telemetria real e decisões estratégicas.\n"
        "Ritmo de cortes rápido (10–20s por cena), ganchos baseados em números concretos "
        "e contraste financeiro imediato nos primeiros 15 segundos. ZERO uso de transmissão "
        "oficial da FOM; visual 100% programático com HyperFrames, Remotion e fotos CC.\n"
        "Cada episódio mantém duração cirúrgica entre 8 e 11 minutos para retenção máxima "
        "e monetização mid-roll, com derivação de 3 cortes verticais Shorts 9:16.\n",
    )
    _write_json(
        root / "brand" / "style-guide.json",
        {
            "channel": "Fórmula Contada",
            "colors": {
                "background_carbon": "#0B0D10",
                "accent_f1_red": "#E10600",
                "text_primary_white": "#F4F5F7",
                "highlight_financial_gold": "#D4AF37",
            },
            "safe_zones": {
                "master_16x9": {
                    "width": 1920,
                    "height": 1080,
                    "margin_x": 96,
                    "margin_y": 54,
                },
                "shorts_9x16": {
                    "width": 1080,
                    "height": 1920,
                    "top": 220,
                    "bottom": 420,
                    "left": 80,
                    "right": 140,
                },
            },
            "video_defaults": {
                "fps": 30,
                "chunk_min_sec": 10,
                "chunk_max_sec": 20,
                "min_font_px_1080p": 32,
                "min_caption_px_shorts": 54,
            },
        },
    )
    _write_text(
        root / "brand" / "sfx-bgm-rules.md",
        "# Regras de Mixagem, SFX e BGM\n\n"
        "- Loudness integrada obrigatória: -14.0 LUFS (±1.0 LU).\n"
        "- True Peak máximo: -1.0 dBTP.\n"
        "- Sidechain ducking automático via FFmpeg sidechaincompress: BGM reduz 6–10 dB "
        "sempre que a voz entra e recupera suavemente nas pausas.\n"
        "- Taxonomia SFX: risers, whooshes, radio beeps, impactos financeiros.\n",
    )

    # 3. Shared Schemas & scripts (compute_runner.py + colab_render_offload.ipynb)
    schemas = {
        "style-guide.schema.json": {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "type": "object",
            "required": ["colors", "safe_zones", "video_defaults"],
            "properties": {
                "colors": {
                    "type": "object",
                    "required": [
                        "background_carbon",
                        "accent_f1_red",
                        "text_primary_white",
                        "highlight_financial_gold",
                    ],
                    "properties": {
                        "accent_f1_red": {"type": "string", "pattern": "^#[0-9A-Fa-f]{6}$"}
                    },
                },
                "safe_zones": {"type": "object"},
                "video_defaults": {
                    "type": "object",
                    "properties": {"fps": {"type": "integer", "const": 30}},
                },
            },
        },
        "scene_plan.schema.json": {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "type": "object",
            "required": ["episode_id", "fps", "resolution", "scenes"],
            "properties": {
                "episode_id": {"type": "string"},
                "fps": {"type": "integer", "const": 30},
                "resolution": {"type": "string"},
                "scenes": {"type": "array", "minItems": 1},
            },
        },
        "timestamps.schema.json": {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "type": "object",
            "required": ["episode_id", "duration_sec", "words", "scene_timings"],
            "properties": {
                "episode_id": {"type": "string"},
                "duration_sec": {"type": "number", "minimum": 480, "maximum": 660},
                "words": {"type": "array", "minItems": 1},
                "scene_timings": {"type": "array", "minItems": 1},
            },
        },
        "audio_manifest.schema.json": {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "type": "object",
            "required": ["voice_clean", "bgm_stems", "sfx_events", "target_lufs", "true_peak_dbtp"],
            "properties": {
                "voice_clean": {"type": "string"},
                "target_lufs": {"type": "number"},
                "true_peak_dbtp": {"type": "number"},
            },
        },
        "seo_metadata.schema.json": {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "type": "object",
            "required": ["title", "description", "tags"],
            "properties": {
                "title": {"type": "string", "minLength": 5},
                "description": {"type": "string", "minLength": 10},
                "tags": {"type": "array", "minItems": 5},
            },
        },
    }
    for fname, schema in schemas.items():
        _write_json(root / "schemas" / fname, schema)

    compute_runner = root / "scripts" / "compute_runner.py"
    _write_text(
        compute_runner,
        "#!/usr/bin/env python3\n"
        "import argparse\n"
        "p = argparse.ArgumentParser(description='Local / Colab compute runner')\n"
        "p.add_argument('--backend', choices=['local', 'colab'], default='local')\n"
        "if __name__ == '__main__':\n"
        "    args = p.parse_args()\n"
        "    print(f'compute_runner ready: {args.backend}')\n",
    )
    compute_runner.chmod(compute_runner.stat().st_mode | stat.S_IXUSR)

    _write_json(
        root / "scripts" / "colab_render_offload.ipynb",
        {
            "nbformat": 4,
            "nbformat_minor": 5,
            "metadata": {"accelerator": "GPU"},
            "cells": [
                {
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": ["# Mount Google Drive & check GPU\n", "!nvidia-smi\n"],
                },
                {
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": [
                        "# Optional FastF1 telemetry, Whisper alignment, and batch chunk render\n",
                        "print('Colab GPU render offload ready')\n",
                    ],
                },
            ],
        },
    )

    # 4. Templates: 6 HyperFrames Canvas-2D blocks + 4 Remotion templates
    hf_blocks = ("mapa", "card_financeiro", "timeline", "foto_paralaxe", "manchete", "capitulo")
    for block in hf_blocks:
        _write_text(
            root / "templates" / "hyperframes" / block / "index.html",
            f"<!doctype html>\n<html><head><title>{block}</title></head><body>\n"
            f"<canvas id='c' width='1920' height='1080'></canvas>\n"
            f"<script>\n"
            f"// Loads brand/style-guide.json (#0B0D10, #E10600, #F4F5F7, #D4AF37) @ 30fps\n"
            f"const ctx = document.getElementById('c').getContext('2d');\n"
            f"window.addEventListener('hf-seek', (e) => {{ /* deterministic render */ }});\n"
            f"</script></body></html>\n",
        )

    _write_json(
        root / "templates" / "remotion" / "package.json",
        {
            "name": "f1-channel-factory-remotion",
            "version": "1.0.0",
            "dependencies": {"remotion": "4.0.548", "react": "18.3.1"},
        },
    )
    _write_text(
        root / "templates" / "remotion" / "src" / "Root.tsx",
        "// Uses brand/style-guide.json (#0B0D10, #E10600, #F4F5F7, #D4AF37)\n"
        "export const RemotionRoot = () => (\n"
        "  <>\n"
        "    <Composition id='TelemetriaFastF1' fps={30} width={1920} height={1080} />\n"
        "    <Composition id='ChartRace' fps={30} width={1920} height={1080} />\n"
        "    <Composition id='LowerThird' fps={30} width={1920} height={1080} /* transparent alpha webm */ />\n"
        "    <Composition id='Shorts9x16' fps={30} width={1080} height={1920} />\n"
        "  </>\n"
        ");\n",
    )

    # 5. Research / Outliers
    _write_json(
        root / "research" / "outliers" / "collected.json",
        [
            {
                "channel": "@ottohistorias_yt",
                "title": "O Contrato Bilionário que Mudou a Fórmula 1",
                "views": 840000,
                "duration_sec": 560,
            }
        ],
    )
    _write_text(
        root / "research" / "outliers" / "swipe_report.md",
        "# Relatório de Outliers (@ottohistorias_yt + F1)\n\n"
        "- Duração ideal: 8 a 11 minutos (mid-roll).\n"
        "- Padrão vencedor: F1 + números financeiros concretos + demissões de alto impacto.\n"
        "- Tema selecionado para EP01: A Demissão de R$ 600 Milhões na F1.\n",
    )

    # 6. Synthesize real base media (15s 16:9 sidechain-ducked clip, 35s 9:16 short, PNGs)
    ep = root / "episodes" / "EP01"
    voice_15s = tmp_media / "voice_15s.wav"
    bgm_15s = tmp_media / "bgm_15s.wav"
    mixed_15s = tmp_media / "mixed_15s.wav"
    base_15s = tmp_media / "base_15s.mp4"

    # Voice: 9.8s modulated tone on [0.5, 10.3], silent during [0, 0.5) and (10.3, 15.0]
    _run_ffmpeg(
        [
            "-f", "lavfi",
            "-i", "aevalsrc='0.35*sin(2*PI*440*t)*between(t,0.5,10.3)|0.35*sin(2*PI*440*t)*between(t,0.5,10.3)':s=48000:d=15",
            "-c:a", "pcm_s16le",
            str(voice_15s),
        ]
    )
    # BGM: continuous harmonic bed
    _run_ffmpeg(
        [
            "-f", "lavfi",
            "-i", "aevalsrc='0.14*(sin(2*PI*220*t)+0.5*sin(2*PI*330*t))|0.14*(sin(2*PI*220*t)+0.5*sin(2*PI*330*t))':s=48000:d=15",
            "-c:a", "pcm_s16le",
            str(bgm_15s),
        ]
    )
    # Real sidechaincompress ducking + linear gain to -14.0 LUFS / <= -1.5 dBTP
    _run_ffmpeg(
        [
            "-i", str(bgm_15s),
            "-i", str(voice_15s),
            "-filter_complex",
            "[1:a]asplit=2[v_sc][v_mix];"
            "[0:a][v_sc]sidechaincompress=threshold=0.02:ratio=12:attack=15:release=600:makeup=1[bgm_ducked];"
            "[bgm_ducked][v_mix]amix=inputs=2:duration=first:normalize=0,volume=-2.8dB[outa]",
            "-map", "[outa]",
            "-ar", "48000",
            "-ac", "2",
            "-c:a", "pcm_s16le",
            str(mixed_15s),
        ]
    )
    # 15s 1080p 30fps CFR H.264 + AAC base clip
    _run_ffmpeg(
        [
            "-f", "lavfi",
            "-i", "testsrc2=size=1920x1080:rate=30:duration=15",
            "-i", str(mixed_15s),
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-crf", "35",
            "-pix_fmt", "yuv420p",
            "-g", "30",
            "-threads", "2",
            "-c:a", "aac",
            "-b:a", "128k",
            "-ar", "48000",
            "-ac", "2",
            "-shortest",
            str(base_15s),
        ]
    )

    # 33 chunks (33 * 15s = 495.0s)
    num_chunks = 33
    chunk_dur = 15.0
    total_dur = num_chunks * chunk_dur  # 495.0s

    # Master 16:9 (495.0s via stream_loop -c copy)
    final_dir = ep / "05_final"
    final_dir.mkdir(parents=True, exist_ok=True)
    master_mp4 = final_dir / "EP01_master_16x9_1080p.mp4"
    _run_ffmpeg(
        [
            "-stream_loop", str(num_chunks - 1),
            "-i", str(base_15s),
            "-c", "copy",
            "-movflags", "+faststart",
            str(master_mp4),
        ]
    )

    # Clean voice WAV (495.0s via stream_loop -c copy)
    audio_dir = ep / "03_audio"
    (audio_dir / "bgm").mkdir(parents=True, exist_ok=True)
    (audio_dir / "sfx").mkdir(parents=True, exist_ok=True)
    voice_clean = audio_dir / "ep01_voice_clean.wav"
    _run_ffmpeg(
        [
            "-stream_loop", str(num_chunks - 1),
            "-i", str(voice_15s),
            "-c", "copy",
            str(voice_clean),
        ]
    )
    shutil.copy2(bgm_15s, audio_dir / "bgm" / "f1_tension_bed.wav")
    _run_ffmpeg(
        [
            "-f", "lavfi",
            "-i", "sine=frequency=880:duration=1:sample_rate=48000",
            "-c:a", "pcm_s16le",
            str(audio_dir / "sfx" / "whoosh_01.wav"),
        ]
    )

    # 3x Vertical Shorts 9:16 (35.0s each: 5s base looped 7x)
    base_short_5s = tmp_media / "base_short_5s.mp4"
    _run_ffmpeg(
        [
            "-f", "lavfi",
            "-i", "testsrc2=size=1080x1920:rate=30:duration=5",
            "-f", "lavfi",
            "-i", "aevalsrc='0.25*sin(2*PI*330*t)|0.25*sin(2*PI*330*t)':s=48000:d=5",
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-crf", "35",
            "-pix_fmt", "yuv420p",
            "-g", "30",
            "-threads", "2",
            "-c:a", "aac",
            "-b:a", "128k",
            "-ar", "48000",
            "-ac", "2",
            "-shortest",
            str(base_short_5s),
        ]
    )
    shorts_dir = final_dir / "shorts"
    shorts_dir.mkdir(parents=True, exist_ok=True)
    short_01 = shorts_dir / "EP01_short_01.mp4"
    _run_ffmpeg(
        [
            "-stream_loop", "6",
            "-i", str(base_short_5s),
            "-c", "copy",
            "-movflags", "+faststart",
            str(short_01),
        ]
    )
    shutil.copy2(short_01, shorts_dir / "EP01_short_02.mp4")
    shutil.copy2(short_01, shorts_dir / "EP01_short_03.mp4")

    # Thumbnail 1280x720 + QA PNGs 1920x1080
    pkg_dir = ep / "01_package"
    pkg_dir.mkdir(parents=True, exist_ok=True)
    thumb_png = pkg_dir / "ep01_thumbnail_1280x720.png"
    _run_ffmpeg(
        [
            "-f", "lavfi",
            "-i", "testsrc2=size=1280x720:duration=1",
            "-frames:v", "1",
            str(thumb_png),
        ]
    )
    _write_json(
        pkg_dir / "title_scorecard.json",
        {
            "ptbr_winner": "A Demissão de R$ 600 Milhões na F1: O Preço Real de Demitir Horner, Pérez e Ricciardo",
            "en_parallel": "The $120M Cost of Getting Fired in F1",
            "title_py_score": 92,
            "thumbnail_concept": "Alto contraste carbono + vermelho F1 + números financeiros dourados.",
        },
    )

    qa_base_png = tmp_media / "qa_1080p.png"
    _run_ffmpeg(
        [
            "-f", "lavfi",
            "-i", "testsrc2=size=1920x1080:duration=1",
            "-frames:v", "1",
            str(qa_base_png),
        ]
    )

    # 7. Populate 02_script, 03_audio manifests, 04_chunks + QA, 05_final docs
    script_dir = ep / "02_script"
    assets_dir = script_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    cc_photo = assets_dir / "redbull_paddock_cc.png"
    shutil.copy2(thumb_png, cc_photo)

    ptbr_para = (
        "Na Fórmula 1 moderna, demitir um chefe de equipe ou um piloto campeão custa "
        "centenas de milhões em rescisões contratuais, bônus de desempenho e acordos de "
        "confidencialidade registrados oficialmente no Reino Unido. "
    )
    _write_text(
        script_dir / "script_ptbr.md",
        "# EP01 — A Demissão de R$ 600 Milhões na F1\n\n" + (ptbr_para * 45),
    )
    _write_text(
        script_dir / "script_en_ref.md",
        "# EP01 — The $120M Cost of Getting Fired in F1\n\n"
        + ("In modern Formula 1, firing a team principal or driver triggers massive contract payouts. " * 25),
    )
    _write_json(
        script_dir / "hookscore_report.json",
        {"hook_score": 91, "en_parallel_score": 93, "formula": "Concrete Financial Shock"},
    )
    _write_json(
        script_dir / "telemetry_data.json",
        {
            "source": ["OpenF1", "Jolpica-F1"],
            "season": 2024,
            "drivers": [
                {"code": "VER", "points": 437, "avg_speed_kph": 238.4, "laps_analyzed": 57},
                {"code": "PER", "points": 152, "avg_speed_kph": 231.9, "laps_analyzed": 57},
            ],
            "financial_filings": [
                {"subject": "Christian Horner", "amount_gbp_m": 76.027, "source": "UK Companies House"},
                {"subject": "Sergio Perez", "amount_usd_m": 18.0, "source": "Public Contract Estimates"},
                {"subject": "Daniel Ricciardo", "amount_usd_m": 18.0, "source": "Public Contract Estimates"},
            ],
        },
    )
    _write_json(
        script_dir / "asset_manifest.json",
        {
            "episode_id": "EP01",
            "assets": [
                {
                    "id": "asset_01",
                    "local_path": "assets/redbull_paddock_cc.png",
                    "source": "Wikimedia Commons",
                    "license": "CC-BY-SA-4.0",
                    "fom_free": True,
                }
            ],
        },
    )

    chapter_names = [
        "O Preço de R$ 600 Milhões",
        "O Caso Christian Horner",
        "A Conta de Sergio Pérez",
        "O Acordo de Daniel Ricciardo",
        "Telemetria vs Contrato",
        "Quem Paga a Fatura na F1",
    ]
    scenes = []
    scene_timings = []
    words = []
    chunks_dir = ep / "04_chunks"
    qa_dir = chunks_dir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    templates_cycle = [
        ("hyperframes", "mapa"),
        ("hyperframes", "card_financeiro"),
        ("hyperframes", "timeline"),
        ("hyperframes", "foto_paralaxe"),
        ("hyperframes", "manchete"),
        ("hyperframes", "capitulo"),
        ("remotion", "TelemetriaFastF1"),
        ("remotion", "ChartRace"),
        ("ffmpeg_kenburns", "kenburns"),
    ]

    for idx in range(1, num_chunks + 1):
        sid = f"scene_{idx:02d}"
        start_s = (idx - 1) * chunk_dur
        end_s = idx * chunk_dur
        engine, template_id = templates_cycle[(idx - 1) % len(templates_cycle)]
        chap = chapter_names[(idx - 1) * len(chapter_names) // num_chunks]

        scenes.append(
            {
                "scene_id": sid,
                "chunk_index": idx,
                "chapter": chap,
                "target_start_sec": start_s,
                "target_end_sec": end_s,
                "duration_sec": chunk_dur,
                "engine": engine,
                "template_id": template_id,
                "a_b_roll": "B-roll" if idx % 2 == 0 else "A-roll",
                "cut_keyword": f"kw_{idx:02d}",
                "narration_text": f"Cena {idx:02d}: dados financeiros e telemetria real da F1.",
                "visual_summary": f"Visual {template_id} para {sid}",
                "template_props": {"headline": f"Cena {idx:02d}"},
                "lower_third": {
                    "enabled": idx % 3 == 0,
                    "title": "Fórmula Contada",
                    "subtitle": chap,
                    "start_offset_sec": 1.0,
                    "duration_sec": 4.0,
                },
                "sfx_cues": [{"type": "whoosh", "offset_sec": 0.2}],
                "bgm_track": "bgm/f1_tension_bed.wav",
                "asset_refs": [
                    {
                        "asset_id": "asset_01",
                        "license": "CC-BY-SA-4.0",
                        "fom_free": True,
                    }
                ],
            }
        )
        scene_timings.append(
            {
                "scene_id": sid,
                "chunk_index": idx,
                "start_sec": start_s,
                "end_sec": end_s,
                "duration_sec": chunk_dur,
            }
        )
        # Word intervals aligned to [start_s + 0.5, start_s + 10.5] (matching voice_15s.wav!)
        for w_i in range(10):
            ws = start_s + 0.5 + w_i * 1.0
            we = ws + 0.9
            words.append({"word": f"palavra_{idx}_{w_i}", "start": ws, "end": we, "scene_id": sid})

        # Rendered chunk MP4 (hardlink to base_15s for speed)
        ch_mp4 = chunks_dir / f"chunk_{idx:02d}_{sid}.mp4"
        os.link(base_15s, ch_mp4)
        for tag in ("start", "mid", "end"):
            os.link(qa_base_png, qa_dir / f"chunk_{idx:02d}_{tag}.png")

    _write_json(
        script_dir / "scene_plan.json",
        {
            "episode_id": "EP01",
            "title": "A Demissão de R$ 600 Milhões na F1",
            "language": "pt-BR",
            "dub_ready_languages": ["en-US"],
            "fps": 30,
            "resolution": "1920x1080",
            "target_duration_sec": total_dur,
            "scenes": scenes,
        },
    )
    _write_json(
        audio_dir / "timestamps.json",
        {
            "episode_id": "EP01",
            "duration_sec": total_dur,
            "language": "pt-BR",
            "words": words,
            "scene_timings": scene_timings,
        },
    )
    _write_json(
        audio_dir / "audio_manifest.json",
        {
            "voice_clean": "ep01_voice_clean.wav",
            "bgm_stems": [{"path": "bgm/f1_tension_bed.wav", "license": "Royalty-Free"}],
            "sfx_events": [
                {"path": "sfx/whoosh_01.wav", "timestamp_sec": 15.0, "type": "whoosh"},
                {"path": "sfx/whoosh_01.wav", "timestamp_sec": 120.0, "type": "whoosh"},
            ],
            "deadair_stats": {"trimmed_segments": 12, "removed_sec": 18.4},
            "sidechain_ducking": {"enabled": True, "threshold": 0.02, "ratio": 12},
            "target_lufs": -14.0,
            "true_peak_dbtp": -1.0,
        },
    )
    _write_json(
        qa_dir / "qa_report.json",
        {"status": "PASS", "chunks_checked": num_chunks, "critical_failures": 0},
    )
    _write_text(
        qa_dir / "qa_review.md",
        "# Revisão Visual QA — EP01 (Fórmula Contada)\n\n"
        "Todos os 33 chunks (10–20s cada, 1920x1080 30fps CFR) foram inspecionados nos "
        "keyframes start, mid e end. Zero frames em branco ou sólidos detectados; "
        "tipografia e lower thirds respeitam a safe zone 1920x1080 (margem 96x54px) e "
        "paleta oficial (#0B0D10, #E10600, #F4F5F7, #D4AF37). Nenhum defeito crítico pendente.\n",
    )

    # 8. Final publish artifacts (direction_table, chapters, SRT, SEO, final QA, delivery summary)
    dir_csv = final_dir / "direction_table.csv"
    with dir_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=["time_sec", "scene_id", "cut_keyword", "a_b_roll", "visual", "sfx"],
        )
        writer.writeheader()
        for sc in scenes:
            writer.writerow(
                {
                    "time_sec": f"{sc['target_start_sec']:.1f}",
                    "scene_id": sc["scene_id"],
                    "cut_keyword": sc["cut_keyword"],
                    "a_b_roll": sc["a_b_roll"],
                    "visual": sc["visual_summary"],
                    "sfx": "whoosh_01",
                }
            )
    md_lines = [
        "# Tabela de Direção — EP01\n",
        "| Tempo | Cena | Keyword | A/B-Roll | Visual | SFX |",
        "|---|---|---|---|---|---|",
    ]
    for sc in scenes:
        md_lines.append(
            f"| {sc['target_start_sec']:.1f}s | {sc['scene_id']} | {sc['cut_keyword']} | "
            f"{sc['a_b_roll']} | {sc['visual_summary']} | whoosh_01 |"
        )
    _write_text(final_dir / "direction_table.md", "\n".join(md_lines) + "\n")

    _write_text(
        final_dir / "chapters.txt",
        "00:00 O Preço de R$ 600 Milhões\n"
        "01:15 O Caso Christian Horner\n"
        "02:45 A Conta de Sergio Pérez\n"
        "04:15 O Acordo de Daniel Ricciardo\n"
        "06:00 Telemetria vs Contrato\n"
        "07:30 Quem Paga a Fatura na F1\n",
    )

    srt_blocks = []
    for idx, st in enumerate(scene_timings, start=1):
        s_t = _fmt_srt_time(st["start_sec"] + 0.5)
        e_t = _fmt_srt_time(min(total_dur, st["start_sec"] + 10.5))
        srt_blocks.append(f"{idx}\n{s_t} --> {e_t}\nLegenda PT-BR da cena {idx:02d}.\n")
    _write_text(final_dir / "ep01_ptbr.srt", "\n".join(srt_blocks))

    _write_json(
        final_dir / "seo_metadata.json",
        {
            "title": "A Demissão de R$ 600 Milhões na F1: O Preço Real de Demitir Horner, Pérez e Ricciardo",
            "description": "Documentário investigativo com zero transmissão oficial da FOM e telemetria real.",
            "tags": ["Formula 1", "F1", "Red Bull", "Christian Horner", "Sergio Perez", "Fórmula Contada"],
        },
    )
    _write_text(
        final_dir / "seo_metadata.md",
        "# SEO Metadata — EP01 (Fórmula Contada)\n\n"
        "- Título PT-BR: A Demissão de R$ 600 Milhões na F1: O Preço Real de Demitir Horner, Pérez e Ricciardo\n"
        "- Descrição, tags e capítulos otimizados para descoberta orgânica em PT-BR e dublagem EN.\n",
    )

    fqa_dir = final_dir / "final_qa_screenshots"
    fqa_dir.mkdir(parents=True, exist_ok=True)
    for i in range(1, 6):
        os.link(qa_base_png, fqa_dir / f"final_qa_0{i}.png")

    _write_text(
        final_dir / "delivery_summary.md",
        "# Resumo de Entrega — EP01 (Fórmula Contada)\n\n"
        "- Master 16:9 1080p 30fps CFR (495s, -14.0 LUFS, True Peak <= -1.0 dBTP, sidechain ducking verificado).\n"
        "- 3 Shorts verticais 9:16 1080x1920 (35s cada, -14.0 LUFS, legendas cinéticas).\n"
        "- Tabela de direção (.md/.csv), capítulos YouTube (chapters.txt), legendas PT-BR (ep01_ptbr.srt), "
        "metadados SEO (.json/.md), screenshots finais de QA e espelhamento verificado no Google Drive /YouTube_F1_Factory/.\n",
    )

    # 9. Build Mock Drive manifest with exact byte sizes matching disk
    mock_drive_path = root.parent / f"{root.name}_mock_drive.json"
    _write_mock_drive_manifest(root, mock_drive_path)
    return mock_drive_path


def _write_mock_drive_manifest(root: Path, manifest_path: Path) -> None:
    files: dict[str, dict] = {}
    mirror_relpaths = [
        "brand/style-guide.json",
        "scripts/colab_render_offload.ipynb",
        "episodes/EP01/05_final/EP01_master_16x9_1080p.mp4",
        "episodes/EP01/05_final/shorts/EP01_short_01.mp4",
        "episodes/EP01/05_final/shorts/EP01_short_02.mp4",
        "episodes/EP01/05_final/shorts/EP01_short_03.mp4",
        "episodes/EP01/05_final/chapters.txt",
        "episodes/EP01/05_final/ep01_ptbr.srt",
        "episodes/EP01/05_final/direction_table.csv",
        "episodes/EP01/05_final/seo_metadata.json",
    ]
    for idx, rel in enumerate(mirror_relpaths, start=1):
        fp = root / rel
        if fp.is_file():
            files[rel] = {
                "id": f"mock_id_{idx:03d}",
                "name": fp.name,
                "mimeType": "video/mp4" if fp.suffix == ".mp4" else "application/octet-stream",
                "size": fp.stat().st_size,
            }
    _write_json(
        manifest_path,
        {
            "root": {
                "id": "mock_root_youtube_f1_factory",
                "name": "YouTube_F1_Factory",
                "mimeType": "application/vnd.google-apps.folder",
            },
            "files": files,
        },
    )


def clone_factory_fast(src_root: Path, src_drive: Path, dst_root: Path) -> Path:
    """Fast isolated clone: hardlinks media files (>50KB), copies small files & symlinks."""
    dst_root.mkdir(parents=True, exist_ok=True)
    for dirpath, dirnames, filenames in os.walk(src_root):
        rel_dir = Path(dirpath).relative_to(src_root)
        target_dir = dst_root / rel_dir
        target_dir.mkdir(parents=True, exist_ok=True)
        # Preserve symlinked directories (.venv, skills/youtube-agent-skill)
        for d in list(dirnames):
            sp = Path(dirpath) / d
            if sp.is_symlink():
                (target_dir / d).symlink_to(os.readlink(sp))
                dirnames.remove(d)
        for f in filenames:
            sp = Path(dirpath) / f
            dp = target_dir / f
            if sp.is_symlink():
                dp.symlink_to(os.readlink(sp))
            elif sp.stat().st_size > 50_000:
                os.link(sp, dp)
            else:
                shutil.copy2(sp, dp)

    dst_drive = dst_root.parent / f"{dst_root.name}_mock_drive.json"
    shutil.copy2(src_drive, dst_drive)
    return dst_drive


# ---------------------------------------------------------------------------
# 15 Targeted Corruption Mutators (MUT-01 .. MUT-15)
# ---------------------------------------------------------------------------
def _mut_01_wrong_brand_hex(root: Path, _drive: Path) -> None:
    p = root / "brand" / "style-guide.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["colors"]["accent_f1_red"] = "#00FF00"
    _write_json(p, d)


def _mut_02_short_master_duration(root: Path, _drive: Path) -> None:
    master = root / "episodes" / "EP01" / "05_final" / "EP01_master_16x9_1080p.mp4"
    tmp_out = root.parent / f"{root.name}_short_master.mp4"
    _run_ffmpeg(["-i", str(master), "-t", "120", "-c", "copy", str(tmp_out)])
    master.unlink()
    shutil.move(str(tmp_out), str(master))


def _mut_03_wrong_shorts_resolution(root: Path, _drive: Path) -> None:
    s2 = root / "episodes" / "EP01" / "05_final" / "shorts" / "EP01_short_02.mp4"
    tmp_out = root.parent / f"{root.name}_bad_short.mp4"
    _run_ffmpeg(
        [
            "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30:duration=35",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=35:sample_rate=48000",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "35", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", str(tmp_out),
        ]
    )
    s2.unlink()
    shutil.move(str(tmp_out), str(s2))


def _mut_04_loudness_violation(root: Path, _drive: Path) -> None:
    master = root / "episodes" / "EP01" / "05_final" / "EP01_master_16x9_1080p.mp4"
    tmp_out = root.parent / f"{root.name}_loud_master.mp4"
    _run_ffmpeg(
        [
            "-i", str(master),
            "-c:v", "copy",
            "-af", "volume=+12dB",
            "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
            str(tmp_out),
        ]
    )
    master.unlink()
    shutil.move(str(tmp_out), str(master))


def _mut_05_blank_black_frame(root: Path, _drive: Path) -> None:
    qa_png = root / "episodes" / "EP01" / "04_chunks" / "qa" / "chunk_01_mid.png"
    qa_png.unlink()
    _run_ffmpeg(
        [
            "-f", "lavfi", "-i", "color=c=black:s=1920x1080:d=1",
            "-frames:v", "1", str(qa_png),
        ]
    )


def _mut_06_missing_fom_free(root: Path, _drive: Path) -> None:
    am_p = root / "episodes" / "EP01" / "02_script" / "asset_manifest.json"
    am = json.loads(am_p.read_text(encoding="utf-8"))
    am["assets"][0]["fom_free"] = False
    _write_json(am_p, am)

    sp_p = root / "episodes" / "EP01" / "02_script" / "scene_plan.json"
    sp = json.loads(sp_p.read_text(encoding="utf-8"))
    sp["scenes"][0]["asset_refs"][0]["fom_free"] = False
    _write_json(sp_p, sp)


def _mut_07_chapter_spacing_violation(root: Path, _drive: Path) -> None:
    cp = root / "episodes" / "EP01" / "05_final" / "chapters.txt"
    _write_text(cp, "00:15 Intro\n00:20 Parte 2\n01:00 Parte 3\n")


def _mut_08_scene_plan_timestamps_mismatch(root: Path, _drive: Path) -> None:
    ts_p = root / "episodes" / "EP01" / "03_audio" / "timestamps.json"
    ts = json.loads(ts_p.read_text(encoding="utf-8"))
    ts["scene_timings"].pop()
    _write_json(ts_p, ts)


def _mut_09_missing_short(root: Path, _drive: Path) -> None:
    (root / "episodes" / "EP01" / "05_final" / "shorts" / "EP01_short_03.mp4").unlink()


def _mut_10_corrupt_srt(root: Path, _drive: Path) -> None:
    srt_p = root / "episodes" / "EP01" / "05_final" / "ep01_ptbr.srt"
    _write_text(srt_p, "1\n00:01:00,000 --> 00:00:50,000\nLegenda invertida\n")


def _mut_11_missing_hyperframes_block(root: Path, _drive: Path) -> None:
    shutil.rmtree(root / "templates" / "hyperframes" / "mapa")


def _mut_12_missing_drive_entry(root: Path, drive_path: Path) -> None:
    d = json.loads(drive_path.read_text(encoding="utf-8"))
    d["files"].pop("episodes/EP01/05_final/EP01_master_16x9_1080p.mp4", None)
    _write_json(drive_path, d)


def _mut_13_chunk_duration_out_of_bounds(root: Path, _drive: Path) -> None:
    ch1 = root / "episodes" / "EP01" / "04_chunks" / "chunk_01_scene_01.mp4"
    tmp_out = root.parent / f"{root.name}_short_chunk.mp4"
    _run_ffmpeg(["-i", str(ch1), "-t", "5", "-c", "copy", str(tmp_out)])
    ch1.unlink()
    shutil.move(str(tmp_out), str(ch1))

    sp_p = root / "episodes" / "EP01" / "02_script" / "scene_plan.json"
    sp = json.loads(sp_p.read_text(encoding="utf-8"))
    sp["scenes"][0]["duration_sec"] = 5.0
    _write_json(sp_p, sp)

    ts_p = root / "episodes" / "EP01" / "03_audio" / "timestamps.json"
    ts = json.loads(ts_p.read_text(encoding="utf-8"))
    ts["scene_timings"][0]["duration_sec"] = 5.0
    _write_json(ts_p, ts)


def _mut_14_typography_safe_zone_violation(root: Path, _drive: Path) -> None:
    p = root / "brand" / "style-guide.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["video_defaults"]["min_font_px_1080p"] = 18
    _write_json(p, d)


def _mut_15_missing_bgm_ducking(root: Path, _drive: Path) -> None:
    """Replace Master audio with voice-only (no BGM in pauses -> fails ducking audit)."""
    master = root / "episodes" / "EP01" / "05_final" / "EP01_master_16x9_1080p.mp4"
    voice = root / "episodes" / "EP01" / "03_audio" / "ep01_voice_clean.wav"
    tmp_out = root.parent / f"{root.name}_noduck_master.mp4"
    _run_ffmpeg(
        [
            "-i", str(master),
            "-i", str(voice),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-af", "volume=-2.5dB",
            "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
            "-shortest",
            str(tmp_out),
        ]
    )
    master.unlink()
    shutil.move(str(tmp_out), str(master))


MUTATIONS: list[tuple[str, str, Callable[[Path, Path], None], list[str]]] = [
    ("MUT-01", "Wrong Brand Hex Color (#E10600 -> #00FF00)", _mut_01_wrong_brand_hex, ["test_t1_f03_02_style_guide_exact_tokens"]),
    ("MUT-02", "Out-of-Range Master Duration (120s < 480s)", _mut_02_short_master_duration, ["test_t2_bva_01_master_duration", "test_t3_comb_05_chunks_and_voice_vs_master_duration", "test_t4_prod_01_youtube_delivery_readiness_bundle"]),
    ("MUT-03", "Wrong Shorts Resolution (1280x720 instead of 1080x1920)", _mut_03_wrong_shorts_resolution, ["test_t1_f16_01_three_vertical_shorts", "test_t2_bva_05_shorts_stream_specs", "test_t4_prod_01_youtube_delivery_readiness_bundle"]),
    ("MUT-04", "Audio Loudness & True Peak Violation (+12 dB)", _mut_04_loudness_violation, ["test_t2_bva_06_loudness_and_true_peak", "test_t4_prod_01_youtube_delivery_readiness_bundle"]),
    ("MUT-05", "Blank Solid-Black QA Frame", _mut_05_blank_black_frame, ["test_t2_bva_07_non_blank_frames_and_pngs", "test_t4_prod_03_sidechain_ducking_and_visual_qa_audit"]),
    ("MUT-06", "Missing FOM-Free Flag (fom_free: false)", _mut_06_missing_fom_free, ["test_t1_f08_02_cc_visual_asset_manifest", "test_t3_comb_06_asset_manifest_vs_scene_plan_and_disk", "test_t4_prod_02_zero_fom_content_id_compliance"]),
    ("MUT-07", "Chapter Spacing Violation (starts 00:15, <10s gap)", _mut_07_chapter_spacing_violation, ["test_t2_bva_08_chapter_spacing_rules"]),
    ("MUT-08", "Mismatched scene_plan vs timestamps", _mut_08_scene_plan_timestamps_mismatch, ["test_t3_comb_01_scene_plan_vs_timestamps", "test_t3_comb_02_timestamps_vs_rendered_chunks"]),
    ("MUT-09", "Missing Short (delete EP01_short_03.mp4)", _mut_09_missing_short, ["test_t1_f16_01_three_vertical_shorts", "test_t4_prod_01_youtube_delivery_readiness_bundle"]),
    ("MUT-10", "Corrupt SRT (reversed timestamps)", _mut_10_corrupt_srt, ["test_t3_comb_04_timestamps_vs_srt"]),
    ("MUT-11", "Missing HyperFrames Block (delete mapa/)", _mut_11_missing_hyperframes_block, ["test_t1_f09_01_six_hyperframes_blocks"]),
    ("MUT-12", "Missing Drive Mirror Entry (remove Master from Drive)", _mut_12_missing_drive_entry, ["test_t1_f18_01_google_drive_mirror", "test_t4_prod_04_google_drive_mirror_audit"]),
    ("MUT-13", "Chunk Duration Out-of-Bounds (5.0s < 10.0s)", _mut_13_chunk_duration_out_of_bounds, ["test_t2_bva_03_chunk_duration_bounds"]),
    ("MUT-14", "Typography / Safe-Zone Violation (min_font_px_1080p=18)", _mut_14_typography_safe_zone_violation, ["test_t2_bva_09_safe_zones_and_typography"]),
    ("MUT-15", "Missing BGM / Sidechain Ducking Failure", _mut_15_missing_bgm_ducking, ["test_t4_prod_03_sidechain_ducking_and_visual_qa_audit"]),
]
