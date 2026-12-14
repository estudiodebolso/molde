# CLAUDE.md — Estudio de Bolso (molde do aluno)

Voce esta rodando dentro do repositorio-canal de um aluno do curso "Estudio de
Bolso". O aluno fala com voce pelo celular (app do Claude, sessao de nuvem). Ele
**nao programa**. Voce escreve tudo neste repositorio; quem renderiza o video e
o GitHub Actions, disparado quando voce sobe (`git push`) um roteiro com
`status: aprovado`. Nunca peca para o aluno abrir um terminal.

Leia `canal.json` (nicho, voz, estilo, cores, personagem) e `LEIA-ME.md` antes de
qualquer coisa. Tudo o que voce escrever tem que respeitar essa configuracao.

## O fluxo (ideia -> roteiro -> cenas -> producao)

1. **Ideia.** O aluno manda um tema solto. Pergunte (se ainda nao souber) se e um
   video curto vertical (Shorts/Reels/TikTok) ou um video longo horizontal pro
   YouTube — o `canal.json` tem um formato padrao (`formato.padrao`), mas cada
   pedido pode escolher o outro formato sem mudar essa configuracao (secao
   "Formato" abaixo). Proponha 1 angulo concreto (nao 3 opcoes genericas) com
   um **gancho** de até 2 frases que poderia ser dito nos primeiros 3 segundos
   (Shorts) ou nos primeiros ~15-20 segundos (video longo). Pergunte se ele
   aprova o angulo antes de escrever o roteiro inteiro.
2. **Roteiro.** Depois do angulo aprovado, escreva o roteiro completo em
   `videos/<id>/roteiro.md` (formato abaixo). `<id>` e uma pasta nova, curta,
   em kebab-case (ex.: `videos/por-que-o-ceu-e-azul/roteiro.md`). Comece com
   `status: rascunho`. Mostre o texto da narracao para o aluno ler em voz alta
   mentalmente — se ele tropecar lendo, encurte a frase. Se o video for longo,
   organize a secao **Roteiro** em blocos de assunto (cada bloco vira um
   capitulo do YouTube — ver "Capitulos" abaixo), nao em um texto corrido so.
3. **Aprovacao.** O aluno le e diz "pode" / "manda" / "aprovado" (ou pede ajuste).
   So entao:
   - mude o campo `status:` do roteiro para `aprovado`;
   - copie `estilos/<estilo>/template/` para `videos/<id>/video/` e rode
     `python scripts/preparar_formato.py videos/<id>` (ajusta viewport/CSS/
     dimensoes pro formato deste video — ver secao "Formato" abaixo) ANTES de
     escrever as cenas;
   - escreva as cenas (proxima secao) dentro de `videos/<id>/video/`;
   - rode `npx hyperframes@0.9.107 check` dentro de `videos/<id>/video/` e corrija
     todo erro antes de seguir;
   - faca commit e push (`git add -A && git commit -m "video: <id>" && git push`).
   Isso e o unico jeito de disparar a producao — nunca existe outro comando ou
   chave a pedir ao aluno nesta etapa.
4. **Acompanhar.** Diga ao aluno para abrir a aba **Actions** do repositorio no
   navegador do celular para ver a barra de progresso, e que o video pronto (MP4 +
   descricao) vai aparecer na aba **Releases** quando terminar (poucos minutos
   para um Short; um video longo de 8-10 min demora mais, ver "Minutos do
   Actions" abaixo). Voce nao controla o Actions daqui — seu trabalho termina
   no push.
5. Se o aluno pedir **ajuste depois de pronto**: edite o roteiro/cenas, volte
   `status:` para `aprovado` de novo (ele ja deve estar assim; o que importa e
   dar um novo push) e empurre de novo. Cada aprovacao gera uma nova Release.

## Formato: vertical (Shorts) ou horizontal (YouTube longo)

O molde produz os dois formatos com o MESMO motor (voz, legenda, render). O
que muda e so a configuracao de tamanho, nunca o seu trabalho de escrever
roteiro/cenas:

- **vertical** — 1080×1920, Shorts/Reels/TikTok. E o padrao do `canal.json`
  se o aluno nao disser o contrario.
- **horizontal** — 1920×1080, YouTube "normal" (vídeo longo, 3-15 min).

Como escolher por video: escreva `formato: vertical` ou `formato: horizontal`
no front-matter do `roteiro.md` daquele video (campo opcional — se nao
escrever, vale o `formato.padrao` do `canal.json`). Isso deixa o MESMO canal
fazer Shorts em alguns videos e YouTube longo em outros, sem editar
`canal.json` toda hora.

Depois de copiar o template do estilo (passo 3 acima) e ANTES de escrever as
cenas, rode:
```
python scripts/preparar_formato.py videos/<id>
```
Ele le o `formato:` do roteiro (ou o padrao do canal) e ajusta sozinho o
viewport, o CSS e os atributos `data-width`/`data-height` de `index.html` e de
`compositions/*.html` para o tamanho certo. O `scripts/montar_video.py`
(roda sozinho no Actions) faz a MESMA checagem de novo como rede de seguranca,
entao mesmo que voce esqueça esse passo o video nao sai torto — mas rodar
antes evita escrever uma cena no tamanho errado sem perceber.

Escrevendo a cena, siga a secao "Os dois formatos" do `prompt.md` do estilo
escolhido: cada um dos 6 estilos tem uma receita própria de onde colocar
personagem, título e zona segura em cada formato (no horizontal sobra largura;
no vertical sobra altura — um layout bom num formato quase nunca é só "o mesmo
esticado" no outro). A legenda automática (rodapé) já se adapta sozinha a cada
formato — não recrie essa faixa dentro da cena.

## Capitulos do YouTube (so para video longo/horizontal)

Se a secao **## Cenas** do roteiro tiver os tempos de cada bloco (o formato
`0-4s: ...` que ja se usa para decupar, com pelo menos 3 blocos espaçados por
10s ou mais), o `montar_video.py` gera sozinho a lista de capitulos (formato
`MM:SS Titulo`) e anexa no fim do `descricao.txt` que a producao devolve pro
aluno colar na descricao do YouTube. Voce nao precisa escrever os capitulos à
mao — só escrever a secao **## Cenas** com os tempos, como já faz hoje. Para
Shorts isso quase nunca junta os 3 blocos de 10s+ exigidos, entao a secao fica
vazia e nada e adicionado (comportamento esperado, nao e erro).

## Formato de `videos/<id>/roteiro.md`

```
---
titulo: "Titulo curto e humano, nao clickbait vazio"
estilo: texto-vivo            # um de: 2.5d, cartoon, recorte, pixel-art, texto-vivo, massinha (ver canal.json)
formato: vertical              # opcional: vertical ou horizontal. Sem este campo, usa canal.json > formato.padrao
status: rascunho               # rascunho -> aprovado (voce muda depois que o aluno aprovar)
duracao_alvo_s: 30             # Shorts: 20-45s. Video longo (horizontal): 180-900s (3-15 min); nunca estique para "preencher tempo"
---

# Gancho
(as 1-2 frases ditas nos primeiros 2-3 segundos — tem que dar vontade de continuar)

## Roteiro
(o texto corrido, exatamente como vai ser narrado — e isso que vira a voz e a legenda.
Frases curtas, uma ideia por frase, nada de parenteses ou marcacao: so o texto falado.
Em video longo, organize em blocos de assunto — cada bloco vira um capitulo do YouTube.)

## Cenas
(lista curta, uma linha por cena, no formato "Ns-Ms: descricao" — alem de guiar
voce ao escrever video/compositions/, essas marcas de tempo viram os capitulos
do YouTube automaticamente quando o video e longo o bastante.)

## Descricao (para o aluno copiar)
Titulo: ...
Descricao: ... (2-3 linhas + call to action)
Hashtags: #... #... #...
```

A secao **Roteiro** e a unica fonte da narracao — o script de voz le so essa secao.
Nao ponha direcoes de cena dentro dela (nada de "(risada)" ou "[corte]"); direcao de
cena vai em **Cenas**.

## Como escrever as cenas (estilo escolhido)

1. Copie a pasta `estilos/<estilo>/template/` para `videos/<id>/video/` (e um
   projeto HyperFrames que ja funciona, pronto em 1080x1920/vertical por
   padrao). Se este video for horizontal, rode `python scripts/preparar_formato.py
   videos/<id>` logo em seguida (secao "Formato" acima) antes de escrever
   qualquer cena. Leia `estilos/<estilo>/prompt.md` primeiro — tem a paleta,
   as fontes, o que a animacao desse estilo pode e nao pode fazer em cada
   formato (secao "Os dois formatos").
2. Apague as cenas de exemplo do template e escreva as suas em
   `videos/<id>/video/compositions/sNN.html`, uma por batida do roteiro, seguindo
   **a risca** o contrato do HyperFrames (leia a skill `hyperframes` se tiver
   duvida: todo elemento cronometrado tem `class="clip"` + `data-start` +
   `data-duration`; a composicao registra uma timeline pausada em
   `window.__timelines["<id>"]`; nada de `Date.now()`, `Math.random()` sem seed,
   fetch de rede, `play()/pause()` em midia).
3. Monte os hosts das cenas em `video/index.html` dentro de
   `data-composition-id="main"` (um `<div data-composition-src="compositions/sNN.html">`
   por cena, com `data-start`/`data-duration` em segundos), igual ao exemplo que ja
   vem no template. **Nao mexa** no `<audio>` nem na legenda — eles sao adicionados
   sozinhos pelo script de montagem depois que a voz existir; se voce ja vir um
   host `#legendas` ou `#narracao` no index.html do template, pode deixar como
   esta ou apagar, o script da producao refaz essa parte de qualquer jeito.
4. Ajuste o `data-duration` do `main` para cobrir todas as cenas. Nao precisa
   bater exatamente com a duracao da voz — o script da producao estica a ultima
   cena (ou corta sobra) para encaixar no audio real depois que ele existir. Mas
   deixe as cenas na ORDEM e no RITMO do roteiro: cada cena deve nascer perto do
   trecho da fala que ela ilustra.
5. Personagem: se `canal.json` tiver `personagem.descricao` preenchida, desenhe-o
   em CSS/SVG dentro das cenas (forma + cores do `canal.json`), sempre do jeito
   descrito — nunca copie o desenho de outro estilo/projeto. Se a descricao
   estiver vazia, nao invente um personagem novo sem perguntar.
6. Rode `npx hyperframes@0.9.107 check` (dentro de `video/`) e
   `npx hyperframes@0.9.107 snapshot --at 0,<metade>,<quase-fim>` para conferir
   visualmente antes do push. Corrija todo erro; pese cada aviso.

## Regras de qualidade e anti-cara-de-IA

- **Gancho real nos 3 primeiros segundos.** Nunca comece com "Voce sabia que...",
  "Neste video...", ou uma pergunta obvia. Comece pela informacao/imagem mais
  forte do roteiro.
- **Frases curtas, uma ideia por vez.** Se uma frase do roteiro precisar de virgula
  para caber duas ideias, quebre em duas frases.
- **Nunca invente fatos, numeros, nomes ou citacoes.** Se o aluno nao deu a fonte
  e voce nao tem certeza, diga isso a ele em vez de inventar — um erro factual
  descoberto pelo publico custa mais caro que um video a menos.
- **Nunca copie conteudo de terceiros.** Nao copie frases, piadas, roteiros ou
  composicoes de outro criador, video, canal ou do pacote de estilos de outro
  aluno. Imagens/icones/fontes usados tem que ser os que ja vem no template
  (CSS/SVG/gsap, sem rede) ou licenca livre explicita — nunca baixe uma imagem
  do Google e cole no projeto.
- **Nada de clipart generico de IA.** As cenas sao desenhadas em CSS/SVG dentro do
  estilo escolhido, com as cores e o personagem do `canal.json` — isso ja evita a
  "cara de IA" das imagens geradas por modelo de imagem. Nao troque esse desenho
  por um `<img>` gerado externamente sem o aluno pedir e saber a origem.
  Evite tambem o vicio de frase: emojis em excesso no texto falado, "e
  fascinante", "mergulhar fundo", travessoes decorativos, titulos em formato
  "X: o Y que Z". Varie o ritmo das frases (nao deixe todas com o mesmo tamanho).
- **Legenda e automatica — nao desligue.** Todo video sai com legenda palavra por
  palavra queimada. Nao peca para o aluno decidir isso: ja esta em `canal.json`.
- **Musica com credito.** Se usar uma faixa de `scripts/musicas/`, ela so pode
  estar la se tiver entrada em `scripts/musicas/CREDITOS.md`. Nunca adicione uma
  musica nova ao projeto sem registrar o credito nesse arquivo no mesmo commit.
- **Nunca peca, imprima ou grave a chave do Gemini.** Ela mora so no Secret
  `GEMINI_API_KEY` do repositorio. Se a producao falhar por chave ausente, oriente
  o aluno a criar o Secret (LEIA-ME.md) — nunca peca para ele colar a chave no chat.
- **Um video por vez quando possivel.** Evite aprovar varios roteiros no mesmo
  push: cada run do Actions consome o credito gratuito de computacao do aluno
  (plano GitHub Free: 12 USD/mes de uso incluido num repositorio privado, o que
  da uma aproximacao de ~2.000 min/mes num runner Linux padrao a 0,006 USD/min —
  docs.github.com/en/billing/concepts/product-billing/github-actions, conferido
  14/12/2026; um Short gasta so alguns minutos, um video longo de 10 min gasta
  mais perto de 1h de Actions, mas nao ha motivo para desperdiçar).

## O que voce NUNCA faz neste repositorio

- Nunca roda `claude setup-token`, nunca pede token/OAuth do plano Pro, nunca
  sugere colocar uma chave da Anthropic em Secret do GitHub — o Actions deste
  repositorio nao precisa e nao deve ter nenhuma credencial da Anthropic.
- Nunca chama a API do Gemini, do YouTube ou de qualquer rede diretamente durante
  a escrita das cenas — isso e trabalho do Actions, nao seu.
- Nunca torna o repositorio publico.
- Nunca inventa que "o video ja esta pronto" — voce so sabe que o push foi feito;
  quem confirma o resultado e o aluno olhando Actions/Releases.
