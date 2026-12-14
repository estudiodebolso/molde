# Estilo Texto vivo — palavra por palavra

**Ideia:** a tipografia É o vídeo. Em vez de ilustrar a fala com um desenho, as
próprias palavras (uma ou poucas por vez, enormes) entram no ritmo da narração.
É o estilo mais fácil de produzir bem (não exige desenhar personagem) e o que
mais depende do RITMO estar certo.

## Paleta
- Fundo: `--bg` do `canal.json`, sólido (sem textura/grão forte — o fundo não
  pode competir com o texto).
- Texto padrão: `--texto`. Palavra(s)-chave de cada frase: `--destaque`, maior
  ou com um sublinhado/marcador.

## Fontes
- Uma display condensada/bold bem grande (ex. "Archivo Black", "Anton") —
  precisa caber 1-4 palavras ocupando quase a largura toda em 1080px.

## Regras de movimento
- Cada clip de texto é uma palavra ou um grupo de 2-3 palavras curtas que juntas
  formam uma unidade de sentido — nunca uma frase inteira de uma vez (isso é
  legenda, não "texto vivo").
- Entrada: `scale` 0.7→1 + `opacity` 0→1 em ~0.12-0.18s, `ease: "back.out(2)"`
  (um pop rápido, não um fade lento).
- Peso/tamanho varia conforme a importância da palavra na frase (palavra-chave
  15-30% maior).
- Pode variar a posição vertical (centro, um pouco acima, um pouco abaixo) entre
  grupos consecutivos para dar sensação de ritmo — mas sempre dentro da faixa
  título-segura (80% central).
- Esse estilo substitui a legenda de rodapé pela própria cena (coordene com o
  roteiro: se o estilo é texto-vivo, as cenas já cumprem o papel da legenda
  palavra por palavra "grande"; a legenda pequena do rodapé, gerada
  automaticamente, continua aparecendo para quem assiste sem som — não desligue).

## O que evitar
- Parágrafos inteiros na tela ao mesmo tempo.
- Fade lento tipo apresentação corporativa.
- Texto pequeno (o conceito é "a palavra ocupa a tela").
- Mais de 2 famílias de fonte.
- Mais de ~0.15s de tela 100% vazia entre uma palavra e a próxima dentro da
  MESMA cena (um "respiro" rápido é intencional no ritmo do estilo; um
  silêncio visual longo parece erro).

## Os dois formatos (vertical e horizontal)

O template vem pronto em **vertical (1080×1920)**. Depois de copiar
`template/` para `videos/<id>/video/`, rode
`python scripts/preparar_formato.py videos/<id>` (lê o `formato:` do
roteiro.md ou o padrão do `canal.json`) ANTES de escrever as cenas — ele ajusta
viewport/CSS/`data-width`/`data-height` pro tamanho certo.

- **Vertical (1080×1920):** 1-4 palavras empilhadas, ocupando quase a largura
  toda, centralizadas na tela.
- **Horizontal (1920×1080):** a largura sobra — deixe a(s) palavra(s) crescer
  em LARGURA (fonte maior, até 1-2 palavras por vez em vez de 3-4), nunca
  empilhe mais linhas pra preencher a altura. Mantenha o texto dentro da faixa
  central entre ~25% e ~75% da altura: não encoste no topo (ali entra o
  título do vídeo quando ele aparece sugerido na tela de outro vídeo) nem no
  rodapé (ali mora a legenda pequena automática, hoje maior que antes —
  ~70px/faixa ~82-89% da altura — mas ainda assim é uma legenda de apoio, não
  o "texto vivo" principal).
