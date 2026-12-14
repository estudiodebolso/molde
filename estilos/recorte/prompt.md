# Estilo Recorte — colagem animada

**Ideia:** peças de "papel" recortado (formas com bordas levemente irregulares,
sombra de papel colado) que entram deslizando/caindo como numa colagem feita à
mão.

## Paleta
- Fundo: papel-base num tom claro/kraft (ou o `--bg` do `canal.json` se ele for
  claro; se for escuro, use uma "mesa" escura com as peças de papel coloridas
  por cima — nunca peças brancas sobre fundo branco).
- Peças: `--primaria`, `--destaque` e 1-2 tons neutros (kraft/creme), cada peça
  uma cor sólida, nunca gradiente (papel não tem gradiente).

## Fontes
- Destaque: uma manuscrita/handwritten (ex. "Caveat" ou "Permanent Marker").
- Corpo: uma serifada humanista simples (ex. "Georgia"/"Lora") — contraste entre
  "escrito à mão" e "impresso", que é a cara de colagem.

## Regras de movimento
- Cada peça entra com um movimento reto curto (queda ou deslize lateral) e para
  com um leve "balanço" de rotação de ±3-6° fixo (definido no `data-start` da
  peça, não randômico) — como se tivesse sido solta e ainda vibrasse.
- Toda peça tem uma rotação de repouso levemente torta (±2-5°, nunca 0°
  perfeito) — isso é o que faz parecer colagem e não clipart.
- Sombra de papel: `filter: drop-shadow(2px 4px 0 rgba(0,0,0,.25))` ou similar,
  fixa, nunca animada quadro a quadro.
- Camadas podem se sobrepor levemente (uma peça por cima do canto de outra) —
  isso reforça a colagem.

## O que evitar
- Bordas perfeitamente retas/retangulares em todas as peças (vira slide, não
  recorte) — use `clip-path: polygon(...)` com pelo menos um vértice fora do
  retângulo perfeito.
- Rotação sempre em 0° (peça "alinhada" demais quebra o efeito manual).
- Gradientes ou sombras suaves tipo Material Design.
- Movimento constante/robótico — colagem tem pausas.
- **Cena com todas as peças em `opacity:0`/fora da tela ao mesmo tempo no
  início dela** — produz um quadro vazio a CADA cena. Escalone as entradas
  (uma peça de cada vez, como já é a regra de movimento acima) em vez de
  juntar todas no mesmo atraso.

## Os dois formatos (vertical e horizontal)

O template vem pronto em **vertical (1080×1920)**. Depois de copiar
`template/` para `videos/<id>/video/`, rode
`python scripts/preparar_formato.py videos/<id>` (lê o `formato:` do
roteiro.md ou o padrão do `canal.json`) ANTES de escrever as cenas — ele ajusta
viewport/CSS/`data-width`/`data-height` pro tamanho certo.

- **Vertical (1080×1920):** peças empilhadas verticalmente, como um mural
  alto visto de baixo pra cima. Deixe os ~15-20% finais da altura livres de
  peças (ali mora a legenda automática + a zona de botões do
  Shorts/Reels/TikTok).
- **Horizontal (1920×1080):** espalhe as peças lado a lado, como uma mesa de
  colagem larga — pode sobrepor peças perto do centro, mas deixe os 4 cantos
  mais livres (ali entram elementos do player do YouTube, como a tela final
  nos últimos segundos) e evite peças abaixo de ~80% da altura (faixa da
  legenda automática).
