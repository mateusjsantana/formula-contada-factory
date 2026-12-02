# Outlier Research Analysis — Fórmula Contada (EP01 Topic Selection)

> **Data Collection Method:** Live metadata extraction via `yt-dlp --flat-playlist -J` across 3 benchmark motorsport/F1 channels (`65` valid videos after filtering entries with `view_count: None`), analyzed with `youtube-agent-skill/skills/yt-viral/swipe.py --min 1.5 --json` on both raw (`collected.json`) and EN-normalized (`collected_en.json`) datasets.  
> **Raw Data:** [collected.json](file:///home/antigravity/f1-channel-factory/research/outliers/collected.json) | [collected_en.json](file:///home/antigravity/f1-channel-factory/research/outliers/collected_en.json) | [swipe_report.json](file:///home/antigravity/f1-channel-factory/research/outliers/swipe_report.json)

---

## 1. Channel Baseline Benchmarks

| Channel | Videos Analyzed | Median Views | Mean Views | Max Views | Median Duration | Duration Range | Primary Angle |
|---|---:|---:|---:|---:|---:|---|---|
| **`@ottohistorias_yt` (Otto Historias)** | 18 (all) | **327,000** | 338,944 | 764,000 | **563s (9m 23s)** | 481s–796s (8.0–13.3m) | F1 + Money, Luxury, Firings, Hidden Economics (PT-BR) |
| **`@Driver61` (Driver61)** | 25 | **1,200,000** | 1,761,600 | 6,400,000 | **1,120s (18m 40s)** | 599s–3,310s (10.0–55.2m) | Deep Motorsport Engineering, Telemetry & Extremes (EN) |
| **`@wearetherace` (THE RACE)** | 22 *(3 None filtered)* | **452,500** | 440,318 | 738,000 | **619s (10m 19s)** | 514s–911s (8.6–15.2m) | Paddock Analysis, Driver Market & Technical Breakdowns (EN) |

---

## 2. Top Verified Outliers (`swipe.py --min 1.5`)

Across all 65 collected videos, `swipe.py` identified **18 outliers (`>= 1.5x` channel median)**.

### 2.1 `@ottohistorias_yt` Outliers (Direct PT-BR Benchmark)

| Multiple | Views | Channel Median | Duration | `swipe.py` Formula | Video Title |
|---:|---:|---:|---:|---|---|
| **2.34x** | 764,000 | 327,000 | 510s (8m 30s) | `Unclassified` *(Luxury/Money)* | A Vida de LUXO de Kimi Antonelli *(EN: Inside the Luxury Life of Kimi Antonelli)* |
| **2.22x** | 727,000 | 327,000 | 646s (10m 46s) | `The Question` | How Much Has Lance Stroll's Father Spent on F1? |
| **1.83x** | 597,000 | 327,000 | 481s (8m 01s) | `The Question` | Why Haas Fired Esteban Ocon |
| **1.80x** | 588,000 | 327,000 | 796s (13m 16s) | `The Comparison` | Richest vs. Poorest F1 Drivers (Their True Stories) |
| **1.60x** | 523,000 | 327,000 | 600s (10m 00s) | `The Question` | Why almost all F1 drivers live in Monaco |
| **1.56x** | 510,000 | 327,000 | 517s (8m 37s) | `Unclassified` *(Luxury/Money)* | The Luxurious Life of Lawrence Stroll |

### 2.2 Cross-Channel Motorsport Outliers (`@Driver61` & `@wearetherace`)

| Multiple | Channel | Views | Median | `swipe.py` Formula | Video Title |
|---:|---|---:|---:|---|---|
| **5.33x** | Driver61 | 6,400,000 | 1,200,000 | `The Question` | Why This Genius Race Car Was Banned |
| **4.75x** | Driver61 | 5,700,000 | 1,200,000 | `Unclassified` | The Insane Genius of a Formula 1 Gearbox |
| **3.67x** | Driver61 | 4,400,000 | 1,200,000 | `The List` | 0 to 345mph in 3.7 Seconds |
| **3.42x** | Driver61 | 4,100,000 | 1,200,000 | `Unclassified` | The Insane Engineering of the World's Fastest Car |
| **2.83x** | Driver61 | 3,400,000 | 1,200,000 | `The Question` | What Happens to F1 Cars After Racing? |
| **2.58x** | Driver61 | 3,100,000 | 1,200,000 | `The Question` | How Formula 1 Cars Are Made |
| **2.33x** | Driver61 | 2,800,000 | 1,200,000 | `Unclassified` | So Genius It Makes Modern F1 Look STUPID! |
| **1.67x** | Driver61 | 2,000,000 | 1,200,000 | `Unclassified` | Man Builds Formula 1 Car at Home |

---

## 3. Extracted `@ottohistorias_yt` DNA & Pattern Synthesis

1. **Surgical Mid-Roll Runtime (`8:01–10:46`):**
   - `@ottohistorias_yt`'s median duration is **`563s` (9m 23s)**, and 5 of its 6 outliers sit between **8m 01s and 10m 46s**. This maximizes mid-roll ad inventory while keeping average view duration (AVD) high without padding.
2. **High-Contrast Financial + Firing Triggers:**
   - The top 4 `@ottohistorias_yt` outliers combine **extreme money** (*"How Much Has Lance Stroll's Father Spent on F1?"*, 2.22x; *"Richest vs. Poorest F1 Drivers"*, 1.80x) and **high-stakes F1 firings** (*"Why Haas Fired Esteban Ocon"*, 1.83x).
   - Non-F1 or generic gossip topics on the same channel underperform dramatically (*"A Queda da Nike"*: 10k views / `0.03x`; *"Why Hamilton and Leclerc Can't Stand Each Other"*: 10k views / `0.03x`). **Concrete financial receipts beat paddock gossip by >50x.**
3. **Dominant Hook Formulas (`swipe.py`):**
   - **`The Question`** (`Why...`, `How Much...`, `What Happens...`) accounts for the highest share of classified outliers across both `@ottohistorias_yt` and `@Driver61`.
   - **`The Comparison`** (`Richest vs. Poorest`) and **concrete numerical extremes** (`0 to 345mph in 3.7 Seconds`, `$3 Billion`, `$100 Million`) consistently drive click-through rate (CTR).
4. **The Blue-Ocean Gap (`@ottohistorias_yt` × `@Driver61`):**
   - `@ottohistorias_yt` nails **F1 money & firings** in PT-BR, but rarely integrates **forensic corporate filings** or **real lap telemetry**.
   - `@Driver61` and `@wearetherace` nail **engineering & telemetry**, but rarely package stories around **jaw-dropping severance economics** in a tight 9-minute documentary format.

---

## 4. Why EP01's Topic Is the #1 Blue-Ocean Outlier Choice

- **Selected EP01 Topic (PT-BR):** **"A Demissão de R$ 600 Milhões na F1: O Preço Real de Demitir Horner, Pérez e Ricciardo"**
- **EN-Parallel Reference:** *"The $120M Cost of Getting Fired in F1"*

### Strategic Fit Against Verified Outlier Data
1. **Stacks the Two Strongest `@ottohistorias_yt` Triggers Simultaneously:** Combines **extreme F1 money** (`R$ 600 milhões` / `£76.027M` / `$120M+`) with **high-profile F1 firings** (Christian Horner, Sergio Pérez, Daniel Ricciardo) — directly fusing the 2.22x financial trigger and 1.83x firing trigger.
2. **Primary-Document Receipts (Zero Gossip):** Anchored in **UK Companies House 2025 accounts filed in October 2026** disclosing Christian Horner's **£76.027M** total Red Bull exit package, paired with press-reported severance estimates for Sergio Pérez (`US$ 16–20M`) and Daniel Ricciardo (`US$ 18M`).
3. **Hard On-Track Telemetry Proof (`@Driver61` Edge):** Directly connects the severance bills to **OpenF1 2024 Mexico City GP Qualifying telemetry** (`session_key=9621`: VER `1:16.171` vs PER `1:17.611`, `+1.440s` cornering gap despite identical `348 km/h` top speed) and **Jolpica-F1 2024/2022 standings** (285-point VER–PER gap costing Red Bull P1→P3 WCC; 85-point NOR–RIC gap costing McLaren P4 WCC by 14 points).
4. **100% Zero-FOM Content ID Safe:** Every visual beat can be told through financial cards, Companies House document graphics, OpenF1 telemetry plots, Jolpica chart races, and CC-licensed Wikimedia editorial photography — zero official F1 broadcast footage required.
5. **Target Runtime Alignment:** Planned at **~9m 15s (`~555s`)**, landing right on `@ottohistorias_yt`'s `563s` median sweet spot.
