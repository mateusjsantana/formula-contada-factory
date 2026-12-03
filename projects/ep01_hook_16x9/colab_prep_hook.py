#!/usr/bin/env python3
"""
Runs on Google Colab for EP01 Hook 16:9:
  1. faster-whisper (medium, pt) -> word-level timestamps JSON for hook_algenib.wav
  2. rembg (isnet-general-use + u2net_human_seg union + alpha de-haze 150..235 + hole fill)
     -> clean transparent PNG cutouts for Horner, Perez, Ricciardo, RB20 + magenta QA sheet!
  3. MediaPipe Face Landmarker -> rig JSON for Horner, Perez, Ricciardo!
"""

from __future__ import annotations

import json
import subprocess
import urllib.request
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageOps

WORK = Path("/content/hook_prep")
RAW = WORK / "raw"
OUT = WORK / "out"
OUT.mkdir(parents=True, exist_ok=True)

# 1. Whisper word timestamps
print("[COLAB-1/3] Running faster-whisper on hook_algenib.wav...", flush=True)
from faster_whisper import WhisperModel

pcm16k = subprocess.check_output([
    "ffmpeg", "-v", "error", "-i", str(WORK / "hook_algenib.wav"),
    "-f", "f32le", "-acodec", "pcm_f32le", "-ar", "16000", "-ac", "1", "-"
])
audio_np = np.frombuffer(pcm16k, dtype=np.float32)

model = WhisperModel("medium", device="cpu", compute_type="int8")
segments, info = model.transcribe(audio_np, language="pt", word_timestamps=True, vad_filter=False)
words = []
for seg in segments:
    for w in seg.words or []:
        tok = w.word.strip()
        if tok:
            words.append({"w": tok, "s": round(float(w.start), 3), "e": round(float(w.end), 3)})
(OUT / "words.json").write_text(json.dumps({"duration": round(float(info.duration), 3), "words": words}, indent=2, ensure_ascii=False) + "\n")
print(f"[COLAB-1/3] Whisper OK: {len(words)} words, dur={info.duration:.2f}s", flush=True)

# 2. rembg cutouts
print("[COLAB-2/3] Running rembg cutouts...", flush=True)
from rembg import new_session, remove

sess_gen = new_session("isnet-general-use")
sess_hum = new_session("u2net_human_seg")


def clean_alpha(alpha: np.ndarray) -> np.ndarray:
    a = np.clip((alpha.astype(np.float32) - 150.0) / (235.0 - 150.0) * 255.0, 0, 255).astype(np.uint8)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, kernel)
    return a


def make_cutout(src_path: Path, dst_path: Path, is_human: bool) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGBA")
    # Limit huge images to 1400px max side for fast clean matting
    im.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
    r_gen = np.array(remove(im, session=sess_gen))
    a = r_gen[:, :, 3]
    if is_human:
        r_hum = np.array(remove(im, session=sess_hum))
        a = np.maximum(a, r_hum[:, :, 3])
    a = clean_alpha(a)
    rgba = np.array(im)
    rgba[:, :, 3] = a
    ys, xs = np.where(a > 10)
    if len(xs) > 0:
        pad = 12
        x0, x1 = max(0, int(xs.min()) - pad), min(rgba.shape[1], int(xs.max()) + pad)
        y0, y1 = max(0, int(ys.min()) - pad), min(rgba.shape[0], int(ys.max()) + pad)
        rgba = rgba[y0:y1, x0:x1]
    out_im = Image.fromarray(rgba, mode="RGBA")
    out_im.save(dst_path)
    return out_im


specs = [
    ("horner_portrait.jpg", "horner_cutout.png", True),
    ("perez_portrait.jpg", "perez_cutout.png", True),
    ("ricciardo_portrait.jpg", "ricciardo_cutout.png", True),
    ("rb20_car.jpg", "rb20_cutout.png", False),
]
cut_imgs = {}
for src, dst, hum in specs:
    cut_imgs[dst] = make_cutout(RAW / src, OUT / dst, hum)
    print(f"[COLAB-2/3] Cutout OK: {dst} {cut_imgs[dst].size}", flush=True)

sheet = Image.new("RGB", (1400, 760), (255, 0, 255))
draw = ImageDraw.Draw(sheet)
for idx, (name, cim) in enumerate(cut_imgs.items()):
    r, c = divmod(idx, 2)
    thumb = ImageOps.contain(cim, (640, 320))
    sheet.paste(thumb, (c * 700 + (700 - thumb.width) // 2, r * 380 + 16), thumb)
    draw.rectangle([c * 700 + 10, r * 380 + 340, c * 700 + 320, r * 380 + 372], fill=(0, 0, 0))
    draw.text((c * 700 + 20, r * 380 + 350), name, fill=(255, 255, 0))
sheet.save(OUT / "qa_cutouts_magenta.jpg", quality=90)

# 3. MediaPipe Face Landmarker
print("[COLAB-3/3] Running MediaPipe Face Landmarker on Horner, Perez, Ricciardo...", flush=True)
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

model_path = WORK / "face_landmarker.task"
if not model_path.exists():
    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
        model_path,
    )
landmarker = mp_vision.FaceLandmarker.create_from_options(
    mp_vision.FaceLandmarkerOptions(base_options=mp_python.BaseOptions(model_asset_path=str(model_path)), num_faces=1)
)


def detect_rig(cut_png: Path) -> dict:
    im = Image.open(cut_png).convert("RGBA")
    w, h = im.size
    for frac in (0.70, 1.0):
        crop_h = int(h * frac)
        head = im.crop((0, 0, w, crop_h))
        bg = Image.new("RGB", head.size, (128, 128, 128))
        bg.paste(head, (0, 0), head)
        scale = 1024.0 / max(1, bg.width)
        up = bg.resize((1024, max(1, int(round(bg.height * scale)))), Image.Resampling.LANCZOS)
        res = landmarker.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.array(up)))
        if res.face_landmarks:
            lm = res.face_landmarks[0]
            def pt(i: int):
                return (round((lm[i].x * w) / w, 4), round((lm[i].y * crop_h) / h, 4))
            p13, p14, p61, p291, p152, p10 = pt(13), pt(14), pt(61), pt(291), pt(152), pt(10)
            my = round((p13[1] + p14[1]) * 0.5, 4)
            mcx = round((p61[0] + p291[0]) * 0.5, 4)
            mw = round(abs(p291[0] - p61[0]), 4)
            fh = round(abs(p152[1] - p10[1]), 4)
            return {
                "mouth_line_y": my,
                "mouth_center_x": mcx,
                "mouth_width": mw,
                "chin_x": p152[0],
                "chin_y": p152[1],
                "mouth_to_chin": round(max(0.02, p152[1] - my), 4),
                "neck_pivot_x": p152[0],
                "neck_pivot_y": round(min(0.98, p152[1] + 0.25 * fh), 4),
            }
    # Safe fallback if profile angle fails detection
    return {
        "mouth_line_y": 0.48, "mouth_center_x": 0.50, "mouth_width": 0.14,
        "chin_x": 0.50, "chin_y": 0.58, "mouth_to_chin": 0.10,
        "neck_pivot_x": 0.50, "neck_pivot_y": 0.68,
    }


rigs = {}
for k, fname in [("horner", "horner_cutout.png"), ("perez", "perez_cutout.png"), ("ricciardo", "ricciardo_cutout.png")]:
    rigs[k] = detect_rig(OUT / fname)
    print(f"[COLAB-3/3] Rig {k}: {rigs[k]}", flush=True)
(OUT / "rigs.json").write_text(json.dumps(rigs, indent=2) + "\n")
print("[COLAB] HOOK PREP DONE!", flush=True)
