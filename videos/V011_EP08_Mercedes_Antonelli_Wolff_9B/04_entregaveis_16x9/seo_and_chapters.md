# SEO, Títulos, Thumbnails e Capítulos — EP08

> **Status:** Fases 2, 3, 4 e 5 concluídas — capítulos **travados nos timestamps reais do Whisper** (`366.555s`, áudio `Algenib` `-14.01 LUFS`).  
> **Skills/Scripts consultados:** `title-formulas`, `yt-package` (`title.py`), `thumbnail-concepts`, `brand/THUMBNAIL_PLAYBOOK_F1.md`, `yt-seo`, `yt-chapters` (`chapters.py`), QA visual delegado a subagente (`Thumbnail QA Inspector`).

---

## 1. Título Vencedor & Cruzamento (`title.py` + `title-formulas`)

- **Título PT-BR escolhido (`100/100` pareado, 47 chars):**  
  **`Mercedes e Antonelli: Campeão aos 20 por US$ 5M`**  
  *(Corte mobile ~40 chars: `"Mercedes e Antonelli: Campeão aos 20..."` — preserva equipe, piloto e feito. Atende à recomendação do QA visual de explicitar **Mercedes** no título, já que as thumbnails não usam logo.)*
- **Texto das Thumbnails (`0%` duplicação de tokens):**
  - **Thumb B — PRINCIPAL (`#11 Low to Big Number`):** **`£1`** → **`9,2 BI`**
  - **Thumb A — VARIANTE A/B (`#49 Center Headline`):** **`9,2 BILHÕES`**
- **Alternativa #2 PT-BR (`100/100` pareado, 45 chars):** `Por Que o Campeão da F1 2026 Ganha Só US$ 5M?`
- **Alternativa #3 PT-BR (`100/100` pareado com `CAMPEÃO ESTAGIÁRIO?`, 51 chars):** `De £1 a US$ 9,2B: A Máquina de Lucro da Mercedes F1`
- **EN-dub ref:** `Mercedes Paid Its 20-Year-Old F1 Champion $5M` (`98/100`, 45 chars)

### Tabela de Fórmulas (Baseada nos Outliers Reais da Fase 1 — `/tmp/yt_outliers.json`)

| Fórmula | Origem / Prova | Status | Aplicação no EP08 |
| :--- | :--- | :--- | :--- |
| `[EQUIPE/PILOTO]: [FEITO] por [CIFRA]` | [SplashAndGo — 3.34x (127k vs. 38k)](https://www.youtube.com/watch?v=-YpJk79yQ4w) (*F1 2026: Mercedes champions...*) | ✅ Proven | `Mercedes e Antonelli: Campeão aos 20 por US$ 5M` |
| `Por Que [SUJEITO] [PARADOXO]?` | [Driver61 — 8.31x (6,5M vs. 782k)](https://www.youtube.com/watch?v=--gfBRgeIZo) (*Why This Genius Race Car Was Banned*) | ✅ Proven | `Por Que o Campeão da F1 2026 Ganha Só US$ 5M?` |
| `De [VALOR MÍNIMO] a [IMPÉRIO BILIONÁRIO]` | [MagnatesMedia — 9.03x (7,8M)](https://www.youtube.com/watch?v=fNh_GyRbJDA) & [4.98x (4,3M)](https://www.youtube.com/watch?v=x1_a20ZDBlU) | 🧪 Untested here | `De £1 a US$ 9,2B: A Máquina de Lucro da Mercedes F1` (e no selo da Thumb B) |

---

## 2. Teste A/B de Thumbnails (`brand/THUMBNAIL_PLAYBOOK_F1.md` + QA Subagente)

- **Thumb B — PRINCIPAL RECOMENDADA (`#11 Low to Big Number`):**  
  `ep08_thumb_b_numbers_1280x720.jpg` — Toto Wolff em primeiro plano e Kimi Antonelli atrás à direita (fotos reais de referência da Wikimedia Commons), fundo carbono escuro com selo **`£1`** → seta vermelha → **`9,2 BI`** dourado gigante. Canto inferior direito livre (`07:12`).  
  *Parecer QA:* **Aprovada sem regeneração.** Narrativa instantânea de multiplicação, melhor leitura em 320px e contato visual direto dos dois.
- **Thumb A — VARIANTE TEST & COMPARE (`#49 Center Headline`):**  
  `ep08_thumb_a_center_1280x720.jpg` — Split screen frontal de alto contraste (Kimi Antonelli em luz prata/teal vs. Toto Wolff em luz dourada) com headline centralizada inferior **`9,2 BILHÕES`** em dourado metálico. Canto inferior direito livre (`07:12`).  
  *Parecer QA:* **Aprovada sem regeneração.** Semelhança facial alta, acentuação `Õ` perfeita e zero logos rivais.

---

## 3. Descrição YouTube (PT-BR — Primeiras 2 Linhas Otimizadas para Busca)

```text
Por que o campeão mundial da Fórmula 1 em 2026 ganhou apenas US$ 5 milhões fixos na Mercedes — e como Toto Wolff transformou a equipe de £1 em uma máquina de US$ 9,2 bilhões?

Neste dossiê, cruzamos o ranking da Forbes (dezembro de 2026) com os balanços oficiais da Mercedes-Benz Grand Prix Limited na Companies House para mostrar a estrutura de bônus de Kimi Antonelli, o dividendo de £125 milhões (99% do lucro) e o salto societário que levou a fortuna de Wolff a US$ 3,4 bilhões.

⏱️ Capítulos
00:00 O campeão de US$ 5 milhões
00:24 Antonelli vs. Verstappen, Hamilton e Stroll
01:03 Da academia Mercedes ao título aos 20 anos
02:12 A engenharia de bônus de 83%
02:59 Os documentos oficiais da Companies House
03:42 Mercedes (US$ 225M) vs. McLaren no prejuízo
04:09 De £1 a US$ 9,2 bilhões com Toto Wolff
05:26 A ironia final e o contrato de 2027

📌 Fontes principais:
• UK Companies House — Mercedes-Benz Grand Prix Limited (Co. 00787446, contas 2025)
• Forbes — Highest-Paid Formula 1 Drivers 2026 (08/12/2026) & Most Valuable F1 Teams 2026 (20/11/2026)
• Formula 1 Official, Mercedes-AMG Petronas F1 Team, SportsPro, AutoNext, RacingNews365

#Formula1 #F1 #MercedesF1 #KimiAntonelli #TotoWolff #SobAViseira
```

---

## 4. Tags (15 — Foco em Busca PT-BR e Desambiguação)
`formula 1`, `f1`, `f1 2026`, `kimi antonelli`, `kimi antonelli salario`, `mercedes f1`, `toto wolff`, `fortuna toto wolff`, `quanto vale mercedes f1`, `salario pilotos f1 2026`, `george russell`, `max verstappen salario`, `companies house f1`, `bastidores f1`, `sob a viseira`

---

## 5. Teste das 3 Queries de Busca (`yt-seo`)
1. `kimi antonelli salario mercedes 2026` → **OK** (título: `Mercedes`, `Antonelli`, `US$ 5M`; descrição linhas 1–2: `2026`, `US$ 5 milhões`, `Mercedes`, `Kimi Antonelli`)
2. `por que campeao f1 ganha menos` → **OK** (título: `Campeão`, `US$ 5M`; linha 1 da descrição: `Por que o campeão mundial da Fórmula 1 em 2026 ganhou apenas US$ 5 milhões`)
3. `quanto vale mercedes f1 toto wolff` → **OK** (linha 1 da descrição: `Toto Wolff`, `US$ 9,2 bilhões`; thumbs `£1 → 9,2 BI` / `9,2 BILHÕES`)

---

## 6. Comentário Fixado Sugerido
> Olhando os números frios: segurar **Kimi Antonelli** em **US$ 5M** fixos com **US$ 24M em bônus por vitória** foi a jogada de gestão mais inteligente da F1 moderna — ou é **injusto** o campeão mundial fechar o ano ganhando menos que o companheiro de equipe? Comenta o seu lado 👇
