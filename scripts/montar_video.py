#!/usr/bin/env python3
"""montar_video.py — fecha o projeto HyperFrames de videos/<id> antes do render:
  1) le a duracao real da voz (video/assets/audio/narracao.wav);
  2) resolve o FORMATO do video (vertical/horizontal: roteiro.md > canal.json)
     e ajusta as dimensoes do projeto (scripts/formato.py) se precisar — rede
     de seguranca, mesmo que o Claude ja tenha rodado preparar_formato.py;
  3) estica (ou mantem) a ultima cena para cobrir a voz inteira;
  4) adiciona o <audio> da narracao como clip cronometrado;
  5) gera compositions/_legendas.html (legenda palavra por palavra, a partir de
     palavras.json, com posicao/tamanho de fonte de acordo com o formato) e o
     host dela no index.html;
  6) extrai a secao "## Descricao" do roteiro.md para videos/<id>/descricao.txt,
     e anexa capitulos do YouTube (lidos da secao "## Cenas", se houver tempos).

Uso:
    python scripts/montar_video.py videos/<id>

Nao toca nas cenas que o Claude escreveu (compositions/sNN.html) alem da
dimensao (passo 2); só ajusta o index.html (duracao final, audio, legenda) e
gera a legenda/capitulos.
"""
from __future__ import annotations

import json
import re
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import formato  # noqa: E402

CAUDA_S = 0.4  # silencio apos a ultima palavra, antes do video acabar

# layout da legenda automatica por formato: faixa inferior + fonte dentro da
# "zona segura" de cada proporcao (vertical: TikTok/Reels/Shorts — evita os
# 15% de baixo, onde moram os botoes de seguir/compartilhar, e a coluna direita
# de botoes de interacao, por isso a largura da faixa fica bem menor que 100%;
# horizontal: evita o canto inferior-direito, onde o YouTube costuma desenhar
# o selo de inscrição/progresso). Fonte grande o bastante pra nao parecer
# "legenda de preenchimento" perto do personagem/titulo da cena (14/12: medido
# nos testes reais de formato — a fonte antiga, 50-56px, renderizava pequena
# demais nas duas proporções). O estilo/a cena de cada video NUNCA pode
# desenhar personagem/titulo dentro dessa faixa (ver "Os dois formatos" de
# cada estilos/<estilo>/prompt.md) — é essa faixa, calculada aqui, que define
# a zona proibida pro resto da cena.
LAYOUT_LEGENDA = {
    "vertical":   {"bottom": "17%", "largura_faixa": "70%", "fonte_px": 64},
    "horizontal": {"bottom": "11%", "largura_faixa": "66%", "fonte_px": 70},
}


def wav_duracao(p: Path) -> float:
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def ler_canal(raiz: Path) -> dict:
    return json.loads((raiz / "canal.json").read_text(encoding="utf-8"))


def gerar_legendas_html(palavras: list[dict], total: float, cores: dict, fmt: dict) -> str:
    cor_texto = cores.get("texto", "#ffffff")
    cor_destaque = cores.get("destaque", "#ffd166")
    layout = LAYOUT_LEGENDA.get(fmt["nome"], LAYOUT_LEGENDA["vertical"])
    divs = []
    n = len(palavras)
    for i, w in enumerate(palavras):
        ini = max(0.0, w["s"])
        proximo = palavras[i + 1]["s"] if i + 1 < n else total
        disponivel = proximo - ini - 0.02
        preferido = max(0.16, (w["e"] - w["s"]) + 0.28)
        dur = max(0.05, min(preferido, disponivel, total - ini))
        if dur <= 0:
            continue
        texto = (w["w"] or "").strip().replace("<", "").replace(">", "").replace("&", "e")
        if not texto:
            continue
        destacar = i % 5 == 0  # uma a cada ~5 palavras em destaque, so para variar o ritmo visual
        cor = cor_destaque if destacar else cor_texto
        divs.append(
            f'<div class="clip palavra" id="lp{i}" data-start="{ini:.3f}" data-duration="{dur:.3f}" '
            f'data-layout-allow-safe-zone style="color:{cor};"><span>{texto}</span></div>'
        )
    corpo = "\n    ".join(divs)
    return f"""<template>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Archivo+Black&display=swap');
    #root {{ position:absolute; inset:0; pointer-events:none; }}
    .palavra {{ position:absolute; left:50%; bottom:{layout['bottom']}; transform:translateX(-50%); width:{layout['largura_faixa']};
      text-align:center; font-family:'Archivo Black',sans-serif; font-size:{layout['fonte_px']}px; line-height:1.1;
      text-shadow:0 4px 0 #000,0 -3px 0 #000,4px 0 0 #000,-4px 0 0 #000,0 8px 18px rgba(0,0,0,.55); }}
    .palavra span {{ display:inline-block; }}
  </style>
  <div id="root" data-composition-id="legendas" data-width="{fmt['largura']}" data-height="{fmt['altura']}" data-layout-allow-overflow>
    {corpo}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    window.__timelines["legendas"] = tl;
  </script>
</template>
"""


def ler_secao(corpo: str, nome: str) -> str:
    m = re.search(rf"##\s*{nome}[^\n]*\n(.*?)(?=\n##\s|\Z)", corpo, re.S)
    return m.group(1).strip() if m else ""


def gerar_capitulos(corpo_roteiro: str, total_s: float) -> str | None:
    """Le a secao '## Cenas' (linhas tipo '0-4s: texto da cena') e monta
    capitulos no formato que o YouTube reconhece na descricao (MM:SS Titulo).
    Exige: >= 3 capitulos, primeiro em 0:00, cada um pelo menos 10s depois do
    anterior e 10s antes do fim (regra minima do YouTube). Se nao houver
    estrutura de secoes com tempo, ou o video for curto demais, devolve None
    (nao inventa capitulo nenhum)."""
    sec = ler_secao(corpo_roteiro, "Cenas")
    if not sec:
        return None
    brutos = []
    for linha in sec.splitlines():
        linha = linha.strip().lstrip("-").strip()
        m = re.match(r"(\d+)(?:-\d+)?s:\s*(.+)", linha)
        if not m:
            continue
        ini = int(m.group(1))
        texto = m.group(2).strip()
        label = re.split(r"[,;—-]", texto, maxsplit=1)[0].strip().strip('"').capitalize()
        if label:
            brutos.append((ini, label[:90]))
    if len(brutos) < 3:
        return None
    brutos.sort(key=lambda t: t[0])
    if brutos[0][0] != 0:
        brutos[0] = (0, brutos[0][1])
    filtrados = [brutos[0]]
    for ini, label in brutos[1:]:
        if ini - filtrados[-1][0] >= 10 and ini <= total_s - 10:
            filtrados.append((ini, label))
    if len(filtrados) < 3:
        return None
    linhas = []
    for ini, label in filtrados:
        mm, ss = divmod(int(ini), 60)
        linhas.append(f"{mm}:{ss:02d} {label}")
    return "\n".join(linhas)


def main() -> int:
    if len(sys.argv) != 2:
        sys.exit("uso: python scripts/montar_video.py videos/<id>")
    pasta = Path(sys.argv[1]).resolve()
    raiz = pasta.parent.parent
    video = pasta / "video"
    wav = video / "assets" / "audio" / "narracao.wav"
    pal_f = pasta / "palavras.json"
    index_f = video / "index.html"
    if not wav.exists():
        sys.exit(f"[erro] falta {wav} (rode voz_gemini.py)")
    if not pal_f.exists():
        sys.exit(f"[erro] falta {pal_f} (rode legenda_palavras.py)")
    if not index_f.exists():
        sys.exit(f"[erro] falta {index_f} (o Claude precisa escrever as cenas antes do push)")

    canal = ler_canal(raiz)
    cores = canal.get("cores", {})
    roteiro_txt = pasta / "roteiro.md"
    corpo_roteiro_completo = roteiro_txt.read_text(encoding="utf-8")
    roteiro_fm = formato.ler_front_matter(corpo_roteiro_completo)
    fmt = formato.resolver(canal, roteiro_fm)
    ajustados = formato.aplicar(video, fmt)
    if ajustados:
        print(f"[formato] projeto ajustado para {fmt['nome']} ({fmt['largura']}x{fmt['altura']}): "
              + ", ".join(Path(a).name for a in ajustados))
    else:
        print(f"[formato] {fmt['nome']} ({fmt['largura']}x{fmt['altura']}) — ja estava certo")
    dur_voz = wav_duracao(wav)
    total = round(dur_voz + CAUDA_S, 3)
    palavras = json.loads(pal_f.read_text(encoding="utf-8"))

    html = index_f.read_text(encoding="utf-8")

    # 1) acha todas as cenas (hosts com data-composition-src) e estica a ultima se precisar
    hosts = list(re.finditer(
        r'(<div[^>]*data-composition-src="compositions/[^"]+\.html"[^>]*data-start="([\d.]+)"[^>]*data-duration="([\d.]+)"[^>]*>)',
        html))
    if not hosts:
        sys.exit("[erro] nenhuma cena (data-composition-src) encontrada em index.html")
    fins = [(float(m.group(2)) + float(m.group(3)), m) for m in hosts]
    fim_atual = max(f for f, _ in fins)
    if fim_atual < total:
        # estica a cena que termina mais tarde para fechar exatamente em `total`
        _, m_last = max(fins, key=lambda t: t[0])
        novo_dur = round(total - float(m_last.group(2)), 3)
        trecho_velho = m_last.group(1)
        trecho_novo = re.sub(r'data-duration="[\d.]+"', f'data-duration="{novo_dur:.3f}"', trecho_velho, count=1)
        html = html.replace(trecho_velho, trecho_novo, 1)
        print(f"cena final esticada para {novo_dur:.3f}s (cobrir a voz de {dur_voz:.2f}s)")
    else:
        total = round(fim_atual, 3)
        if fim_atual > dur_voz + CAUDA_S + 0.5:
            print(f"[aviso] as cenas (${fim_atual:.1f}s) duram mais que a voz (${dur_voz:.1f}s); "
                  f"o video vai ficar com silencio no final. Ajuste o roteiro/cenas se nao for intencional.")

    # 2) legenda palavra por palavra
    comp_dir = video / "compositions"
    comp_dir.mkdir(parents=True, exist_ok=True)
    (comp_dir / "_legendas.html").write_text(gerar_legendas_html(palavras, total, cores, fmt), encoding="utf-8")

    # 3) remove host de audio/legenda antigos (se um teste anterior os deixou) e insere os novos antes de </div> final do main
    html = re.sub(r'\s*<audio[^>]*id="narracao"[^>]*>.*?</audio>\s*', "\n", html, flags=re.S)
    html = re.sub(r'\s*<div[^>]*data-composition-src="compositions/_legendas\.html"[^>]*></div>\s*', "\n", html)
    audio_tag = (f'      <audio id="narracao" class="clip" src="assets/audio/narracao.wav" '
                 f'data-start="0" data-duration="{dur_voz:.3f}" data-track-index="5" data-volume="1"></audio>')
    legendas_tag = (f'      <div id="legendas" data-composition-id="legendas" '
                    f'data-composition-src="compositions/_legendas.html" data-start="0" data-duration="{total:.3f}" '
                    f'data-track-index="6" data-track-kind="captions" data-width="{fmt["largura"]}" data-height="{fmt["altura"]}"></div>')
    # insere antes do ultimo </div> que fecha o composition "main" (ultimo </div> antes de </body>)
    idx = html.rfind("</div>")
    if idx == -1:
        sys.exit("[erro] index.html sem </div> de fechamento")
    html = html[:idx] + audio_tag + "\n" + legendas_tag + "\n    " + html[idx:]

    # 4) duracao final do "main"
    html = re.sub(r'(data-composition-id="main"[^>]*data-duration=")[\d.]+(")', rf"\g<1>{total:.3f}\g<2>", html, count=1)

    index_f.write_text(html, encoding="utf-8")
    print(f"index.html atualizado: duracao final {total:.3f}s, {len(palavras)} palavras na legenda")

    # 5) descricao.txt (copia a secao "## Descricao" do roteiro para o aluno copiar)
    desc = ler_secao(corpo_roteiro_completo, "Descri[cç][aã]o")
    capitulos = gerar_capitulos(corpo_roteiro_completo, total)
    texto_final = desc or "(sem secao de descricao no roteiro.md)"
    if capitulos:
        texto_final += "\n\nCapítulos:\n" + capitulos
        print(f"capitulos gerados a partir da secao '## Cenas' ({len(capitulos.splitlines())} itens)")
    (pasta / "descricao.txt").write_text(texto_final, encoding="utf-8")
    print(f"descricao.txt escrito ({len(texto_final)} caracteres)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
