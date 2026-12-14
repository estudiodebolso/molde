# Estilo 2.5D — profundidade sem 3D

**Ideia:** camadas planas (fundo, meio, personagem/objeto, primeiro plano) com
sombra projetada e uma câmera que "respira" (zoom/pan muito leve), dando sensação
de profundidade sem usar 3D real.

## Paleta
- Fundo: `--bg` do `canal.json` (padrão `#120a2e`), com um degradê radial sutil
  mais claro no centro.
- Camadas em `--primaria` e tons derivados (mais escuro = mais ao fundo).
- Destaque/texto-chave: `--destaque`.
- Texto: `--texto` sempre sobre uma camada com contraste suficiente (teste: texto
  branco nunca em cima de uma cor clara da paleta).

## Fontes
- Título/destaque: uma display geométrica bold (ex. "Poppins" 700/800 via Google
  Fonts).
- Corpo/legenda: a mesma família em peso 500-600 (nunca misture mais de 2 famílias).

## Regras de movimento
- A câmera (um wrapper `#cena` que envolve todas as camadas) pode `scale` entre
  1.0 e 1.15 e `x`/`y` até ~40px ao longo da cena inteira — `ease: power1.inOut`,
  nunca linear (fica mecânico) e nunca mais que isso (vira zoom de PowerPoint).
- Cada camada tem seu próprio leve deslocamento (parallax): a de trás anda menos,
  a de frente anda mais, no mesmo sentido da câmera.
- Entradas de elementos: `scale` de 0.92→1 + `opacity` 0→1, nunca mais que 0.35s,
  com `stagger` entre camadas (a de trás entra primeiro).
- Sombra: `box-shadow` ou `filter: drop-shadow(...)` fixo (não anima o blur a
  cada frame — pesado e sem ganho visual).

## O que evitar
- `transform: perspective()`/`rotate3d` fortes — isso vira "3D de verdade" malfeito,
  não é o estilo. 2.5D é plano com profundidade de *luz e paralaxe*, não geometria.
- Rotação de página giratória (slide de apresentação).
- Texto dentro de uma camada que tem perspectiva (fica ilegível/deformado).
- Mais de 4 camadas por cena (fica poluído e pesado para renderizar).
- **Cena com todas as camadas em `opacity:0` ao mesmo tempo no início dela**
  (ex. `tl.set([...todas], {opacity:0}, 0)` + `tl.to(..., delay)` pra todas) —
  produz um quadro vazio durante o atraso, repetido a CADA cena. Deixe a
  camada de fundo sempre visível (ela já costuma não animar opacity) e faça
  as entradas em `stagger` real (uma de cada vez), não todas no mesmo instante.

## Os dois formatos (vertical e horizontal)

O template vem pronto em **vertical (1080×1920)**. Depois de copiar
`template/` para `videos/<id>/video/`, rode
`python scripts/preparar_formato.py videos/<id>` (lê o `formato:` do
roteiro.md ou o padrão do `canal.json`) ANTES de escrever as cenas — ele ajusta
viewport/CSS/`data-width`/`data-height` pro tamanho certo.

- **Vertical (1080×1920):** camadas empilhadas verticalmente (fundo longe,
  objeto/personagem perto no centro, texto no topo ou no centro) — a câmera
  "respira" mais em Y. Mantenha personagem/texto acima de ~75% da altura: a
  legenda automática (rodapé) usa a faixa final definida em
  `scripts/montar_video.py` (`LAYOUT_LEGENDA`, hoje ~79-83% da altura no
  vertical) e os 15% finais são reservados aos botões do Shorts/Reels/TikTok.
- **Horizontal (1920×1080):** espalhe as camadas na LARGURA — fundo preenche
  a cena toda, personagem/objeto de um lado, texto do lado oposto; a câmera
  "respira" mais em X (a tela já é larga, não precisa de pan vertical). Não
  desça elementos importantes além de ~80% da altura (faixa da legenda
  automática, hoje ~82-89%).
