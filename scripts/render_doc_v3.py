#!/usr/bin/env python3
"""
Fórmula Contada v3 — Smooth Sub-Pixel + Real Video Documentary Engine
Upgrades v2 with:
  1. 100% JITTER-FREE sub-pixel motion via OpenCV cv2.warpAffine(INTER_LINEAR) streamed to FFmpeg
     (completely eliminates FFmpeg zoompan integer-pixel rounding jitter!).
  2. Real moving video B-roll clips (3.5-5.0s silent cuts) interleaved with smooth editorial photos,
     archival frames, yellow-highlighter paper quote cards, split comparisons, and 2 Remotion climax charts.
  3. Locked 1:1 to Gemini 2.5 Flash TTS (voice: Algenib) post-trim timings + -14 LUFS mastered audio.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from render_doc_v2 import (  # noqa: E402
    compose_archival_frame,
    compose_fullbleed_frame,
    compose_quote_card,
    compose_split_compare,
)

FPS = 30
WIDTH = 1920
HEIGHT = 1080


def run_cmd(cmd: list[str]) -> None:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed ({res.returncode}): {res.stderr[-1200:]}")


def render_smooth_subpixel_motion(
    pil_img: Image.Image,
    dur: float,
    out_mp4: Path,
    motion: str = "zoom_in",
) -> None:
    """
    True sub-pixel bilinear camera motion via OpenCV warpAffine -> FFmpeg stdin.
    Zero integer-pixel snapping -> 100% butter-smooth like Premiere / After Effects.
    """
    frames = max(1, int(round(dur * FPS)))
    # Convert PIL RGB -> OpenCV BGR
    src_bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    sh, sw = src_bgr.shape[:2]

    # Ensure source is at least 1920x1080
    if sw < WIDTH or sh < HEIGHT:
        scale0 = max(WIDTH / sw, HEIGHT / sh)
        src_bgr = cv2.resize(src_bgr, (int(round(sw * scale0)), int(round(sh * scale0))), interpolation=cv2.INTER_LANCZOS4)
        sh, sw = src_bgr.shape[:2]

    base_scale = max(WIDTH / sw, HEIGHT / sh)

    cmd = [
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "libx264", "-preset", "superfast", "-crf", "19",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-vsync", "cfr",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    try:
        for i in range(frames):
            t = i / max(1, frames - 1)
            if motion == "zoom_in":
                z = 1.0 + 0.06 * t
                pan_x_frac = 0.0
                pan_y_frac = 0.0
            elif motion == "zoom_out":
                z = 1.06 - 0.06 * t
                pan_x_frac = 0.0
                pan_y_frac = 0.0
            elif motion == "pan_right":
                z = 1.07
                pan_x_frac = -0.025 + 0.05 * t
                pan_y_frac = 0.0
            elif motion == "pan_left":
                z = 1.07
                pan_x_frac = 0.025 - 0.05 * t
                pan_y_frac = 0.0
            else:  # gentle_push (for cards & archival frames)
                z = 1.0 + 0.022 * t
                pan_x_frac = 0.0
                pan_y_frac = 0.0

            s = base_scale * z
            # Center of source maps to center of destination + smooth sub-pixel pan
            cx_src = sw * 0.5 + pan_x_frac * sw
            cy_src = sh * 0.5 + pan_y_frac * sh
            tx = WIDTH * 0.5 - s * cx_src
            ty = HEIGHT * 0.5 - s * cy_src

            M = np.array([[s, 0.0, tx], [0.0, s, ty]], dtype=np.float64)
            frame = cv2.warpAffine(
                src_bgr,
                M,
                (WIDTH, HEIGHT),
                flags=cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_REFLECT_101,
            )
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg rawvideo pipe failed ({ret}): {stderr[-1000:]}")


def render_video_broll_clip(
    video_src: Path,
    start_offset: float,
    dur: float,
    out_mp4: Path,
    label: str = "",
) -> None:
    """Slice real moving video B-roll, crop to 1920x1080 30fps, silent, subtle grade + optional label."""
    vf_parts = [
        f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase:flags=lanczos",
        f"crop={WIDTH}:{HEIGHT}",
        f"fps={FPS}",
        "eq=contrast=1.06:saturation=1.05",
    ]
    if label:
        esc = label.upper().replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
        font_path = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
        vf_parts.append(
            f"drawtext=fontfile={font_path}:text='{esc}':fontcolor=#F6F7F9:fontsize=38:x=96:y=968:shadowcolor=black@0.85:shadowx=2:shadowy=2"
        )
    vf_parts.append("format=yuv420p")

    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-ss", f"{max(0.0, start_offset):.3f}",
        "-i", str(video_src),
        "-t", f"{dur:.4f}",
        "-vf", ",".join(vf_parts),
        "-an",
        "-c:v", "libx264", "-preset", "superfast", "-crf", "19",
        "-r", str(FPS), "-vsync", "cfr",
        "-movflags", "+faststart",
        str(out_mp4),
    ])


def build_v3_storyboard(
    scenes: list[dict[str, Any]],
    timing_by_id: dict[str, dict[str, Any]],
    media_by_cat: dict[str, list[Path]],
    video_clips: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    cursors = {k: 0 for k in media_by_cat}

    def pick_photo(cat: str) -> Path:
        pool = media_by_cat.get(cat) or media_by_cat["paddock_f1"]
        idx = cursors[cat] % len(pool)
        cursors[cat] += 1
        return pool[idx]

    vid_cursor = 0
    vid_offsets: dict[str, float] = {}

    def pick_video(dur: float) -> tuple[Path, float] | None:
        nonlocal vid_cursor
        if not video_clips:
            return None
        for _ in range(len(video_clips)):
            vc = video_clips[vid_cursor % len(video_clips)]
            vid_cursor += 1
            p = ROOT / vc["local_path"]
            vdur = float(vc["duration_sec"])
            if not p.exists() or vdur < dur + 0.4:
                continue
            cur_off = vid_offsets.get(vc["local_path"], 0.3)
            if cur_off + dur > vdur - 0.2:
                cur_off = 0.3
            vid_offsets[vc["local_path"]] = cur_off + dur + 0.5
            return (p, cur_off)
        return None

    def cats_for_scene(s: dict[str, Any]) -> list[str]:
        ch = s["chapter"]
        sid = s["scene_id"].lower()
        txt = s["narration_text"].lower()
        if "horner" in sid or ch == "02_horner":
            return ["horner", "redbull_car", "circuits_places", "paddock_f1"]
        if "ricciardo" in sid or "mclaren" in sid or ch == "04_ricciardo":
            return ["ricciardo", "mclaren", "paddock_f1", "circuits_places"]
        if "perez" in sid or "telemetry" in sid or "mexico" in sid or ch == "03_perez_telemetry":
            return ["perez", "verstappen", "redbull_car", "circuits_places"]
        if "verstappen" in txt:
            return ["verstappen", "redbull_car", "paddock_f1"]
        return ["horner", "perez", "ricciardo", "mclaren", "redbull_car", "paddock_f1"]

    remotion_climax = {
        "s19_wcc_chart_race_2024": ROOT / "episodes/EP01/04_chunks/chunk_20_s19_wcc_chart_race_2024.mp4",
        "s21_telemetry_speed_348": ROOT / "episodes/EP01/04_chunks/chunk_22_s21_telemetry_speed_348.mp4",
    }
    motions = ["zoom_in", "pan_right", "zoom_out", "pan_left"]
    shots: list[dict[str, Any]] = []
    shot_num = 1

    for s in sorted(scenes, key=lambda x: x["chunk_index"]):
        sid = s["scene_id"]
        st = timing_by_id[sid]
        dur = float(st["duration_sec"])
        cats = cats_for_scene(s)

        if sid in remotion_climax and remotion_climax[sid].exists() and dur >= 15.0:
            lead = 4.0
            rem_dur = min(13.0, dur - lead)
            tail = round(dur - lead - rem_dur, 4)
            vp = pick_video(lead)
            if vp:
                shots.append({
                    "shot_idx": shot_num, "scene_id": sid, "style": "video_broll",
                    "duration_sec": lead, "video_src": str(vp[0]), "start_offset": vp[1],
                    "label": "MUNDIAL DE CONSTRUTORES 2024" if "wcc" in sid else "GP DO MÉXICO 2024 • OPENF1",
                })
            else:
                shots.append({
                    "shot_idx": shot_num, "scene_id": sid, "style": "fullbleed",
                    "duration_sec": lead, "photo": str(pick_photo(cats[0])),
                    "label": "MUNDIAL DE CONSTRUTORES 2024" if "wcc" in sid else "GP DO MÉXICO 2024 • OPENF1",
                    "motion": "zoom_in",
                })
            shot_num += 1
            shots.append({
                "shot_idx": shot_num, "scene_id": sid, "style": "video_clip",
                "duration_sec": rem_dur, "video_src": str(remotion_climax[sid]),
            })
            shot_num += 1
            if tail >= 1.5:
                shots.append({
                    "shot_idx": shot_num, "scene_id": sid, "style": "fullbleed",
                    "duration_sec": tail, "photo": str(pick_photo(cats[1])), "label": "", "motion": "zoom_out",
                })
                shot_num += 1
            continue

        n_sub = max(2, min(6, int(round(dur / 4.1))))
        base_d = dur / n_sub
        durs = [round(base_d, 4)] * (n_sub - 1)
        durs.append(round(dur - sum(durs), 4))

        narr = s["narration_text"].strip()
        first_sent = narr.split(".")[0].strip() + "."
        if len(first_sent) > 165:
            first_sent = first_sent[:162].rsplit(" ", 1)[0].rstrip(",;—-") + "..."
        kw = s.get("cut_keyword", "")

        for sub_i, sub_d in enumerate(durs):
            cat = cats[(sub_i + s["chunk_index"]) % len(cats)]
            photo = pick_photo(cat)

            if sub_i == 1 and s["template_id"] in ("card_financeiro", "manchete") and (s["chunk_index"] % 2 == 1):
                portrait_cat = "horner" if "horner" in cats else ("perez" if "perez" in cats else ("ricciardo" if "ricciardo" in cats else cats[0]))
                shots.append({
                    "shot_idx": shot_num, "scene_id": sid, "style": "quote_card",
                    "duration_sec": sub_d,
                    "bg_photo": str(pick_photo("paddock_f1")),
                    "portrait_photo": str(pick_photo(portrait_cat)),
                    "quote_text": first_sent,
                    "highlight_phrase": kw,
                    "attribution": "UK COMPANIES HOUSE • FÓRMULA CONTADA" if "horner" in cats else "DADOS OFICIAIS F1 • FÓRMULA CONTADA",
                    "motion": "gentle_push",
                })
            elif sub_i == 1 and ("ver_285" in sid or "vs_norris" in sid or "three_exits" in sid):
                if "norris" in sid:
                    lp, rp = pick_photo("mclaren"), pick_photo("ricciardo")
                    ll, ls, rl, rs = "Lando Norris (2022)", "122 PTS", "Daniel Ricciardo", "37 PTS"
                elif "ver_285" in sid:
                    lp, rp = pick_photo("verstappen"), pick_photo("perez")
                    ll, ls, rl, rs = "Max Verstappen (2024)", "437 PTS", "Sergio Pérez", "152 PTS"
                else:
                    lp, rp = pick_photo("horner"), pick_photo("perez")
                    ll, ls, rl, rs = "Christian Horner", "£76,03M", "Pérez + Ricciardo", "US$ 38M"
                shots.append({
                    "shot_idx": shot_num, "scene_id": sid, "style": "split_compare",
                    "duration_sec": sub_d,
                    "left_photo": str(lp), "right_photo": str(rp),
                    "left_label": ll, "left_stat": ls, "right_label": rl, "right_stat": rs,
                    "motion": "gentle_push",
                })
            elif (shot_num % 2 == 1) and (vp := pick_video(sub_d)) is not None:
                # Interleave real moving F1/city video clips on ~45% of shots!
                lbl = ""
                if sub_i == 0 and s["chunk_index"] in (1, 10, 19, 21, 32, 34):
                    label_map = {
                        1: "RED BULL RACING • 2024",
                        10: "MILTON KEYNES • REINO UNIDO",
                        19: "AUTÓDROMO HERMANOS RODRÍGUEZ",
                        21: "GP DO MÉXICO 2024",
                        32: "MCLAREN • WOKING",
                        34: "MCLAREN MCL38 • CAMPEÃ 2024",
                    }
                    lbl = label_map.get(s["chunk_index"], "")
                shots.append({
                    "shot_idx": shot_num, "scene_id": sid, "style": "video_broll",
                    "duration_sec": sub_d, "video_src": str(vp[0]), "start_offset": vp[1],
                    "label": lbl,
                })
            elif (shot_num % 6 == 0):
                lbl = {
                    "horner": "CHRISTIAN HORNER • RED BULL RACING",
                    "perez": "SERGIO PÉREZ • RED BULL",
                    "ricciardo": "DANIEL RICCIARDO • MCLAREN",
                    "mclaren": "MCLAREN F1 TEAM • WOKING",
                }.get(cat, "")
                shots.append({
                    "shot_idx": shot_num, "scene_id": sid, "style": "archival_frame",
                    "duration_sec": sub_d, "photo": str(photo), "label": lbl, "motion": "gentle_push",
                })
            else:
                lbl = ""
                if sub_i == 0 and s["chunk_index"] in (4, 13, 26):
                    lbl = {4: "CHRISTIAN HORNER", 13: "SERGIO PÉREZ", 26: "DANIEL RICCIARDO"}[s["chunk_index"]]
                shots.append({
                    "shot_idx": shot_num, "scene_id": sid, "style": "fullbleed",
                    "duration_sec": sub_d, "photo": str(photo), "label": lbl,
                    "motion": motions[shot_num % len(motions)],
                })
            shot_num += 1

    return shots


def render_one_shot(shot: dict[str, Any], out_dir: Path, force: bool) -> Path:
    idx = shot["shot_idx"]
    out_mp4 = out_dir / f"shot_{idx:03d}_{shot['style']}.mp4"
    if not force and out_mp4.exists() and out_mp4.stat().st_size > 15_000:
        return out_mp4

    style = shot["style"]
    dur = float(shot["duration_sec"])

    if style == "video_clip":
        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-threads", "2",
            "-i", shot["video_src"], "-t", f"{dur:.4f}", "-an",
            "-c:v", "libx264", "-preset", "superfast", "-crf", "19",
            "-r", str(FPS), "-vsync", "cfr", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(out_mp4),
        ])
        return out_mp4

    if style == "video_broll":
        render_video_broll_clip(
            Path(shot["video_src"]),
            float(shot["start_offset"]),
            dur,
            out_mp4,
            label=shot.get("label", ""),
        )
        return out_mp4

    if style == "fullbleed":
        img = compose_fullbleed_frame(Path(shot["photo"]), shot.get("label", ""))
    elif style == "archival_frame":
        img = compose_archival_frame(Path(shot["photo"]), shot.get("label", ""))
    elif style == "quote_card":
        img = compose_quote_card(
            Path(shot["bg_photo"]),
            Path(shot["portrait_photo"]),
            shot["quote_text"],
            shot["highlight_phrase"],
            shot["attribution"],
        )
    elif style == "split_compare":
        img = compose_split_compare(
            Path(shot["left_photo"]),
            Path(shot["right_photo"]),
            shot["left_label"],
            shot["left_stat"],
            shot["right_label"],
            shot["right_stat"],
        )
    else:
        raise ValueError(f"Unknown style: {style}")

    render_smooth_subpixel_motion(img, dur, out_mp4, motion=shot.get("motion", "zoom_in"))
    return out_mp4


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("episode_id", nargs="?", default="EP01")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()

    ep_dir = ROOT / "episodes" / args.episode_id
    plan = json.loads((ep_dir / "02_script" / "scene_plan.json").read_text(encoding="utf-8"))
    ts_v3 = json.loads((ep_dir / "03_audio" / "scene_timings_v3.json").read_text(encoding="utf-8"))
    timing_by_id = {st["scene_id"]: st for st in ts_v3["scene_timings"]}

    media_idx = json.loads((ep_dir / "02_script" / "doc_media" / "media_index.json").read_text(encoding="utf-8"))
    media_by_cat: dict[str, list[Path]] = {}
    for it in media_idx:
        p = ROOT / it["local_path"]
        if p.exists():
            media_by_cat.setdefault(it["category"], []).append(p)

    vid_idx_path = ep_dir / "02_script" / "doc_videos" / "video_index.json"
    video_clips = json.loads(vid_idx_path.read_text(encoding="utf-8")) if vid_idx_path.exists() else []

    shots = build_v3_storyboard(plan["scenes"], timing_by_id, media_by_cat, video_clips)
    shots_dir = ep_dir / "04_chunks_v3"
    shots_dir.mkdir(parents=True, exist_ok=True)

    style_counts: dict[str, int] = {}
    for sh in shots:
        style_counts[sh["style"]] = style_counts.get(sh["style"], 0) + 1
    print(f"[V3] Storyboard ready: {len(shots)} shots -> {style_counts}", flush=True)
    (shots_dir / "storyboard_v3.json").write_text(
        json.dumps({"episode_id": args.episode_id, "total_shots": len(shots), "style_counts": style_counts, "shots": shots}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    out_paths: dict[int, Path] = {}
    completed = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futs = {pool.submit(render_one_shot, sh, shots_dir, args.force): sh["shot_idx"] for sh in shots}
        for fut in concurrent.futures.as_completed(futs):
            idx = futs[fut]
            out_paths[idx] = fut.result()
            completed += 1
            if completed % 15 == 0 or completed == len(shots):
                pct = int(round(100 * completed / len(shots)))
                print(f"[V3] Progress: {completed}/{len(shots)} shots ({pct}%)", flush=True)

    ordered = [out_paths[sh["shot_idx"]] for sh in shots]
    concat_txt = shots_dir / ".v3_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in ordered) + "\n", encoding="utf-8")

    video_only = shots_dir / "ep01_v3_video_only.mp4"
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy",
        str(video_only),
    ])
    concat_txt.unlink(missing_ok=True)

    master_wav = ep_dir / "03_audio" / "master_mix_v3.wav"
    out_master = ep_dir / "05_final" / f"{args.episode_id}_master_16x9_v3.mp4"

    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-i", str(video_only),
        "-i", str(master_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest",
        "-movflags", "+faststart",
        str(out_master),
    ])
    print(f"[V3] DONE! {out_master.name} ({out_master.stat().st_size / (1024*1024):.1f} MB) with {len(shots)} smooth/video cuts!", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
