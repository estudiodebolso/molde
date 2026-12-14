#!/usr/bin/env python3
"""preparar_formato.py — ajusta as dimensões de um projeto HyperFrames recém-
copiado (videos/<id>/video) para o formato do vídeo (vertical ou horizontal),
ANTES de escrever as cenas de verdade. Não gera voz, não chama rede, não
renderiza — só reescreve viewport/CSS/data-width/data-height.

Uso:
    python scripts/preparar_formato.py videos/<id>
        -> usa o `formato:` do roteiro.md (se o campo existir) ou, senão,
           o formato padrão do canal.json.
    python scripts/preparar_formato.py videos/<id> horizontal
        -> força um formato específico (sobrepõe roteiro.md/canal.json;
           útil pra testar ou pra decidir o formato antes de escrever o
           roteiro).

Rode isso logo depois do passo "copie a pasta estilos/<estilo>/template/
para videos/<id>/video/" do CLAUDE.md — as cenas que você escrever depois já
nascem no tamanho certo (e o `montar_video.py` roda isso de novo sozinho no
Actions como rede de segurança, então nunca fica "preso" no formato errado).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import formato  # noqa: E402


def main() -> int:
    if len(sys.argv) not in (2, 3):
        sys.exit("uso: python scripts/preparar_formato.py videos/<id> [vertical|horizontal]")
    pasta = Path(sys.argv[1]).resolve()
    raiz = pasta.parent.parent
    video = pasta / "video"
    if not video.is_dir():
        sys.exit(f"[erro] nao achei {video} (copie estilos/<estilo>/template/ para la antes)")

    canal_f = raiz / "canal.json"
    canal = json.loads(canal_f.read_text(encoding="utf-8")) if canal_f.exists() else {}

    fm = {}
    roteiro = pasta / "roteiro.md"
    if roteiro.exists():
        fm = formato.ler_front_matter(roteiro.read_text(encoding="utf-8"))
    if len(sys.argv) == 3:
        fm = {**fm, "formato": sys.argv[2]}

    fmt = formato.resolver(canal, fm)
    alterados = formato.aplicar(video, fmt)
    if alterados:
        print(f"ok: projeto ajustado para {fmt['nome']} ({fmt['largura']}x{fmt['altura']}) "
              f"em {len(alterados)} arquivo(s):")
        for a in alterados:
            print(f"  - {a}")
    else:
        print(f"ok: projeto ja estava no formato {fmt['nome']} ({fmt['largura']}x{fmt['altura']}); nada pra mudar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
