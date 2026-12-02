# EP01 Opening Hook Validation Report (`hookscore.py`)

> **Tool Executed:** `/home/antigravity/f1-channel-factory/.venv/bin/python /home/antigravity/f1-channel-factory/skills/youtube-agent-skill/skills/yt-script/hookscore.py --hook '...' --json`  
> **Raw CLI Output Log:** [hookscore_report.json](file:///home/antigravity/f1-channel-factory/episodes/EP01/02_script/hookscore_report.json)

---

## 1. Tested Hook Candidates (EN-Parallel + PT-BR Master)

| ID | Target Formula | EN Verdict | EN Band | Properties (`SPEC / ADDR / STAK / CURI / BREV`) | EN-Parallel Hook |
|---|---|---:|---|---|---|
| **`H4` (WINNER)** | **The Mistake + Question** | **86** | **STRONG** | `100 / 76 / 88 / 100 / 100` | *"You watched Red Bull lose the 2024 title, but almost nobody saw the 285-point cost behind £76M in exits—why?"* |
| `H1` | Contrarian Flip + Statistic | **73** | **STRONG** | `91 / 76 / 62 / 76 / 100` | *"You think F1 teams waste money on cars, but Red Bull and McLaren paid $120M just to fire 3 people—why?"* |
| `H3` | The Receipt | 71 | WORKABLE | `96 / 76 / 62 / 59 / 100` | *"When you add up Horner, Pérez, and Ricciardo, F1 teams lost $120M in severance without 1 lap—how did that happen?"* |
| `H2` | Statistic + Contrarian Flip | 64 | WORKABLE | `91 / 96 / 36 / 93 / 100` | *"If you think £76M buys an F1 title car, you missed what Red Bull actually paid to fire 1 boss—why?"* |
| `H5` | Someone Else's Result | 52 | WEAK | `96 / 26 / 62 / 59 / 100` | *"Christian Horner walked away with £76M from Red Bull while Pérez and Ricciardo cost $38M more—what do the filings reveal?"* |

*(Note: Upstream `hookscore.py` uses English/ASCII regexes for `ADDRESS` (`you/your`), `STAKES`, and `CURIOSITY`, so PT-BR strings score 38–42 natively. Parallel EN evaluation is the canonical scoring method per `brand/voice.md`.)*

---

## 2. Selected Opening Hook (`H4` — Verdict `86 / STRONG`)

- **PT-BR Opening (Sentence 1 of `script_ptbr.md`):**
  > *"Você viu a Red Bull perder o título de construtores de 2024, mas quase ninguém viu o prejuízo de 285 pontos por trás de 76 milhões de libras em demissões — por quê?"*
- **EN-Parallel Opening (Sentence 1 of `script_en_ref.md`):**
  > *"You watched Red Bull lose the 2024 title, but almost nobody saw the 285-point cost behind £76M in exits—why?"*

### Why `H4` Wins
1. **Perfect 100/100 on 3 of 5 Dimensions:** `SPECIFICITY: 100` (`2024`, `285-point`, `£76M`), `CURIOSITY: 100` (`but`, `almost`, `nobody`, `why?`), `BREVITY: 100` (`20` words — spoken in ~8 seconds).
2. **Direct Second-Person Address (`ADDRESS: 76`):** Opens immediately with `"You watched..."` / `"Você viu..."` inside word 1.
3. **High Financial & Sporting Stakes (`STAKES: 88`):** Connects losing the championship (`lose`) directly to the `285-point` gap and `£76M` severance bill.
4. **Follows All 5 `hooks.json` Core Rules:** Confirms title click immediately, single unified thesis, concrete numbers, paired with a `card_financeiro` visual proof receipt inside the first 15 seconds, zero channel intro or subscribe pitch.
