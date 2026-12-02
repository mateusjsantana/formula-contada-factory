#!/usr/bin/env python3
"""Schema and semantic validator for f1-channel-factory JSON contracts.

Usage:
  python scripts/validate_schemas.py
  python scripts/validate_schemas.py --schema scene_plan episodes/EP01/02_script/scene_plan.json
  python scripts/validate_schemas.py --all [--json]

Exit codes:
  0: All validated files passed schema and semantic checks.
  1: One or more schema or semantic validation errors occurred.
  2: Invalid CLI usage, missing file, or unreadable JSON.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

FACTORY_ROOT = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = FACTORY_ROOT / "schemas"

KNOWN_EPISODE_CONTRACTS: dict[str, str] = {
    "scene_plan.json": "scene_plan",
    "timestamps.json": "timestamps",
    "audio_manifest.json": "audio_manifest",
    "seo_metadata.json": "seo_metadata",
    "asset_manifest.json": "asset_manifest",
}

ENGINE_TEMPLATE_MAP: dict[str, set[str]] = {
    "hyperframes": {
        "mapa",
        "card_financeiro",
        "timeline",
        "foto_paralaxe",
        "manchete",
        "capitulo",
    },
    "remotion": {
        "TelemetriaFastF1",
        "ChartRace",
        "LowerThird",
        "Shorts9x16",
    },
    "ffmpeg_kenburns": {
        "kenburns",
    },
}

DURATION_TOLERANCE_SEC = 0.05


def resolve_schema_path(schema_name: str) -> Path:
    """Resolve a schema name (with or without .schema.json) to its Path."""
    clean = schema_name.strip()
    if clean.endswith(".schema.json"):
        candidate = SCHEMAS_DIR / clean
    elif clean.endswith(".json"):
        candidate = SCHEMAS_DIR / clean
    else:
        candidate = SCHEMAS_DIR / f"{clean}.schema.json"
    return candidate


def format_json_path(error_path: Any) -> str:
    """Format a jsonschema error path as a '$' JSONPath expression."""
    parts = ["$"]
    for elem in error_path:
        if isinstance(elem, int):
            parts.append(f"[{elem}]")
        else:
            parts.append(f".{elem}")
    return "".join(parts)


def run_semantic_checks(schema_key: str, data: dict[str, Any]) -> list[str]:
    """Run cross-field semantic checks beyond structural JSON Schema validation."""
    errors: list[str] = []

    if schema_key == "scene_plan":
        scenes = data.get("scenes", [])
        seen_scene_ids: set[str] = set()
        for idx, scene in enumerate(scenes):
            scene_id = scene.get("scene_id")
            if scene_id is not None:
                if scene_id in seen_scene_ids:
                    errors.append(
                        f"$.scenes[{idx}].scene_id: duplicate scene_id '{scene_id}'"
                    )
                else:
                    seen_scene_ids.add(scene_id)

            expected_chunk = idx + 1
            actual_chunk = scene.get("chunk_index")
            if actual_chunk != expected_chunk:
                errors.append(
                    f"$.scenes[{idx}].chunk_index: expected sequential {expected_chunk}, got {actual_chunk}"
                )

            start = scene.get("target_start_sec", 0)
            end = scene.get("target_end_sec", 0)
            duration = scene.get("duration_sec", 0)
            if end <= start:
                errors.append(
                    f"$.scenes[{idx}]: target_end_sec ({end}) must be strictly greater than target_start_sec ({start})"
                )
            elif abs((end - start) - duration) > DURATION_TOLERANCE_SEC:
                errors.append(
                    f"$.scenes[{idx}].duration_sec: duration_sec ({duration}) does not match "
                    f"target_end_sec - target_start_sec ({end - start:.3f}, tolerance {DURATION_TOLERANCE_SEC}s)"
                )

            engine = scene.get("engine")
            template_id = scene.get("template_id")
            allowed_templates = ENGINE_TEMPLATE_MAP.get(engine)
            if allowed_templates is not None and template_id not in allowed_templates:
                errors.append(
                    f"$.scenes[{idx}].template_id: template '{template_id}' is not valid for "
                    f"engine '{engine}' (allowed: {sorted(allowed_templates)})"
                )

    elif schema_key == "timestamps":
        for idx, word in enumerate(data.get("words", [])):
            if word["end"] < word["start"]:
                errors.append(
                    f"$.words[{idx}]: end ({word['end']}) must be >= start ({word['start']})"
                )
        seen_timing_ids: set[str] = set()
        for idx, st in enumerate(data.get("scene_timings", [])):
            scene_id = st.get("scene_id")
            if scene_id is not None:
                if scene_id in seen_timing_ids:
                    errors.append(
                        f"$.scene_timings[{idx}].scene_id: duplicate scene_id '{scene_id}'"
                    )
                else:
                    seen_timing_ids.add(scene_id)

            expected_chunk = idx + 1
            actual_chunk = st.get("chunk_index")
            if actual_chunk != expected_chunk:
                errors.append(
                    f"$.scene_timings[{idx}].chunk_index: expected sequential {expected_chunk}, got {actual_chunk}"
                )

            start_sec = st["start_sec"]
            end_sec = st["end_sec"]
            duration_sec = st["duration_sec"]
            if end_sec <= start_sec:
                errors.append(
                    f"$.scene_timings[{idx}]: end_sec ({end_sec}) must be > start_sec ({start_sec})"
                )
            elif abs((end_sec - start_sec) - duration_sec) > DURATION_TOLERANCE_SEC:
                errors.append(
                    f"$.scene_timings[{idx}].duration_sec: duration_sec ({duration_sec}) does not match "
                    f"end_sec - start_sec ({end_sec - start_sec:.3f}, tolerance {DURATION_TOLERANCE_SEC}s)"
                )

    elif schema_key == "audio_manifest":
        for idx, stem in enumerate(data.get("bgm_stems", [])):
            if "start_sec" in stem and "end_sec" in stem:
                if stem["end_sec"] <= stem["start_sec"]:
                    errors.append(
                        f"$.bgm_stems[{idx}]: end_sec ({stem['end_sec']}) must be strictly greater than start_sec ({stem['start_sec']})"
                    )

    elif schema_key == "seo_metadata":
        chapters = data.get("chapters", [])
        if chapters:
            first = chapters[0]
            if first.get("timestamp") != "00:00" or first.get("start_sec") != 0:
                errors.append(
                    "$.chapters[0]: first YouTube chapter must start at timestamp '00:00' and start_sec 0"
                )
            prev_start = first.get("start_sec", 0)
            for idx in range(1, len(chapters)):
                curr_start = chapters[idx].get("start_sec", 0)
                if curr_start <= prev_start:
                    errors.append(
                        f"$.chapters[{idx}].start_sec: must be strictly greater than previous chapter ({prev_start})"
                    )
                elif curr_start - prev_start < 10:
                    errors.append(
                        f"$.chapters[{idx}].start_sec: chapter spacing ({curr_start - prev_start}s) must be >= 10s"
                    )
                prev_start = curr_start

    return errors


def validate_file(target_path: Path, schema_name: str) -> tuple[bool, list[str]]:
    """Validate a single JSON file against its Draft 2020-12 schema and semantic rules."""
    schema_path = resolve_schema_path(schema_name)
    if not schema_path.is_file():
        raise FileNotFoundError(f"Schema not found: {schema_path}")
    if not target_path.is_file():
        raise FileNotFoundError(f"Target file not found: {target_path}")

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    data = json.loads(target_path.read_text(encoding="utf-8"))

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    schema_errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))

    messages = [
        f"{format_json_path(err.absolute_path)}: {err.message}"
        for err in schema_errors
    ]

    if not messages and isinstance(data, dict):
        schema_key = schema_path.name.removesuffix(".schema.json")
        messages.extend(run_semantic_checks(schema_key, data))

    return (len(messages) == 0, messages)


def collect_all_targets() -> list[tuple[Path, str]]:
    """Collect brand/style-guide.json and any existing episode contract JSONs."""
    targets: list[tuple[Path, str]] = [
        (FACTORY_ROOT / "brand" / "style-guide.json", "style-guide")
    ]
    episodes_dir = FACTORY_ROOT / "episodes"
    if episodes_dir.is_dir():
        for json_path in sorted(episodes_dir.rglob("*.json")):
            schema_key = KNOWN_EPISODE_CONTRACTS.get(json_path.name)
            if schema_key:
                targets.append((json_path, schema_key))
    return targets


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate f1-channel-factory JSON files against Draft 2020-12 schemas."
    )
    parser.add_argument(
        "--schema",
        metavar="NAME",
        help="Schema name (e.g., style-guide, scene_plan, timestamps, audio_manifest, seo_metadata, asset_manifest).",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Validate brand/style-guide.json and all discovered episode contract JSON files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Emit machine-readable JSON validation summary.",
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="Path to JSON file to validate when using --schema.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)

    if args.all and (args.schema or args.file):
        print("Error: --all cannot be combined with --schema or positional file.", file=sys.stderr)
        return 2
    if args.schema and not args.file:
        print("Error: --schema requires a target JSON file path.", file=sys.stderr)
        return 2
    if args.file and not args.schema:
        print("Error: positional file requires --schema <name>.", file=sys.stderr)
        return 2

    if args.all:
        targets = collect_all_targets()
    elif args.schema and args.file:
        targets = [(Path(args.file), args.schema)]
    else:
        targets = [(FACTORY_ROOT / "brand" / "style-guide.json", "style-guide")]

    results: list[dict[str, Any]] = []
    any_failed = False

    for target_path, schema_name in targets:
        try:
            ok, errors = validate_file(target_path, schema_name)
        except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError, OSError) as exc:
            if args.json_output:
                print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
            else:
                print(f"[ERROR] {target_path}: {exc}", file=sys.stderr)
            return 2

        try:
            display_path = str(target_path.resolve().relative_to(FACTORY_ROOT))
        except ValueError:
            display_path = str(target_path)

        results.append(
            {
                "file": display_path,
                "schema": resolve_schema_path(schema_name).name,
                "ok": ok,
                "errors": errors,
            }
        )
        if not ok:
            any_failed = True

    if args.json_output:
        print(
            json.dumps(
                {
                    "ok": not any_failed,
                    "validated_count": len(results),
                    "results": results,
                },
                indent=2,
            )
        )
    else:
        for res in results:
            if res["ok"]:
                print(f"[PASS] {res['file']} ({res['schema']})")
            else:
                for err in res["errors"]:
                    print(f"[FAIL] {res['file']}: {err}")

    return 1 if any_failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
