#!/usr/bin/env python3
"""Generic reusable 9:16 Shorts V3 builder for Sob a Viseira (EP07+).

Reads a JSON shorts_plan.json + episode voice/bgm stems + Whisper word-level JSON
and builds crisp 1080x1920 vertical Shorts (25-35s) with:
  - Full-bleed blurred dark background + sharp framed real photos (zero face cropping)
  - Subtle sub-pixel smooth zoom (cv2.warpAffine float64 / linear scale, ZERO integer jitter)
  - Elevated safe-zone uppercase kinetic captions at y=1260 (1-2 words, midcaptions style)
  - Clean -14 LUFS mastered audio with per-Short bgm_offset and sidechaincompress ducking
  - Zero per-episode Python files required!

Usage:
  .venv/bin/python scripts/build_episode_shorts.py --plan <shorts_plan.json>
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30
CAPTION_Y = 1260


def find_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ]
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def cover_crop(img: Image.Image, tw: int, th: int, focus_y: float = 0.25) -> Image.Image:
    scale = max(tw / img.width, th / img.height)
    nw, nh = max(tw, int(img.width * scale)), max(th, int(img.height * scale))
    rs = img.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = int((nh - th) * focus_y)
    y0 = max(0, min(nh - th, y0))
    return rs.crop((x0, y0, x0 + tw, y0 + th))


def prepare_card(img_path: Path, focus_y: float = 0.22) -> np.ndarray:
    im = Image.open(img_path).convert("RGB")
    bg = cover_crop(im, W, H, 0.5).filter(ImageFilter.GaussianBlur(36))
    bg_arr = (np.asarray(bg, dtype=np.float32) * 0.30).astype(np.uint8)
    bg = Image.fromarray(bg_arr)

    # Sharp foreground card (extra headroom below @SOBAVISEIRA watermark)
    fg = cover_crop(im, W, 1100, focus_y)
    bg.paste(fg, (0, 290))

    # Top, caption-band (y~1140-1380), and bottom smooth dark scrims for crisp contrast
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(360):
        alpha = int(215 * (1 - y / 360))
        d.line([(0, y), (W, y)], fill=(8, 10, 14, alpha))
    for y in range(1100, H):
        if y < 1260:
            alpha = int(195 * ((y - 1100) / 160))
        elif y < 1380:
            alpha = 195
        else:
            alpha = int(min(235, 195 + 40 * ((y - 1380) / 540)))
        d.line([(0, y), (W, y)], fill=(8, 10, 14, alpha))
    merged = Image.alpha_composite(bg.convert("RGBA"), ov).convert("RGB")
    return cv2.cvtColor(np.asarray(merged), cv2.COLOR_RGB2BGR)


def build_audio_clip(voice_wav: Path, bgm_wav: Path, start: float, end: float, bgm_offset: float, out_wav: Path) -> float:
    dur = end - start
    tmp_mix = out_wav.with_suffix(".pre.wav")
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2",
            "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(voice_wav),
            "-ss", f"{bgm_offset:.3f}", "-t", f"{dur:.3f}", "-i", str(bgm_wav),
            "-filter_complex",
            (
                "[0:a]highpass=f=80,asplit=2[vm][vsc];"
                "[1:a]volume=-17dB,afade=t=out:st=" + f"{max(0.1, dur-1.0):.2f}:d=1.0[bb];"
                "[bb][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=350:knee=2.828:makeup=1[bd];"
                "[vm][bd]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[out]"
            ),
            "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(tmp_mix),
        ],
        check=True,
    )
    # 1-pass target -14 LUFS safe peak for Short delivery
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2",
            "-i", str(tmp_mix),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=9",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
        ],
        check=True,
    )
    tmp_mix.unlink(missing_ok=True)
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(out_wav)]
        ).decode().strip()
    )


def render_short(spec: dict[str, Any], words_all: list[dict[str, Any]], base_dir: Path, voice_wav: Path, bgm_wav: Path) -> None:
    sid = spec["id"]
    start = float(spec["start_sec"])
    end = float(spec["end_sec"])
    out_mp4 = base_dir / spec["output"]
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path("/tmp/vox_shorts_tmp")
    tmp_dir.mkdir(parents=True, exist_ok=True)

    aud_wav = tmp_dir / f"{sid}.wav"
    aud_dur = build_audio_clip(voice_wav, bgm_wav, start, end, float(spec.get("bgm_offset_sec", 0.0)), aud_wav)
    total_frames = round(aud_dur * FPS)

    # Filter & group words into 1-2 uppercase midcaptions chunks (offset relative to clip start)
    clip_words = [
        {"start": w["start"] - start, "end": w["end"] - start, "word": w["word"].strip()}
        for w in words_all
        if w["end"] > start and w["start"] < end and w["word"].strip()
    ]
    groups: list[tuple[float, float, str]] = []
    i = 0
    while i < len(clip_words):
        chunk = clip_words[i : i + 2]
        if len(chunk) == 2 and len(chunk[0]["word"]) + len(chunk[1]["word"]) > 15:
            chunk = chunk[:1]
        txt = " ".join(c["word"] for c in chunk).upper().strip(".,;:—")
        groups.append((max(0.0, chunk[0]["start"] - 0.06), chunk[-1]["end"] + 0.04, txt))
        i += len(chunk)

    # Prepare photo cards
    slides = spec["slides"]
    cards = [prepare_card(base_dir / s["path"], float(s.get("focus_y", 0.22))) for s in slides]
    seg_len = max(1, total_frames // max(1, len(cards)))

    font_cap = find_font(64, bold=True)
    font_hdr = find_font(40, bold=True)
    font_wm = find_font(28, bold=True)
    hook_text = spec.get("hook_banner", "").upper()
    cta_text = spec.get("cta_prompt", "").upper()
    cta_start_t = max(0.0, aud_dur - float(spec.get("cta_tail_sec", 3.8)))
    font_cta = find_font(34, bold=True)

    ff_cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-",
        "-i", str(aud_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        "-t", f"{aud_dur:.4f}",
        str(out_mp4),
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    g_idx = 0
    for f in range(total_frames):
        t = f / FPS
        c_idx = min(len(cards) - 1, f // seg_len)
        local_f = f - c_idx * seg_len
        local_prog = local_f / max(1, seg_len)

        # Sub-pixel float64 warpAffine Ken Burns (ZERO integer slice jitter!)
        scale = 1.0 + 0.035 * local_prog
        cx, cy = W / 2.0, H * 0.44
        M = np.array(
            [
                [scale, 0.0, cx * (1.0 - scale)],
                [0.0, scale, cy * (1.0 - scale)],
            ],
            dtype=np.float64,
        )
        frame = cv2.warpAffine(cards[c_idx], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

        # Subtle 2-frame white flash on cuts for snappy retention pacing
        if c_idx > 0 and local_f < 2:
            flash_a = 0.22 if local_f == 0 else 0.10
            frame = np.clip(frame.astype(np.float32) * (1.0 - flash_a) + 255.0 * flash_a, 0, 255).astype(np.uint8)

        # Overlay typography cleanly with PIL RGBA
        pil_f = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(pil_f, "RGBA")

        if hook_text:
            bb = draw.textbbox((0, 0), hook_text, font=font_hdr)
            tw = bb[2] - bb[0]
            bx0 = (W - tw) // 2 - 28
            bx1 = (W + tw) // 2 + 28
            draw.rounded_rectangle([bx0, 128, bx1, 204], radius=12, fill=(225, 6, 0, 240))
            draw.text((W // 2, 166), hook_text, font=font_hdr, fill=(255, 255, 255, 255), anchor="mm")

        draw.text((W // 2, 236), "@SOBAVISEIRA", font=font_wm, fill=(240, 240, 245, 215), anchor="mm")

        # Polarizing comment CTA pill in final ~3.8s, strictly above y=1260 captions
        if cta_text and t >= cta_start_t:
            cbb = draw.textbbox((0, 0), cta_text, font=font_cta)
            ctw = cbb[2] - cbb[0]
            cx0 = (W - ctw) // 2 - 30
            cx1 = (W + ctw) // 2 + 30
            draw.rounded_rectangle([cx0, 1068, cx1, 1136], radius=14, fill=(212, 175, 55, 245), outline=(0, 0, 0, 220), width=3)
            draw.text((W // 2, 1102), cta_text, font=font_cta, fill=(10, 12, 16, 255), anchor="mm")

        # Active midcaption strictly at safe zone y=1260 with dark pill scrim + thick stroke
        while g_idx < len(groups) - 1 and t > groups[g_idx][1]:
            g_idx += 1
        if groups and groups[g_idx][0] <= t <= groups[g_idx][1]:
            cap_txt = groups[g_idx][2]
            if cap_txt:
                draw.text(
                    (W // 2, CAPTION_Y),
                    cap_txt,
                    font=font_cap,
                    fill=(255, 255, 255, 255),
                    anchor="mm",
                    stroke_width=5,
                    stroke_fill=(0, 0, 0, 235),
                )

        proc.stdin.write(cv2.cvtColor(np.asarray(pil_f), cv2.COLOR_RGB2BGR).tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed for Short {sid} (exit={rc})")
    print(f"[SHORT OK] {out_mp4} | {aud_dur:.2f}s | {total_frames}f | cuts={len(cards)} | caption_y={CAPTION_Y}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Generic Sob a Viseira 9:16 Shorts V3 builder.")
    ap.add_argument("--plan", type=Path, required=True)
    args = ap.parse_args()

    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    base_dir = Path(plan["episode_dir"])
    voice_wav = base_dir / plan["voice_clean"]
    bgm_wav = base_dir / plan["bgm_bed"]
    words_all = json.loads((base_dir / plan["whisper_words"]).read_text(encoding="utf-8"))
    for spec in plan["shorts"]:
        render_short(spec, words_all, base_dir, voice_wav, bgm_wav)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
