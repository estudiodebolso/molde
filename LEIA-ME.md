# Estúdio de Bolso — o seu molde

Este repositório é o seu canal. Você NÃO precisa saber programar, mexer em terminal
ou instalar nada no celular. Você conversa com o Claude (no app ou no site, numa
sessão de nuvem) e ele escreve tudo aqui dentro. A produção (voz, legenda, render)
acontece sozinha no GitHub, de graça, e o vídeo pronto volta para você.

## O caminho, em 6 passos

1. **Ideia** — você manda a ideia pelo chat do Claude ("quero um vídeo sobre X").
2. **Roteiro** — o Claude escreve o roteiro (gancho + texto) e te mostra. Você lê e aprova.
3. **Voz** — quando você aprova, o Claude marca o roteiro como `status: aprovado` e
   sobe (push) para o GitHub. Isso dispara a produção sozinha: a voz é gerada com a
   sua chave gratuita do Gemini.
4. **Animação** — as cenas no estilo que você escolheu (veja `canal.json`) já foram
   escritas pelo Claude antes do aprovado; a legenda palavra por palavra é gerada a
   partir da voz.
5. **Produção** — tudo isso roda nos servidores do GitHub, de graça: o plano GitHub
   Free dá 12 USD/mês de uso de computação num repositório privado, o que dá perto
   de 2.000 minutos por mês num runner Linux padrão (0,006 USD/min — conferido em
   docs.github.com em 14/12/2026). Nada pesa no seu celular.
6. **Pronto** — o MP4 e a descrição prontos para copiar aparecem como uma
   "Release" deste repositório. Abra a aba **Releases** pelo navegador do celular
   e baixe.

## Antes do primeiro vídeo

- [ ] Preencha `canal.json`: nicho do canal, cores, a descrição do seu personagem
      (se o seu canal tiver um) e o formato padrão (`formato.padrao`: `vertical`
      para Shorts/Reels/TikTok ou `horizontal` para vídeo longo de YouTube — dá
      pra pedir o outro formato num vídeo específico sem mudar isso aqui, é só
      falar com o Claude).
- [ ] Crie uma chave gratuita em https://aistudio.google.com/apikey (conta Google).
- [ ] Guarde essa chave como **Secret** deste repositório: Settings → Secrets and
      variables → Actions → New repository secret → nome `GEMINI_API_KEY`.
      (Nunca cole a chave no chat do Claude nem em nenhum arquivo do repositório.)
- [ ] Confira se o repositório está **privado** (Settings → general → Danger Zone).

## Pedindo um vídeo (depois do primeiro)

Fale com o Claude normalmente: "quero um vídeo curto sobre [tema]" (Shorts/Reels/
TikTok, vertical) ou "quero um vídeo longo pro YouTube sobre [tema]" (horizontal,
com capítulos). Ele propõe o roteiro, você aprova ou pede ajuste, e quando estiver
bom ele sobe sozinho. Você acompanha o progresso na aba **Actions** do repositório
(barra de progresso) e, no final, baixa na aba **Releases**. Um vídeo longo demora
bem mais que um Short pra renderizar (mais voz, mais legenda, mais cena) — é
normal a barra de progresso levar dezenas de minutos num vídeo de 10 minutos.

## Se a voz falhar

A chave gratuita do Gemini tem uma cota diária. Se ela acabar, a produção para e
mostra o horário em que a cota volta — não fica tentando sem parar. É só esperar e
pedir de novo (ou dar novo push) depois do horário indicado.

## Estrutura do repositório (não precisa mexer, é para curiosidade)

- `canal.json` — a configuração do seu canal.
- `estilos/` — os 6 estilos prontos (2.5D, Cartoon, Recorte, Pixel art, Texto vivo,
  Massinha), cada um com o prompt/regras e um modelo de cena funcionando.
- `videos/<id>/roteiro.md` — cada vídeo pedido vira uma pasta aqui.
- `scripts/` — o motor (voz, legenda, montagem). O Claude não precisa editar isso.
- `.github/workflows/produzir.yml` — a receita que roda no GitHub quando você aprova.

Qualquer dúvida, é só perguntar para o Claude dentro deste repositório — ele leu o
`CLAUDE.md` e sabe o fluxo inteiro.
