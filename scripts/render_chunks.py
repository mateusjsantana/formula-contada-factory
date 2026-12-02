#!/usr/bin/env python3
"""
Fórmula Contada — M5 Chunked Rendering & QA Screenshot Pipeline
Renders all scenes from scene_plan.json synced to exact post-trim durations from timestamps.json:
  - hyperframes -> templates/hyperframes/render_block.mjs (Canvas 2D)
  - remotion    -> templates/remotion (ChartRace, TelemetriaFastF1)
  - ffmpeg_kenburns -> FFmpeg smooth Ken Burns + editorial caption overlay
Also extracts a midpoint QA screenshot for every rendered chunk.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
FPS = 30
WIDTH = 1920
HEIGHT = 1080


def run_cmd(cmd: list[str], cwd: Path | None = None) -> None:
    res = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(
            f"Command failed ({res.returncode}): {' '.join(cmd)}\n"
            f"STDOUT:\n{res.stdout[-1500:]}\nSTDERR:\n{res.stderr[-1500:]}"
        )


def ffprobe_ok(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 10_000:
        return False
    res = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,nb_frames",
            "-of", "csv=p=0", str(path),
        ],
        capture_output=True,
        text=True,
    )
    return res.returncode == 0 and f"{WIDTH},{HEIGHT}" in res.stdout


def normalize_chunk(src_mp4: Path, dst_mp4: Path, duration_sec: float) -> None:
    """Ensure exact 1920x1080 30fps CFR yuv420p H.264 video-only chunk with exact duration."""
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-i", str(src_mp4),
        "-t", f"{duration_sec:.4f}",
        "-vf", f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=#0B0D10,fps={FPS},format=yuv420p",
        "-an",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-r", str(FPS), "-vsync", "cfr",
        "-movflags", "+faststart",
        str(dst_mp4),
    ])


def extract_qa_screenshot(mp4_path: Path, out_png: Path, duration_sec: float) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    mid = max(0.5, duration_sec * 0.52)
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-ss", f"{mid:.3f}",
        "-i", str(mp4_path),
        "-frames:v", "1",
        str(out_png),
    ])


import concurrent.futures
import re


def parse_amount_string(amount_str: str) -> tuple[str, float, str, int]:
    """Parse strings like '£76,027M', 'US$ 18M', 'R$ 600M+', '285 pts', '+1,440s'."""
    s = str(amount_str).strip()
    m = re.match(r"^([^0-9\-+]*?)([\-+]?\d+(?:[.,]\d+)?)(.*)$", s)
    if not m:
        return ("", 0.0, s, 0)
    prefix = m.group(1).strip()
    if prefix and not prefix.endswith(" ") and len(prefix) > 1 and not prefix.endswith("$") and prefix not in ("£", "€"):
        prefix += " "
    num_raw = m.group(2).replace(",", ".")
    val = float(num_raw)
    suffix = m.group(3).strip()
    decimals = len(num_raw.split(".")[1]) if "." in num_raw else 0
    decimals = min(decimals, 2)
    return (prefix, val, suffix, decimals)


def adapt_hyperframes_props(block: str, raw_props: dict[str, Any], scene: dict[str, Any]) -> dict[str, Any]:
    """Adapt scene_plan.json template_props to exact HyperFrames block schema keys."""
    p = dict(raw_props)
    if block == "capitulo":
        num_str = str(p.get("chapter_number", "01")).zfill(2)
        num_int = int(re.sub(r"\D", "", num_str) or "1")
        return {
            "chapter_number": num_str,
            "chapter_index": num_int,
            "total_chapters": 5,
            "chapter_label": f"CAPÍTULO {num_str}",
            "title": p.get("chapter_title") or p.get("title") or scene["visual_summary"],
            "subtitle": p.get("chapter_subtitle") or p.get("subtitle") or "",
            "kicker": "FÓRMULA CONTADA • INVESTIGAÇÃO F1",
            "right_tag": "DOSSIÊ FINANCEIRO",
            "source": "FÓRMULA CONTADA • EP01",
            "accent_color": p.get("accent_color", "#E10600"),
        }

    if block == "card_financeiro":
        amount = p.get("amount", "")
        prefix, val, suffix, decimals = parse_amount_string(amount)
        subtext = p.get("subtext") or p.get("secondary_conversion") or ""
        badge = p.get("badge") or p.get("delta_badge") or "DADO VERIFICADO"
        eyebrow = p.get("eyebrow") or p.get("kicker") or "AUDITORIA FINANCEIRA F1"
        headline = p.get("headline") or p.get("title") or scene["visual_summary"]
        items = p.get("items") or [
            {"label": headline[:48], "value": str(amount) or "—", "ratio": 0.92, "color": "gold"},
            {"label": subtext[:56] or "Impacto operacional na temporada", "value": badge[:22], "ratio": 0.68, "color": "red"},
            {"label": f"Capítulo: {scene['chapter'].replace('_', ' ').upper()}", "value": "F1 2024–2026", "ratio": 0.45, "color": "white"},
        ]
        return {
            "kicker": eyebrow,
            "right_tag": "FÓRMULA CONTADA",
            "title": headline,
            "target_value": val,
            "currency_prefix": prefix,
            "currency_suffix": suffix,
            "decimals": decimals,
            "secondary_conversion": subtext,
            "delta_badge": badge,
            "items": items,
            "source": eyebrow,
        }

    if block == "foto_paralaxe":
        img = p.get("photo_path") or p.get("image_path") or ""
        if img and not Path(img).is_absolute():
            img = str((ROOT / img).resolve())
        attr = ""
        if scene.get("asset_refs"):
            attr = scene["asset_refs"][0].get("attribution", "")[:58]
        raw_cap = p.get("subtitle") or p.get("caption") or ""
        if len(raw_cap) > 54:
            raw_cap = raw_cap[:51].rstrip() + "..."
        return {
            "kicker": "FÓRMULA CONTADA • ARQUIVO EDITORIAL",
            "right_tag": "100% FOM-FREE",
            "headline": p.get("title") or p.get("headline") or "",
            "caption": raw_cap,
            "accent_metric": p.get("callout_value") or p.get("accent_metric") or "",
            "photo_path": img,
            "image_path": img,
            "attribution": attr or "Wikimedia Commons (CC)",
            "zoom_from": 1.0,
            "zoom_to": 1.08,
            "pan_x": 28,
            "pan_y": -14,
        }

    if block == "manchete":
        hw = p.get("highlight_words")
        highlight_phrase = p.get("highlight_phrase") or (hw[0] if isinstance(hw, list) and hw else "")
        src = p.get("source") or p.get("publication") or "DOCUMENTO OFICIAL"
        narr = scene.get("narration_text", "").strip()
        first_sent = narr.split(".")[0].strip() + "." if narr else ""
        if len(first_sent) > 130:
            first_sent = first_sent[:127].rstrip() + "..."
        return {
            "kicker": "REGISTRO DOCUMENTAL • FÓRMULA CONTADA",
            "right_tag": "ARQUIVO F1",
            "publication": src[:44],
            "date_label": p.get("date_label") or "2024–2026",
            "doc_code": f"FC-EP01-{scene['chunk_index']:02d}",
            "headline": p.get("headline") or "",
            "highlight_phrase": highlight_phrase,
            "subtext": p.get("subtext") or first_sent,
            "stamp": "VERIFICADO",
            "source": src[:54],
        }

    if block == "mapa":
        points = p.get("points")
        mode = "circuit"
        if not points and p.get("locations"):
            mode = "locations"
            locs = p["locations"]
            coords = [(0.22, 0.38), (0.50, 0.56), (0.78, 0.34), (0.64, 0.70)]
            points = []
            for idx, loc in enumerate(locs[:4]):
                cx, cy = coords[idx % len(coords)]
                label = loc if isinstance(loc, str) else loc.get("name", str(loc))
                points.append({"x": cx, "y": cy, "label": label, "highlight": idx == 0})
        return {
            "kicker": "MAPA ESTRATÉGICO • FÓRMULA CONTADA",
            "right_tag": "DADOS REAIS",
            "title": p.get("title") or "MAPA DA TEMPORADA",
            "subtitle": p.get("subtitle") or "",
            "callout_metric": p.get("delta") or p.get("callout_metric") or "F1 2024",
            "mode": mode,
            "points": points or [],
            "source": "OpenF1 / Jolpica-F1 • Fórmula Contada",
        }

    if block == "timeline":
        raw_events = p.get("events", [])
        norm_events = []
        for ev in raw_events:
            if isinstance(ev, dict):
                lbl = ev.get("title") or ev.get("label") or ev.get("event") or ""
                det = ev.get("detail") or ev.get("description") or f"Marco registrado no dossiê Fórmula Contada ({ev.get('date', '')})."
                norm_events.append({
                    "date": str(ev.get("date", "")),
                    "title": str(lbl),
                    "detail": str(det),
                })
        return {
            "kicker": "LINHA DO TEMPO • FÓRMULA CONTADA",
            "right_tag": "CRONOLOGIA",
            "title": p.get("title") or "CRONOLOGIA",
            "events": norm_events,
            "source": "Fórmula Contada • Dossiê EP01",
        }

    return p


def render_hyperframes_scene(scene: dict[str, Any], dur: float, out_mp4: Path, quality: str) -> None:
    block = scene["template_id"]
    props = adapt_hyperframes_props(block, scene.get("template_props", {}), scene)

    with tempfile.TemporaryDirectory(prefix="fc_hf_") as td:
        props_file = Path(td) / "props.json"
        raw_out = Path(td) / "raw.mp4"
        props_file.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")

        cmd = [
            "node",
            str(ROOT / "templates" / "hyperframes" / "render_block.mjs"),
            "--block", block,
            "--props", str(props_file),
            "--duration", f"{dur:.3f}",
            "--fps", str(FPS),
            "--quality", quality,
            "--out", str(raw_out),
        ]
        run_cmd(cmd, cwd=ROOT / "templates" / "hyperframes")
        normalize_chunk(raw_out, out_mp4, dur)


def build_remotion_props(scene: dict[str, Any], dur: float) -> dict[str, Any]:
    tpl = scene["template_id"]
    raw_props = dict(scene.get("template_props", {}))
    tel_file = raw_props.get("telemetry_file", "episodes/EP01/02_script/telemetry_data.json")
    tel = json.loads((ROOT / tel_file).read_text(encoding="utf-8"))

    if tpl == "ChartRace":
        wcc = tel["jolpica_standings"]["season_2024"]["wcc_round_progression"]
        team_colors = {
            "red_bull": "#E10600",
            "mclaren": "#D4AF37",
            "ferrari": "#DC0000",
            "mercedes": "#00D2BE",
            "aston_martin": "#229971",
            "alpine": "#0093CC",
            "sauber": "#52E252",
            "haas": "#B6BABD",
            "rb": "#6692FF",
            "williams": "#64C4FF",
        }
        keyframes = []
        for entry in wcc:
            vals = []
            for tid, info in entry["standings"].items():
                vals.append({
                    "id": tid,
                    "name": info["name"],
                    "team": f"P{info['position']} • {info['wins']} vit." if info["wins"] else f"P{info['position']}",
                    "value": float(info["points"]),
                    "highlight": tid in ("red_bull", "mclaren"),
                    "color": team_colors.get(tid, "#A8B0BC"),
                })
            keyframes.append({
                "label": f"Etapa {entry['round']}",
                "values": vals,
            })
        return {
            "title": raw_props.get("title", "MUNDIAL DE CONSTRUTORES 2024"),
            "subtitle": raw_props.get("subtitle", "Progressão real por etapa (Fonte: Jolpica-F1)"),
            "unit_prefix": "",
            "unit_suffix": " pts",
            "decimals": 0,
            "max_bars": 6,
            "source_note": "Fonte: Jolpica-F1 API • Temporada 2024",
            "duration_sec": round(dur, 3),
            "keyframes": keyframes,
        }

    if tpl == "TelemetriaFastF1":
        q = tel["openf1_mexico_2024_qualifying"]
        cs = q["comparison_series"]
        # Downsample cleanly to ~40 points for crisp SVG rendering
        step = max(1, len(cs) // 40)
        sampled = cs[::step]
        if sampled[-1] is not cs[-1]:
            sampled.append(cs[-1])
        ver_pts = [
            {
                "distance": float(pt["distance_m"]),
                "speed": float(pt["ver_speed_kmh"]),
                "throttle": float(pt["ver_throttle"]),
                "brake": float(pt["ver_brake"]) * 100.0 if pt["ver_brake"] <= 1 else float(pt["ver_brake"]),
                "gear": int(pt["ver_gear"]),
            }
            for pt in sampled
        ]
        per_pts = [
            {
                "distance": float(pt["distance_m"]),
                "speed": float(pt["per_speed_kmh"]),
                "throttle": float(pt["per_throttle"]),
                "brake": float(pt["per_brake"]) * 100.0 if pt["per_brake"] <= 1 else float(pt["per_brake"]),
                "gear": int(pt["per_gear"]),
            }
            for pt in sampled
        ]
        return {
            "title": raw_props.get("title", "TELEMETRIA REAL: VER #1 vs PER #11"),
            "subtitle": raw_props.get("subtitle", "GP do México 2024 • OpenF1"),
            "event_label": f"{q['location'].upper()} 2024 • CLASSIFICAÇÃO",
            "source_badge": "OPENF1 • TELEMETRIA REAL",
            "delta_callout": "+1,440s NA MESMA VOLTA (P18 NO Q1)",
            "duration_sec": round(dur, 3),
            "drivers": [
                {
                    "code": "VER",
                    "name": "Max Verstappen",
                    "team": "Red Bull Racing",
                    "color": "#F4F5F7",
                    "lap_time": "1:16.171",
                    "points": ver_pts,
                },
                {
                    "code": "PER",
                    "name": "Sergio Pérez",
                    "team": "Red Bull Racing",
                    "color": "#E10600",
                    "lap_time": "1:17.611",
                    "gap_label": "+1.440s",
                    "points": per_pts,
                },
            ],
        }

    return raw_props


def render_remotion_scene(scene: dict[str, Any], dur: float, out_mp4: Path) -> None:
    comp_id = scene["template_id"]
    props = build_remotion_props(scene, dur)
    remotion_dir = ROOT / "templates" / "remotion"

    with tempfile.TemporaryDirectory(prefix="fc_rem_") as td:
        props_file = Path(td) / "props.json"
        raw_out = Path(td) / "raw.mp4"
        props_file.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")

        cmd = [
            str(remotion_dir / "node_modules" / ".bin" / "remotion"),
            "render",
            "src/index.ts",
            comp_id,
            str(raw_out),
            f"--props={props_file}",
            "--concurrency=1",
            "--codec=h264",
            "--pixel-format=yuv420p",
            "--browser-executable=/usr/bin/google-chrome",
            "--log=error",
        ]
        run_cmd(cmd, cwd=remotion_dir)
        normalize_chunk(raw_out, out_mp4, dur)


def escape_drawtext(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
    )


def render_kenburns_scene(scene: dict[str, Any], dur: float, out_mp4: Path) -> None:
    props = scene.get("template_props", {})
    img_path = ROOT / props["image_path"]
    if not img_path.exists():
        raise FileNotFoundError(f"Ken Burns image not found: {img_path}")

    total_frames = max(1, int(round(dur * FPS)))
    zoom_start = float(props.get("zoom_start", 1.0))
    zoom_end = float(props.get("zoom_end", 1.08))
    zoom_step = (zoom_end - zoom_start) / max(1, total_frames)
    pan = props.get("pan", "center_in")

    if pan == "left_to_right":
        x_expr = f"(iw-iw/zoom)*on/{total_frames}"
        y_expr = "(ih-ih/zoom)/2"
    elif pan == "right_to_left":
        x_expr = f"(iw-iw/zoom)*(1-on/{total_frames})"
        y_expr = "(ih-ih/zoom)/2"
    elif pan == "center_up":
        x_expr = "(iw-iw/zoom)/2"
        y_expr = f"(ih-ih/zoom)*(0.65-0.35*on/{total_frames})"
    else:
        x_expr = "(iw-iw/zoom)/2"
        y_expr = "(ih-ih/zoom)/2"

    caption = props.get("caption", "")
    font_path = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

    vf_parts = [
        "scale=2400:1350:force_original_aspect_ratio=increase:flags=lanczos",
        "crop=2400:1350",
        f"zoompan=z='{zoom_start:.4f}+{zoom_step:.6f}*on':x='{x_expr}':y='{y_expr}':d={total_frames}:s={WIDTH}x{HEIGHT}:fps={FPS}",
        # Subtle dark editorial vignette & bottom bar inside safe zone
        "drawbox=x=0:y=860:w=1920:h=220:color=#0B0D10@0.82:t=fill",
        "drawbox=x=96:y=886:w=8:h=84:color=#E10600@1.0:t=fill",
        "drawbox=x=1516:y=44:w=308:h=48:color=#0B0D10@0.72:t=fill",
    ]
    if caption:
        esc = escape_drawtext(caption.upper())
        vf_parts.append(
            f"drawtext=fontfile={font_path}:text='{esc}':fontcolor=#F4F5F7:fontsize=38:x=124:y=908"
        )
    vf_parts.append(
        f"drawtext=fontfile={font_path}:text='FÓRMULA CONTADA':fontcolor=#D4AF37:fontsize=26:x=1540:y=56"
    )
    vf_parts.append("format=yuv420p")

    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-loop", "1", "-i", str(img_path),
        "-t", f"{dur:.4f}",
        "-vf", ",".join(vf_parts),
        "-an",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-r", str(FPS), "-vsync", "cfr",
        "-movflags", "+faststart",
        str(out_mp4),
    ])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("episode_id", nargs="?", default="EP01")
    parser.add_argument("--quality", default="looks", choices=["draft", "looks", "delivery"])
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--only", help="Comma-separated chunk indices to render (e.g. 1,2,19)")
    parser.add_argument("--jobs", type=int, default=2, help="Parallel render workers (default 2)")
    args = parser.parse_args()

    ep_dir = ROOT / "episodes" / args.episode_id
    plan = json.loads((ep_dir / "02_script" / "scene_plan.json").read_text(encoding="utf-8"))
    ts = json.loads((ep_dir / "03_audio" / "timestamps.json").read_text(encoding="utf-8"))
    timing_by_id = {st["scene_id"]: st for st in ts["scene_timings"]}

    chunks_dir = ep_dir / "04_chunks"
    qa_dir = chunks_dir / "qa"
    chunks_dir.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    only_set = None
    if args.only:
        only_set = {int(x.strip()) for x in args.only.split(",") if x.strip()}

    scenes = sorted(plan["scenes"], key=lambda s: s["chunk_index"])
    target_scenes = [s for s in scenes if only_set is None or s["chunk_index"] in only_set]

    def process_one(scene: dict[str, Any]) -> dict[str, Any]:
        idx = scene["chunk_index"]
        sid = scene["scene_id"]
        dur = float(timing_by_id[sid]["duration_sec"])
        out_mp4 = chunks_dir / f"chunk_{idx:02d}_{sid}.mp4"
        qa_png = qa_dir / f"chunk_{idx:02d}_{sid}_mid.png"
        eng = scene["engine"]
        tpl = scene["template_id"]

        if not args.force and ffprobe_ok(out_mp4):
            print(f"[M5] SKIP {idx:02d}/{len(scenes)} {sid} (already valid)", flush=True)
        else:
            print(f"[M5] RENDER {idx:02d}/{len(scenes)} {sid} [{eng}:{tpl}] dur={dur:.2f}s ...", flush=True)
            if eng == "hyperframes":
                render_hyperframes_scene(scene, dur, out_mp4, args.quality)
            elif eng == "remotion":
                render_remotion_scene(scene, dur, out_mp4)
            elif eng == "ffmpeg_kenburns":
                render_kenburns_scene(scene, dur, out_mp4)
            else:
                raise ValueError(f"Unsupported engine: {eng}")
            print(f"[M5] OK {idx:02d}/{len(scenes)} {sid}", flush=True)

        if not qa_png.exists() or args.force:
            extract_qa_screenshot(out_mp4, qa_png, dur)

        return {
            "chunk_index": idx,
            "scene_id": sid,
            "engine": eng,
            "template_id": tpl,
            "duration_sec": dur,
            "mp4_path": str(out_mp4.relative_to(ROOT)),
            "qa_screenshot": str(qa_png.relative_to(ROOT)),
        }

    rendered_manifest: list[dict[str, Any]] = []
    if args.jobs <= 1:
        for sc in target_scenes:
            rendered_manifest.append(process_one(sc))
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futs = [pool.submit(process_one, sc) for sc in target_scenes]
            for fut in concurrent.futures.as_completed(futs):
                rendered_manifest.append(fut.result())

    rendered_manifest.sort(key=lambda r: r["chunk_index"])

    if only_set is None:
        (chunks_dir / "chunks_manifest.json").write_text(
            json.dumps({"episode_id": args.episode_id, "chunks": rendered_manifest}, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    print(f"[M5] Done! Processed {len(rendered_manifest)} chunks.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
