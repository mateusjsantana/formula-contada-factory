"""Tier 2 — Boundary & Corner Cases (BVA & Negative Testing) E2E Tests."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

_E2E_DIR = Path(__file__).resolve().parent
if str(_E2E_DIR) not in sys.path:
    sys.path.insert(0, str(_E2E_DIR))

from config import get_config
from media_probes import (
    check_cfr,
    detect_black_segments,
    probe_loudness,
    probe_media,
    sample_frame_luma_stats,
)
from validators import (
    load_json,
    parse_chapters,
    validate_against_schema,
    validate_style_guide,
)


def _find_skill_script(skill_dir: Path, filename: str) -> Path | None:
    if not skill_dir.is_dir():
        return None
    matches = list(skill_dir.rglob(filename))
    return matches[0] if matches else None


class TestTier2Boundaries(unittest.TestCase):
    """Tier 2: Strict boundary value analysis & negative CLI/schema rejection."""

    @property
    def root(self) -> Path:
        return get_config().root

    # --- 4.1 Boundary Value Analysis ---
    def test_t2_bva_01_master_duration(self) -> None:
        master = self.root / "episodes" / "EP01" / "05_final" / "EP01_master_16x9_1080p.mp4"
        info = probe_media(master)
        dur = info["duration"]
        self.assertGreaterEqual(dur, 480.0, f"Master duration {dur:.2f}s < 480.0s (8 min)")
        self.assertLessEqual(dur, 660.0, f"Master duration {dur:.2f}s > 660.0s (11 min)")

    def test_t2_bva_02_shorts_duration(self) -> None:
        sdir = self.root / "episodes" / "EP01" / "05_final" / "shorts"
        for i in (1, 2, 3):
            sp = sdir / f"EP01_short_0{i}.mp4"
            info = probe_media(sp)
            dur = info["duration"]
            self.assertGreaterEqual(dur, 30.0, f"{sp.name} duration {dur:.2f}s < 30.0s")
            self.assertLessEqual(dur, 50.0, f"{sp.name} duration {dur:.2f}s > 50.0s")

    def test_t2_bva_03_chunk_duration_bounds(self) -> None:
        sp = load_json(self.root / "episodes" / "EP01" / "02_script" / "scene_plan.json")
        ts = load_json(self.root / "episodes" / "EP01" / "03_audio" / "timestamps.json")

        for sc in sp.get("scenes", []):
            d = float(sc["duration_sec"])
            self.assertGreaterEqual(d, 10.0, f"scene_plan {sc['scene_id']} dur {d}s < 10.0s")
            self.assertLessEqual(d, 20.0, f"scene_plan {sc['scene_id']} dur {d}s > 20.0s")

        for st in ts.get("scene_timings", []):
            d = float(st["duration_sec"])
            self.assertGreaterEqual(d, 10.0, f"timestamps {st['scene_id']} dur {d}s < 10.0s")
            self.assertLessEqual(d, 20.0, f"timestamps {st['scene_id']} dur {d}s > 20.0s")

        chunks = sorted((self.root / "episodes" / "EP01" / "04_chunks").glob("chunk_*.mp4"))
        self.assertTrue(chunks, "No rendered chunk MP4s found")
        for ch in chunks:
            d = probe_media(ch)["duration"]
            self.assertGreaterEqual(d, 9.75, f"{ch.name} duration {d:.2f}s < 9.75s")
            self.assertLessEqual(d, 20.25, f"{ch.name} duration {d:.2f}s > 20.25s")

    def test_t2_bva_04_master_stream_specs(self) -> None:
        master = self.root / "episodes" / "EP01" / "05_final" / "EP01_master_16x9_1080p.mp4"
        info = probe_media(master)
        self.assertTrue(info["video_streams"], "Master missing video stream")
        self.assertTrue(info["audio_streams"], "Master missing audio stream")

        vs = info["video_streams"][0]
        self.assertEqual(vs.get("width"), 1920)
        self.assertEqual(vs.get("height"), 1080)
        self.assertEqual(Fraction(int(vs["width"]), int(vs["height"])), Fraction(16, 9))
        self.assertEqual(vs.get("codec_name"), "h264")
        self.assertEqual(vs.get("pix_fmt"), "yuv420p")
        is_cfr, r_fps, avg_fps = check_cfr(vs, target_fps=30.0, tol=0.1)
        self.assertTrue(is_cfr, f"Master not 30fps CFR (r={r_fps:.3f}, avg={avg_fps:.3f})")

        aus = info["audio_streams"][0]
        self.assertEqual(aus.get("codec_name"), "aac")
        self.assertEqual(int(aus.get("sample_rate", 0)), 48000)
        self.assertEqual(int(aus.get("channels", 0)), 2)

    def test_t2_bva_05_shorts_stream_specs(self) -> None:
        sdir = self.root / "episodes" / "EP01" / "05_final" / "shorts"
        for i in (1, 2, 3):
            sp = sdir / f"EP01_short_0{i}.mp4"
            info = probe_media(sp)
            self.assertTrue(info["video_streams"], f"{sp.name}: missing video stream")
            self.assertTrue(info["audio_streams"], f"{sp.name}: missing audio stream")

            vs = info["video_streams"][0]
            self.assertEqual(vs.get("width"), 1080, f"{sp.name}: width != 1080")
            self.assertEqual(vs.get("height"), 1920, f"{sp.name}: height != 1920")
            self.assertEqual(Fraction(int(vs["width"]), int(vs["height"])), Fraction(9, 16))
            self.assertEqual(vs.get("codec_name"), "h264", f"{sp.name}: codec != h264")
            self.assertEqual(vs.get("pix_fmt"), "yuv420p", f"{sp.name}: pix_fmt != yuv420p")
            is_cfr, r_fps, avg_fps = check_cfr(vs, target_fps=30.0, tol=0.1)
            self.assertTrue(is_cfr, f"{sp.name}: not 30fps CFR (r={r_fps}, avg={avg_fps})")

            aus = info["audio_streams"][0]
            self.assertEqual(aus.get("codec_name"), "aac", f"{sp.name}: audio codec != aac")
            self.assertGreaterEqual(int(aus.get("sample_rate", 0)), 44100)
            self.assertIn(int(aus.get("channels", 0)), (1, 2))

    def test_t2_bva_06_loudness_and_true_peak(self) -> None:
        fdir = self.root / "episodes" / "EP01" / "05_final"
        targets = [
            fdir / "EP01_master_16x9_1080p.mp4",
            fdir / "shorts" / "EP01_short_01.mp4",
            fdir / "shorts" / "EP01_short_02.mp4",
            fdir / "shorts" / "EP01_short_03.mp4",
        ]
        for media_file in targets:
            loud = probe_loudness(media_file)
            lufs = loud["input_i"]
            tp = loud["input_tp"]
            self.assertGreaterEqual(
                lufs, -15.0, f"{media_file.name}: loudness {lufs:.2f} LUFS < -15.0"
            )
            self.assertLessEqual(
                lufs, -13.0, f"{media_file.name}: loudness {lufs:.2f} LUFS > -13.0"
            )
            self.assertLessEqual(
                tp, -1.0, f"{media_file.name}: True Peak {tp:.2f} dBTP > -1.0 dBTP"
            )

    def test_t2_bva_07_non_blank_frames_and_pngs(self) -> None:
        fdir = self.root / "episodes" / "EP01" / "05_final"
        master = fdir / "EP01_master_16x9_1080p.mp4"
        master_dur = probe_media(master)["duration"]

        # Master blackdetect (fast 1fps scan)
        m_blacks = detect_black_segments(master, min_duration=1.5, pix_th=0.05, subsample_fps=1)
        self.assertEqual(m_blacks, [], f"Master contains black segments >= 1.5s: {m_blacks}")

        # Sampled frames on Master (10%, 50%, 90%)
        for frac in (0.1, 0.5, 0.9):
            stats = sample_frame_luma_stats(master, timestamp_sec=master_dur * frac)
            self.assertGreaterEqual(stats["std_luma"], 5.0, f"Master frame at {frac:.0%} flat/blank: {stats}")
            self.assertGreaterEqual(stats["mean_luma"], 3.0, f"Master frame at {frac:.0%} black: {stats}")

        # Shorts blackdetect
        for i in (1, 2, 3):
            sp = fdir / "shorts" / f"EP01_short_0{i}.mp4"
            s_blacks = detect_black_segments(sp, min_duration=1.5, pix_th=0.05)
            self.assertEqual(s_blacks, [], f"{sp.name} contains black segments >= 1.5s: {s_blacks}")

        # Thumbnail, chunk QA PNGs, final QA PNGs
        pngs: list[Path] = []
        pngs.extend(sorted((self.root / "episodes" / "EP01" / "01_package").glob("*.png")))
        pngs.extend(sorted((self.root / "episodes" / "EP01" / "04_chunks" / "qa").glob("*.png")))
        pngs.extend(sorted((fdir / "final_qa_screenshots").glob("*.png")))
        self.assertTrue(pngs, "No PNG files found for non-blank visual QA")

        for png in pngs:
            stats = sample_frame_luma_stats(png)
            self.assertGreaterEqual(
                stats["std_luma"],
                5.0,
                f"Blank/flat PNG detected: {png.name} (std_luma={stats['std_luma']:.2f})",
            )
            self.assertGreaterEqual(
                stats["mean_luma"],
                3.0,
                f"Solid-black PNG detected: {png.name} (mean_luma={stats['mean_luma']:.2f})",
            )

    def test_t2_bva_08_chapter_spacing_rules(self) -> None:
        fdir = self.root / "episodes" / "EP01" / "05_final"
        cp = fdir / "chapters.txt"
        master_dur = probe_media(fdir / "EP01_master_16x9_1080p.mp4")["duration"]
        chapters, errors = parse_chapters(cp.read_text(encoding="utf-8"))
        self.assertEqual(errors, [], f"Chapter rule violations: {errors}")
        self.assertGreaterEqual(len(chapters), 3)
        self.assertEqual(chapters[0][0], 0.0)
        self.assertLess(
            chapters[-1][0],
            master_dur,
            f"Last chapter ({chapters[-1][0]}s) >= master duration ({master_dur:.2f}s)",
        )

    def test_t2_bva_09_safe_zones_and_typography(self) -> None:
        sg = load_json(self.root / "brand" / "style-guide.json")
        errors = validate_style_guide(sg)
        self.assertEqual(errors, [], f"Style guide boundary violations: {errors}")

    # --- 4.2 Negative & Invalid Input Rejection Tests ---
    def test_t2_neg_01_title_empty_input(self) -> None:
        script = _find_skill_script(self.root / "skills" / "youtube-agent-skill", "title.py")
        self.assertIsNotNone(script, "title.py not found")
        proc = subprocess.run(
            [sys.executable, str(script)],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        combined = proc.stdout + proc.stderr
        self.assertNotIn("Traceback (most recent call last)", combined)
        self.assertTrue(
            proc.returncode != 0 or any(w in combined.lower() for w in ("usage", "error", "empty", "required")),
            f"title.py with missing args neither failed nor printed usage/error: rc={proc.returncode}, out={combined!r}",
        )

    def test_t2_neg_02_hookscore_missing_file(self) -> None:
        script = _find_skill_script(self.root / "skills" / "youtube-agent-skill", "hookscore.py")
        self.assertIsNotNone(script, "hookscore.py not found")
        proc = subprocess.run(
            [sys.executable, str(script), "/tmp/nonexistent_hook_xyz_99999.txt"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        combined = proc.stdout + proc.stderr
        self.assertNotIn("Traceback (most recent call last)", combined)
        import re as _re
        scored = bool(_re.search(r"\bVERDICT\s+\d+", combined))
        self.assertTrue(
            proc.returncode != 0
            or (not scored and "hookscore.py" in combined.lower()),
            f"hookscore.py silently scored missing file: rc={proc.returncode}, out={combined!r}",
        )

    def test_t2_neg_03_chapters_malformed_input(self) -> None:
        script = _find_skill_script(self.root / "skills" / "youtube-agent-skill", "chapters.py")
        self.assertIsNotNone(script, "chapters.py not found")
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
            tf.write("00:15 Intro\n00:20 Part 2\n")
            bad_path = Path(tf.name)
        try:
            proc = subprocess.run(
                [sys.executable, str(script), str(bad_path)],
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            combined = (proc.stdout + proc.stderr).lower()
            self.assertTrue(
                proc.returncode != 0
                or any(k in combined for k in ("00:00", "0:00", "10", "invalid", "error", "warn", "fail", "chapter")),
                f"chapters.py did not flag malformed chapters: rc={proc.returncode}, out={combined!r}",
            )
        finally:
            bad_path.unlink(missing_ok=True)

    def test_t2_neg_04_deadair_missing_input(self) -> None:
        script = _find_skill_script(self.root / "skills" / "youtube-agent-skill", "deadair.py")
        self.assertIsNotNone(script, "deadair.py not found")
        proc = subprocess.run(
            [sys.executable, str(script), "/tmp/nonexistent_audio_xyz_99999.wav"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        self.assertNotEqual(proc.returncode, 0, "deadair.py must exit non-zero on missing input")

    def test_t2_neg_05_schema_rejects_invalid_scene_plan(self) -> None:
        schemas = list((self.root / "schemas").glob("*scene_plan*.json"))
        self.assertTrue(schemas, "Missing scene_plan JSON schema in schemas/")
        schema = load_json(schemas[0])
        bad_instance = {"episode_id": "EP01", "fps": "invalid_string"}
        errs = validate_against_schema(bad_instance, schema)
        self.assertTrue(errs, "scene_plan schema failed to reject invalid instance missing scenes & bad fps")

    def test_t2_neg_06_schema_rejects_invalid_style_and_timestamps(self) -> None:
        style_schemas = list((self.root / "schemas").glob("*style*.json"))
        ts_schemas = list((self.root / "schemas").glob("*timestamps*.json"))
        self.assertTrue(style_schemas, "Missing style-guide JSON schema")
        self.assertTrue(ts_schemas, "Missing timestamps JSON schema")

        bad_style = {"colors": {"accent_f1_red": "not-a-hex"}, "fps": "thirty"}
        bad_ts = {"episode_id": "EP01", "duration_sec": -5}
        self.assertTrue(
            validate_against_schema(bad_style, load_json(style_schemas[0])),
            "style-guide schema failed to reject invalid payload",
        )
        self.assertTrue(
            validate_against_schema(bad_ts, load_json(ts_schemas[0])),
            "timestamps schema failed to reject invalid payload",
        )


if __name__ == "__main__":
    unittest.main()
