#!/usr/bin/env python3
"""Unified CLI entrypoint for the opaque-box 4-tier E2E test suite.

Usage:
  python3 f1-channel-factory/tests/e2e/run_e2e.py --tier 1|2|3|4|all [--root <path>]
      [--skip-drive] [--mock-drive <json>] [--self-test] [--json-report <path>] [--verbose]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import unittest
from pathlib import Path

_E2E_DIR = Path(__file__).resolve().parent
if str(_E2E_DIR) not in sys.path:
    sys.path.insert(0, str(_E2E_DIR))

from config import DEFAULT_ROOT, E2EConfig, set_config
import self_test as self_test_mod
import test_tier1_features
import test_tier2_boundaries
import test_tier3_combinations
import test_tier4_production


TIER_MAP = {
    "1": [test_tier1_features.TestTier1Features],
    "2": [test_tier2_boundaries.TestTier2Boundaries],
    "3": [test_tier3_combinations.TestTier3Combinations],
    "4": [test_tier4_production.TestTier4Production],
    "all": [
        test_tier1_features.TestTier1Features,
        test_tier2_boundaries.TestTier2Boundaries,
        test_tier3_combinations.TestTier3Combinations,
        test_tier4_production.TestTier4Production,
    ],
}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Opaque-box 4-tier E2E test suite for f1-channel-factory."
    )
    p.add_argument(
        "--tier",
        choices=["1", "2", "3", "4", "all"],
        default="all",
        help="Test tier to execute (default: all).",
    )
    p.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_ROOT,
        help=f"Target f1-channel-factory root directory (default: {DEFAULT_ROOT}).",
    )
    p.add_argument(
        "--skip-drive",
        action="store_true",
        help="Skip live/mock Google Drive verification tests.",
    )
    p.add_argument(
        "--mock-drive",
        type=Path,
        default=None,
        help="Path to mock Drive JSON manifest (replaces live gdrive CLI).",
    )
    p.add_argument(
        "--self-test",
        action="store_true",
        help="Run pass-on-valid + 15-mutation catch self-test in isolated /tmp workspace.",
    )
    p.add_argument(
        "--json-report",
        type=Path,
        default=None,
        help="Write structured JSON test report to the given path.",
    )
    p.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Verbose test output.",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.self_test:
        try:
            ok, report = self_test_mod.run_self_test(verbose=args.verbose)
        except Exception as exc:
            print(f"[ERROR] --self-test aborted: {exc}", file=sys.stderr)
            return 1
        if args.json_report:
            args.json_report.parent.mkdir(parents=True, exist_ok=True)
            args.json_report.write_text(
                json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        return 0 if ok else 1

    cfg = E2EConfig(
        root=args.root.resolve(),
        skip_drive=args.skip_drive,
        mock_drive_json=args.mock_drive.resolve() if args.mock_drive else None,
    )
    set_config(cfg)

    t0 = time.monotonic()
    loader = unittest.TestLoader()
    suite = unittest.TestSuite(
        loader.loadTestsFromTestCase(cls) for cls in TIER_MAP[args.tier]
    )
    runner = unittest.TextTestRunner(verbosity=2 if args.verbose else 1)
    result = runner.run(suite)
    elapsed = round(time.monotonic() - t0, 2)

    summary = {
        "tier": args.tier,
        "root": str(cfg.root),
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skipped": len(result.skipped),
        "passed": result.wasSuccessful(),
        "elapsed_sec": elapsed,
        "failed_tests": [str(t) for t, _ in result.failures],
        "error_tests": [str(t) for t, _ in result.errors],
    }

    if args.json_report:
        args.json_report.parent.mkdir(parents=True, exist_ok=True)
        args.json_report.write_text(
            json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
