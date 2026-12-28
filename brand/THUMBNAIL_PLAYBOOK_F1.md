# Playbook Oficial de Thumbnails V2.0 — Sob a Viseira (Alto CTR Editorial)

> **Regra da Fábrica (Atualizado em 28/12/2026):** Evolução do playbook `@Richard_YTS` 2026 validada contra referências reais de alto CTR no feed de Fórmula 1 (`BR`). O canal **Sob a Viseira** é *faceless* documental (dinheiro, bastidores, engenharia e política), mas **abandona thumbs sombrias, cinzentas e rostos neutros "3x4"**. Toda capa deve saltar no **Dark Mode do YouTube** em `320px` (celular).

---

## Os 5 Princípios Inegociáveis V2.0 (Anti-"RG Cinza")
1. **Zero rosto neutro "3x4":** Sempre exigir **expressão e postura real** (confiança, sorriso de vitória, punho cerrado, choque, olhar tenso, mão no rosto). *Proibido* dois pilotos olhando reto com cara de passaporte.
2. **Luminosidade que salta no Dark Mode:** Abandonar composições 80% preto/cinza chuva. Usar **vermelho vivo (`#E10600`), amarelo elétrico (`#FFD400`), luz solar natural de paddock ou pôr do sol saturado**.
3. **Hierarquia clara (Quem ganha × Quem perde / Prova):** Quebrar simetria chapada `50/50`. Destacar o protagonista/vencedor maior à frente e em cor quente; deixar rival/era antiga menor, desfocado ou em tom frio atrás.
4. **História em `0,2s` (0 a 4 palavras curtas):** Se a imagem sozinha já conta o choque (ex.: jato vs econômica, cheque `US$ 40M` rasgado `DEMITIDO` vs dois pilotos sorrindo `SEM CHEQUE`), o clique é imediato. **Zero duplicação com o título** (`title.py 100/100`).
5. **Fotos reais como `ImagePaths` + auditoria de micro-texto:** Sempre passar fotos reais do elenco/carros para o gerador (`generate_image` / Nano Banana Pro) e **auditar visualmente** números de carro, anos em documentos e nomes nos macacões antes de aprovar.

---

## Os 2 Moldes Principais de Teste A/B (Obrigatórios por Episódio)

### Molde A — **Diagonal Carro/Prova + Protagonista(s)** *(Alta Energia Editorial)*
- **Esquerda:** carro 3/4 iluminado em ação (pôr do sol/faíscas) ou objeto/prova técnica em destaque com seta amarela.
- **Divisor:** **diagonal luminosa** vermelha/amarela cortando o quadro.
- **Direita:** close expressivo (1 rosto grande ou dupla em profundidade, nunca 3x4 neutro) com macacões reais e rim light quente.
- **Base:** **2 blocos curtos itálicos pesados** — esquerda **Amarelo `#FFD400`** (dado numérico: `R$ 50M`, `+25 CV`, `US$ 100M`) + direita **Branco `#FFFFFF`** (gancho: `SEM CHEQUE`, `BANIDO`, `FORA`).
- *Proibido:* selo `NOTÍCIAS` ou barra de plantão jornalístico.

### Molde B — **Split Contraste Visceral** *(Narrativa Instantânea `0,2s`)*
- **Divisor:** linha branca fina vertical no centro.
- **Lado Esquerdo vs Direito:** contraste extremo de **era, status ou dinheiro** com **alta luminosidade** (ex.: cheque rasgado `US$ 40M` `DEMITIDO` vs dupla sorrindo no paddock claro `SEM CHEQUE`; luxo de jato vs classe econômica; `#12` Sauber vs `#20` era nova).
- **Texto:** **0 a 2 etiquetas curtas** (1 em cada metade, amarelo + branco, sem poluição de jornal).

---

## Formatos Complementares Validados (por Pilar)
- **Dinheiro/Contratos:** `#11 Low to Big Number`, `#12 Red to Green`, `#14 Economics Of…`
- **Engenharia/Proibido:** `#44 Cutaway + One Word` *(ex.: EP10 `V12 PROIBIDO`)*, `#38 Understated Arrow`, `#43 Spotlight Object`
- **Elenco/Grid (ex.: rankings, fim de ano):** **Camadas Expressivas** (1 rosto grande à frente + 4 menores em profundidade, expressões genuínas e cor quente — *zero* fundo cinza vazio)
- **Rivalidade/Escândalo:** **Status & Hierarquia Saturada** (vencedor sorrindo em destaque à esquerda × rival/era antiga em tom frio à direita + 1 linha curta `FIM DO` [caixa amarela] + `CHEQUE` [branco])

---

## Formatos PROIBIDOS no Sob a Viseira
- **Selfie/Vlog/Host**, **Saúde/AI Tools**, **`NOTÍCIAS` / Breaking News** (quebra o posicionamento investigativo) e **Excesso de texto** (3 camadas de manchete / resumo diário).
- **Canto inferior direito:** sempre livre de texto/rosto crítico (área do selo de duração do YouTube).

---

## Checklist Obrigatório Pré-Aprovação
- [ ] Passou em `title.py --title "..." --thumb "..."` (`100/100`, 0% duplicação com o título).
- [ ] Expressões faciais reais/energéticas (zero 3x4 neutro).
- [ ] Salta no Dark Mode em miniatura `320px` (não parece cinza/chuva).
- [ ] Zero erros de IA: número do carro, ano, bandeira, nome no cinto/macacão e patrocinador principal conferidos.
- [ ] Contact sheet `A vs B` lado a lado salvo e aprovado antes de subir ao Drive/YouTube.
