# Estilo Massinha — formas orgânicas (claymation)

**Ideia:** blobs orgânicos (tipo massinha/plasticina), textura de grão sutil,
movimento levemente "imperfeito" quadro a quadro — lembrando stop-motion, nunca
perfeitamente suave.

## Paleta
- Tons terrosos/pastéis derivados de `--primaria`/`--destaque` do `canal.json`
  (se as cores do canal forem muito saturadas/neon, suavize-as aqui — massinha
  não é neon).
- Fundo: um tom neutro claro (mesa de trabalho) com grão sutil
  (`feTurbulence` SVG em opacidade baixa, igual ao grão usado no resto do curso).

## Fontes
- Uma redonda e "fofa" (ex. "Baloo 2" peso 600-700, ou "Quicksand" bold).

## Regras de movimento
- Formas usam `border-radius` assimétrico (ex. `62% 38% 55% 45% / 45% 55% 42% 58%`)
  — nunca um círculo/retângulo perfeito.
- "Squish" ao pousar/parar: achata levemente (`scaleY` menor, `scaleX` maior por
  ~0.1s) e volta — é o equivalente ao squash do cartoon, mas mais lento e mole.
- Jitter de stop-motion: a cada ~0.12-0.18s, mude ligeiramente a forma do
  `border-radius` (2-4 variações fixas alternando) mesmo durante um "estado de
  repouso" — isso simula a imperfeição de massinha de verdade sendo filmada
  quadro a quadro. Use `tl.set(...)` em instantes fixos, nunca interpolação
  suave entre os estados.
- Textura: um `::after` ou `<div>` com ruído SVG em opacity ~0.05-0.08 por cima
  de cada blob.

## O que evitar
- Movimento perfeitamente suave e contínuo (sem jitter) — isso vira "blob de
  motion design", não massinha.
- Bordas geométricas perfeitas (círculo, quadrado, cantos iguais).
- Paleta neon/saturada ou metálica.
- Textura/grão forte demais (acima de ~0.1 de opacidade já suja a leitura).
- **Cena com o blob/texto em `opacity:0` ao mesmo tempo no início dela** —
  produz um quadro vazio a CADA cena (não só na primeira). Entradas de
  `opacity` só pra um elemento de cada vez, nunca todos juntos com atraso.

## Os dois formatos (vertical e horizontal)

O template vem pronto em **vertical (1080×1920)**. Depois de copiar
`template/` para `videos/<id>/video/`, rode
`python scripts/preparar_formato.py videos/<id>` (lê o `formato:` do
roteiro.md ou o padrão do `canal.json`) ANTES de escrever as cenas — ele ajusta
viewport/CSS/`data-width`/`data-height` pro tamanho certo.

- **Vertical (1080×1920):** o blob/personagem centralizado, texto acima ou
  abaixo dele, como se estivesse sobre a mesa de trabalho vista de cima.
  Mantenha tudo acima de ~75% da altura — a legenda automática (rodapé) e os
  15% finais (botões do Shorts/Reels/TikTok) ficam abaixo disso.
- **Horizontal (1920×1080):** a "mesa" fica mais larga que alta — desloque o
  blob/personagem pra um lado e o texto pro lado oposto, mantendo o mesmo
  jitter/squish; não estique o blob na largura só porque sobrou espaço. Não
  desça elementos além de ~80% da altura (faixa da legenda automática, hoje
  ~82-89%).
