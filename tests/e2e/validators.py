"""Pure-stdlib schema, contract, SRT, chapters, and FOM-free compliance validators."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


REQUIRED_BRAND_COLORS = {
    "background_carbon": "#0B0D10",
    "accent_f1_red": "#E10600",
    "text_primary_white": "#F4F5F7",
    "highlight_financial_gold": "#D4AF37",
}

ALLOWED_ENGINES = {"hyperframes", "remotion", "ffmpeg_kenburns"}
ALLOWED_TEMPLATES = {
    "mapa",
    "card_financeiro",
    "timeline",
    "foto_paralaxe",
    "manchete",
    "capitulo",
    "TelemetriaFastF1",
    "ChartRace",
    "LowerThird",
    "Shorts9x16",
    "kenburns",
}

ALLOWED_LICENSE_TOKENS = (
    "cc-by",
    "cc by",
    "cc-by-sa",
    "cc0",
    "public domain",
    "pd",
    "wikimedia",
    "programmatic",
    "synthetic",
    "royalty-free",
    "royalty free",
    "mit",
    "apache",
    "openf1",
    "jolpica",
    "generated",
    "original",
    "free",
)

BANNED_FOM_PATTERNS = (
    re.compile(r"\bfom_broadcast\b", re.IGNORECASE),
    re.compile(r"\bf1tv_rip\b", re.IGNORECASE),
    re.compile(r"\bsky_sports_clip\b", re.IGNORECASE),
    re.compile(r"\bofficial_broadcast_footage\b", re.IGNORECASE),
    re.compile(r"\bfom_clip\b", re.IGNORECASE),
    re.compile(r"\bworld_feed_rip\b", re.IGNORECASE),
    re.compile(r"\bfom_official_video\b", re.IGNORECASE),
)

_CHAPTER_LINE_RE = re.compile(r"^(?:(\d{1,2}):)?(\d{1,2}):(\d{2})\s+(.+)$")
_SRT_TIME_RE = re.compile(
    r"^(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})$"
)


def load_json(path: Path) -> Any:
    """Load UTF-8 JSON file."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate_json_schema_file(path: Path) -> list[str]:
    """Verify a JSON Schema file is valid JSON and defines an object schema."""
    errors: list[str] = []
    try:
        schema = load_json(path)
    except Exception as exc:
        return [f"{path.name}: invalid JSON ({exc})"]
    if not isinstance(schema, dict):
        return [f"{path.name}: root must be a JSON object"]
    if "$schema" not in schema and schema.get("type") != "object":
        errors.append(f"{path.name}: missing '$schema' or 'type': 'object'")
    if "properties" not in schema or not isinstance(schema["properties"], dict):
        errors.append(f"{path.name}: missing 'properties' dict")
    return errors


def _matches_json_type(val: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(val, dict)
    if expected == "array":
        return isinstance(val, list)
    if expected == "string":
        return isinstance(val, str)
    if expected == "integer":
        return isinstance(val, int) and not isinstance(val, bool)
    if expected == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if expected == "boolean":
        return isinstance(val, bool)
    if expected == "null":
        return val is None
    return True


def validate_against_schema(instance: Any, schema: dict, path: str = "$") -> list[str]:
    """Pure-stdlib subset JSON Schema validator (Draft 7 / 2020-12 core keywords)."""
    errors: list[str] = []
    if not isinstance(schema, dict):
        return errors

    expected_type = schema.get("type")
    if isinstance(expected_type, str):
        if not _matches_json_type(instance, expected_type):
            errors.append(
                f"{path}: expected type '{expected_type}', got {type(instance).__name__}"
            )
            return errors
    elif isinstance(expected_type, list):
        if not any(_matches_json_type(instance, t) for t in expected_type):
            errors.append(f"{path}: value does not match any type in {expected_type}")
            return errors

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")

    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} not in enum {schema['enum']}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: len({instance!r}) < minLength {schema['minLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            errors.append(f"{path}: {instance!r} does not match pattern {schema['pattern']!r}")

    if isinstance(instance, dict):
        for req in schema.get("required", []):
            if req not in instance:
                errors.append(f"{path}: missing required key '{req}'")
        props = schema.get("properties", {})
        if isinstance(props, dict):
            for key, subschema in props.items():
                if key in instance:
                    errors.extend(
                        validate_against_schema(instance[key], subschema, f"{path}.{key}")
                    )

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: array length {len(instance)} < minItems {schema['minItems']}")
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(f"{path}: array length {len(instance)} > maxItems {schema['maxItems']}")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for idx, item in enumerate(instance):
                errors.extend(validate_against_schema(item, item_schema, f"{path}[{idx}]"))

    return errors


def _deep_find_key(obj: Any, target_key: str) -> Any:
    if isinstance(obj, dict):
        if target_key in obj:
            return obj[target_key]
        for v in obj.values():
            found = _deep_find_key(v, target_key)
            if found is not None:
                return found
    return None


def validate_style_guide(data: dict) -> list[str]:
    """Validate brand/style-guide.json against PROJECT.md Contract 1."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["style-guide.json root must be an object"]

    # Check exact 4 hex colors (either under 'colors' or top-level)
    colors_block = data.get("colors", data)
    for token, expected_hex in REQUIRED_BRAND_COLORS.items():
        actual = colors_block.get(token) if isinstance(colors_block, dict) else None
        if actual is None:
            actual = _deep_find_key(data, token)
        if not isinstance(actual, str) or actual.strip().upper() != expected_hex.upper():
            errors.append(
                f"color '{token}' expected '{expected_hex}', got {actual!r}"
            )

    # Safe zones
    safe_zones = data.get("safe_zones", {})
    if not isinstance(safe_zones, dict):
        errors.append("missing 'safe_zones' object")
    else:
        m16 = safe_zones.get("master_16x9", {})
        if not isinstance(m16, dict):
            errors.append("missing 'safe_zones.master_16x9'")
        else:
            mx = m16.get("margin_x", m16.get("horizontal_margin", m16.get("left")))
            my = m16.get("margin_y", m16.get("vertical_margin", m16.get("top")))
            if mx != 96 or my != 54:
                errors.append(
                    f"master_16x9 safe zone expected 96x54 margins, got margin_x={mx}, margin_y={my}"
                )

        s9 = safe_zones.get("shorts_9x16", {})
        if not isinstance(s9, dict):
            errors.append("missing 'safe_zones.shorts_9x16'")
        else:
            for k, min_val in (("top", 220), ("bottom", 420), ("left", 80), ("right", 140)):
                v = s9.get(k)
                if not isinstance(v, (int, float)) or v < min_val:
                    errors.append(f"shorts_9x16.{k} expected >= {min_val}, got {v!r}")

    # Video defaults / typography
    fps = _deep_find_key(data, "fps")
    cmin = _deep_find_key(data, "chunk_min_sec")
    cmax = _deep_find_key(data, "chunk_max_sec")
    f1080 = _deep_find_key(data, "min_font_px_1080p")
    fshorts = _deep_find_key(data, "min_caption_px_shorts")

    if fps != 30:
        errors.append(f"fps expected 30, got {fps!r}")
    if cmin != 10:
        errors.append(f"chunk_min_sec expected 10, got {cmin!r}")
    if cmax != 20:
        errors.append(f"chunk_max_sec expected 20, got {cmax!r}")
    if not isinstance(f1080, (int, float)) or f1080 < 32:
        errors.append(f"min_font_px_1080p expected >= 32, got {f1080!r}")
    if not isinstance(fshorts, (int, float)) or fshorts < 54:
        errors.append(f"min_caption_px_shorts expected >= 54, got {fshorts!r}")

    return errors


def validate_scene_plan(data: dict, strict_chunk_bounds: bool = True) -> list[str]:
    """Validate episodes/EP01/02_script/scene_plan.json against Contract 2."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["scene_plan.json root must be an object"]

    if data.get("episode_id") != "EP01":
        errors.append(f"episode_id expected 'EP01', got {data.get('episode_id')!r}")
    if not data.get("title"):
        errors.append("missing non-empty 'title'")
    if data.get("language") != "pt-BR":
        errors.append(f"language expected 'pt-BR', got {data.get('language')!r}")
    dub = data.get("dub_ready_languages", [])
    if not isinstance(dub, list) or "en-US" not in dub:
        errors.append(f"dub_ready_languages must include 'en-US', got {dub!r}")
    if data.get("fps") != 30:
        errors.append(f"fps expected 30, got {data.get('fps')!r}")
    if data.get("resolution") != "1920x1080":
        errors.append(f"resolution expected '1920x1080', got {data.get('resolution')!r}")

    tdur = data.get("target_duration_sec")
    if not isinstance(tdur, (int, float)) or not (480.0 <= float(tdur) <= 660.0):
        errors.append(f"target_duration_sec must be in [480, 660], got {tdur!r}")

    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("scenes must be a non-empty list")
        return errors

    required_scene_keys = (
        "scene_id",
        "chunk_index",
        "chapter",
        "duration_sec",
        "engine",
        "template_id",
        "narration_text",
        "asset_refs",
    )
    for idx, sc in enumerate(scenes):
        if not isinstance(sc, dict):
            errors.append(f"scenes[{idx}] must be an object")
            continue
        for key in required_scene_keys:
            if key not in sc:
                errors.append(f"scenes[{idx}] missing '{key}'")
        dur = sc.get("duration_sec")
        if strict_chunk_bounds and (
            not isinstance(dur, (int, float)) or not (10.0 <= float(dur) <= 20.0)
        ):
            errors.append(
                f"scenes[{idx}] ({sc.get('scene_id')}) duration_sec={dur} not in [10.0, 20.0]"
            )
        if sc.get("engine") not in ALLOWED_ENGINES:
            errors.append(f"scenes[{idx}] invalid engine {sc.get('engine')!r}")
        if sc.get("template_id") not in ALLOWED_TEMPLATES:
            errors.append(f"scenes[{idx}] invalid template_id {sc.get('template_id')!r}")
        refs = sc.get("asset_refs", [])
        if not isinstance(refs, list):
            errors.append(f"scenes[{idx}].asset_refs must be a list")
        else:
            for r_i, ref in enumerate(refs):
                if not isinstance(ref, dict):
                    errors.append(f"scenes[{idx}].asset_refs[{r_i}] must be an object")
                    continue
                if not ref.get("license"):
                    errors.append(f"scenes[{idx}].asset_refs[{r_i}] missing 'license'")
                if ref.get("fom_free") is not True:
                    errors.append(f"scenes[{idx}].asset_refs[{r_i}] fom_free must be True")

    return errors


def validate_timestamps(data: dict) -> list[str]:
    """Validate episodes/EP01/03_audio/timestamps.json against Contract 3."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["timestamps.json root must be an object"]

    if data.get("episode_id") != "EP01":
        errors.append(f"episode_id expected 'EP01', got {data.get('episode_id')!r}")
    dur = data.get("duration_sec")
    if not isinstance(dur, (int, float)) or not (480.0 <= float(dur) <= 660.0):
        errors.append(f"duration_sec must be in [480, 660], got {dur!r}")

    words = data.get("words")
    if not isinstance(words, list) or not words:
        errors.append("words must be a non-empty list")
    else:
        for i, w in enumerate(words[:50]):
            if not isinstance(w, dict):
                errors.append(f"words[{i}] must be an object")
                continue
            for k in ("word", "start", "end", "scene_id"):
                if k not in w:
                    errors.append(f"words[{i}] missing '{k}'")
            if "start" in w and "end" in w and float(w["start"]) > float(w["end"]):
                errors.append(f"words[{i}] start > end ({w['start']} > {w['end']})")

    timings = data.get("scene_timings")
    if not isinstance(timings, list) or not timings:
        errors.append("scene_timings must be a non-empty list")
    else:
        for i, st in enumerate(timings):
            if not isinstance(st, dict):
                errors.append(f"scene_timings[{i}] must be an object")
                continue
            for k in ("scene_id", "chunk_index", "start_sec", "end_sec", "duration_sec"):
                if k not in st:
                    errors.append(f"scene_timings[{i}] missing '{k}'")
            if "start_sec" in st and "end_sec" in st:
                if float(st["start_sec"]) >= float(st["end_sec"]):
                    errors.append(f"scene_timings[{i}] start_sec >= end_sec")

    return errors


def validate_audio_manifest(data: dict) -> list[str]:
    """Validate episodes/EP01/03_audio/audio_manifest.json against Contract 3."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["audio_manifest.json root must be an object"]
    if not data.get("voice_clean"):
        errors.append("missing 'voice_clean'")
    bgm = data.get("bgm_stems")
    if not isinstance(bgm, list) or not bgm:
        errors.append("bgm_stems must be a non-empty list")
    sfx = data.get("sfx_events")
    if not isinstance(sfx, list) or not sfx:
        errors.append("sfx_events must be a non-empty list")
    if "deadair_stats" not in data or not isinstance(data["deadair_stats"], dict):
        errors.append("missing 'deadair_stats' object")
    if data.get("target_lufs") != -14.0:
        errors.append(f"target_lufs expected -14.0, got {data.get('target_lufs')!r}")
    if data.get("true_peak_dbtp") != -1.0:
        errors.append(f"true_peak_dbtp expected -1.0, got {data.get('true_peak_dbtp')!r}")
    return errors


def validate_asset_manifest(data: dict) -> list[str]:
    """Validate episodes/EP01/02_script/asset_manifest.json."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["asset_manifest.json root must be an object"]
    assets = data.get("assets")
    if not isinstance(assets, list) or not assets:
        return ["asset_manifest.json must have non-empty 'assets' list"]
    for i, item in enumerate(assets):
        if not isinstance(item, dict):
            errors.append(f"assets[{i}] must be an object")
            continue
        if not item.get("license"):
            errors.append(f"assets[{i}] missing non-empty 'license'")
        if item.get("fom_free") is not True:
            errors.append(f"assets[{i}] fom_free must be True (got {item.get('fom_free')!r})")
    return errors


def validate_seo_metadata(data: dict) -> list[str]:
    """Validate episodes/EP01/05_final/seo_metadata.json."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["seo_metadata.json root must be an object"]
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        errors.append("missing non-empty 'title'")
    if not isinstance(data.get("description"), str) or not data["description"].strip():
        errors.append("missing non-empty 'description'")
    tags = data.get("tags")
    if not isinstance(tags, list) or len(tags) < 5:
        errors.append(f"tags must be a list with >= 5 entries, got {type(tags).__name__}")
    return errors


def parse_chapters(text: str) -> tuple[list[tuple[float, str]], list[str]]:
    """Parse chapters.txt and validate YouTube chapter rules."""
    chapters: list[tuple[float, str]] = []
    errors: list[str] = []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        return [], ["chapters.txt is empty"]

    for idx, line in enumerate(lines, start=1):
        m = _CHAPTER_LINE_RE.match(line)
        if not m:
            errors.append(f"line {idx}: invalid chapter format: {line!r}")
            continue
        h_str, m_str, s_str, title = m.groups()
        hours = int(h_str) if h_str is not None else 0
        minutes = int(m_str)
        seconds = int(s_str)
        if seconds >= 60 or (h_str is not None and minutes >= 60):
            errors.append(f"line {idx}: invalid time component in {line!r}")
            continue
        total_sec = float(hours * 3600 + minutes * 60 + seconds)
        if not title.strip():
            errors.append(f"line {idx}: empty chapter title")
        chapters.append((total_sec, title.strip()))

    if len(chapters) < 3:
        errors.append(f"YouTube requires >= 3 chapters, found {len(chapters)}")
    if chapters and chapters[0][0] != 0.0:
        errors.append(f"First chapter must start at 00:00 (0.0s), got {chapters[0][0]}s")

    for i in range(1, len(chapters)):
        prev_t = chapters[i - 1][0]
        curr_t = chapters[i][0]
        if curr_t <= prev_t:
            errors.append(f"Chapter {i + 1} timestamp ({curr_t}s) not strictly > previous ({prev_t}s)")
        elif (curr_t - prev_t) < 10.0:
            errors.append(
                f"Chapter {i + 1} gap ({curr_t - prev_t:.1f}s) is < 10.0s minimum"
            )

    return chapters, errors


def parse_srt(text: str) -> tuple[list[dict], list[str]]:
    """Parse SRT subtitle file and validate indices, format, and monotonicity."""
    errors: list[str] = []
    cues: list[dict] = []
    normalized = text.replace("\r\n", "\n").strip()
    if not normalized:
        return [], ["SRT file is empty"]

    blocks = re.split(r"\n{2,}", normalized)
    prev_start = -1.0
    for expected_idx, block in enumerate(blocks, start=1):
        lines = [ln for ln in block.split("\n") if ln.strip() != ""]
        if len(lines) < 3:
            errors.append(f"Block {expected_idx}: fewer than 3 lines ({lines!r})")
            continue
        if not lines[0].strip().isdigit() or int(lines[0].strip()) != expected_idx:
            errors.append(
                f"Block {expected_idx}: expected sequential index {expected_idx}, got {lines[0]!r}"
            )
        m = _SRT_TIME_RE.match(lines[1].strip())
        if not m:
            errors.append(f"Block {expected_idx}: invalid SRT timecode {lines[1]!r}")
            continue
        sh, sm, ss, sms, eh, em, es, ems = (int(x) for x in m.groups())
        start_s = sh * 3600 + sm * 60 + ss + sms / 1000.0
        end_s = eh * 3600 + em * 60 + es + ems / 1000.0
        if start_s >= end_s:
            errors.append(
                f"Block {expected_idx}: start ({start_s:.3f}s) >= end ({end_s:.3f}s)"
            )
        if prev_start >= 0.0 and start_s < prev_start:
            errors.append(
                f"Block {expected_idx}: non-monotonic start ({start_s:.3f}s < {prev_start:.3f}s)"
            )
        prev_start = start_s
        cue_text = "\n".join(lines[2:]).strip()
        if not cue_text:
            errors.append(f"Block {expected_idx}: empty subtitle text")
        cues.append(
            {"index": expected_idx, "start": start_s, "end": end_s, "text": cue_text}
        )

    return cues, errors


def _license_is_allowed(lic: str) -> bool:
    low = lic.lower()
    return any(tok in low for tok in ALLOWED_LICENSE_TOKENS)


def scan_fom_compliance(
    asset_manifest: dict,
    scene_plan: dict,
    audio_manifest: dict,
    seo_metadata: dict,
) -> list[str]:
    """Audit manifests for 100% fom_free compliance, allowed licenses, and zero FOM clips."""
    errors: list[str] = []

    for i, item in enumerate(asset_manifest.get("assets", [])):
        if item.get("fom_free") is not True:
            errors.append(f"asset_manifest.assets[{i}] fom_free != True")
        lic = str(item.get("license", ""))
        if not lic or not _license_is_allowed(lic):
            errors.append(f"asset_manifest.assets[{i}] disallowed/empty license: {lic!r}")
        for field in ("source", "license", "url", "notes", "path", "id"):
            val = str(item.get(field, ""))
            for pat in BANNED_FOM_PATTERNS:
                if pat.search(val):
                    errors.append(
                        f"asset_manifest.assets[{i}].{field} matched banned FOM pattern: {val!r}"
                    )

    for s_i, scene in enumerate(scene_plan.get("scenes", [])):
        for r_i, ref in enumerate(scene.get("asset_refs", [])):
            if ref.get("fom_free") is not True:
                errors.append(f"scene_plan.scenes[{s_i}].asset_refs[{r_i}] fom_free != True")
            lic = str(ref.get("license", ""))
            if not lic or not _license_is_allowed(lic):
                errors.append(
                    f"scene_plan.scenes[{s_i}].asset_refs[{r_i}] disallowed license: {lic!r}"
                )

    for label, payload in (
        ("audio_manifest", audio_manifest),
        ("seo_metadata", seo_metadata),
    ):
        blob = json.dumps(payload, ensure_ascii=False)
        for pat in BANNED_FOM_PATTERNS:
            if pat.search(blob):
                errors.append(f"{label} matched banned FOM pattern {pat.pattern!r}")

    return errors
