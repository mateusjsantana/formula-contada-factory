"""Tier 3 — Cross-Feature Combinations (Pairwise Combinatorial) E2E Tests."""

from __future__ import annotations

import csv
import re
import sys
import unittest
from pathlib import Path

_E2E_DIR = Path(__file__).resolve().parent
if str(_E2E_DIR) not in sys.path:
    sys.path.insert(0, str(_E2E_DIR))

from config import get_config
from media_probes import probe_media
from validators import (
    BANNED_FOM_PATTERNS,
    REQUIRED_BRAND_COLORS,
    load_json,
    parse_chapters,
    parse_srt,
)


def _resolve_path(base_dir: Path, root: Path, raw: str) -> Path:
    p = Path(raw)
    if p.is_absolute():
        return p
    if (base_dir / p).exists():
        return base_dir / p
    return root / p


def _parse_timestamp_to_sec(raw: str) -> float | None:
    s = raw.strip()
    m = re.match(r"^(?:(\d+):)?(\d{1,2}):(\d{2})(?:\.(\d+))?$", s)
    if m:
        h = int(m.group(1) or 0)
        mn = int(m.group(2))
        sec = int(m.group(3))
        frac = float(f"0.{m.group(4)}") if m.group(4) else 0.0
        return h * 3600 + mn * 60 + sec + frac
    try:
        return float(s)
    except ValueError:
        return None


class TestTier3Combinations(unittest.TestCase):
    """Tier 3: Structural and temporal invariants across milestone artifact pairs."""

    @property
    def root(self) -> Path:
        return get_config().root

    def test_t3_comb_01_scene_plan_vs_timestamps(self) -> None:
        sp = load_json(self.root / "episodes" / "EP01" / "02_script" / "scene_plan.json")
        ts = load_json(self.root / "episodes" / "EP01" / "03_audio" / "timestamps.json")
        scenes = sp["scenes"]
        timings = ts["scene_timings"]

        self.assertEqual(
            len(scenes),
            len(timings),
            f"Scene count mismatch: scene_plan={len(scenes)} vs timestamps={len(timings)}",
        )

        valid_scene_ids = set()
        prev_end = 0.0
        for idx, (sc, st) in enumerate(zip(scenes, timings)):
            self.assertEqual(
                sc["scene_id"],
                st["scene_id"],
                f"Index {idx} scene_id mismatch: {sc['scene_id']} != {st['scene_id']}",
            )
            self.assertEqual(
                int(sc["chunk_index"]),
                int(st["chunk_index"]),
                f"Index {idx} chunk_index mismatch: {sc['chunk_index']} != {st['chunk_index']}",
            )
            valid_scene_ids.add(sc["scene_id"])
            start_s = float(st["start_sec"])
            end_s = float(st["end_sec"])
            self.assertLess(start_s, end_s, f"scene_timings[{idx}] start_sec >= end_sec")
            if idx > 0:
                self.assertLessEqual(
                    prev_end,
                    start_s + 0.05,
                    f"scene_timings[{idx}] overlaps previous ({prev_end} > {start_s})",
                )
            prev_end = end_s

        self.assertLessEqual(
            abs(float(timings[-1]["end_sec"]) - float(ts["duration_sec"])),
            0.5,
            "Last scene_timing end_sec does not match timestamps.duration_sec within 0.5s",
        )

        for i, w in enumerate(ts.get("words", [])):
            self.assertIn(
                w["scene_id"],
                valid_scene_ids,
                f"words[{i}] references unknown scene_id {w['scene_id']!r}",
            )
            self.assertLessEqual(
                float(w["start"]),
                float(w["end"]),
                f"words[{i}] start > end",
            )

    def test_t3_comb_02_timestamps_vs_rendered_chunks(self) -> None:
        ts = load_json(self.root / "episodes" / "EP01" / "03_audio" / "timestamps.json")
        timings = ts["scene_timings"]
        cdir = self.root / "episodes" / "EP01" / "04_chunks"
        chunks = sorted(cdir.glob("chunk_*.mp4"))

        self.assertEqual(
            len(chunks),
            len(timings),
            f"Chunk MP4 count ({len(chunks)}) != scene_timings count ({len(timings)})",
        )

        for st in timings:
            idx = int(st["chunk_index"])
            sid = str(st["scene_id"])
            expected = cdir / f"chunk_{idx:02d}_{sid}.mp4"
            if not expected.is_file():
                # Fallback to prefix match chunk_<NN>_*.mp4
                matches = list(cdir.glob(f"chunk_{idx:02d}_*.mp4"))
                self.assertTrue(matches, f"Missing rendered chunk for index {idx:02d} ({sid})")
                expected = matches[0]
            mp4_dur = probe_media(expected)["duration"]
            target_dur = float(st["duration_sec"])
            self.assertLessEqual(
                abs(mp4_dur - target_dur),
                0.5,
                f"{expected.name} duration {mp4_dur:.2f}s differs from scene_timing {target_dur:.2f}s by >0.5s",
            )

    def test_t3_comb_03_scene_plan_vs_direction_table(self) -> None:
        sp = load_json(self.root / "episodes" / "EP01" / "02_script" / "scene_plan.json")
        fdir = self.root / "episodes" / "EP01" / "05_final"
        csv_p = fdir / "direction_table.csv"
        md_p = fdir / "direction_table.md"

        with csv_p.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            rows = list(reader)
            headers = reader.fieldnames or []

        self.assertGreaterEqual(
            len(rows),
            len(sp["scenes"]),
            f"direction_table.csv rows ({len(rows)}) < scene_plan scenes ({len(sp['scenes'])})",
        )

        csv_blob = csv_p.read_text(encoding="utf-8").lower()
        md_blob = md_p.read_text(encoding="utf-8").lower()
        self.assertIn("|", md_blob, "direction_table.md must contain a Markdown table")

        for sc in sp["scenes"]:
            sid = str(sc["scene_id"]).lower()
            kw = str(sc.get("cut_keyword", "")).lower()
            self.assertTrue(
                sid in csv_blob or (kw and kw in csv_blob),
                f"Scene {sc['scene_id']} (keyword={kw!r}) missing from direction_table.csv",
            )

        # Check timestamp monotonicity if a time column exists
        time_col = next((h for h in headers if "time" in h.lower() or "start" in h.lower()), None)
        if time_col:
            prev_t = -1.0
            for idx, row in enumerate(rows):
                t = _parse_timestamp_to_sec(str(row.get(time_col, "")))
                if t is not None:
                    self.assertGreaterEqual(
                        t,
                        prev_t - 0.01,
                        f"direction_table.csv row {idx} timestamp {t}s < previous {prev_t}s",
                    )
                    prev_t = t

    def test_t3_comb_04_timestamps_vs_srt(self) -> None:
        fdir = self.root / "episodes" / "EP01" / "05_final"
        master_dur = probe_media(fdir / "EP01_master_16x9_1080p.mp4")["duration"]
        srt_text = (fdir / "ep01_ptbr.srt").read_text(encoding="utf-8")
        cues, errors = parse_srt(srt_text)
        self.assertEqual(errors, [], f"SRT syntax/monotonicity errors: {errors}")
        self.assertTrue(cues, "SRT contains zero cues")

        last_end = cues[-1]["end"]
        self.assertGreaterEqual(
            last_end,
            master_dur - 15.0,
            f"SRT ends too early ({last_end:.2f}s vs master {master_dur:.2f}s)",
        )
        self.assertLessEqual(
            last_end,
            master_dur + 0.5,
            f"SRT overflows master duration ({last_end:.2f}s > {master_dur:.2f}s + 0.5s)",
        )

    def test_t3_comb_05_chunks_and_voice_vs_master_duration(self) -> None:
        cdir = self.root / "episodes" / "EP01" / "04_chunks"
        voice = self.root / "episodes" / "EP01" / "03_audio" / "ep01_voice_clean.wav"
        master = self.root / "episodes" / "EP01" / "05_final" / "EP01_master_16x9_1080p.mp4"

        chunks = sorted(cdir.glob("chunk_*.mp4"))
        self.assertTrue(chunks, "No chunk MP4s found")
        sum_chunks = sum(probe_media(ch)["duration"] for ch in chunks)
        voice_dur = probe_media(voice)["duration"]
        master_dur = probe_media(master)["duration"]

        self.assertLessEqual(
            abs(sum_chunks - master_dur),
            2.0,
            f"|sum(chunks) {sum_chunks:.2f}s - master {master_dur:.2f}s| > 2.0s",
        )
        self.assertLessEqual(
            abs(voice_dur - master_dur),
            3.0,
            f"|voice_clean {voice_dur:.2f}s - master {master_dur:.2f}s| > 3.0s",
        )

    def test_t3_comb_06_asset_manifest_vs_scene_plan_and_disk(self) -> None:
        sdir = self.root / "episodes" / "EP01" / "02_script"
        am = load_json(sdir / "asset_manifest.json")
        sp = load_json(sdir / "scene_plan.json")

        for sc in sp["scenes"]:
            for ref in sc.get("asset_refs", []):
                self.assertIs(ref.get("fom_free"), True, f"{sc['scene_id']}: asset_ref fom_free != True")
                self.assertTrue(str(ref.get("license", "")).strip(), f"{sc['scene_id']}: empty license")

        for item in am.get("assets", []):
            self.assertIs(item.get("fom_free"), True, f"asset_manifest item fom_free != True: {item}")
            local_ref = item.get("local_path") or item.get("path")
            if local_ref:
                resolved = _resolve_path(sdir, self.root, str(local_ref))
                self.assertTrue(
                    resolved.is_file() and resolved.stat().st_size > 0,
                    f"Missing/empty local asset: {local_ref}",
                )
            for field in ("source", "license", "url", "notes"):
                val = str(item.get(field, ""))
                for pat in BANNED_FOM_PATTERNS:
                    self.assertIsNone(
                        pat.search(val),
                        f"Banned FOM string matched in asset_manifest.{field}: {val!r}",
                    )

    def test_t3_comb_07_style_guide_vs_templates(self) -> None:
        sg = load_json(self.root / "brand" / "style-guide.json")
        self.assertIsInstance(sg, dict)

        for label, tdir in (
            ("hyperframes", self.root / "templates" / "hyperframes"),
            ("remotion", self.root / "templates" / "remotion"),
        ):
            self.assertTrue(tdir.is_dir(), f"Missing {tdir}")
            combined = "\n".join(
                p.read_text(encoding="utf-8", errors="ignore")
                for p in tdir.rglob("*")
                if p.is_file()
                and "node_modules" not in p.parts
                and p.suffix.lower() in {".html", ".js", ".ts", ".tsx", ".jsx", ".css", ".json"}
            )
            loads_sg = "style-guide.json" in combined
            embeds_hex = all(
                hx.lower() in combined.lower() for hx in REQUIRED_BRAND_COLORS.values()
            )
            self.assertTrue(
                loads_sg or embeds_hex,
                f"{label} templates must either load style-guide.json or embed exact brand hex colors",
            )
            self.assertIn("30", combined, f"{label} templates must reference 30fps default")

    def test_t3_comb_08_audio_manifest_paths_and_chapters_alignment(self) -> None:
        audio_dir = self.root / "episodes" / "EP01" / "03_audio"
        fdir = self.root / "episodes" / "EP01" / "05_final"
        am = load_json(audio_dir / "audio_manifest.json")
        sp = load_json(self.root / "episodes" / "EP01" / "02_script" / "scene_plan.json")
        master_dur = probe_media(fdir / "EP01_master_16x9_1080p.mp4")["duration"]

        voice_p = _resolve_path(audio_dir, self.root, str(am["voice_clean"]))
        self.assertTrue(voice_p.is_file(), f"audio_manifest.voice_clean missing: {voice_p}")

        for stem in am.get("bgm_stems", []):
            raw_p = stem["path"] if isinstance(stem, dict) else str(stem)
            p = _resolve_path(audio_dir, self.root, str(raw_p))
            self.assertTrue(p.is_file(), f"BGM stem missing: {raw_p} -> {p}")

        for ev in am.get("sfx_events", []):
            if isinstance(ev, dict):
                raw_p = ev.get("path") or ev.get("file")
                if raw_p:
                    p = _resolve_path(audio_dir, self.root, str(raw_p))
                    self.assertTrue(p.is_file(), f"SFX event file missing: {raw_p} -> {p}")
                if "timestamp_sec" in ev:
                    ts_val = float(ev["timestamp_sec"])
                    self.assertGreaterEqual(ts_val, 0.0)
                    self.assertLessEqual(ts_val, master_dur + 0.5)

        chapters, errs = parse_chapters((fdir / "chapters.txt").read_text(encoding="utf-8"))
        self.assertEqual(errs, [], f"Invalid chapters.txt: {errs}")
        self.assertGreaterEqual(len(chapters), 3)
        scene_chapters = {str(s["chapter"]).strip() for s in sp["scenes"] if s.get("chapter")}
        self.assertGreaterEqual(len(scene_chapters), 1)


if __name__ == "__main__":
    unittest.main()
