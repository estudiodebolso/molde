# Estilo Cartoon — gags físicas

**Ideia:** cores vivas, contornos grossos, personagem exagerado. O movimento é a
piada: squash & stretch, antecipação antes de agir, "overshoot" ao parar.

## Paleta
- Fundo: `--primaria` do `canal.json` em tom saturado (ou um complementar vivo),
  nunca escuro/sóbrio — cartoon é cor chapada e alegre.
- Contornos: preto ou um tom bem escuro da paleta, grossos (6-10px em 1080px de
  largura).
- Destaque: `--destaque` em formas/balões de fala/ícones.

## Fontes
- Uma bold redonda e cômica (ex. "Fredoka" ou "Baloo 2" via Google Fonts),
  inclusive no corpo — cartoon não usa serifada.

## Regras de movimento
- **Squash & stretch:** todo pulo/impacto muda a escala (achata ao pousar,
  alonga ao subir) — `scaleX`/`scaleY` opostos, nunca escala uniforme.
- **Antecipação:** antes de um movimento rápido, um recuo pequeno e curto no
  sentido contrário (ex. agacha antes de saltar).
- **Overshoot:** ao chegar no destino, passa um pouco e volta
  (`ease: "back.out(1.7)"` ou `"elastic.out(1, 0.5)"`).
- Entradas de texto: "pop" com overshoot, nunca fade simples (fade é para estilos
  mais sóbrios, não cartoon).
- Pode (e deve) ter 1-2 efeitos sonoros marcados nas cenas (pop, boing) — ver
  `scripts/musicas/CREDITOS.md` antes de adicionar qualquer som novo.

## O que evitar
- Movimento com `ease: "power1"` em tudo — sem squash/stretch e sem overshoot
  isso fica "slide de apresentação", não cartoon.
- Paleta pastel/dessaturada.
- Fonte serifada ou condensada.
- Personagem parado enquanto fala (sempre uma pequena reação de corpo por frase).
- Personagem ou título pequenos/encostados na borda — ver tamanhos mínimos e
  margens na seção "Os dois formatos" abaixo.
- **Cena com tudo invisível ao mesmo tempo no início dela.** Nunca deixe
  `tl.set([...todos os elementos...], { opacity: 0, ... }, 0)` seguido de um
  `tl.to(..., delay)` pra TODOS eles — isso cria um quadro 100% vazio (sem
  personagem nem título) durante o atraso, e isso se repete a CADA troca de
  cena, não só no início do vídeo (bug real já visto: ~0.1s de tela vazia a
  cada corte). Se quiser um "pop" de entrada, anime só `y`/`scale` a partir de
  `opacity: 1` (desliza/aumenta, nunca aparece do nada), ou garanta que pelo
  menos o personagem fique visível (`opacity: 1`) desde o frame 0 de cada cena
  e só o balão/título entre com atraso.

## Os dois formatos (vertical e horizontal)

O template vem pronto em **vertical (1080×1920)**. Depois de copiar
`template/` para `videos/<id>/video/`, rode
`python scripts/preparar_formato.py videos/<id>` (lê o `formato:` do
roteiro.md ou o padrão do `canal.json`) ANTES de escrever as cenas — ele ajusta
viewport/CSS/`data-width`/`data-height` pro tamanho certo.

A legenda automática (rodapé) ocupa uma faixa calculada em `scripts/montar_video.py`
(`LAYOUT_LEGENDA`) — hoje: vertical `bottom:17%` (faixa ~79-83% da altura, 70%
de largura central); horizontal `bottom:11%` (faixa ~82-89% da altura, 66% de
largura central). **O personagem e o título nunca podem entrar nessa faixa** —
se o valor de `LAYOUT_LEGENDA` mudar, ajuste os percentuais abaixo também.

- **Vertical (1080×1920):** personagem centralizado horizontalmente
  (`left` entre ~24-30%, `width` ~46-50%), ocupando no máximo até **~72% da
  altura** (ex.: `top:36%; height:36%`) — isso deixa livre a faixa de ~72% até
  100% (legenda automática + os 15% de baixo reservados a botões de
  seguir/compartilhar do Shorts/Reels/TikTok). Nunca estique o personagem até
  o rodapé. Título/balão de fala no terço superior, mas com margem do topo
  (`top` ~16-20%, não ~6-10% — testado: abaixo disso o YouTube Shorts marca
  "fora da zona segura" no topo), fonte grande (62-72px).
- **Horizontal (1920×1080):** personagem de um lado (esquerdo ou direito),
  com margem de pelo menos **6% da borda** (nunca `left:0`/colado no canto),
  **largura ~32-38%** da tela (bem maior que no vertical — aqui sobra largura,
  um personagem de 26% de largura parece pequeno) e altura limitada a
  **~55-60%** (ex.: `top:16%; height:58%`) pra não descer até a faixa da
  legenda (~82-89%). O texto/balão de fala fica do lado oposto, também com
  margem (~6-8%) da borda, fonte grande (**80-100px**, nunca ~60px — texto
  pequeno no canto é o erro mais comum aqui) e posicionado mais pro centro
  vertical da cena (`top` ~28-32%) em vez de colado no topo — os dois nunca
  centralizados sozinhos no meio com as laterais vazias.
