# sfx-bgm-rules.md — Fórmula Contada Audio Mixing, Ducking & Loudness Rules

> **Scope:** Authoritative audio engineering specification for all `Fórmula Contada` episodes (`16:9` Master and `9:16` Shorts).  
> **Reference Contracts:** `brand/style-guide.json` (`audio_defaults`), `schemas/audio_manifest.schema.json`.

---

## 1. Loudness & Delivery Standards

All final delivered audio tracks (both `EPXX_master_16x9_1080p.mp4` and `EPXX_short_0{1,2,3}.mp4`) MUST satisfy:

| Metric | Target | Acceptance Tolerance | Notes |
|---|---|---|---|
| **Integrated Loudness (I)** | **`-14.0 LUFS`** | `±1.0 LU` (`-15.0` to `-13.0 LUFS`) | YouTube native loudness normalization target |
| **Maximum True Peak (TP)** | **`<= -1.0 dBTP`** | Hard ceiling `-1.0 dBTP` | Pass `TP=-1.5` to FFmpeg `loudnorm` so AAC encoding inter-sample overshoot stays safely `<= -1.0 dBTP` |
| **Loudness Range (LRA)** | **`<= 11.0 LU`** | `7.0–11.0 LU` ideal | Keeps documentary narration punchy on mobile and desktop |
| **Delivery Codec & Rate** | `AAC-LC 192 kbps` | `48000 Hz`, `2 channels (stereo)` | Intermediate master stems stored as `48000 Hz`, `16-bit` or `24-bit` PCM WAV |

---

## 2. Pre-Master Gain Staging (Bus Levels)

Before running the final two-pass `loudnorm` pass, balance all buses to these exact reference targets:

1. **Voice Clean Stem (`epXX_voice_clean.wav`):**
   - Post-`deadair.py` trimmed narration (isolated stem for EN-dub readiness).
   - Pre-mix target: **`-16.0 LUFS`**, high-pass filter at `80 Hz` (removes sub rumble), subtle presence boost `+2 dB @ 3.5 kHz`, gentle `3:1` dynamics control.
2. **BGM Bed (Unducked — pauses & chapter transitions):**
   - **`-20 dB` to `-18 dB`** relative to voice (`~ -34 LUFS`). Audible tension and atmosphere during pauses without overpowering transitions.
3. **BGM Bed (Ducked — during active narration):**
   - **`-28 dB` to `-32 dB`** relative to voice (`~ -44 LUFS`), achieving **10–14 dB** of smooth, transparent gain reduction whenever the narrator speaks.
4. **SFX Cues:**
   - Transient peaks between **`-14 dBFS` and `-6 dBFS`** depending on SFX category (see Section 6). Never mask narrator consonant intelligibility (`2–5 kHz`).

---

## 3. Exact FFmpeg `sidechaincompress` Ducking Formula

Use FFmpeg's `sidechaincompress` filter so the BGM automatically ducks whenever the clean voice stem is active, and swells smoothly during chapter pauses:

```bash
# [0:a] = clean voice stem (48kHz stereo)
# [1:a] = stitched BGM bed (48kHz stereo, same or longer duration)
ffmpeg -threads 2 \
  -i ep01_voice_clean.wav \
  -i ep01_bgm_bed.wav \
  -filter_complex "\
[0:a]asplit=2[voice_main][voice_sc];\
[1:a]volume=-18dB[bgm_base];\
[bgm_base][voice_sc]sidechaincompress=threshold=0.02:ratio=8:attack=25:release=400:knee=2.82843:makeup=1[bgm_ducked];\
[voice_main][bgm_ducked]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[mix_vb]" \
  -map "[mix_vb]" -ar 48000 -ac 2 -c:a pcm_s16le mix_voice_bgm.wav
```

### Parameter Rationale
- **`threshold=0.02`** (`≈ -34 dBFS`): Triggers ducking immediately on speech onset while ignoring low-level room noise.
- **`ratio=8`**: Delivers clean 10–12 dB gain reduction during active narration.
- **`attack=25` (ms)**: Fast enough to protect the first syllable without audible click artifacts.
- **`release=400` (ms)**: Prevents pumping between words while allowing the BGM to breathe during chapter transitions (`>= 0.8s` gaps).
- **`knee=2.82843`**: Soft-knee curve for natural documentary feel.
- **`normalize=0` on `amix`**: Critical! Prevents FFmpeg `amix` from dividing input amplitudes by `N` (which would drop voice volume by `-6 dB`).

When mixing timed SFX events (`sfx_events[]` from `audio_manifest.json`), delay each SFX cue with `adelay=<ms>|<ms>,volume=<gain_db>dB` and sum with `[mix_vb]` via `amix=inputs=K:duration=first:dropout_transition=0:normalize=0` before the two-pass `loudnorm` stage.

---

## 4. Exact FFmpeg Two-Pass `loudnorm` Normalization Formula

Always use **two-pass linear `loudnorm`** (never single-pass dynamic normalization for final delivery) to guarantee exact `-14.0 LUFS` and `<= -1.0 dBTP` without pumping.

### Pass 1 — Measure Pre-Master Mix
```bash
ffmpeg -threads 2 -i mix_premaster.wav \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" \
  -f null -
```
Parse the JSON block from `stderr`: `input_i` (`<MI>`), `input_tp` (`<MTP>`), `input_lra` (`<MLRA>`), `input_thresh` (`<MTH>`), and `target_offset` (`<OFF>`).

### Pass 2 — Linear Apply
```bash
ffmpeg -threads 2 -i mix_premaster.wav \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=<MI>:measured_TP=<MTP>:measured_LRA=<MLRA>:measured_thresh=<MTH>:offset=<OFF>:linear=true:print_format=summary" \
  -ar 48000 -ac 2 -c:a pcm_s16le ep01_master_audio.wav
```

### Post-Encode Verification
After muxing `AAC 192 kbps` into the final MP4, re-measure with Pass 1 on the final MP4 and assert:
- `-15.0 <= input_i <= -13.0`
- `input_tp <= -1.0`

---

## 5. BGM Mood, BPM & Stem Switching Rules

| `bgm_track` ID | Mood & Instrumentation | BPM | Recommended Narrative Role |
|---|---|---|---|
| `bgm_investigation_dark` | Dark analog synth pulse, muted sub-bass, sparse percussion | `96–108` | Act 1 Hook & Act 2 corporate/contractual investigation |
| `bgm_financial_tension` | Muted piano ostinato, low bowed strings, subtle clock tick | `88–98` | Financial breakdowns, Companies House filings, buyout math |
| `bgm_telemetry_drive` | Rhythmic electronic arpeggio, crisp hi-hat pulse | `112–122` | Act 3 OpenF1 telemetry traces, lap comparisons, chart races |
| `bgm_irony_climax` | Sparse cinematic pad swell, warm resolution chord | `92–104` | Act 4 ironic twist, conclusion, and binary CTA |

### BGM Placement Rules
- **Instrumental only:** Zero vocals, zero lyrics, zero competing lead melodies in the `1–4 kHz` speech band.
- **Seamless loops:** All stems must loop cleanly without audible clicks.
- **Chapter-boundary switching:** Switch `bgm_track` only at chapter or act transitions using a `1.0–1.5s` crossfade (`acrossfade=d=1.2:c1=tri:c2=tri`).
- **Silence-for-impact:** Optional `0.8–1.5s` BGM dropout right before a shocking financial reveal or ironic twist.

---

## 6. SFX Taxonomy & Placement Rules

| `sfx_type` | Description | Peak Target | Usage |
|---|---|---|---|
| `team_radio_beep` | Synthesized dual-tone motorsport comms chirp (original, non-FOM) | `-12 dBFS` | Quotes, radio-style callouts, chapter transitions |
| `engine_bed_subtle` | Low-pass filtered procedural motorsport rumble | `-24 dBFS` | `2–4s` subtle texture under circuit maps and telemetry reveals |
| `riser_tension` | Filtered white-noise + sub sweep (`1.5–2.5s`) | `-10 dBFS` | Leading into major dollar/pound reveal or plot twist |
| `whoosh_transition` | Short directional air swipe (`0.25–0.45s`) | `-12 dBFS` | Scene cuts, lower-third entry, financial card slide |
| `cash_document_sting` | Crisp metallic/paper/chime accent | `-10 dBFS` | Highlighting financial gold figures (`£76.027M`, `$18M`, `R$ 600M`) |
| `stamp_impact` | Deep muted thud (`0.30s`) | `-8 dBFS` | Headline reveal, official filing stamp, `"DEMITIDO"` / `"FIRED"` callout |
| `telemetry_tick` | Subtle digital blip (`0.05s`) | `-16 dBFS` | Chart race bars, lap-by-lap counters, animated timelines |

- **Density cap:** Maximum 1–2 SFX cues per `10–20s` scene chunk (avoid sensory clutter).
- **Absolute timestamps:** All SFX events in `audio_manifest.json` MUST be anchored to post-trim absolute timestamps (`at_sec` matching `timestamps.json`).

---

## 7. Content ID Safety Policy

- **Zero official F1/FOM audio:** Never sample F1 TV broadcasts, official FIA/FOM team radio clips, or the Brian Tyler Formula 1 theme.
- **Zero copyrighted commercial music:** Never use commercial tracks that trigger YouTube Content ID claims or revenue sharing.
- **Mandatory provenance:** Every BGM stem and SFX file must be procedurally synthesized (Python/NumPy/FFmpeg), `CC0`, or verified royalty-free, and MUST be logged in `audio_manifest.json` with `"fom_free": true` and an explicit `"license"` string.
