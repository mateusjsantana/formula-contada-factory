# Engenharia Reversa — Estilo `Ref-01` (Noir 2.5D Documentary Diorama)

> **Referência analisada:** `Sob_a_Viseira/REFS/Ref-01` (`720x1280`, `30 fps`, `67.2s`, `-14.1 LUFS`, `~155 WPM`).
> **Objetivo:** Segundo estilo visual oficial do canal **Sob a Viseira** — complementar ao Estilo A (*Colagem Editorial Cinética*, baseado em `video-ref.mp4`). Ideal para histórias de bastidores sombrios, conspirações de paddock, rivalidades pessoais e decisões milionárias.

---

## 1. Diferença entre os Dois Estilos Oficiais do Canal

| Dimensão | Estilo A — Colagem Editorial (`video-ref.mp4`) | Estilo B — Noir 2.5D Diorama (`Ref-01`) |
|---|---|---|
| **Atmosfera** | Alta energia, jornalismo pop/editorial, cores vibrantes (`#1C33D8`, `#FFD400`, `#EFE9DC`) | Cinema noir investigativo, claro-escuro sombrio (`#07080A`, âmbar quente, vermelho neon `#D92329`) |
| **Câmera** | Cortes rápidos (chicote/whip-pan), colagem 2D em camadas | Câmera contínua 2.5D, **Rack Focus (desfoque de profundidade ao vivo)**, mesa física em perspectiva 3D |
| **Legendas** | Palavra por palavra centralizada com destaque cromático | **Frases curtas condensadas (2–4 palavras)** discretas no terço inferior (`#F2EFE9`) + callouts técnicos `[ TEXTO ]` |
| **Ritmo de Voz** | Rápido e elétrico (`170–185 WPM`, `atempo=1.18`) | Grave, pausado e cinematográfico (`~150–155 WPM`, `atempo=1.12`) |
| **Trilha Sonora** | Ritmo constante editorial + SFX de papel/corte | **3 Atos cinematográficos**: pulso tenso → pad orquestral de tensão no confronto → *BRAAM* + beat épico na virada |

---

## 2. Os 10 Pilares Técnicos do Estilo `Ref-01`

1. **Paleta Chiaroscuro Warm-Noir:**
   - Fundo base obsidiana (`#07080A` a `#12100E`) com vinheta radial forte.
   - Luz-chave quente (âmbar/tungstênio `#D89A4B`, simulando janela de fábrica ou luminária de mesa).
   - Vermelho carmesim (`#D92329`) reservado exclusivamente para **tensão, datas gigantes, neon de marca, anéis de alerta e valores críticos**.
2. **Profundidade 2.5D e Rack Focus ao Vivo (Assinatura Principal):**
   - Personagens recortados em planos Z distintos (`foreground` vs `midground`) + fundo com neon desfocado.
   - Durante diálogos/confrontos, o foco (`filter: blur(...)`) e a exposição (`brightness`) migram suavemente entre o personagem da frente e o de trás, transformando 2 fotos estáticas em uma cena cinematográfica de diálogo.
3. **Superfícies Físicas em Perspectiva 3D:**
   - Mesa de investigação escura (`perspective(1200px) rotateX(...)`) com **fotos Polaroid/impressas** com borda creme e sombra projetada realista.
   - Etiquetas de papel pardo (*manila tags*) com valores carimbados em vermelho (`US$ 100M`, `1000`).
4. **Datas Gigantes Atrás do Personagem (Z-Depth Masking):**
   - Números condensados massivos em vermelho carmesim com leve glow (`1963`, `2024`) posicionados **atrás** do cutout do personagem.
5. **Callouts Técnicos Monoespaçados com Linha-Guia:**
   - Rótulos técnicos em caixa alta dentro de colchetes (`[ CLUTCH SLIPPING ]`, `[ -285 PONTOS ]`) conectados ao objeto por uma linha branca fina (`1px`) + ponto âncora circular.
6. **Blueprints e Diagramas Wireframe:**
   - Pranchas técnicas inclinadas (papel creme envelhecido ou wireframe branco sobre preto) com **anel vermelho animado** destacando a falha mecânica ou estratégica.
7. **Tipografia Editorial Contida (Sem Poluição Visual):**
   - Apenas frases-chave de 2–4 palavras em fonte condensada bold (`Archivo Narrow` / `Oswald` / `DIN Condensed`), caixa alta, branco quente (`#F2EFE9`), posicionadas no terço inferior sem caixa colorida gritante.
8. **Transições Contínuas de Câmera (Poucos Cortes Secos):**
   - Em 67s do `Ref-01`, o detector de cena registrou apenas 5 cortes duros: a maioria das transições ocorre por *dolly-in/out*, *whip-push*, *fade-through-black* curto (6–10 frames) ou fechamento de portas/vinheta.
9. **Sound Design em 3 Atos (`-14.1 LUFS`, `True Peak -1.3 dBTP`, `LRA 2.9 LU`):**
   - **Ato 1 (Mistério/Setup):** Sub-bass pulsado + ticking sutil + SFX mecânicos/papel.
   - **Ato 2 (Confronto/Rack Focus):** Queda da batida + pad/cordas graves sustentadas criando tensão.
   - **Ato 3 (Virada/Clímax):** Impacto *BRAAM* + batida pulsante épica + ronco/motor.
10. **Loop Infinito Sem Costura:**
    - O último segundo retorna visualmente ao enquadramento inicial do protagonista, incentivando *replay* automático em Shorts/Reels.
