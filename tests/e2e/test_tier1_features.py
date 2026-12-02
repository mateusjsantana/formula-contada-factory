"""Tier 1 — Feature Coverage (Category Partition) E2E Tests.

Covers Features 1–18 from PROJECT.md via strictly opaque-box assertions.
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

_E2E_DIR = Path(__file__).resolve().parent
if str(_E2E_DIR) not in sys.path:
    sys.path.insert(0, str(_E2E_DIR))

from config import get_config
from media_probes import (
    check_cfr,
    parse_png_dimensions,
    probe_mean_volume,
    probe_media,
    require_ffmpeg_tools,
)
from validators import (
    load_json,
    parse_chapters,
    parse_srt,
    validate_asset_manifest,
    validate_audio_manifest,
    validate_json_schema_file,
    validate_scene_plan,
    validate_seo_metadata,
    validate_style_guide,
    validate_timestamps,
)


def _find_skill_script(skill_dir: Path, filename: str) -> Path | None:
    if not skill_dir.is_dir():
        return None
    matches = list(skill_dir.rglob(filename))
    return matches[0] if matches else None


def _resolve_asset_path(base_dir: Path, root: Path, raw_path: str) -> Path:
    p = Path(raw_path)
    if p.is_absolute():
        return p
    if (base_dir / p).exists():
        return base_dir / p
    return root / p


class TestTier1Features(unittest.TestCase):
    """Tier 1: Isolated happy-path checks for Features 1–18."""

    @property
    def cfg(self):
        return get_config()

    @property
    def root(self) -> Path:
        return self.cfg.root

    # --- Feature 1: System Toolchain & Python/Node Env ---
    def test_t1_f01_01_system_toolchain(self) -> None:
        ffmpeg_bin, ffprobe_bin = require_ffmpeg_tools()
        for tool in (ffmpeg_bin, ffprobe_bin):
            proc = subprocess.run(
                [tool, "-version"], capture_output=True, text=True, timeout=15, check=False
            )
            self.assertEqual(proc.returncode, 0, f"{tool} -version failed: {proc.stderr}")

        node_bin = shutil.which("node")
        self.assertIsNotNone(node_bin, "node binary not found on PATH")
        proc = subprocess.run(
            [node_bin, "-v"], capture_output=True, text=True, timeout=15, check=False
        )
        self.assertEqual(proc.returncode, 0, f"node -v failed: {proc.stderr}")
        m = re.match(r"v(\d+)\.", proc.stdout.strip())
        self.assertIsNotNone(m, f"Unexpected node version output: {proc.stdout!r}")
        self.assertGreaterEqual(int(m.group(1)), 18, f"Node major version < 18: {proc.stdout!r}")

        chrome = (
            shutil.which("google-chrome")
            or shutil.which("chromium")
            or shutil.which("chromium-browser")
        )
        self.assertIsNotNone(chrome, "google-chrome / chromium executable not found")

    def test_t1_f01_02_python_venv(self) -> None:
        venv_py = self.root / ".venv" / "bin" / "python"
        self.assertTrue(venv_py.is_file(), f"Missing venv python: {venv_py}")
        code = (
            "import edge_tts, yt_dlp, requests, numpy, pandas, pydub, PIL, jsonschema; "
            "print('OK')"
        )
        proc = subprocess.run(
            [str(venv_py), "-c", code],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f".venv import check failed (rc={proc.returncode}): {proc.stderr}",
        )

    # --- Feature 2: youtube-agent-skill Clone ---
    def test_t1_f02_01_youtube_agent_skill_clone(self) -> None:
        skill_dir = self.root / "skills" / "youtube-agent-skill"
        self.assertTrue(skill_dir.is_dir(), f"Missing clone directory: {skill_dir}")
        required = (
            "swipe.py",
            "title.py",
            "hookscore.py",
            "deadair.py",
            "retention.py",
            "chapters.py",
        )
        missing = [name for name in required if _find_skill_script(skill_dir, name) is None]
        self.assertEqual(missing, [], f"Missing youtube-agent-skill scripts: {missing}")

    def test_t1_f02_02_youtube_agent_skill_cli_smoke(self) -> None:
        skill_dir = self.root / "skills" / "youtube-agent-skill"
        for name in (
            "swipe.py",
            "title.py",
            "hookscore.py",
            "deadair.py",
            "retention.py",
            "chapters.py",
        ):
            script = _find_skill_script(skill_dir, name)
            self.assertIsNotNone(script, f"Script {name} not found under {skill_dir}")
            proc = subprocess.run(
                [sys.executable, str(script), "--help"],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            self.assertIn(
                proc.returncode,
                (0, 1),
                f"{name} --help failed unexpectedly (rc={proc.returncode}): {proc.stderr}",
            )
            combined = (proc.stdout + proc.stderr).strip()
            self.assertTrue(len(combined) > 20, f"{name} --help printed no usage text")
            self.assertNotIn("Traceback", combined, f"{name} --help raised traceback")
            self.assertNotIn("ImportError", combined, f"{name} --help raised ImportError")
            self.assertNotIn("SyntaxError", combined, f"{name} --help raised SyntaxError")

    # --- Feature 3: Brand Foundation ---
    def test_t1_f03_01_brand_voice(self) -> None:
        voice = self.root / "brand" / "voice.md"
        self.assertTrue(voice.is_file(), f"Missing {voice}")
        content = voice.read_text(encoding="utf-8")
        self.assertGreaterEqual(len(content.encode("utf-8")), 500, "brand/voice.md too short (<500B)")
        low = content.lower()
        self.assertTrue(
            "apex insider" in low or "f1" in low or "fórmula 1" in low,
            "brand/voice.md must reference Fórmula Contada or F1 documentary identity",
        )

    def test_t1_f03_02_style_guide_exact_tokens(self) -> None:
        sg_path = self.root / "brand" / "style-guide.json"
        self.assertTrue(sg_path.is_file(), f"Missing {sg_path}")
        data = load_json(sg_path)
        errors = validate_style_guide(data)
        self.assertEqual(errors, [], f"style-guide.json validation errors: {errors}")

    def test_t1_f03_03_sfx_bgm_rules(self) -> None:
        rules = self.root / "brand" / "sfx-bgm-rules.md"
        self.assertTrue(rules.is_file(), f"Missing {rules}")
        content = rules.read_text(encoding="utf-8")
        self.assertGreaterEqual(len(content.encode("utf-8")), 300, "sfx-bgm-rules.md too short (<300B)")
        low = content.lower()
        self.assertIn("-14", low, "sfx-bgm-rules.md must specify -14 LUFS")
        self.assertIn("-1", low, "sfx-bgm-rules.md must specify -1.0 dBTP true peak")
        self.assertTrue(
            "duck" in low or "sidechain" in low,
            "sfx-bgm-rules.md must specify sidechain ducking rules",
        )

    # --- Feature 4: Shared Schemas & Compute/Colab Wrapper ---
    def test_t1_f04_01_shared_schemas(self) -> None:
        schemas_dir = self.root / "schemas"
        self.assertTrue(schemas_dir.is_dir(), f"Missing {schemas_dir}")
        json_files = sorted(schemas_dir.glob("*.json"))
        self.assertGreaterEqual(len(json_files), 5, "Expected >= 5 schema JSON files")

        names_lower = [f.name.lower() for f in json_files]
        for expected_stem in ("style", "scene_plan", "timestamps", "audio_manifest", "seo_metadata"):
            self.assertTrue(
                any(expected_stem in n for n in names_lower),
                f"Missing schema file matching '{expected_stem}' in {names_lower}",
            )

        all_errors: list[str] = []
        for sf in json_files:
            all_errors.extend(validate_json_schema_file(sf))
        self.assertEqual(all_errors, [], f"Invalid JSON Schema files: {all_errors}")

    def test_t1_f04_02_compute_runner_cli(self) -> None:
        runner = self.root / "scripts" / "compute_runner.py"
        self.assertTrue(runner.is_file(), f"Missing {runner}")
        proc = subprocess.run(
            [sys.executable, str(runner), "--help"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"compute_runner.py --help failed (rc={proc.returncode}): {proc.stderr}",
        )
        self.assertTrue(len((proc.stdout + proc.stderr).strip()) > 10)

    def test_t1_f04_03_colab_offload_notebook(self) -> None:
        nb_path = self.root / "scripts" / "colab_render_offload.ipynb"
        self.assertTrue(nb_path.is_file(), f"Missing {nb_path}")
        nb = load_json(nb_path)
        self.assertEqual(nb.get("nbformat"), 4, "Notebook must be nbformat 4")
        cells = nb.get("cells", [])
        self.assertIsInstance(cells, list)
        code_cells = [
            c
            for c in cells
            if isinstance(c, dict)
            and c.get("cell_type") == "code"
            and "".join(c.get("source", [])).strip()
        ]
        self.assertGreaterEqual(len(code_cells), 2, "Expected >= 2 non-empty code cells in Colab notebook")
        full_src = "\n".join("".join(c.get("source", [])) for c in code_cells).lower()
        self.assertTrue(
            any(tok in full_src for tok in ("gpu", "render", "fastf1", "whisper", "drive", "colab")),
            "Colab notebook code cells must reference GPU/render/FastF1/Whisper/Drive",
        )

    # --- Feature 5: Outlier Research ---
    def test_t1_f05_01_outlier_research(self) -> None:
        out_dir = self.root / "research" / "outliers"
        self.assertTrue(out_dir.is_dir(), f"Missing {out_dir}")
        json_files = list(out_dir.glob("*.json"))
        self.assertTrue(json_files, f"No JSON files found in {out_dir}")
        collected_valid = False
        for jf in json_files:
            data = load_json(jf)
            blob = json.dumps(data, ensure_ascii=False).lower()
            if data and ("otto" in blob or "f1" in blob or "formula" in blob):
                collected_valid = True
                break
        self.assertTrue(collected_valid, "Outlier JSON must reference @ottohistorias_yt or F1 data")

        report_files = [
            p
            for p in out_dir.iterdir()
            if p.is_file()
            and p.suffix.lower() in {".md", ".txt", ".json"}
            and p.stat().st_size > 100
        ]
        self.assertGreaterEqual(len(report_files), 2, "Expected collected JSON + swipe.py report in research/outliers/")

    # --- Feature 6: EP01 Packaging ---
    def test_t1_f06_01_packaging_scores(self) -> None:
        pkg_dir = self.root / "episodes" / "EP01" / "01_package"
        self.assertTrue(pkg_dir.is_dir(), f"Missing {pkg_dir}")
        docs = [
            p
            for p in pkg_dir.iterdir()
            if p.is_file() and p.suffix.lower() in {".json", ".md", ".txt"} and p.stat().st_size > 50
        ]
        self.assertTrue(docs, f"No packaging scorecard/concept files in {pkg_dir}")

    def test_t1_f06_02_thumbnail_png(self) -> None:
        pkg_dir = self.root / "episodes" / "EP01" / "01_package"
        pngs = sorted(pkg_dir.glob("*.png"))
        self.assertTrue(pngs, f"No thumbnail PNG found in {pkg_dir}")
        thumb = pngs[0]
        self.assertGreater(thumb.stat().st_size, 10_000, f"Thumbnail too small (<10KB): {thumb}")
        w, h = parse_png_dimensions(thumb)
        self.assertEqual((w, h), (1280, 720), f"Thumbnail expected 1280x720, got {w}x{h}")

    # --- Feature 7: EP01 Script & Hook Validation ---
    def test_t1_f07_01_ptbr_and_en_scripts(self) -> None:
        sdir = self.root / "episodes" / "EP01" / "02_script"
        ptbr = sdir / "script_ptbr.md"
        en_ref = sdir / "script_en_ref.md"
        self.assertTrue(ptbr.is_file(), f"Missing {ptbr}")
        self.assertTrue(en_ref.is_file(), f"Missing {en_ref}")
        pt_words = re.findall(r"\b\w+\b", ptbr.read_text(encoding="utf-8"))
        en_words = re.findall(r"\b\w+\b", en_ref.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(pt_words), 1000, f"script_ptbr.md too short ({len(pt_words)} words)")
        self.assertLessEqual(len(pt_words), 2200, f"script_ptbr.md too long ({len(pt_words)} words)")
        self.assertGreaterEqual(len(en_words), 100, f"script_en_ref.md too short ({len(en_words)} words)")

    def test_t1_f07_02_hookscore_report(self) -> None:
        hr = self.root / "episodes" / "EP01" / "02_script" / "hookscore_report.json"
        self.assertTrue(hr.is_file(), f"Missing {hr}")
        data = load_json(hr)
        self.assertTrue(bool(data), "hookscore_report.json is empty")
        blob = json.dumps(data)
        self.assertRegex(blob, r"\d+", "hookscore_report.json must contain numeric score(s)")

    # --- Feature 8: Real F1 Telemetry & CC Visual Assets ---
    def test_t1_f08_01_real_f1_telemetry_data(self) -> None:
        tel = self.root / "episodes" / "EP01" / "02_script" / "telemetry_data.json"
        self.assertTrue(tel.is_file(), f"Missing {tel}")
        self.assertGreater(tel.stat().st_size, 500, "telemetry_data.json too small (<500B)")
        data = load_json(tel)
        self.assertTrue(bool(data), "telemetry_data.json is empty")

    def test_t1_f08_02_cc_visual_asset_manifest(self) -> None:
        sdir = self.root / "episodes" / "EP01" / "02_script"
        am_path = sdir / "asset_manifest.json"
        self.assertTrue(am_path.is_file(), f"Missing {am_path}")
        data = load_json(am_path)
        errors = validate_asset_manifest(data)
        self.assertEqual(errors, [], f"asset_manifest.json errors: {errors}")

        for item in data["assets"]:
            local_ref = item.get("local_path") or item.get("path")
            if local_ref:
                resolved = _resolve_asset_path(sdir, self.root, str(local_ref))
                self.assertTrue(
                    resolved.is_file() and resolved.stat().st_size > 0,
                    f"Referenced asset missing or empty: {local_ref} -> {resolved}",
                )

    def test_t1_f08_03_scene_plan_contract(self) -> None:
        sp_path = self.root / "episodes" / "EP01" / "02_script" / "scene_plan.json"
        self.assertTrue(sp_path.is_file(), f"Missing {sp_path}")
        data = load_json(sp_path)
        errors = validate_scene_plan(data, strict_chunk_bounds=True)
        self.assertEqual(errors, [], f"scene_plan.json errors: {errors}")

    # --- Feature 9: 6 HyperFrames Canvas-2D Blocks ---
    def test_t1_f09_01_six_hyperframes_blocks(self) -> None:
        hf_dir = self.root / "templates" / "hyperframes"
        self.assertTrue(hf_dir.is_dir(), f"Missing {hf_dir}")
        required_blocks = (
            "mapa",
            "card_financeiro",
            "timeline",
            "foto_paralaxe",
            "manchete",
            "capitulo",
        )
        for block in required_blocks:
            bdir = hf_dir / block
            self.assertTrue(bdir.is_dir(), f"Missing HyperFrames block directory: {bdir}")
            files = [p for p in bdir.rglob("*") if p.is_file() and p.stat().st_size > 0]
            self.assertTrue(files, f"HyperFrames block '{block}' contains no non-empty files")

    def test_t1_f09_02_hyperframes_deterministic_seek(self) -> None:
        hf_dir = self.root / "templates" / "hyperframes"
        for block in ("mapa", "card_financeiro", "timeline", "foto_paralaxe", "manchete", "capitulo"):
            bdir = hf_dir / block
            self.assertTrue(bdir.is_dir(), f"Missing block: {bdir}")
            sources = [
                p.read_text(encoding="utf-8", errors="ignore")
                for p in bdir.rglob("*")
                if p.is_file() and p.suffix.lower() in {".html", ".js", ".ts", ".mjs", ".css", ".json"}
            ]
            combined = "\n".join(sources).lower()
            self.assertTrue(
                any(tok in combined for tok in ("hf-seek", "__hf", "fromto", "canvas", "getcontext")),
                f"HyperFrames block '{block}' missing deterministic seek/Canvas 2D primitive",
            )

    # --- Feature 10: 4 Remotion React/TS Templates ---
    def test_t1_f10_01_four_remotion_templates(self) -> None:
        rem_dir = self.root / "templates" / "remotion"
        self.assertTrue(rem_dir.is_dir(), f"Missing {rem_dir}")
        pkg = rem_dir / "package.json"
        self.assertTrue(pkg.is_file(), f"Missing {pkg}")
        pkg_data = load_json(pkg)
        deps = {**pkg_data.get("dependencies", {}), **pkg_data.get("devDependencies", {})}
        self.assertTrue(
            any("remotion" in k.lower() for k in deps),
            "templates/remotion/package.json must declare remotion dependency",
        )
        src_text = "\n".join(
            p.read_text(encoding="utf-8", errors="ignore")
            for p in rem_dir.rglob("*")
            if p.is_file()
            and "node_modules" not in p.parts
            and p.suffix.lower() in {".ts", ".tsx", ".js", ".jsx"}
        )
        for comp_id in ("TelemetriaFastF1", "ChartRace", "LowerThird", "Shorts9x16"):
            self.assertIn(comp_id, src_text, f"Remotion composition '{comp_id}' not registered")

    def test_t1_f10_02_remotion_alpha_and_9x16_config(self) -> None:
        rem_dir = self.root / "templates" / "remotion"
        src_text = "\n".join(
            p.read_text(encoding="utf-8", errors="ignore")
            for p in rem_dir.rglob("*")
            if p.is_file()
            and "node_modules" not in p.parts
            and p.suffix.lower() in {".ts", ".tsx", ".js", ".jsx", ".json"}
        )
        self.assertIn("1080", src_text)
        self.assertIn("1920", src_text)
        self.assertTrue(
            "transparent" in src_text.lower() or "alpha" in src_text.lower() or "vp8" in src_text.lower() or "webm" in src_text.lower(),
            "Remotion LowerThird must configure transparent/alpha WebM support",
        )

    # --- Feature 11: Cloud TTS Narration & deadair.py Trim ---
    def test_t1_f11_01_clean_voice_wav(self) -> None:
        wav = self.root / "episodes" / "EP01" / "03_audio" / "ep01_voice_clean.wav"
        self.assertTrue(wav.is_file(), f"Missing {wav}")
        info = probe_media(wav)
        self.assertTrue(info["audio_streams"], "ep01_voice_clean.wav has no audio stream")
        codec = str(info["audio_streams"][0].get("codec_name", ""))
        self.assertTrue(codec.startswith("pcm_"), f"Expected PCM WAV codec, got {codec!r}")
        self.assertGreaterEqual(info["duration"], 480.0, f"Voice WAV too short: {info['duration']}s")
        self.assertLessEqual(info["duration"], 660.0, f"Voice WAV too long: {info['duration']}s")
        vol = probe_mean_volume(wav)
        self.assertGreater(vol["mean_volume_db"], -45.0, f"Voice WAV appears silent: {vol}")

    # --- Feature 12: Post-Trim Timestamps, BGM & SFX ---
    def test_t1_f12_01_post_trim_timestamps(self) -> None:
        ts_path = self.root / "episodes" / "EP01" / "03_audio" / "timestamps.json"
        self.assertTrue(ts_path.is_file(), f"Missing {ts_path}")
        errors = validate_timestamps(load_json(ts_path))
        self.assertEqual(errors, [], f"timestamps.json errors: {errors}")

    def test_t1_f12_02_bgm_and_sfx_stems(self) -> None:
        audio_dir = self.root / "episodes" / "EP01" / "03_audio"
        audio_exts = {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aac"}
        for sub in ("bgm", "sfx"):
            sdir = audio_dir / sub
            self.assertTrue(sdir.is_dir(), f"Missing directory: {sdir}")
            files = [p for p in sdir.iterdir() if p.is_file() and p.suffix.lower() in audio_exts]
            self.assertTrue(files, f"No audio stems found in {sdir}")
            info = probe_media(files[0])
            self.assertTrue(info["audio_streams"], f"Audio stem unreadable: {files[0]}")

    def test_t1_f12_03_audio_manifest(self) -> None:
        am = self.root / "episodes" / "EP01" / "03_audio" / "audio_manifest.json"
        self.assertTrue(am.is_file(), f"Missing {am}")
        errors = validate_audio_manifest(load_json(am))
        self.assertEqual(errors, [], f"audio_manifest.json errors: {errors}")

    # --- Feature 13: Chunked 10–20s Scene Rendering ---
    def test_t1_f13_01_rendered_chunks(self) -> None:
        cdir = self.root / "episodes" / "EP01" / "04_chunks"
        self.assertTrue(cdir.is_dir(), f"Missing {cdir}")
        chunks = sorted(cdir.glob("chunk_*.mp4"))
        self.assertGreaterEqual(len(chunks), 24, f"Expected >= 24 chunk MP4s, found {len(chunks)}")
        for ch in chunks:
            info = probe_media(ch)
            self.assertTrue(info["video_streams"], f"{ch.name}: missing video stream")
            vs = info["video_streams"][0]
            self.assertEqual((vs.get("width"), vs.get("height")), (1920, 1080), f"{ch.name}: wrong resolution")
            self.assertEqual(vs.get("codec_name"), "h264", f"{ch.name}: expected h264")
            self.assertEqual(vs.get("pix_fmt"), "yuv420p", f"{ch.name}: expected yuv420p")
            is_cfr, r_fps, avg_fps = check_cfr(vs, target_fps=30.0, tol=0.1)
            self.assertTrue(is_cfr, f"{ch.name}: not 30fps CFR (r={r_fps}, avg={avg_fps})")

    # --- Feature 14: Visual QA Screenshots & Self-Review ---
    def test_t1_f14_01_chunk_qa_screenshots(self) -> None:
        cdir = self.root / "episodes" / "EP01" / "04_chunks"
        qadir = cdir / "qa"
        self.assertTrue(qadir.is_dir(), f"Missing {qadir}")
        chunks = sorted(cdir.glob("chunk_*.mp4"))
        self.assertTrue(chunks, "No chunk MP4s found")
        for ch in chunks:
            m = re.match(r"^(chunk_\d+)", ch.stem)
            self.assertIsNotNone(m, f"Unexpected chunk filename: {ch.name}")
            prefix = m.group(1)
            for tag in ("start", "mid", "end"):
                png = qadir / f"{prefix}_{tag}.png"
                self.assertTrue(png.is_file(), f"Missing QA screenshot: {png.name}")
                w, h = parse_png_dimensions(png)
                self.assertGreater(w, 0)
                self.assertGreater(h, 0)

    def test_t1_f14_02_qa_report_and_self_review(self) -> None:
        qadir = self.root / "episodes" / "EP01" / "04_chunks" / "qa"
        rpt = qadir / "qa_report.json"
        rev = qadir / "qa_review.md"
        self.assertTrue(rpt.is_file(), f"Missing {rpt}")
        self.assertTrue(rev.is_file(), f"Missing {rev}")
        data = load_json(rpt)
        self.assertIsInstance(data, dict)
        self.assertTrue(bool(data), "qa_report.json is empty")
        self.assertGreaterEqual(rev.stat().st_size, 200, "qa_review.md too short (<200B)")

    # --- Feature 15: FFmpeg Final Mastering ---
    def test_t1_f15_01_master_16x9_deliverable(self) -> None:
        master = self.root / "episodes" / "EP01" / "05_final" / "EP01_master_16x9_1080p.mp4"
        self.assertTrue(master.is_file(), f"Missing {master}")
        self.assertGreater(master.stat().st_size, 1_000_000, "Master MP4 < 1 MB")
        info = probe_media(master)
        self.assertEqual(len(info["video_streams"]), 1, "Master must have 1 video stream")
        self.assertEqual(len(info["audio_streams"]), 1, "Master must have 1 audio stream")

    # --- Feature 16: 3x Vertical Shorts 9:16 ---
    def test_t1_f16_01_three_vertical_shorts(self) -> None:
        sdir = self.root / "episodes" / "EP01" / "05_final" / "shorts"
        for i in (1, 2, 3):
            sp = sdir / f"EP01_short_0{i}.mp4"
            self.assertTrue(sp.is_file(), f"Missing Short: {sp}")
            self.assertGreater(sp.stat().st_size, 100_000, f"Short too small (<100KB): {sp.name}")
            info = probe_media(sp)
            self.assertEqual(len(info["video_streams"]), 1, f"{sp.name}: expected 1 video stream")
            self.assertEqual(len(info["audio_streams"]), 1, f"{sp.name}: expected 1 audio stream")
            vs = info["video_streams"][0]
            self.assertEqual(
                (vs.get("width"), vs.get("height")),
                (1080, 1920),
                f"{sp.name}: expected 1080x1920, got {vs.get('width')}x{vs.get('height')}",
            )

    # --- Feature 17: Direction Table, Chapters, SRT, SEO & Final QA ---
    def test_t1_f17_01_direction_table(self) -> None:
        fdir = self.root / "episodes" / "EP01" / "05_final"
        md = fdir / "direction_table.md"
        csv_p = fdir / "direction_table.csv"
        self.assertTrue(md.is_file() and md.stat().st_size > 100, f"Missing/empty {md}")
        self.assertTrue(csv_p.is_file() and csv_p.stat().st_size > 100, f"Missing/empty {csv_p}")
        with csv_p.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            rows = list(reader)
            headers = [h.lower() for h in (reader.fieldnames or [])]
        self.assertGreaterEqual(len(rows), 10, f"Expected >= 10 direction_table rows, got {len(rows)}")
        header_blob = " ".join(headers)
        for token in ("time", "sfx"):
            self.assertIn(token, header_blob, f"direction_table.csv missing '{token}' column in {headers}")

    def test_t1_f17_02_chapters(self) -> None:
        cp = self.root / "episodes" / "EP01" / "05_final" / "chapters.txt"
        self.assertTrue(cp.is_file(), f"Missing {cp}")
        chapters, errors = parse_chapters(cp.read_text(encoding="utf-8"))
        self.assertTrue(chapters, f"No valid chapters parsed: {errors}")

    def test_t1_f17_03_ptbr_subtitles(self) -> None:
        srt = self.root / "episodes" / "EP01" / "05_final" / "ep01_ptbr.srt"
        self.assertTrue(srt.is_file(), f"Missing {srt}")
        cues, errors = parse_srt(srt.read_text(encoding="utf-8"))
        self.assertTrue(cues, f"No valid SRT cues parsed: {errors}")
        self.assertEqual(errors, [], f"SRT parse errors: {errors}")

    def test_t1_f17_04_seo_metadata(self) -> None:
        fdir = self.root / "episodes" / "EP01" / "05_final"
        seo_json = fdir / "seo_metadata.json"
        seo_md = fdir / "seo_metadata.md"
        self.assertTrue(seo_json.is_file(), f"Missing {seo_json}")
        self.assertTrue(seo_md.is_file() and seo_md.stat().st_size > 100, f"Missing/empty {seo_md}")
        errors = validate_seo_metadata(load_json(seo_json))
        self.assertEqual(errors, [], f"seo_metadata.json errors: {errors}")

    def test_t1_f17_05_final_qa_and_delivery_summary(self) -> None:
        fdir = self.root / "episodes" / "EP01" / "05_final"
        qadir = fdir / "final_qa_screenshots"
        summary = fdir / "delivery_summary.md"
        self.assertTrue(qadir.is_dir(), f"Missing {qadir}")
        pngs = sorted(qadir.glob("*.png"))
        self.assertGreaterEqual(len(pngs), 5, f"Expected >= 5 final QA PNGs, found {len(pngs)}")
        for p in pngs:
            w, h = parse_png_dimensions(p)
            self.assertGreater(w, 0)
            self.assertGreater(h, 0)
        self.assertTrue(summary.is_file() and summary.stat().st_size >= 300, f"Missing/short {summary}")

    # --- Feature 18: Google Drive Mirroring ---
    def test_t1_f18_01_google_drive_mirror(self) -> None:
        if self.cfg.skip_drive:
            self.skipTest("Drive verification skipped via --skip-drive / E2E_SKIP_DRIVE")
        backend = self.cfg.get_drive_backend()
        folder = backend.find_folder(self.cfg.drive_folder_name)
        self.assertIsNotNone(
            folder,
            f"Google Drive root folder '{self.cfg.drive_folder_name}' not found",
        )
        self.assertTrue(folder.id, "Drive root folder has empty ID")
        items = backend.list_recursive(folder.id)
        by_name = {item.name: item for item in items.values() if not item.is_folder}
        required_names = (
            "EP01_master_16x9_1080p.mp4",
            "EP01_short_01.mp4",
            "EP01_short_02.mp4",
            "EP01_short_03.mp4",
            "colab_render_offload.ipynb",
        )
        for req in required_names:
            self.assertIn(req, by_name, f"Missing '{req}' in Google Drive mirror")
            self.assertTrue(by_name[req].id, f"Drive item '{req}' missing ID")
            self.assertGreater(by_name[req].size_bytes, 0, f"Drive item '{req}' has 0 bytes")


if __name__ == "__main__":
    unittest.main()
