#!/usr/bin/env python3
"""Generic reusable 9:16 Shorts V4 builder for Sob a Viseira (EP11+).

Upgrades over V3:
  - Hybrid media[] engine: mixes REAL moving video clips (type="video", full-bleed
    cover or framed card for 16:9 Master motion-graphic slices) + smooth sub-pixel
    images (type="image", float64 warpAffine, zero jitter). Backwards-compatible
    with legacy slides[] plans.
  - True midcaptions typography: uses repo's InterVariable.ttf (ExtraBold) with
    soft drop shadow (no thick black meme outline, no heavy black slab scrim).
  - Clause-aware syntactic caption chunker: never crosses punctuation and never
    strands articles/prepositions at the end of a chunk.
  - Single-focus screen discipline: hook_banner shows only during the first ~2.3s;
    clean @SOBAVISEIRA watermark; seamless loop audio mode (no dead tail fade).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30
CAPTION_Y = 1260

ROOT = Path(__file__).resolve().parent.parent
INTER_VAR = ROOT / "skills" / "cookbook" / "midcaptions" / "fonts" / "InterVariable.ttf"

STOPWORDS_TAIL = {
    "o", "a", "os", "as", "e", "ou", "de", "do", "da", "dos", "das",
    "em", "no", "na", "nos", "nas", "com", "por", "para", "pro", "pra",
    "que", "se", "um", "uma", "uns", "umas", "só", "mas", "ao", "à",
    "aos", "às", "mais", "menos", "até", "sem", "sob", "como", "num", "numa",
}


def load_font(size: int, weight: str = "ExtraBold") -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if INTER_VAR.is_file():
        f = ImageFont.truetype(str(INTER_VAR), size=size)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            try:
                f.set_variation_by_name("Bold")
            except Exception:
                pass
        return f
    for p in (
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(p).is_file():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def cover_crop_bgr(frame: np.ndarray, tw: int, th: int, fx: float = 0.5, fy: float = 0.5) -> np.ndarray:
    sh, sw = frame.shape[:2]
    scale = max(tw / sw, th / sh)
    nw, nh = max(tw, int(round(sw * scale))), max(th, int(round(sh * scale)))
    rs = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_LINEAR)
    x0 = max(0, min(nw - tw, int(round((nw - tw) * fx))))
    y0 = max(0, min(nh - th, int(round((nh - th) * fy))))
    return rs[y0 : y0 + th, x0 : x0 + tw]


_FEATHER_N = 42
_FEATHER_ALPHA = (np.arange(_FEATHER_N, dtype=np.float32) / _FEATHER_N)[:, None, None]


def compose_card_frame(raw_bgr: np.ndarray, fx: float = 0.5, fy: float = 0.5, card_h: int = 1040, card_y: int = 330) -> np.ndarray:
    # Subtle darkened blurred backdrop using fast downscaled blur (CPU-friendly)
    small = cv2.resize(cover_crop_bgr(raw_bgr, 180, 320, 0.5, 0.5), (180, 320))
    blurred = cv2.GaussianBlur(small, (31, 31), 0)
    bg = cv2.resize(blurred, (W, H), interpolation=cv2.INTER_LINEAR)
    bg = (bg.astype(np.float32) * 0.28).astype(np.uint8)

    fg = cover_crop_bgr(raw_bgr, W, card_h, fx, fy)
    # Vectorized soft feather edge at top/bottom of card (zero harsh box!)
    canvas = bg.copy()
    canvas[card_y : card_y + card_h, :] = fg
    top_f = fg[:_FEATHER_N].astype(np.float32)
    top_b = bg[card_y : card_y + _FEATHER_N].astype(np.float32)
    canvas[card_y : card_y + _FEATHER_N] = (top_f * _FEATHER_ALPHA + top_b * (1.0 - _FEATHER_ALPHA)).astype(np.uint8)
    bot_f = fg[card_h - _FEATHER_N :].astype(np.float32)
    bot_b = bg[card_y + card_h - _FEATHER_N : card_y + card_h].astype(np.float32)
    rev_a = _FEATHER_ALPHA[::-1]
    canvas[card_y + card_h - _FEATHER_N : card_y + card_h] = (bot_f * rev_a + bot_b * (1.0 - rev_a)).astype(np.uint8)
    return canvas


def compose_fit_frame(raw_bgr: np.ndarray, card_w: int = 1048, card_y: int = 470, max_h: int = 660) -> np.ndarray:
    """Contain-fit 16:9 animated graphics/charts with ZERO horizontal text cropping over blurred backdrop."""
    small = cv2.resize(cover_crop_bgr(raw_bgr, 180, 320, 0.5, 0.5), (180, 320))
    blurred = cv2.GaussianBlur(small, (31, 31), 0)
    bg = cv2.resize(blurred, (W, H), interpolation=cv2.INTER_LINEAR)
    bg = (bg.astype(np.float32) * 0.24).astype(np.uint8)

    sh, sw = raw_bgr.shape[:2]
    scale = min(card_w / sw, max_h / sh)
    nw, nh = max(2, int(round(sw * scale))), max(2, int(round(sh * scale)))
    fg = cv2.resize(raw_bgr, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR)

    x0 = (W - nw) // 2
    y0 = card_y + (max_h - nh) // 2
    # Subtle soft drop shadow behind floating editorial card
    s0, s1 = max(0, y0 - 8), min(H, y0 + nh + 18)
    sx0, sx1 = max(0, x0 - 10), min(W, x0 + nw + 10)
    bg[s0:s1, sx0:sx1] = (bg[s0:s1, sx0:sx1].astype(np.float32) * 0.45).astype(np.uint8)
    # Crisp 2px neutral rim
    bg[max(0, y0 - 2) : min(H, y0 + nh + 2), max(0, x0 - 2) : min(W, x0 + nw + 2)] = (68, 72, 82)
    bg[y0 : y0 + nh, x0 : x0 + nw] = fg
    return bg


def make_scrim_slice(cap_y: int = CAPTION_Y) -> tuple[int, int, np.ndarray]:
    y0, y1 = max(0, cap_y - 120), min(H, cap_y + 120)
    ys = np.arange(y0, y1, dtype=np.float32)
    bell = np.exp(-0.5 * ((ys - cap_y) / 58.0) ** 2) * 0.28
    return y0, y1, (1.0 - bell)[:, None, None]


def apply_scrim(frame: np.ndarray, scrim: tuple[int, int, np.ndarray]) -> None:
    y0, y1, factor = scrim
    frame[y0:y1] = np.clip(frame[y0:y1].astype(np.float32) * factor, 0, 255).astype(np.uint8)


def chunk_captions(clip_words: list[dict[str, Any]], max_chars: int = 18) -> list[tuple[float, float, str]]:
    """Clause-aware syntactic midcaptions chunker (never breaks across punctuation or strands stopwords)."""
    # Split first into clauses separated by strong punctuation
    clauses: list[list[dict[str, Any]]] = []
    cur: list[dict[str, Any]] = []
    for w in clip_words:
        txt = w["word"].strip()
        if not txt:
            continue
        cur.append(w)
        if re.search(r"[.,?!;:—]$", txt):
            clauses.append(cur)
            cur = []
    if cur:
        clauses.append(cur)

    groups: list[tuple[float, float, str]] = []
    for cl in clauses:
        i = 0
        while i < len(cl):
            # Prefer 2 words; allow 3 if very short (<= 14 chars); drop to 1 if long
            take = 2
            if i + 3 <= len(cl):
                t3 = " ".join(x["word"].strip(".,;:") for x in cl[i : i + 3])
                if len(t3) <= 13:
                    take = 3
            if take == 2 and i + 2 <= len(cl):
                t2 = " ".join(x["word"].strip(".,;:") for x in cl[i : i + 2])
                if len(t2) > max_chars:
                    take = 1
            if i + take > len(cl):
                take = len(cl) - i

            chunk = cl[i : i + take]
            # Avoid leaving a dangling stopword at the end of a chunk when another word remains in clause
            while (
                len(chunk) > 1
                and i + len(chunk) < len(cl)
                and chunk[-1]["word"].strip(".,;:?!").lower() in STOPWORDS_TAIL
            ):
                # Better to pull the following word if still readable, else shrink
                if i + len(chunk) + 1 <= len(cl):
                    cand = cl[i : i + len(chunk) + 1]
                    cand_txt = " ".join(x["word"].strip(".,;:") for x in cand)
                    if len(cand_txt) <= max_chars + 4:
                        chunk = cand
                        break
                chunk = chunk[:-1]

            # If a single word is a dangling stopword and there's a next word in clause, attach it
            if (
                len(chunk) == 1
                and i + 1 < len(cl)
                and chunk[0]["word"].strip(".,;:?!").lower() in STOPWORDS_TAIL
            ):
                chunk = cl[i : i + 2]

            disp = " ".join(x["word"] for x in chunk)
            disp = re.sub(r"[.,;:—]+$", "", disp).strip().upper()
            # Keep clean spacing inside currency / numbers
            disp = re.sub(r"\s+", " ", disp)
            if disp:
                t0 = max(0.0, chunk[0]["start"] - 0.05)
                t1 = chunk[-1]["end"] + 0.05
                # If last word of clause ended up as a lone stopword (e.g. "QUE"), fold into previous chunk
                if (
                    groups
                    and len(chunk) == 1
                    and disp.lower().strip("?!.,") in STOPWORDS_TAIL
                    and len(groups[-1][2]) + 1 + len(disp) <= max_chars + 6
                ):
                    prev_t0, _, prev_txt = groups[-1]
                    groups[-1] = (prev_t0, t1, f"{prev_txt} {disp}")
                else:
                    groups.append((t0, t1, disp))
            i += len(chunk)

    # Ensure strictly non-overlapping sequential display
    for k in range(len(groups) - 1):
        if groups[k][1] > groups[k + 1][0]:
            groups[k] = (groups[k][0], groups[k + 1][0], groups[k][2])
    return groups


def build_audio_clip(
    voice_wav: Path,
    bgm_wav: Path,
    start: float,
    end: float | None,
    bgm_offset: float,
    out_wav: Path,
    loop_mode: bool = True,
) -> float:
    dur = (
        float(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice_wav)]
            ).decode().strip()
        )
        if end is None
        else end - start
    )
    tmp_mix = out_wav.with_suffix(".pre.wav")
    v_args = ["-i", str(voice_wav)] if end is None else ["-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(voice_wav)]
    # In loop_mode keep BGM continuous with only tiny 35ms click-free edge ramps (no dead silence!)
    bgm_fade = (
        f"afade=t=in:st=0:d=0.035,afade=t=out:st={max(0.05, dur-0.04):.3f}:d=0.04"
        if loop_mode
        else f"afade=t=out:st={max(0.1, dur-1.0):.2f}:d=1.0"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2",
            *v_args,
            "-ss", f"{bgm_offset:.3f}", "-t", f"{dur:.3f}", "-i", str(bgm_wav),
            "-filter_complex",
            (
                "[0:a]highpass=f=80,asplit=2[vm][vsc];"
                f"[1:a]volume=-17dB,{bgm_fade}[bb];"
                "[bb][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=320:knee=2.828:makeup=1[bd];"
                "[vm][bd]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[out]"
            ),
            "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(tmp_mix),
        ],
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2",
            "-i", str(tmp_mix),
            "-af", "loudnorm=I=-14:TP=-2.0:LRA=9",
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


def make_text_patch(
    center_xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    fill: tuple[int, int, int, int] = (255, 255, 255, 255),
    shadow_alpha: int = 165,
    blur_r: int = 7,
    offset_y: int = 4,
) -> tuple[int, int, np.ndarray, np.ndarray]:
    """Pre-render clean documentary midcaptions text with soft shadow into a tight (x0, y0, bgr, alpha) patch."""
    cx, cy = center_xy
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    bb = probe.textbbox((cx, cy), text, font=font, anchor="mm")
    pad = blur_r * 3 + 10
    x0, y0 = max(0, bb[0] - pad), max(0, bb[1] - pad)
    x1, y1 = min(W, bb[2] + pad), min(H, bb[3] + pad)
    pw, ph = max(1, x1 - x0), max(1, y1 - y0)

    sh = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.text((cx - x0, cy - y0 + offset_y), text, font=font, fill=(0, 0, 0, shadow_alpha), anchor="mm")
    sh = sh.filter(ImageFilter.GaussianBlur(blur_r))
    ImageDraw.Draw(sh, "RGBA").text((cx - x0, cy - y0), text, font=font, fill=fill, anchor="mm")
    rgba = np.asarray(sh, dtype=np.float32)
    bgr = rgba[:, :, [2, 1, 0]]
    alpha = rgba[:, :, 3:4] / 255.0
    return x0, y0, bgr, alpha


def make_pill_patch(
    center_y: int,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    bg_rgba: tuple[int, int, int, int],
    fg_rgba: tuple[int, int, int, int],
    pad_x: int = 30,
    half_h: int = 38,
    radius: int = 14,
) -> tuple[int, int, np.ndarray, np.ndarray]:
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    bb = probe.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    pw = min(W, tw + pad_x * 2 + 12)
    ph = half_h * 2 + 12
    x0 = (W - pw) // 2
    y0 = center_y - ph // 2
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, pw - 6, ph - 6], radius=radius, fill=bg_rgba)
    d.text((pw // 2, ph // 2), text, font=font, fill=fg_rgba, anchor="mm")
    rgba = np.asarray(im, dtype=np.float32)
    return x0, y0, rgba[:, :, [2, 1, 0]], rgba[:, :, 3:4] / 255.0


def blit_patch(frame: np.ndarray, patch: tuple[int, int, np.ndarray, np.ndarray], alpha_scale: float = 1.0) -> None:
    x0, y0, bgr, alpha = patch
    ph, pw = bgr.shape[:2]
    a = alpha if alpha_scale >= 0.999 else alpha * alpha_scale
    roi = frame[y0 : y0 + ph, x0 : x0 + pw].astype(np.float32)
    frame[y0 : y0 + ph, x0 : x0 + pw] = (bgr * a + roi * (1.0 - a)).astype(np.uint8)


class MediaSegment:
    """Streaming media segment: zero full-clip RAM caching, sequential H.264 decoding."""

    def __init__(self, spec: dict[str, Any], base_dir: Path, start_frame: int, num_frames: int) -> None:
        self.spec = spec
        self.type = spec.get("type", "image")
        self.crop = spec.get("crop", "cover" if self.type == "video" else "card")
        self.fx = float(spec.get("focus_x", 0.5))
        self.fy = float(spec.get("focus_y", 0.5))
        self.speed = float(spec.get("speed", 1.0))
        self.clip_start = float(spec.get("start_sec", 0.0))
        self.start_frame = start_frame
        self.num_frames = num_frames
        self.path = base_dir / spec["path"]
        self.card_img: np.ndarray | None = None
        self._cap: cv2.VideoCapture | None = None
        self._src_fps: float = 30.0
        self._total_src: int = 1
        self._cur_idx: int = -1
        self._last_comp: np.ndarray | None = None

        if self.type == "image":
            raw = cv2.imread(str(self.path))
            if raw is None:
                raise FileNotFoundError(f"Image not found: {self.path}")
            if self.crop == "cover":
                self.card_img = cover_crop_bgr(raw, W, H, self.fx, self.fy)
            elif self.crop == "fit":
                self.card_img = compose_fit_frame(raw)
            else:
                self.card_img = compose_card_frame(raw, self.fx, self.fy)
        elif not self.path.is_file():
            raise FileNotFoundError(f"Video not found: {self.path}")

    def _open(self) -> None:
        if self._cap is not None:
            return
        cap = cv2.VideoCapture(str(self.path))
        if not cap.isOpened():
            raise FileNotFoundError(f"Video not found: {self.path}")
        self._cap = cap
        self._src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        self._total_src = max(1, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)))
        start_idx = int(round(self.clip_start * self._src_fps)) % self._total_src
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_idx)
        self._cur_idx = start_idx - 1

    def close(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        self._last_comp = None

    def get_frame(self, local_f: int) -> np.ndarray:
        if self.type == "image":
            assert self.card_img is not None
            prog = local_f / max(1, self.num_frames)
            scale = 1.0 + 0.045 * prog
            cx, cy = W / 2.0, H * 0.44
            M = np.array([[scale, 0.0, cx * (1.0 - scale)], [0.0, scale, cy * (1.0 - scale)]], dtype=np.float64)
            return cv2.warpAffine(self.card_img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

        self._open()
        assert self._cap is not None
        src_t = self.clip_start + (local_f / FPS) * self.speed
        target_idx = int(round(src_t * self._src_fps)) % self._total_src

        if target_idx == self._cur_idx and self._last_comp is not None:
            return self._last_comp.copy()

        # Rewind only if loop wrapped around or huge jump
        if target_idx < self._cur_idx or target_idx > self._cur_idx + 12:
            self._cap.set(cv2.CAP_PROP_POS_FRAMES, target_idx)
            self._cur_idx = target_idx - 1

        fr = None
        while self._cur_idx < target_idx:
            ok, got = self._cap.read()
            if not ok:
                # Wrap cleanly to start
                self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, got = self._cap.read()
                if not ok:
                    break
                self._cur_idx = 0
            else:
                self._cur_idx += 1
            fr = got

        if fr is not None:
            self._last_comp = (
                cover_crop_bgr(fr, W, H, self.fx, self.fy)
                if self.crop == "cover"
                else compose_fit_frame(fr)
            )
        if self._last_comp is None:
            raise RuntimeError(f"Zero frames decoded from {self.path}")
        return self._last_comp.copy()


def render_short(spec: dict[str, Any], default_words: list[dict[str, Any]] | None, base_dir: Path, default_voice: Path, bgm_wav: Path) -> None:
    sid = spec["id"]
    out_mp4 = base_dir / spec["output"]
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path("/tmp/vox_shorts_v4_tmp")
    tmp_dir.mkdir(parents=True, exist_ok=True)

    if spec.get("voice_wav"):
        voice_wav = base_dir / spec["voice_wav"]
        start, end = 0.0, None
    else:
        voice_wav = default_voice
        start, end = float(spec["start_sec"]), float(spec["end_sec"])

    loop_mode = bool(spec.get("loop_mode", True))
    aud_wav = tmp_dir / f"{sid}.wav"
    aud_dur = build_audio_clip(voice_wav, bgm_wav, start, end, float(spec.get("bgm_offset_sec", 0.0)), aud_wav, loop_mode=loop_mode)
    total_frames = round(aud_dur * FPS)

    if spec.get("whisper_words"):
        words_raw = json.loads((base_dir / spec["whisper_words"]).read_text(encoding="utf-8"))
        clip_words = [{"start": w["start"], "end": w["end"], "word": w["word"].strip()} for w in words_raw if w["word"].strip()]
    else:
        assert default_words is not None and end is not None
        clip_words = [
            {"start": w["start"] - start, "end": w["end"] - start, "word": w["word"].strip()}
            for w in default_words
            if w["end"] > start and w["start"] < end and w["word"].strip()
        ]
    groups = chunk_captions(clip_words, max_chars=int(spec.get("max_caption_chars", 18)))

    media_specs = spec.get("media") or [{"type": "image", "crop": "card", **s} for s in spec["slides"]]
    explicit_durs = [m.get("dur_sec") for m in media_specs]
    if all(d is not None for d in explicit_durs):
        raw_frames = [max(24, round(float(d) * FPS)) for d in explicit_durs]
        scale_f = total_frames / sum(raw_frames)
        seg_frames = [max(18, int(round(fr * scale_f))) for fr in raw_frames]
        seg_frames[-1] += total_frames - sum(seg_frames)
    else:
        base_f = total_frames // len(media_specs)
        seg_frames = [base_f] * len(media_specs)
        seg_frames[-1] += total_frames - sum(seg_frames)

    segments: list[MediaSegment] = []
    cur_f = 0
    for mspec, nfr in zip(media_specs, seg_frames):
        segments.append(MediaSegment(mspec, base_dir, cur_f, nfr))
        cur_f += nfr

    # Pre-render static/per-group text overlays ONCE (massive speedup!)
    font_cap = load_font(int(spec.get("caption_size", 56)), "ExtraBold")
    font_hdr = load_font(42, "ExtraBold")
    font_wm = load_font(24, "SemiBold")
    font_cta = load_font(30, "ExtraBold")

    wm_patch = make_text_patch((W // 2, 152), "@SOBAVISEIRA", font_wm, fill=(248, 248, 252, 205), shadow_alpha=155, blur_r=5, offset_y=2)
    hook_text = spec.get("hook_banner", "").upper()
    hook_dur = float(spec.get("hook_banner_sec", 2.3))
    hook_patch = make_pill_patch(285, hook_text, font_hdr, (225, 6, 0, 238), (255, 255, 255, 255), pad_x=30, half_h=38, radius=14) if hook_text else None
    cta_text = spec.get("cta_prompt", "").upper()
    cta_start_t = aud_dur - float(spec.get("cta_tail_sec", 3.0)) if cta_text else aud_dur + 99
    cta_patch = make_pill_patch(1117, cta_text, font_cta, (212, 175, 55, 235), (10, 12, 16, 255), pad_x=26, half_h=31, radius=12) if cta_text else None
    cap_patches = [
        make_text_patch((W // 2, CAPTION_Y), g[2], font_cap, fill=(255, 255, 255, 255), shadow_alpha=185, blur_r=8, offset_y=4)
        for g in groups
    ]
    scrim = make_scrim_slice(CAPTION_Y)

    ff_cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-nostats", "-threads", "2",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-",
        "-i", str(aud_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        "-t", f"{aud_dur:.4f}",
        str(out_mp4),
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    seg_idx = 0
    g_idx = 0
    n_video = sum(1 for m in media_specs if m.get("type") == "video")
    try:
        for f in range(total_frames):
            t = f / FPS
            while seg_idx < len(segments) - 1 and f >= segments[seg_idx].start_frame + segments[seg_idx].num_frames:
                segments[seg_idx].close()
                seg_idx += 1
            seg = segments[seg_idx]
            local_f = f - seg.start_frame
            frame = seg.get_frame(local_f)

            if seg_idx > 0 and local_f == 0:
                frame = np.clip(frame.astype(np.float32) * 0.85 + 255.0 * 0.15, 0, 255).astype(np.uint8)

            apply_scrim(frame, scrim)
            blit_patch(frame, wm_patch)

            if hook_patch is not None and t <= hook_dur:
                alpha_s = 1.0 if t < hook_dur - 0.35 else max(0.0, (hook_dur - t) / 0.35)
                blit_patch(frame, hook_patch, alpha_s)

            if cta_patch is not None and t >= cta_start_t:
                blit_patch(frame, cta_patch)

            while g_idx < len(groups) - 1 and t > groups[g_idx][1]:
                g_idx += 1
            if groups and groups[g_idx][0] <= t <= groups[g_idx][1]:
                blit_patch(frame, cap_patches[g_idx])

            proc.stdin.write(frame.tobytes())
    finally:
        for seg in segments:
            seg.close()

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg failed for Short {sid} (exit={rc})")
    print(f"[SHORT V4 OK] {out_mp4} | {aud_dur:.2f}s | {total_frames}f | cuts={len(segments)} ({n_video} video) | loop={loop_mode} | font=InterExtraBold | caption_y={CAPTION_Y}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Generic Sob a Viseira 9:16 Shorts V4 builder.")
    ap.add_argument("--plan", type=Path, required=True)
    args = ap.parse_args()

    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    base_dir = Path(plan["episode_dir"])
    default_voice = base_dir / plan["voice_clean"] if plan.get("voice_clean") else base_dir
    bgm_wav = base_dir / plan["bgm_bed"]
    default_words = json.loads((base_dir / plan["whisper_words"]).read_text(encoding="utf-8")) if plan.get("whisper_words") else None
    for spec in plan["shorts"]:
        render_short(spec, default_words, base_dir, default_voice, bgm_wav)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
