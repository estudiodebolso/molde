#!/usr/bin/env python3
"""formato.py — formato de vídeo (vertical/horizontal) do Estúdio de Bolso.

Usado por `montar_video.py` (safety net automático, roda no Actions) e por
`preparar_formato.py` (o Claude do aluno roda isso logo depois de copiar um
template de estilo). Só mexe em texto (viewport/CSS/atributos de dimensão) —
nunca chama rede, nunca gera voz/legenda/render.

Duas opções, uma única fonte de verdade (FORMATOS):
    vertical   -> 1080x1920, 30fps (Shorts/Reels/TikTok — padrão do canal)
    horizontal -> 1920x1080, 30fps (YouTube, vídeo longo)

Resolução do formato de UM vídeo, do mais específico pro mais geral:
    1) `roteiro.md` (campo `formato:` no front-matter) — permite o MESMO canal
       fazer Shorts verticais e vídeos longos horizontais, episódio por
       episódio, sem mudar o canal.json;
    2) `canal.json` (`formato.padrao`) — o formato padrão do canal;
    3) "vertical", se nada estiver definido (mesmo comportamento de sempre).
"""
from __future__ import annotations

import re
from pathlib import Path

FORMATOS = {
    "vertical":   {"largura": 1080, "altura": 1920, "fps": 30},
    "horizontal": {"largura": 1920, "altura": 1080, "fps": 30},
}


def ler_front_matter(roteiro_md_texto: str) -> dict:
    """Lê o front-matter YAML simples (chave: valor, sem aninhamento) do topo
    de um roteiro.md. Devolve {} se não houver front-matter."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", roteiro_md_texto, re.S)
    if not m:
        return {}
    fm = {}
    for linha in m.group(1).splitlines():
        if ":" in linha:
            k, v = linha.split(":", 1)
            v = v.split("#", 1)[0]  # comentário inline, se houver
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm


def resolver(canal: dict, roteiro_fm: dict | None = None) -> dict:
    """Decide o formato final (nome + largura/altura/fps) para UM vídeo."""
    nome = ""
    if roteiro_fm:
        nome = (roteiro_fm.get("formato") or "").strip().lower()
    if not nome:
        nome = ((canal.get("formato") or {}).get("padrao") or "vertical").strip().lower()
    if nome not in FORMATOS:
        nome = "vertical"
    return {"nome": nome, **FORMATOS[nome]}


def _ajustar_arquivo(txt: str, alvo_largura: int, alvo_altura: int) -> tuple[str, bool]:
    """Reescreve viewport/CSS/data-width/data-height de 1 arquivo HTML para o
    tamanho alvo. Descobre o tamanho atual pelo par data-width/data-height
    (o canvas raiz de toda composição HyperFrames do molde declara os dois).
    Se o arquivo não tiver esses atributos, ou já estiver no tamanho certo,
    não mexe em nada (idempotente)."""
    m_w = re.search(r'data-width="(\d+)"', txt)
    m_h = re.search(r'data-height="(\d+)"', txt)
    if not m_w or not m_h:
        return txt, False
    lw, lh = int(m_w.group(1)), int(m_h.group(1))
    if lw == alvo_largura and lh == alvo_altura:
        return txt, False
    novo = txt
    # atributos data-width/data-height (todas as ocorrências: main + hosts de cena)
    novo = re.sub(rf'data-width="{lw}"', f'data-width="{alvo_largura}"', novo)
    novo = re.sub(rf'data-height="{lh}"', f'data-height="{alvo_altura}"', novo)
    # <meta name="viewport" content="width=1080, height=1920">
    novo = re.sub(rf'width={lw},\s*height={lh}', f'width={alvo_largura}, height={alvo_altura}', novo)
    # html, body { width:1080px; height:1920px; ... }
    novo = re.sub(rf'width:\s*{lw}px', f'width:{alvo_largura}px', novo)
    novo = re.sub(rf'height:\s*{lh}px', f'height:{alvo_altura}px', novo)
    return novo, novo != txt


def aplicar(video_dir: Path, fmt: dict) -> list[str]:
    """Aplica o formato resolvido a TODOS os HTML do projeto (index.html +
    compositions/*.html). Idempotente — arquivo já no tamanho certo não é
    tocado. Devolve a lista dos arquivos efetivamente alterados (pra log)."""
    alvo_largura, alvo_altura = fmt["largura"], fmt["altura"]
    alterados = []
    arquivos = [video_dir / "index.html"]
    comp = video_dir / "compositions"
    if comp.is_dir():
        arquivos += sorted(comp.glob("*.html"))
    for f in arquivos:
        if not f.exists():
            continue
        txt = f.read_text(encoding="utf-8")
        novo, mudou = _ajustar_arquivo(txt, alvo_largura, alvo_altura)
        if mudou:
            f.write_text(novo, encoding="utf-8")
            alterados.append(str(f))
    return alterados
