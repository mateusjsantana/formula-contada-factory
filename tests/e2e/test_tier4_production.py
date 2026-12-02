"""Tier 4 — Real-World Production Acceptance Scenarios E2E Tests."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_E2E_DIR = Path(__file__).resolve().parent
if str(_E2E_DIR) not in sys.path:
    sys.path.insert(0, str(_E2E_DIR))

from config import get_config
from media_probes import (
    parse_png_dimensions,
    probe_loudness,
    probe_media,
    sample_frame_luma_stats,
    verify_sidechain_ducking,
)
from validators import (
    load_json,
    parse_chapters,
    parse_srt,
    scan_fom_compliance,
    validate_seo_metadata,
)


class TestTier4Production(unittest.TestCase):
    """Tier 4: Holistic YouTube publish sign-off, Content ID, acoustic ducking & Drive audit."""

    @property
    def cfg(self):
        return get_config()

    @property
    def root(self) -> Path:
        return self.cfg.root

    def test_t4_prod_01_youtube_delivery_readiness_bundle(self) -> None:
        ep = self.root / "episodes" / "EP01"
        fdir = ep / "05_final"

        # 1. Master 16:9
        master = fdir / "EP01_master_16x9_1080p.mp4"
        self.assertTrue(master.is_file(), f"Missing Master: {master}")
        m_info = probe_media(master)
        m_vs = m_info["video_streams"][0]
        self.assertEqual((m_vs["width"], m_vs["height"]), (1920, 1080))
        self.assertTrue(480.0 <= m_info["duration"] <= 660.0, f"Master dur={m_info['duration']:.2f}s")
        m_loud = probe_loudness(master)
        self.assertTrue(-15.0 <= m_loud["input_i"] <= -13.0, f"Master LUFS={m_loud['input_i']}")
        self.assertLessEqual(m_loud["input_tp"], -1.0, f"Master TP={m_loud['input_tp']}")

        # 2. 3x Vertical Shorts 9:16
        for i in (1, 2, 3):
            sp = fdir / "shorts" / f"EP01_short_0{i}.mp4"
            self.assertTrue(sp.is_file(), f"Missing Short: {sp}")
            s_info = probe_media(sp)
            s_vs = s_info["video_streams"][0]
            self.assertEqual((s_vs["width"], s_vs["height"]), (1080, 1920))
            self.assertTrue(30.0 <= s_info["duration"] <= 50.0, f"{sp.name} dur={s_info['duration']:.2f}s")
            s_loud = probe_loudness(sp)
            self.assertTrue(-15.0 <= s_loud["input_i"] <= -13.0, f"{sp.name} LUFS={s_loud['input_i']}")
            self.assertLessEqual(s_loud["input_tp"], -1.0, f"{sp.name} TP={s_loud['input_tp']}")

        # 3. Thumbnail 1280x720
        thumbs = sorted((ep / "01_package").glob("*.png"))
        self.assertTrue(thumbs, "Missing 1280x720 thumbnail PNG")
        self.assertEqual(parse_png_dimensions(thumbs[0]), (1280, 720))

        # 4. Publish metadata bundle
        for req_file in (
            fdir / "chapters.txt",
            fdir / "ep01_ptbr.srt",
            fdir / "seo_metadata.json",
            fdir / "seo_metadata.md",
            fdir / "direction_table.md",
            fdir / "direction_table.csv",
            fdir / "delivery_summary.md",
        ):
            self.assertTrue(
                req_file.is_file() and req_file.stat().st_size > 0,
                f"Missing/empty publish artifact: {req_file.name}",
            )

        _, ch_errs = parse_chapters((fdir / "chapters.txt").read_text(encoding="utf-8"))
        self.assertEqual(ch_errs, [], f"Invalid chapters.txt: {ch_errs}")
        _, srt_errs = parse_srt((fdir / "ep01_ptbr.srt").read_text(encoding="utf-8"))
        self.assertEqual(srt_errs, [], f"Invalid ep01_ptbr.srt: {srt_errs}")
        self.assertEqual(validate_seo_metadata(load_json(fdir / "seo_metadata.json")), [])

        # 5. Final QA screenshots (>= 5 non-blank PNGs)
        qa_pngs = sorted((fdir / "final_qa_screenshots").glob("*.png"))
        self.assertGreaterEqual(len(qa_pngs), 5, "Expected >= 5 final QA screenshots")
        for p in qa_pngs:
            stats = sample_frame_luma_stats(p)
            self.assertGreaterEqual(stats["std_luma"], 5.0, f"Blank final QA PNG: {p.name}")

    def test_t4_prod_02_zero_fom_content_id_compliance(self) -> None:
        ep = self.root / "episodes" / "EP01"
        asset_manifest = load_json(ep / "02_script" / "asset_manifest.json")
        scene_plan = load_json(ep / "02_script" / "scene_plan.json")
        audio_manifest = load_json(ep / "03_audio" / "audio_manifest.json")
        seo_metadata = load_json(ep / "05_final" / "seo_metadata.json")

        errors = scan_fom_compliance(asset_manifest, scene_plan, audio_manifest, seo_metadata)
        self.assertEqual(errors, [], f"Zero-FOM Content ID audit failed: {errors}")

    def test_t4_prod_03_sidechain_ducking_and_visual_qa_audit(self) -> None:
        ep = self.root / "episodes" / "EP01"
        master = ep / "05_final" / "EP01_master_16x9_1080p.mp4"
        voice_clean = ep / "03_audio" / "ep01_voice_clean.wav"
        timestamps = load_json(ep / "03_audio" / "timestamps.json")
        audio_manifest = load_json(ep / "03_audio" / "audio_manifest.json")

        # (a) Audio manifest declares sidechain ducking + acoustic verification
        manifest_blob = str(audio_manifest).lower()
        self.assertTrue(
            "duck" in manifest_blob or "sidechain" in manifest_blob,
            "audio_manifest.json must declare sidechain ducking configuration",
        )
        duck = verify_sidechain_ducking(master, voice_clean, timestamps)
        self.assertTrue(
            duck["passed"],
            f"Acoustic sidechain ducking verification failed: {duck}",
        )

        # (b) Visual QA screenshots (chunk QA + final QA) & qa_report.json
        qa_report = load_json(ep / "04_chunks" / "qa" / "qa_report.json")
        failed_count = int(qa_report.get("critical_failures", qa_report.get("failed", 0)) or 0)
        self.assertEqual(failed_count, 0, f"qa_report.json reports unresolved failures: {qa_report}")

        all_qa_pngs = sorted((ep / "04_chunks" / "qa").glob("*.png")) + sorted(
            (ep / "05_final" / "final_qa_screenshots").glob("*.png")
        )
        self.assertTrue(all_qa_pngs, "No QA PNGs found")
        for png in all_qa_pngs:
            w, h = parse_png_dimensions(png)
            self.assertIn(
                (w, h),
                {(1920, 1080), (1080, 1920), (1280, 720)},
                f"Unexpected QA screenshot dimensions {w}x{h} in {png.name}",
            )
            stats = sample_frame_luma_stats(png)
            self.assertGreaterEqual(
                stats["std_luma"], 5.0, f"Blank/flat QA screenshot: {png.name} ({stats})"
            )

    def test_t4_prod_04_google_drive_mirror_audit(self) -> None:
        if self.cfg.skip_drive:
            self.skipTest("Drive audit skipped via --skip-drive / E2E_SKIP_DRIVE")

        backend = self.cfg.get_drive_backend()
        root_folder = backend.find_folder(self.cfg.drive_folder_name)
        self.assertIsNotNone(
            root_folder,
            f"Google Drive root folder '{self.cfg.drive_folder_name}' not found",
        )
        remote_items = backend.list_recursive(root_folder.id)
        remote_by_name = {
            item.name: item for item in remote_items.values() if not item.is_folder
        }

        local_expected: dict[str, Path] = {
            "style-guide.json": self.root / "brand" / "style-guide.json",
            "colab_render_offload.ipynb": self.root / "scripts" / "colab_render_offload.ipynb",
            "EP01_master_16x9_1080p.mp4": self.root
            / "episodes"
            / "EP01"
            / "05_final"
            / "EP01_master_16x9_1080p.mp4",
            "EP01_short_01.mp4": self.root
            / "episodes"
            / "EP01"
            / "05_final"
            / "shorts"
            / "EP01_short_01.mp4",
            "EP01_short_02.mp4": self.root
            / "episodes"
            / "EP01"
            / "05_final"
            / "shorts"
            / "EP01_short_02.mp4",
            "EP01_short_03.mp4": self.root
            / "episodes"
            / "EP01"
            / "05_final"
            / "shorts"
            / "EP01_short_03.mp4",
            "chapters.txt": self.root / "episodes" / "EP01" / "05_final" / "chapters.txt",
            "ep01_ptbr.srt": self.root / "episodes" / "EP01" / "05_final" / "ep01_ptbr.srt",
            "direction_table.csv": self.root
            / "episodes"
            / "EP01"
            / "05_final"
            / "direction_table.csv",
            "seo_metadata.json": self.root
            / "episodes"
            / "EP01"
            / "05_final"
            / "seo_metadata.json",
        }

        for filename, local_path in local_expected.items():
            self.assertIn(filename, remote_by_name, f"Missing '{filename}' in Drive mirror")
            remote = remote_by_name[filename]
            self.assertTrue(remote.id, f"Drive item '{filename}' has empty ID")
            self.assertGreater(remote.size_bytes, 0, f"Drive item '{filename}' has 0 bytes")
            if local_path.is_file():
                self.assertEqual(
                    remote.size_bytes,
                    local_path.stat().st_size,
                    f"Drive byte size mismatch for {filename}: "
                    f"remote={remote.size_bytes} vs local={local_path.stat().st_size}",
                )


if __name__ == "__main__":
    unittest.main()
