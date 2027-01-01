# SEO, Títulos, Capítulos & Thumbnail V2.0 — EP12

## 1. Título Vencedor & Testes `title.py`
| # | Título (PT-BR) | Chars | Thumb Text (`0%` duplicação) | `title.py` | Fórmula |
|---|---|---:|---|---:|---|
| **1 ★** | **`Horner na Ferrari: O Ultimato de 2027`** | `37c` | `-37%` \| `CEO SAI?` | **`100/100`** | `[Nome] na Ferrari: O [Tensão] de [Ano]` (replicada do campeão **EP04** *Hamilton na Ferrari: O Golpe de US$ 100M*, 4,6k+ v) |
| 2 (A/B) | `Horner na Ferrari: £5M e Guerra no Topo` | `39c` | `CEO` \| `SAI?` | `100/100` | `[Nome] na Ferrari: [Valor] e [Conflito]` |
| 3 | `Horner na Ferrari: CEO Ameaçou Sair?` | `36c` | `-37%` \| `2 ANOS` | `100/100` | `[Nome] na Ferrari: [Pergunta aberta]?` |
| 4 | `Horner na Ferrari por 37% a Menos?` | `34c` | `CEO` \| `SAI?` | `100/100` | `[Nome] na Ferrari por [%] a Menos?` |
| 5 | `Ferrari: Horner Aceita Corte de 37%?` | `36c` | `CEO` \| `SAI?` | `100/100` | `[Equipe]: [Nome] Aceita [Corte]?` |
| 6 | `Ferrari Divide Poder por Horner em 2027` | `39c` | `-37%` \| `£5M/ANO` | `100/100` | `[Equipe] [Verbo] [Aposta] em [Ano]` |
| 7 | `Por Que Vigna Barra Horner na Ferrari?` | `38c` | `-37%` \| `£5M/ANO` | `98/100` | `Por Que [Rival] Barra [Nome]?` |
| 8 | `Horner Pode Derrubar o CEO da Ferrari?` | `38c` | `-37%` \| `£5M/ANO` | `100/100` | `[Nome] Pode Derrubar [Alvo]?` |

---

## 2. Teste das 3 Queries de Busca (`yt-seo`)
1. `christian horner ferrari 2027` — coberta no título + linha 1 da descrição.
2. `horner ferrari salario vasseur` — coberta nas 2 primeiras linhas da descrição.
3. `benedetto vigna elkann horner ferrari` — coberta nas 2 primeiras linhas da descrição.

---

## 3. Descrição Pronta para YouTube Studio

```text
Christian Horner na Ferrari em 2027 pode custar até 37,5% a menos no salário — mas o CEO Benedetto Vigna teria ameaçado pedir demissão antes da assinatura.
Veja os números da BBC Sport, os registros da Red Bull na Companies House (£67M), a guerra Vigna vs. John Elkann e o impacto direto em Hamilton e Leclerc após a saída de Frédéric Vasseur.

00:00 O corte de 37% e o ultimato de Vigna
00:41 Os £67M que Horner levou da Red Bull
01:12 Proposta da BBC: £5M vs £8M e 2 anos
02:23 Guerra política: Vigna vs Elkann
03:04 O ultimato e o plano B de Maranello
03:58 Jean Todt vs 19 anos sem título
04:26 A virada de Hamilton sobre Leclerc
05:39 Catar, Abu Dhabi e o risco Multi 21
06:16 Contagem regressiva até o Bahrein 2027

Neste documentário investigativo do Sob a Viseira, cruzamos balanços públicos da Ferrari N.V. (€7,146 bi de receita em 2025), registros da Red Bull Technology no Reino Unido, apurações da BBC Sport (Andrew Benson) e dados oficiais da temporada 2026 da Fórmula 1 para separar fato confirmado de rumor de bastidor.

Fontes principais: BBC Sport, Companies House (UK), Ferrari N.V. Annual Report, Formula1.com, Grande Prêmio, GPFans e Virgilio Sport (Umberto Zapelloni).

Créditos de imagem e vídeo (Creative Commons / Wikimedia Commons): Ferrari SF-25 (2025 Japan/Singapore/Italian GP), 2021 Russian GP warm-up, Formula 1 Turkish GP 2021, Red Bull Racing Pit Stop Practice, Ferrari F430 Spider FPV drone e retratos editoriais sob licença CC BY / CC BY-SA.

Você daria a chave de Maranello a Christian Horner acima de Benedetto Vigna, ou apostaria na continuidade com Jérôme D'Ambrosio? Comenta aqui embaixo.
```

> **Capítulos travados pós-Whisper (`413,23s` = `6m53s`):** `00:00` → `06:16`, `9` capítulos, todos `>= 28s` (validado contra as 3 regras oficiais do YouTube).

---

## 4. Tags PT-BR (14 tags de desambiguação)
`christian horner ferrari`, `horner na ferrari`, `ferrari f1 2027`, `benedetto vigna`, `john elkann ferrari`, `frederic vasseur`, `hamilton leclerc 2026`, `jerome dambrosio ferrari`, `salario christian horner`, `horner red bull rescisao`, `bastidores formula 1`, `scuderia ferrari 2027`, `sob a viseira`, `formula 1`

---

## 5. Comentário Fixado Polarizador
> **Enquete de Maranello:** Se a escolha for direta — **1) Dar a chave para Christian Horner** (mesmo perdendo o CEO Benedetto Vigna) ou **2) Manter a estrutura interna com Jérôme D'Ambrosio** — qual é o único caminho para encerrar os **19 anos** sem título de pilotos? Responde `1` ou `2` e diz o porquê 👇

---

## 6. Conceitos de Thumbnail V2.0 (`brand/THUMBNAIL_PLAYBOOK_F1.md`)

> **Trava obrigatória:** gerar arte final na Fase 4 **somente passando fotos reais** de Christian Horner, Benedetto Vigna e John Elkann em `ImagePaths` (zero rosto gerado do zero, zero expressão 3x4 neutra, canto inferior direito livre do selo de duração).

### Conceito A — **Molde A: Diagonal Alta Energia** *(recomendado para primária)*
- **Esquerda (cor fria/contrato):** folha de contrato/holerite em destaque rasgado ou riscado em vermelho com seta amarela + **Ferrari SF-26 em ação 3/4 iluminada** sob pôr do sol quente.
- **Divisor:** diagonal luminosa vermelha `#E10600` + amarela `#FFD400`.
- **Direita (cor quente, protagonista maior):** close expressivo de **Christian Horner** (olhar tenso/sorriso de canto confiante, foto real de paddock em luz natural) com **Benedetto Vigna** menor e dessaturado ao fundo (sombra/tensão).
- **Texto (3 palavras exatas, `0%` duplicação):** `-37%` *(amarelo `#FFD400` itálico pesado)* | `CEO SAI?` *(branco `#FFFFFF`)* na base esquerda/centro.
- **Prompt-base (`generate_image` com `ImagePaths` reais):** *"High-contrast editorial YouTube thumbnail 16:9, diagonal bright red and electric yellow split line. Left side: glowing red Formula 1 car at golden-hour sunset with a bold yellow arrow pointing to a clean white contract sheet stamped in red. Right side: expressive close-up of [REAL HORNER REF] smiling knowingly in bright paddock sunlight, rim light, warm Ferrari red background glow; smaller desaturated serious portrait of [REAL VIGNA REF] behind him in cooler tone. Bottom-left heavy italic typography: '-37%' in electric yellow #FFD400, followed by 'CEO SAI?' in crisp white #FFFFFF with subtle drop shadow. Bottom-right corner completely clear. Zero passport neutral faces, zero news ticker bars, vibrant Dark-Mode contrast."*

### Conceito B — **Molde B: Split Contraste Visceral** *(A/B de clique em `0,2s`)*
- **Divisor:** linha branca vertical fina no centro.
- **Esquerda (alta energia, amarelo/vermelho vivo):** **Christian Horner** em close expressivo comemorativo / determinado com `£67M` no fundo sutil desfocado + etiqueta amarela **`-37%`**.
- **Direita (tom frio/tensão executiva):** **Benedetto Vigna** com expressão séria/tensa diante do logo/prédio de Maranello em contraste alto + etiqueta branca **`CEO SAI?`**.
- **Prompt-base (`generate_image` com `ImagePaths` reais):** *"High-contrast 16:9 YouTube thumbnail split vertically by a crisp thin white line. Left half: vibrant warm sunlit paddock palette, expressive confident portrait of [REAL HORNER REF] leaning forward, electric yellow #FFD400 bold italic tag '-37%' at bottom left. Right half: cooler high-contrast dramatic lighting over Maranello factory facade, tense portrait of [REAL VIGNA REF] looking sideways, crisp white bold italic tag 'CEO SAI?' at bottom center-right keeping bottom-right corner clear. Sharp editorial documentary aesthetic, zero 3x4 neutral stare, readable at 320px on YouTube Dark Mode."*

### Conceito C — **Complementar: Status & Hierarquia Saturada (`£5M` vs `£8M`)**
- **Esquerda (protagonista dominante):** **Christian Horner** grande em cor quente com fundo `#E10600` vivo.
- **Direita (contraste de poder):** **John Elkann** + **Benedetto Vigna** menores atrás de um organograma simplificado com seta vermelha pulando Vigna até Elkann.
- **Texto:** `BYPASS` *(caixa amarela)* ou `2 ANOS` *(amarelo)* + `GUERRA` *(branco)*. *(Testar apenas se o Conceito B perder tração.)*
