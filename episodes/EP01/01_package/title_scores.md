# EP01 Title & Thumbnail Scorecard (`title.py`)

> **Tool Executed:** `/home/antigravity/f1-channel-factory/.venv/bin/python /home/antigravity/f1-channel-factory/skills/youtube-agent-skill/skills/yt-package/title.py --title '...' --thumb '...' --json`  
> **Raw CLI Output Log:** [titles_tested.json](file:///home/antigravity/f1-channel-factory/episodes/EP01/01_package/titles_tested.json)

---

## 1. Tested Candidates (PT-BR Master + EN-Dub Parallel)

| ID | PT-BR Title (`len`) | PT-BR Thumb | PT Score | EN-Parallel Title (`len`) | EN Thumb | EN Score | EN Issues | Duplicate Words |
|---|---|---|---:|---|---|---:|---|---|
| **`C1_WINNER`** | **A Demissão de R$ 600M na F1: Horner, Pérez e Ricciardo** (`54`) | **`£76M FORA`** | **100** | **The $120M Cost of Getting Fired in F1** (`37`) | **`£76M EXIT`** | **100** | **0** | **0** |
| `C2` | Por Que a F1 Gastou R$ 600M Para Demitir 3 Nomes? (`49`) | `SEM CORRER` | 100 | Why Did F1 Pay $120M to Fire 3 Stars? (`37`) | `ZERO LAPS` | 100 | 0 | 0 |
| `C3` | O Preço Real de Demitir Horner, Pérez e Ricciardo (R$ 600M) (`59`) | `CONTA REAL` | 84 | The Real Price of Firing Horner, Pérez & Ricciardo ($120M) (`58`) | `PAID TO GO` | 100 | 1 (`mobile`) | 1 in PT (`real`) |
| `C4` | £76M Para Sair: A Demissão Mais Cara da F1 (`42`) | `HORNER FORA` | 100 | £76M to Leave: Inside F1's Costliest Exit (`41`) | `ZERO RACES` | 100 | 1 (`mobile`) | 0 |
| `C5` | Quanto Custa Demitir um Piloto na F1? (Conta de R$ 600M) (`56`) | `MULTA REAL` | 100 | What Does Firing an F1 Driver Cost? ($120M) (`43`) | `NO SEAT` | 100 | 1 (`mobile`) | 0 |
| `C6` | 3 Demissões, R$ 600 Milhões: O Lado Oculto da F1 (`48`) | `FORA DO GRID` | 98 | 3 Firings, $120M: F1's Hidden Exit Bills (`40`) | `PAID OUT` | 100 | 0 | 0 |
| `C7` | Red Bull Pagou £76M Para Demitir Horner — E Mais 2 Contas (`57`) | `R$ 600M` | 100 | Red Bull Paid £76M to Fire Horner — Plus 2 More (`47`) | `$120M BILL` | 100 | 1 (`mobile`) | 0 |

---

## 2. Winning Package Selection (`C1_WINNER`)

- **PT-BR Title:** `A Demissão de R$ 600M na F1: Horner, Pérez e Ricciardo` (`54` chars — desktop-safe `<= 60`, core hook `"A Demissão de R$ 600M na F1: Horner,"` lands inside the first 40 chars on mobile feeds).
- **PT-BR Thumbnail Text:** `£76M FORA` (`2` words, zero duplicate content words with title).
- **EN-Parallel Title:** `The $120M Cost of Getting Fired in F1` (`37` chars — strictly `<= 40` mobile-safe, **`100/100`** on `title.py`, **0 issues**).
- **EN-Parallel Thumbnail Text:** `£76M EXIT` (`2` words, zero duplicate content words with title).

### Why `C1_WINNER` Beats the Field
1. **Complementary Math (Title + Thumbnail Pairing):** The title states the combined 3-person total (`R$ 600M` / `$120M`), while the thumbnail drops the single-executive shock number from UK Companies House (`£76M FORA` / `£76M EXIT`). Zero word overlap, maximum curiosity gap.
2. **Name Recognition in PT-BR:** Explicitly naming `Horner, Pérez e Ricciardo` in the PT-BR title captures search and browse intent across both Red Bull and McLaren fanbases in Brazil while staying under 60 characters.
3. **Zero Vague Words / Zero Clickbait:** Uses verifiable figures (`R$ 600M`, `$120M`, `£76M`) with zero banned adjectives (`insane`, `crazy`, `shocking`).
