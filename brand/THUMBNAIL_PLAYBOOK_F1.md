# Playbook Oficial de Thumbnails — Sob a Viseira (Baseado nos 100 Formatos 2026 de @Richard_YTS)

> **Regra da Fábrica:** O canal **Sob a Viseira** é um canal *faceless* (sem host na câmera) de documentário investigativo de Fórmula 1 (dinheiro, bastidores, engenharia e política). Portanto, **descartamos formatos dependentes de host/vlog/saúde/AI tools** e adotamos exclusivamente os **12 formatos de maior CTR adaptados para F1**, executados via **Nano Banana Pro (`models/gemini-3-pro-image`)**.

---

## Os 12 Formatos Campeões por Pilar de Pauta

### Pilar 1 — Dinheiro, Contratos & Bilionários (Hamilton, Verstappen, Stroll, Horner)
1. **`#11 Low to Big Number`** — Protagonista no centro; número pequeno/inicial à esquerda e número explosivo à direita (`£1 → £110M`, `£90M → US$ 3,2 BI`).
2. **`#12 Red to Green`** — Protagonista centralizado com fundo dividido em gradiente/contraste **vermelho (crise/prejuízo/rejeição) → verde (lucro/ações/valorização)** + números antes/depois (ideal para viradas financeiras como Ferrari `+US$ 7 BI` ou Brawn GP).
3. **`#14 The Economics Of…`** — Um ativo de luxo ou equipe de F1 (jato Falcon 8X, superiate, fábrica de Maranello, carro de F1) com **2 a 3 etiquetas cirúrgicas de custo** estilo diagrama VOX.
4. **`#02 The Credential Arrow`** — Retrato editorial de alto contraste do bilionário/piloto + seta limpa apontando para um rótulo curto de impacto (`0% IMPOSTO`, `US$ 100M/ANO`).

### Pilar 2 — Engenharia Proibida, Brechas & Carros Icônicos (Brawn GP, Newey, DAS, Ferrari F2004)
5. **`#44 The Cutaway + One Word`** *(OURO PURO PARA F1)* — Render técnico *cutaway*/raio-X do carro de F1 destacando a peça secreta (difusor duplo, assoalho, motor) + **1 única palavra bold** (`BANIDO`, `ILEGAL`, `GENIAL`).
6. **`#38 The Understated Arrow`** — Foto real em close-up do carro + seta vermelha/amarela fina apontando o detalhe oculto + rótulo minimalista (`A BRECHA`, `2 LINHAS`).
7. **`#43 The Spotlight Object`** — Um único objeto icônico sob luz dramática em fundo escuro absoluto (um capacete, uma nota de £1, um volante de F1, uma Ferrari F40).

### Pilar 3 — Rivalidades, Demissões & Guerra Política no Paddock
8. **`#49 The Center Headline`** — Duas faces reais em confronto (ex.: Toto Wolff vs John Elkann, Hamilton vs Leclerc, Horner vs Marko) com **2 palavras de choque** centralizadas.
9. **`#48 The One in the Crowd`** — Grid inteiro ou fileira de pilotos/chefes em **preto e branco**, com **apenas 1 pessoa destacada em cor viva** (perfeito para *"O único piloto que..."* ou *"O maior erro do grid"*).
10. **`#20 Cheap vs Expensive`** — Split screen direto barato vs caro (ex.: carro de £1 vs Ferrari de US$ 400M; estilo simples de Verstappen vs império de Hamilton).
11. **`#35 Then vs Now`** — Split screen de duas eras icônicas (ex.: Schumacher 1996 vs Hamilton 2025; F1 2009 vs F1 2026).

### Pilar 4 — Geopolítica, Impostos & Escândalos Históricos
12. **`#40 The Red Arrow Map` / `#99 One Word on a Film Still`** — Mapa editorial VOX com seta vermelha (Mônaco `0%`, Maranello, Silverstone) **OU** um frame cinematográfico ultra dramático de corrida/paddock com **1 única palavra gigante** (`TRAIÇÃO`, `PROIBIDO`, `FALÊNCIA`).

---

## Formatos PROIBIDOS no Sob a Viseira
- **Selfie/Vlog/Host (`#06–#08`, `#86–#90`)**: Não usamos host na câmera.
- **Saúde/Fitness/Lab (`#62–#71`)** e **Tech/AI Tools (`#73–#82`)**: Fora do nicho.
- **`#98 Breaking News`**: Barra falsa de plantão jornalístico parece clickbait barato e destrói o posicionamento premium VOX/Netflix do canal.

---

## Regras de Execução (Nano Banana Pro + `title.py`)
- **0% duplicação com o título:** Se o título tem o número (`US$ 100M`), a thumbnail mostra o contraste (`+US$ 7 BILHÕES`, `0% IMPOSTO`, `BANIDO`).
- **Máximo 1 a 3 palavras** na thumbnail, legíveis em tela de celular (`320px`).
- **Canto inferior direito sempre limpo/escuro** (zona do selo de duração do YouTube).
- **Zero logos trocados ou poluição de patrocinadores** (auditoria visual obrigatória).
- **A/B Testing (YouTube Studio "Testar e Comparar"):** Para cada episódio a partir do EP05, podemos gerar **2 variações de formatos diferentes da lista acima** (ex.: `#44 Cutaway + One Word` vs `#11 Low to Big Number`) para testar CTR real!
