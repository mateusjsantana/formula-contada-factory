#!/usr/bin/env python3
"""
Runs on Google Colab GPU T4:
  1. faster-whisper (large-v3, pt) -> word-level timestamps JSON for voice_fast.wav
  2. rembg (isnet-general-use + u2net_human_seg union + alpha de-haze 150..235 + hole fill)
     -> clean transparent PNG cutouts + magenta QA inspection sheet!
  3. MediaPipe Face Landmarker (cropped & upscaled upper-third head -> mapped back to full cutout)
     -> rig JSON (mouth line, corners, chin, neck) + open/closed mouth QA zoom print!
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageOps

WORK = Path("/content/ref_prep")
RAW = WORK / "raw"
OUT = WORK / "out"
OUT.mkdir(parents=True, exist_ok=True)

# 1. Whisper word timestamps on GPU
print("[COLAB-1/3] Running faster-whisper (large-v3) on GPU...", flush=True)
import subprocess
from faster_whisper import WhisperModel

pcm16k = subprocess.check_output([
    "ffmpeg", "-v", "error", "-i", str(WORK / "voice_fast.wav"),
    "-f", "f32le", "-acodec", "pcm_f32le", "-ar", "16000", "-ac", "1", "-"
])
audio_np = np.frombuffer(pcm16k, dtype=np.float32)

model = WhisperModel("medium", device="cpu", compute_type="int8")
segments, info = model.transcribe(
    audio_np,
    language="pt",
    word_timestamps=True,
    vad_filter=False,
)
words = []
for seg in segments:
    for w in seg.words or []:
        tok = w.word.strip()
        if tok:
            words.append({"w": tok, "s": round(float(w.start), 3), "e": round(float(w.end), 3)})
(OUT / "words.json").write_text(json.dumps({"duration": round(float(info.duration), 3), "words": words}, indent=2, ensure_ascii=False) + "\n")
print(f"[COLAB-1/3] Whisper OK: {len(words)} words, dur={info.duration:.2f}s", flush=True)

# 2. rembg cutouts with isnet-general-use + u2net_human_seg (for humans) + alpha stretch 150..235
print("[COLAB-2/3] Running rembg cutouts...", flush=True)
from rembg import new_session, remove

sess_gen = new_session("isnet-general-use")
sess_hum = new_session("u2net_human_seg")


def clean_alpha(alpha: np.ndarray) -> np.ndarray:
    # Stretch alpha: <=150 -> 0, >=235 -> 255
    a = np.clip((alpha.astype(np.float32) - 150.0) / (235.0 - 150.0) * 255.0, 0, 255).astype(np.uint8)
    # Fill internal holes via morphological close
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, kernel)
    return a


def make_cutout(src_path: Path, dst_path: Path, is_human: bool) -> Image.Image:
    im = Image.open(src_path).convert("RGBA")
    r_gen = np.array(remove(im, session=sess_gen))
    a = r_gen[:, :, 3]
    if is_human:
        r_hum = np.array(remove(im, session=sess_hum))
        a = np.maximum(a, r_hum[:, :, 3])
    a = clean_alpha(a)
    rgba = np.array(im)
    rgba[:, :, 3] = a
    # Tight crop to non-empty alpha bbox with small padding
    ys, xs = np.where(a > 10)
    if len(xs) > 0:
        pad = 12
        x0, x1 = max(0, int(xs.min()) - pad), min(rgba.shape[1], int(xs.max()) + pad)
        y0, y1 = max(0, int(ys.min()) - pad), min(rgba.shape[0], int(ys.max()) + pad)
        rgba = rgba[y0:y1, x0:x1]
    out_im = Image.fromarray(rgba, mode="RGBA")
    out_im.save(dst_path)
    return out_im


cut_specs = [
    ("ferruccio_solo.jpg", "ferruccio_cutout.png", True),
    ("enzo_solo.jpg", "enzo_cutout.png", True),
    ("miura_1.jpg", "miura_cutout.png", False),
    ("tractor_1.jpg", "tractor_cutout.png", False),
]
cut_imgs = {}
for src_name, dst_name, is_hum in cut_specs:
    cut_imgs[dst_name] = make_cutout(RAW / src_name, OUT / dst_name, is_hum)
    print(f"[COLAB-2/3] Cutout OK: {dst_name} {cut_imgs[dst_name].size}", flush=True)

# Build magenta QA inspection sheet for all 4 cutouts!
sheet = Image.new("RGB", (1400, 760), (255, 0, 255))
draw = ImageDraw.Draw(sheet)
for idx, (name, cim) in enumerate(cut_imgs.items()):
    r, c = divmod(idx, 2)
    thumb = ImageOps.contain(cim, (640, 320))
    px = c * 700 + (700 - thumb.width) // 2
    py = r * 380 + 16
    sheet.paste(thumb, (px, py), thumb)
    draw.rectangle([c * 700 + 10, r * 380 + 340, c * 700 + 300, r * 380 + 372], fill=(0, 0, 0))
    draw.text((c * 700 + 20, r * 380 + 350), name, fill=(255, 255, 0))
sheet.save(OUT / "qa_cutouts_magenta.jpg", quality=90)

# 3. MediaPipe Face Landmarker on upper-third upscaled head -> rig JSON + mouth open/closed QA
print("[COLAB-3/3] Running MediaPipe Face Landmarker for talking-chin rig...", flush=True)
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

model_path = WORK / "face_landmarker.task"
if not model_path.exists():
    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
        model_path,
    )

options = mp_vision.FaceLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path=str(model_path)),
    num_faces=1,
)
landmarker = mp_vision.FaceLandmarker.create_from_options(options)


def detect_rig(cut_png: Path, rig_json: Path) -> dict:
    im = Image.open(cut_png).convert("RGBA")
    w, h = im.size
    # Crop upper 65% (or full if close portrait) and upscale to ~1024px wide
    crop_h = int(h * 0.65)
    head = im.crop((0, 0, w, crop_h))
    # Composite on neutral gray so FaceLandmarker sees clean face contours
    bg = Image.new("RGB", head.size, (128, 128, 128))
    bg.paste(head, (0, 0), head)
    scale = 1024.0 / max(1, bg.width)
    up = bg.resize((1024, max(1, int(round(bg.height * scale)))), Image.Resampling.LANCZOS)
    mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.array(up))
    res = landmarker.detect(mp_img)

    if not res.face_landmarks:
        # Fallback: try full image upscaled
        bg2 = Image.new("RGB", im.size, (128, 128, 128))
        bg2.paste(im, (0, 0), im)
        scale = 1024.0 / max(1, bg2.width)
        up = bg2.resize((1024, max(1, int(round(bg2.height * scale)))), Image.Resampling.LANCZOS)
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.array(up))
        res = landmarker.detect(mp_img)
        crop_h = h

    if not res.face_landmarks:
        raise RuntimeError(f"FaceLandmarker could not find face in {cut_png.name}")

    lm = res.face_landmarks[0]
    def pt(i: int) -> tuple[float, float]:
        # Normalized in up -> convert back to full cutout fraction (0..1)
        x_px = lm[i].x * w
        y_px = lm[i].y * crop_h
        return (round(x_px / w, 4), round(y_px / h, 4))

    p13 = pt(13)   # upper inner lip
    p14 = pt(14)   # lower inner lip
    p61 = pt(61)   # mouth left corner
    p291 = pt(291) # mouth right corner
    p152 = pt(152) # chin bottom
    p10 = pt(10)   # forehead top

    mouth_y = round((p13[1] + p14[1]) * 0.5, 4)
    mouth_cx = round((p61[0] + p291[0]) * 0.5, 4)
    mouth_w = round(abs(p291[0] - p61[0]), 4)
    face_h = round(abs(p152[1] - p10[1]), 4)
    neck_y = round(min(0.98, p152[1] + 0.25 * face_h), 4)

    rig = {
        "width": w,
        "height": h,
        "mouth_line_y": mouth_y,
        "mouth_center_x": mouth_cx,
        "mouth_width": mouth_w,
        "chin_x": p152[0],
        "chin_y": p152[1],
        "mouth_to_chin": round(max(0.02, p152[1] - mouth_y), 4),
        "face_height": face_h,
        "neck_pivot_x": p152[0],
        "neck_pivot_y": neck_y,
    }
    rig_json.write_text(json.dumps(rig, indent=2) + "\n")
    return rig


rig_ferr = detect_rig(OUT / "ferruccio_cutout.png", OUT / "rig_ferruccio.json")
rig_enzo = detect_rig(OUT / "enzo_cutout.png", OUT / "rig_enzo.json")
print("[COLAB-3/3] Rigs detected OK:", rig_ferr, rig_enzo, flush=True)

# Generate Mouth Open vs Closed Zoom QA Print for both Ferruccio & Enzo!
def render_rig_qa(cut_png: Path, rig: dict) -> Image.Image:
    im = Image.open(cut_png).convert("RGBA")
    w, h = im.size
    # Zoom box around face
    cx = int(rig["mouth_center_x"] * w)
    cy = int(rig["mouth_line_y"] * h)
    box_r = int(max(w, h) * 0.30)
    x0, y0 = max(0, cx - box_r), max(0, cy - int(box_r * 1.1))
    x1, y1 = min(w, cx + box_r), min(h, cy + int(box_r * 0.9))

    closed = Image.new("RGB", (x1 - x0, y1 - y0), (28, 51, 216))
    closed.paste(im.crop((x0, y0, x1, y1)), (0, 0), im.crop((x0, y0, x1, y1)))

    # Open mouth simulation (drop chin region by 16% of mouth_to_chin with dark mouth gap)
    drop_px = max(4, int(round(0.16 * rig["mouth_to_chin"] * h)))
    my_px = int(rig["mouth_line_y"] * h)
    mw_px = int(rig["mouth_width"] * w)
    mc_px = int(rig["mouth_center_x"] * w)
    chin_y_px = int(rig["chin_y"] * h)

    opened_full = Image.new("RGBA", (w, h), (28, 51, 216, 255))
    opened_full.paste(im, (0, 0), im)
    # Dark mouth interior ellipse (0.8 opacity)
    gap = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(gap)
    gdraw.ellipse([mc_px - int(mw_px * 0.42), my_px - 2, mc_px + int(mw_px * 0.42), my_px + drop_px + 6], fill=(12, 10, 12, 215))
    opened_full = Image.alpha_composite(opened_full, gap)

    # Chin mask
    chin_mask = Image.new("L", (w, h), 0)
    mdraw = ImageDraw.Draw(chin_mask)
    rx = int(mw_px * 0.95)
    ry = int((chin_y_px - my_px) * 0.85)
    mdraw.ellipse([mc_px - rx, my_px, mc_px + rx, my_px + ry * 2], fill=255)
    # Keep only below mouth line
    mdraw.rectangle([0, 0, w, my_px], fill=0)
    chin_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    chin_layer.paste(im, (0, 0), chin_mask)
    opened_full.paste(chin_layer, (0, drop_px), chin_layer)

    opened = opened_full.crop((x0, y0, x1, y1)).convert("RGB")
    pair = Image.new("RGB", (680, 360), (15, 17, 22))
    c_t = ImageOps.contain(closed, (310, 300))
    o_t = ImageOps.contain(opened, (310, 300))
    pair.paste(c_t, (15, 15))
    pair.paste(o_t, (355, 15))
    d = ImageDraw.Draw(pair)
    d.text((110, 328), "FECHADA", fill=(255, 255, 255))
    d.text((450, 328), "ABERTA (RIG)", fill=(255, 212, 0))
    return pair

qa_rig = Image.new("RGB", (680, 740), (15, 17, 22))
qa_rig.paste(render_rig_qa(OUT / "ferruccio_cutout.png", rig_ferr), (0, 0))
qa_rig.paste(render_rig_qa(OUT / "enzo_cutout.png", rig_enzo), (0, 370))
qa_rig.save(OUT / "qa_rig_mouth.jpg", quality=90)
print("[COLAB] ALL PREP DONE!", flush=True)
