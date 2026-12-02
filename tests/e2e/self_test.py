"""Self-test suite: verifies 100% PASS on valid synthetic factory & 100% CATCH on 15 mutations."""

from __future__ import annotations

import io
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

_E2E_DIR = Path(__file__).resolve().parent
if str(_E2E_DIR) not in sys.path:
    sys.path.insert(0, str(_E2E_DIR))

from config import E2EConfig, set_config
from fixtures import MUTATIONS, build_valid_factory, clone_factory_fast
from media_probes import require_ffmpeg_tools
import test_tier1_features
import test_tier2_boundaries
import test_tier3_combinations
import test_tier4_production


TIER_CLASSES = [
    test_tier1_features.TestTier1Features,
    test_tier2_boundaries.TestTier2Boundaries,
    test_tier3_combinations.TestTier3Combinations,
    test_tier4_production.TestTier4Production,
]

METHOD_TO_CLASS = {
    name: cls
    for cls in TIER_CLASSES
    for name in dir(cls)
    if name.startswith("test_")
}


def _run_suite(suite: unittest.TestSuite, verbose: bool = False) -> unittest.TestResult:
    stream = sys.stdout if verbose else io.StringIO()
    runner = unittest.TextTestRunner(stream=stream, verbosity=2 if verbose else 0)
    return runner.run(suite)


def run_self_test(verbose: bool = False) -> tuple[bool, dict]:
    """Execute full pass-on-valid + 15-mutation catch verification in /tmp."""
    t0 = time.monotonic()
    require_ffmpeg_tools()

    tmp_base = Path(tempfile.mkdtemp(prefix="f1_e2e_selftest_"))
    report: dict = {
        "valid_pass": False,
        "valid_tests_run": 0,
        "valid_failures": [],
        "valid_errors": [],
        "mutations_total": len(MUTATIONS),
        "mutations_caught": 0,
        "mutations": [],
    }
    try:
        valid_root = tmp_base / "valid_factory"
        if verbose:
            print(f"[self-test] Building synthetic valid factory in {valid_root} ...")
        valid_drive = build_valid_factory(valid_root)
        build_sec = time.monotonic() - t0
        if verbose:
            print(f"[self-test] Synthetic valid factory built in {build_sec:.2f}s")

        # Phase 1: Full Tier 1-4 suite against valid synthetic factory -> MUST PASS 100%
        set_config(E2EConfig(root=valid_root, skip_drive=False, mock_drive_json=valid_drive))
        loader = unittest.TestLoader()
        full_suite = unittest.TestSuite(loader.loadTestsFromTestCase(c) for c in TIER_CLASSES)
        valid_res = _run_suite(full_suite, verbose=verbose)
        report["valid_tests_run"] = valid_res.testsRun
        report["valid_failures"] = [str(t) for t, _ in valid_res.failures]
        report["valid_errors"] = [str(t) for t, _ in valid_res.errors]
        report["valid_pass"] = valid_res.wasSuccessful() and valid_res.testsRun > 0

        if not report["valid_pass"]:
            if not verbose:
                for t, tb in valid_res.failures + valid_res.errors:
                    print(f"[self-test] VALID FAILURE in {t}:\n{tb}", file=sys.stderr)
            return False, report

        # Phase 2: Run all 15 targeted mutations in isolated /tmp clones -> EVERY expected test MUST FAIL
        all_caught = True
        for mut_id, desc, mut_fn, expected_methods in MUTATIONS:
            mut_root = tmp_base / f"mut_{mut_id.lower()}"
            mut_drive = clone_factory_fast(valid_root, valid_drive, mut_root)
            mut_fn(mut_root, mut_drive)

            set_config(E2EConfig(root=mut_root, skip_drive=False, mock_drive_json=mut_drive))
            mut_suite = unittest.TestSuite()
            for method_name in expected_methods:
                cls = METHOD_TO_CLASS[method_name]
                mut_suite.addTest(cls(method_name))

            mut_res = _run_suite(mut_suite, verbose=False)
            failed_names = {t._testMethodName for t, _ in mut_res.failures + mut_res.errors}
            missed = [m for m in expected_methods if m not in failed_names]
            caught = len(missed) == 0
            if caught:
                report["mutations_caught"] += 1
            else:
                all_caught = False

            entry = {
                "id": mut_id,
                "description": desc,
                "expected_failures": expected_methods,
                "actual_failures": sorted(failed_names),
                "caught": caught,
                "missed": missed,
            }
            report["mutations"].append(entry)
            status = "CAUGHT" if caught else "MISSED"
            if verbose or not caught:
                print(
                    f"[self-test] {mut_id} ({status}): {desc} -> "
                    f"failed={sorted(failed_names)}" + (f" MISSED={missed}" if missed else ""),
                    flush=True,
                )

            shutil.rmtree(mut_root, ignore_errors=True)
            mut_drive.unlink(missing_ok=True)

        elapsed = time.monotonic() - t0
        report["elapsed_sec"] = round(elapsed, 2)
        if verbose:
            print(
                f"[self-test] Completed in {elapsed:.2f}s | "
                f"Valid: {report['valid_tests_run']}/{report['valid_tests_run']} PASS | "
                f"Mutations: {report['mutations_caught']}/{report['mutations_total']} CAUGHT",
                flush=True,
            )
        return report["valid_pass"] and all_caught, report
    finally:
        shutil.rmtree(tmp_base, ignore_errors=True)


if __name__ == "__main__":
    ok, _ = run_self_test(verbose=True)
    sys.exit(0 if ok else 1)
