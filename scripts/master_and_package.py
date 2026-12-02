#!/usr/bin/env python3
"""
Fórmula Contada — M6 Mastering, 3x Vertical Shorts (9:16), Direction Table & SEO Metadata
1. Concatenates all 36 rendered 16:9 chunks (1920x1080, 30fps CFR).
2. Builds continuous BGM bed + sample-accurate SFX bus, applies FFmpeg sidechain ducking
   so BGM ducks automatically under narration, and loudnorm-masters to -14 LUFS / -1.5 dBTP.
3. Muxes EP01_master_16x9.mp4 with soft subtitles and chapter metadata.
4. Renders 3 vertical 9:16 Shorts (1080x1920, 30-50s) via Remotion Shorts9x16 + mastered audio.
5. Generates direction_table.md, chapters.txt, EP01_subtitles.srt, and schema-valid seo_metadata.json.
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_RATE = 48000
FPS = 30


def run_cmd(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    res = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(
            f"Command failed ({res.returncode}): {' '.join(cmd)}\n"
            f"STDOUT:\n{res.stdout[-1500:]}\nSTDERR:\n{res.stderr[-1500:]}"
        )
    return res


def read_wav_float(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        n = wf.getnframes()
        raw = wf.readframes(n)
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch == 1:
        return np.stack([data, data], axis=1)
    return data.reshape(-1, ch)[:, :2]


def write_wav_float(path: Path, stereo: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(stereo, -0.98, 0.98) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def fmt_mmss(sec: float) -> str:
    s = int(max(0, round(sec)))
    return f"{s // 60:02d}:{s % 60:02d}"


def build_audio_buses(audio_manifest: dict[str, Any], total_dur: float, work_dir: Path) -> tuple[Path, Path]:
    total_samples = int(math.ceil(total_dur * SAMPLE_RATE))

    # 1. BGM continuous bed
    bgm_buf = np.zeros((total_samples, 2), dtype=np.float32)
    for stem in audio_manifest["bgm_stems"]:
        data = read_wav_float(ROOT / stem["path"])
        gain = 10.0 ** (float(stem["base_gain_db"]) / 20.0)
        start_idx = int(round(float(stem["start_sec"]) * SAMPLE_RATE))
        end_idx = min(total_samples, start_idx + len(data))
        if end_idx > start_idx:
            bgm_buf[start_idx:end_idx] += data[: end_idx - start_idx] * gain
    bgm_bed = work_dir / "bgm_bed.wav"
    write_wav_float(bgm_bed, bgm_buf)

    # 2. Sample-accurate SFX bus
    sfx_buf = np.zeros((total_samples, 2), dtype=np.float32)
    cache: dict[str, np.ndarray] = {}
    for ev in audio_manifest["sfx_events"]:
        p = str(ROOT / ev["path"])
        if p not in cache:
            cache[p] = read_wav_float(Path(p))
        data = cache[p]
        gain = 10.0 ** (float(ev["gain_db"]) / 20.0)
        start_idx = int(round(float(ev["at_sec"]) * SAMPLE_RATE))
        end_idx = min(total_samples, start_idx + len(data))
        if end_idx > start_idx:
            sfx_buf[start_idx:end_idx] += data[: end_idx - start_idx] * gain
    sfx_bus = work_dir / "sfx_bus.wav"
    write_wav_float(sfx_bus, sfx_buf)

    return bgm_bed, sfx_bus


def master_audio(voice_clean: Path, bgm_bed: Path, sfx_bus: Path, out_wav: Path) -> None:
    """Apply FFmpeg sidechain ducking (voice ducks BGM), mix SFX, and loudnorm to -14 LUFS."""
    filter_complex = (
        "[0:a]asplit=2[voice_main][voice_sc];"
        "[1:a][voice_sc]sidechaincompress=threshold=0.015:ratio=6:attack=20:release=350:makeup=1[bgm_ducked];"
        "[voice_main][bgm_ducked][2:a]amix=inputs=3:duration=first:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11[outa]"
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-i", str(voice_clean),
        "-i", str(bgm_bed),
        "-i", str(sfx_bus),
        "-filter_complex", filter_complex,
        "-map", "[outa]",
        "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
        str(out_wav),
    ])


def concat_video_chunks(chunks: list[Path], out_mp4: Path) -> None:
    list_file = out_mp4.parent / ".video_concat.txt"
    list_file.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in chunks) + "\n",
        encoding="utf-8",
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-threads", "2",
        "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-c", "copy",
        str(out_mp4),
    ])
    list_file.unlink(missing_ok=True)


def render_short(
    short_spec: dict[str, Any],
    words_all: list[dict[str, Any]],
    master_audio_wav: Path,
    out_mp4: Path,
) -> None:
    start_sec = float(short_spec["source_start_sec"])
    end_sec = float(short_spec["source_end_sec"])
    dur = round(end_sec - start_sec, 3)

    # Slice and re-zero words for this Short
    short_words = []
    for w in words_all:
        if w["end"] >= start_sec and w["start"] <= end_sec:
            s = max(0.0, round(w["start"] - start_sec, 4))
            e = min(dur, max(s + 0.05, round(w["end"] - start_sec, 4)))
            short_words.append({
                "word": w["word"],
                "start": s,
                "end": e,
                "scene_id": w["scene_id"],
            })

    props = {
        "hook_banner": short_spec["hook_banner"],
        "accent_badge": short_spec["accent_badge"],
        "media_type": "none",
        "media_metric": short_spec["media_metric"],
        "media_headline": short_spec["media_headline"],
        "media_sublabel": short_spec["media_sublabel"],
        "watermark": "@FormulaContada",
        "caption_font_px": 60,
        "caption_window_words": 4,
        "duration_sec": dur,
        "words": short_words,
    }

    remotion_dir = ROOT / "templates" / "remotion"
    with tempfile.TemporaryDirectory(prefix="fc_short_") as td:
        props_file = Path(td) / "short_props.json"
        vid_only = Path(td) / "short_video.mp4"
        aud_slice = Path(td) / "short_audio.wav"
        props_file.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")

        # 1. Render vertical 9:16 video via Remotion Shorts9x16
        run_cmd([
            str(remotion_dir / "node_modules" / ".bin" / "remotion"),
            "render",
            "src/index.ts",
            "Shorts9x16",
            str(vid_only),
            f"--props={props_file}",
            "--concurrency=1",
            "--codec=h264",
            "--pixel-format=yuv420p",
            "--browser-executable=/usr/bin/google-chrome",
            "--log=error",
        ], cwd=remotion_dir)

        # 2. Slice mastered audio & loudnorm to -14 LUFS
        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-threads", "2",
            "-ss", f"{start_sec:.4f}", "-t", f"{dur:.4f}",
            "-i", str(master_audio_wav),
            "-af", "afade=t=in:st=0:d=0.12,afade=t=out:st=" + f"{max(0.0, dur - 0.25):.3f}" + ":d=0.25,loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
            str(aud_slice),
        ])

        # 3. Mux final 9:16 Short
        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-threads", "2",
            "-i", str(vid_only),
            "-i", str(aud_slice),
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SAMPLE_RATE), "-ac", "2",
            "-shortest",
            "-movflags", "+faststart",
            str(out_mp4),
        ])


def build_direction_table(
    scenes: list[dict[str, Any]],
    timing_by_id: dict[str, dict[str, Any]],
    out_md: Path,
) -> None:
    lines = [
        "# Tabela de Direção — EP01 (Fórmula Contada)",
        "",
        "**Episódio:** A Demissão de R$ 600M na F1: Horner, Pérez e Ricciardo  ",
        "**Canal:** Fórmula Contada  ",
        "**Formato:** 1920x1080 • 30fps CFR • -14 LUFS • 100% FOM-Free",
        "",
        "| # | Tempo | Capítulo | Palavra-chave de Corte | A/B-Roll | Motor / Template | O que aparece na tela | SFX / BGM |",
        "|---:|---|---|---|---|---|---|---|",
    ]
    for s in sorted(scenes, key=lambda x: x["chunk_index"]):
        st = timing_by_id[s["scene_id"]]
        t_range = f"`{fmt_mmss(st['start_sec'])}–{fmt_mmss(st['end_sec'])}`"
        sfx_list = ", ".join(c["sfx_type"] for c in s.get("sfx_cues", [])) or "—"
        bgm = s.get("bgm_track", "—")
        vis = s["visual_summary"].replace("|", "/")
        kw = s["cut_keyword"].replace("|", "/")
        lines.append(
            f"| {s['chunk_index']:02d} | {t_range} | `{s['chapter']}` | {kw} | {s['a_b_roll']} | `{s['engine']}:{s['template_id']}` | {vis} | SFX: `{sfx_list}` • BGM: `{bgm}` |"
        )
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    episode_id = sys.argv[1] if len(sys.argv) > 1 else "EP01"
    ep_dir = ROOT / "episodes" / episode_id
    plan = json.loads((ep_dir / "02_script" / "scene_plan.json").read_text(encoding="utf-8"))
    ts = json.loads((ep_dir / "03_audio" / "timestamps.json").read_text(encoding="utf-8"))
    audio_manifest = json.loads((ep_dir / "03_audio" / "audio_manifest.json").read_text(encoding="utf-8"))
    titles_tested = json.loads((ep_dir / "01_package" / "titles_tested.json").read_text(encoding="utf-8"))

    scenes = sorted(plan["scenes"], key=lambda x: x["chunk_index"])
    timing_by_id = {st["scene_id"]: st for st in ts["scene_timings"]}

    chunks_dir = ep_dir / "04_chunks"
    final_dir = ep_dir / "05_final"
    final_dir.mkdir(parents=True, exist_ok=True)

    chunk_paths = [chunks_dir / f"chunk_{s['chunk_index']:02d}_{s['scene_id']}.mp4" for s in scenes]
    missing = [p.name for p in chunk_paths if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing rendered chunks: {missing[:5]} (total {len(missing)})")

    master_mp4 = final_dir / f"{episode_id}_master_16x9.mp4"
    master_wav_saved = ep_dir / "03_audio" / "master_mix.wav"
    srt_src = ep_dir / "03_audio" / "subtitles.srt"
    srt_dst = final_dir / f"{episode_id}_subtitles.srt"
    shutil.copy2(srt_src, srt_dst)
    total_dur = float(ts["duration_sec"])

    if master_mp4.exists() and master_mp4.stat().st_size > 1_000_000 and master_wav_saved.exists():
        print(f"[M6] SKIP Master 16:9 (already exists: {master_mp4.stat().st_size / (1024*1024):.1f} MB)", flush=True)
    else:
        print(f"[M6] Mastering {len(chunk_paths)} chunks + audio for {episode_id}...", flush=True)
        with tempfile.TemporaryDirectory(prefix="fc_master_") as td:
            work = Path(td)
            video_concat = work / "video_concat.mp4"
            concat_video_chunks(chunk_paths, video_concat)

            bgm_bed, sfx_bus = build_audio_buses(audio_manifest, total_dur, work)
            master_wav = work / "audio_master.wav"
            master_audio(ROOT / audio_manifest["voice_clean"], bgm_bed, sfx_bus, master_wav)
            shutil.copy2(master_wav, master_wav_saved)

            run_cmd([
                "ffmpeg", "-y", "-v", "error", "-threads", "2",
                "-i", str(video_concat),
                "-i", str(master_wav),
                "-i", str(srt_dst),
                "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-ar", str(SAMPLE_RATE), "-ac", "2",
                "-c:s", "mov_text", "-metadata:s:s:0", "language=por",
                "-shortest",
                "-movflags", "+faststart",
                str(master_mp4),
            ])
            print(f"[M6] Master 16:9 ready -> {master_mp4.name} ({master_mp4.stat().st_size / (1024*1024):.1f} MB)", flush=True)

    # Render 3 Vertical Shorts (30–50s each)
    def span_for_chunks(c_start: int, c_end: int) -> tuple[float, float]:
        s_id = scenes[c_start - 1]["scene_id"]
        e_id = scenes[c_end - 1]["scene_id"]
        st = float(timing_by_id[s_id]["start_sec"])
        en = float(timing_by_id[e_id]["end_sec"])
        if en - st > 48.0:
            en = st + 46.0
        elif en - st < 32.0:
            en = min(total_dur, st + 36.0)
        return round(st, 3), round(en, 3)

    sh1_s, sh1_e = span_for_chunks(1, 3)
    sh2_s, sh2_e = span_for_chunks(21, 22)
    sh3_s, sh3_e = span_for_chunks(27, 29)

    shorts_specs = [
        {
            "short_id": "EP01_S01",
            "title_pt_br": "A Demissão de R$ 600 Milhões na F1 #f1 #shorts",
            "title_en_dub": "The $120M Cost of Getting Fired in F1 #f1 #shorts",
            "source_start_sec": sh1_s,
            "source_end_sec": sh1_e,
            "duration_sec": round(sh1_e - sh1_s, 3),
            "hook_line": "76 milhões de libras por UMA única demissão na Fórmula 1.",
            "hook_banner": "A DEMISSÃO DE R$ 600 MILHÕES NA F1",
            "accent_badge": "UK COMPANIES HOUSE",
            "media_metric": "£76,027M",
            "media_headline": "Horner, Pérez e Ricciardo: US$ 120M+ sem uma peça nova na pista",
            "media_sublabel": "FÓRMULA CONTADA • BASTIDORES F1",
            "hashtags": ["#f1", "#formula1", "#redbullracing", "#bastidoresf1", "#shorts"],
            "file_path": f"episodes/{episode_id}/05_final/{episode_id}_short_01_horner_600m.mp4",
        },
        {
            "short_id": "EP01_S02",
            "title_pt_br": "348 km/h Igual ao Verstappen... Mas 1,44s Mais Lento #f1",
            "title_en_dub": "Same 348 km/h Top Speed as Verstappen... 1.44s Slower #f1",
            "source_start_sec": sh2_s,
            "source_end_sec": sh2_e,
            "duration_sec": round(sh2_e - sh2_s, 3),
            "hook_line": "Mesma velocidade máxima na reta, mas 1,440s perdidos nas curvas.",
            "hook_banner": "348 KM/H IGUAL... MAS 1,44s MAIS LENTO",
            "accent_badge": "TELEMETRIA OPENF1",
            "media_metric": "+1,440s",
            "media_headline": "Verstappen vs. Pérez no GP do México 2024: onde o tempo sumiu",
            "media_sublabel": "FÓRMULA CONTADA • DADOS REAIS",
            "hashtags": ["#f1", "#telemetria", "#verstappen", "#sergioperez", "#shorts"],
            "file_path": f"episodes/{episode_id}/05_final/{episode_id}_short_02_perez_telemetria.mp4",
        },
        {
            "short_id": "EP01_S03",
            "title_pt_br": "US$ 18 Milhões Para NÃO Correr na F1 #f1 #mclaren",
            "title_en_dub": "Paid $18 Million NOT to Drive in F1 #f1 #mclaren",
            "source_start_sec": sh3_s,
            "source_end_sec": sh3_e,
            "duration_sec": round(sh3_e - sh3_s, 3),
            "hook_line": "A McLaren pagou US$ 18 milhões para Ricciardo sair — e foi campeã.",
            "hook_banner": "US$ 18 MILHÕES PARA NÃO CORRER NA F1",
            "accent_badge": "CONTRATO F1",
            "media_metric": "US$ 18M",
            "media_headline": "O acordo que abriu espaço para Piastri e deu o título de 2024 à McLaren",
            "media_sublabel": "FÓRMULA CONTADA • HISTÓRIAS F1",
            "hashtags": ["#f1", "#mclaren", "#ricciardo", "#piastri", "#shorts"],
            "file_path": f"episodes/{episode_id}/05_final/{episode_id}_short_03_ricciardo_mclaren.mp4",
        },
    ]

    import concurrent.futures

    def render_short_if_needed(sp: dict[str, Any]) -> None:
        out_short = ROOT / sp["file_path"]
        if out_short.exists() and out_short.stat().st_size > 200_000:
            print(f"[M6] SKIP Short {sp['short_id']} (already exists: {out_short.stat().st_size / (1024*1024):.1f} MB)", flush=True)
            return
        print(f"[M6] Rendering Short {sp['short_id']} ({sp['duration_sec']:.1f}s) -> {out_short.name}...", flush=True)
        render_short(sp, ts["words"], master_wav_saved, out_short)
        print(f"[M6] OK Short {sp['short_id']}", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(render_short_if_needed, sp) for sp in shorts_specs]
        for fut in concurrent.futures.as_completed(futs):
            fut.result()

    # Build Direction Table
    build_direction_table(scenes, timing_by_id, final_dir / "direction_table.md")

    # Build YouTube Chapters (starting at 00:00, >= 10s apart)
    chapter_titles = {
        "01_hook": ("A Conta de R$ 600 Milhões", "The $120M Firing Bill"),
        "02_horner": ("Christian Horner e o Balanço de £76M", "Christian Horner and the £76M Filing"),
        "03_perez_telemetry": ("Sergio Pérez: A Telemetria de 1,440s", "Sergio Pérez: The 1.440s Telemetry Gap"),
        "04_ricciardo": ("Daniel Ricciardo: US$ 18M Para Não Correr", "Daniel Ricciardo: $18M Not to Race"),
        "05_irony_verdict": ("O Veredito Bilionário da F1", "F1's Billion-Dollar Verdict"),
    }
    chapters = []
    seen_ch = set()
    for s in scenes:
        ch = s["chapter"]
        if ch not in seen_ch:
            seen_ch.add(ch)
            st_sec = float(timing_by_id[s["scene_id"]]["start_sec"])
            if not chapters:
                st_sec = 0.0
            pt_t, en_t = chapter_titles.get(ch, (ch, ch))
            chapters.append({
                "timestamp": fmt_mmss(st_sec),
                "start_sec": round(st_sec, 3),
                "title_pt_br": pt_t,
                "title_en_dub": en_t,
            })

    (final_dir / "chapters.txt").write_text(
        "\n".join(f"{c['timestamp']} {c['title_pt_br']}" for c in chapters) + "\n",
        encoding="utf-8",
    )

    # Build SEO Metadata conforming strictly to schemas/seo_metadata.schema.json
    winner_title = titles_tested.get("winner", {}).get(
        "title", "A Demissão de R$ 600M na F1: Horner, Pérez e Ricciardo"
    )
    winner_score = float(titles_tested.get("winner", {}).get("score", 88))

    chapters_desc_pt = "\n".join(f"{c['timestamp']} {c['title_pt_br']}" for c in chapters)
    chapters_desc_en = "\n".join(f"{c['timestamp']} {c['title_en_dub']}" for c in chapters)

    seo_payload = {
        "episode_id": episode_id,
        "channel_name": "Fórmula Contada",
        "primary_language": "pt-BR",
        "dub_ready_languages": ["en-US"],
        "titles": {
            "pt_br": winner_title,
            "en_dub": "The $120M Cost of Getting Fired in F1: Horner, Pérez & Ricciardo",
            "selected_title_score": winner_score,
            "candidates": titles_tested.get("candidates", []),
        },
        "description": {
            "pt_br": (
                "Quanto custa demitir na Fórmula 1? Somando as rescisões de Christian Horner (£76,027M "
                "no UK Companies House), Sergio Pérez e Daniel Ricciardo, a conta ultrapassa R$ 600 milhões "
                "— sem colocar uma única peça nova na pista.\n\n"
                "Neste documentário do Fórmula Contada, cruzamos balanços financeiros oficiais, "
                "a classificação real do Mundial de Construtores 2024 (Jolpica-F1) e a telemetria "
                "do GP do México 2024 (OpenF1) para revelar o custo oculto das demissões na F1.\n\n"
                f"Capítulos:\n{chapters_desc_pt}\n\n"
                "Fontes: UK Companies House, OpenF1 API, Jolpica-F1 API, Wikimedia Commons (CC).\n"
                "#Formula1 #F1 #BastidoresF1 #FormulaContada #RedBullRacing"
            ),
            "en_dub": (
                "How much does getting fired in Formula 1 actually cost? Adding the buyouts of "
                "Christian Horner (£76.027M in UK Companies House), Sergio Pérez, and Daniel Ricciardo, "
                "the bill tops $120 million without bolting a single new part onto a car.\n\n"
                f"Chapters:\n{chapters_desc_en}\n\n"
                "Sources: UK Companies House, OpenF1 API, Jolpica-F1 API, Wikimedia Commons (CC).\n"
                "#Formula1 #F1 #RedBullRacing #McLaren"
            ),
        },
        "tags": {
            "pt_br": [
                "formula 1", "f1", "formula contada", "bastidores f1", "christian horner",
                "sergio perez", "daniel ricciardo", "red bull racing", "mclaren f1",
                "telemetria f1", "dinheiro na f1", "demissoes f1", "documentario f1",
            ],
            "en_dub": [
                "formula 1", "f1 documentary", "christian horner", "sergio perez",
                "daniel ricciardo", "red bull racing", "mclaren f1", "f1 telemetry",
                "f1 contracts", "f1 business",
            ],
        },
        "chapters": chapters,
        "thumbnail": {
            "concept": "Alto contraste editorial com Christian Horner, Sergio Pérez e Daniel Ricciardo sobre fundo carbono #0B0D10, selo vermelho #E10600 e destaque financeiro R$ 600M em dourado #D4AF37.",
            "text_overlay_pt_br": "R$ 600M",
            "text_overlay_en_dub": "$120M FIRED",
            "file_path": f"episodes/{episode_id}/01_package/{episode_id}_thumbnail.png",
            "width": 1280,
            "height": 720,
        },
        "shorts": [
            {
                "short_id": sp["short_id"],
                "title_pt_br": sp["title_pt_br"],
                "title_en_dub": sp["title_en_dub"],
                "source_start_sec": sp["source_start_sec"],
                "source_end_sec": sp["source_end_sec"],
                "duration_sec": sp["duration_sec"],
                "hook_line": sp["hook_line"],
                "hashtags": sp["hashtags"],
                "file_path": sp["file_path"],
            }
            for sp in shorts_specs
        ],
    }

    seo_path = final_dir / "seo_metadata.json"
    seo_path.write_text(json.dumps(seo_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[M6] Package complete -> {final_dir}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
