# Estilo Pixel art — estilo game

**Ideia:** paleta restrita, grade de pixels visível, movimento "stepped"
(quadro a quadro, sem suavização) — a estética de jogo 8/16-bit.

## Paleta
- Só 6-10 cores no vídeo inteiro (defina uma pequena paleta fixa a partir de
  `--primaria`/`--destaque`/`--texto` do `canal.json` + 2-3 tons derivados).
  Nunca use gradientes nem sombras suaves — tudo é cor chapada.
- Fundo: um tom escuro sólido ou um "céu" em blocos de 2-3 cores (bandas
  horizontais, sem degradê).

## Fontes
- Uma pixel font (ex. "Press Start 2P" via Google Fonts) para TUDO — título,
  corpo, legenda. Misturar com uma fonte "normal" quebra o estilo.

## Regras de movimento
- `image-rendering: pixelated` em qualquer imagem/ícone.
- Movimento em múltiplos de um grid (ex. passos de 8px ou 16px), nunca valores
  fracionados aleatórios — personagem "anda" em saltos, não deslizando suave.
- Easing: `ease: "none"` (linear) ou passos discretos (`gsap.utils.snap`) —
  nunca `power`/`elastic`/`back`, que são suaves e quebram a ilusão de 8-bit.
- Transições de cena: corte seco ou "dissolve" em blocos quadrados (nunca fade
  suave de opacidade contínua — se usar fade, faça em 2-3 saltos de opacidade,
  não uma curva contínua).
- Elementos piscam (`opacity` alternando 1/0 em saltos, tipo "blink" de jogo
  antigo) em vez de pulsarem suavemente.

## O que evitar
- Anti-aliasing, blur, sombra suave, gradiente — tudo isso é "não-pixel".
- Easing orgânico (power/elastic/back) — denuncia que não é stepped.
- Mais de 10 cores na paleta.
- Fonte serifada/manuscrita.
- Cena com HUD/personagem em `opacity:0` ao mesmo tempo no início dela
  (produz um quadro vazio a cada cena) — prefira "piscar"/saltos de opacidade
  já descritos acima em vez de esconder tudo atrás de um atraso só.

## Os dois formatos (vertical e horizontal)

O template vem pronto em **vertical (1080×1920)**. Depois de copiar
`template/` para `videos/<id>/video/`, rode
`python scripts/preparar_formato.py videos/<id>` (lê o `formato:` do
roteiro.md ou o padrão do `canal.json`) ANTES de escrever as cenas — ele ajusta
viewport/CSS/`data-width`/`data-height` pro tamanho certo.

- **Vertical (1080×1920):** cena em "retrato" de jogo (ex. corredor/plataforma
  vertical), HUD (textos/ícones de jogo) no topo. Nunca nos 15-20% inferiores
  da tela, onde mora a legenda automática.
- **Horizontal (1920×1080):** cena em "paisagem" de jogo clássico (cenário
  lateral, tipo side-scroller) — HUD no topo ou nos cantos superiores, NUNCA
  nos 15-20% inferiores da tela, onde mora a legenda automática.
