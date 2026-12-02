# `f1-channel-factory` Opaque-Box 4-Tier E2E Test Suite

Pure Python 3.12 stdlib + external CLI tools (`ffmpeg`, `ffprobe`, `/opt/antigravity/bin/gdrive`).
Zero third-party Python dependencies (`pytest`, `numpy`, `Pillow`, `jsonschema` are not required).

## Quick Usage

### 1. Run Full Suite Against Production Workspace
```bash
python3 f1-channel-factory/tests/e2e/run_e2e.py --tier all --verbose
```

### 2. Run a Specific Tier (`1`, `2`, `3`, `4`)
```bash
python3 f1-channel-factory/tests/e2e/run_e2e.py --tier 1 --verbose
python3 f1-channel-factory/tests/e2e/run_e2e.py --tier 2 --verbose
python3 f1-channel-factory/tests/e2e/run_e2e.py --tier 3 --verbose
python3 f1-channel-factory/tests/e2e/run_e2e.py --tier 4 --verbose
```

### 3. Run Against an Alternate Root / Offline Mode / JSON Report
```bash
python3 f1-channel-factory/tests/e2e/run_e2e.py \
  --tier all \
  --root /path/to/f1-channel-factory \
  --skip-drive \
  --json-report /tmp/e2e_report.json
```

### 4. Run Synthetic Self-Test (Pass-on-Valid + 15-Mutation Verification)
```bash
python3 f1-channel-factory/tests/e2e/run_e2e.py --self-test --verbose
```

### 5. Standard `unittest` Discovery Mode
```bash
E2E_ROOT=/home/antigravity/f1-channel-factory \
  python3 -m unittest discover -s f1-channel-factory/tests/e2e -p "test_tier*.py" -v
```
Supported environment variables: `E2E_ROOT`, `E2E_SKIP_DRIVE` (`1`/`true`), `E2E_MOCK_DRIVE_JSON`, `E2E_DRIVE_FOLDER`, `E2E_GDRIVE_BIN`.

## Tier Overview (64 Total Tests)

| Tier | Module | Count | Focus |
|---|---|---|---|
| **Tier 1** | `test_tier1_features.py` | 37 | Isolated happy-path feature coverage (Features 1–18 in `PROJECT.md`) |
| **Tier 2** | `test_tier2_boundaries.py` | 15 | Strict BVA (durations, 1080p/9:16 CFR, `-14±1 LUFS`, `<= -1.0 dBTP`, non-blank frames/PNGs, chapters, safe zones) + 6 negative CLI/schema rejection tests |
| **Tier 3** | `test_tier3_combinations.py` | 8 | Cross-milestone pairwise combinatorial invariants (`scene_plan ↔ timestamps ↔ chunks ↔ master ↔ SRT ↔ direction_table ↔ style-guide ↔ audio_manifest`) |
| **Tier 4** | `test_tier4_production.py` | 4 | Real-world YouTube delivery sign-off, Zero-FOM Content ID audit, acoustic sidechain ducking + visual QA audit, Google Drive `/YouTube_F1_Factory/` mirror audit |

## Exit Codes
- `0`: All selected tests passed (0 failures, 0 errors), or `--self-test` achieved 100% valid PASS + 15/15 mutation CATCH.
- `1`: One or more failures/errors, or missing required `ffmpeg`/`ffprobe` binaries.
