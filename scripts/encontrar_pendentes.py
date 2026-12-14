#!/usr/bin/env python3
"""encontrar_pendentes.py — lista pastas videos/<id> com status: aprovado no
roteiro.md que ainda nao tem release pronta (videos/<id>/PRONTO.md ausente).
Imprime um JSON (lista de ids) na stdout, usado pelo workflow do GitHub Actions.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def status_de(roteiro: Path) -> str | None:
    txt = roteiro.read_text(encoding="utf-8")
    m = re.search(r"^status:\s*(\S+)", txt, re.M)
    return m.group(1).strip('"\'') if m else None


def main() -> int:
    pendentes = []
    pasta_videos = RAIZ / "videos"
    if not pasta_videos.is_dir():
        print(json.dumps(pendentes))
        return 0
    for d in sorted(pasta_videos.iterdir()):
        roteiro = d / "roteiro.md"
        if not roteiro.is_file():
            continue
        if d.name.startswith("_"):  # pastas de exemplo (ex.: _exemplo) nunca disparam produçao
            continue
        if status_de(roteiro) != "aprovado":
            continue
        if (d / "PRONTO.md").exists():
            continue
        pendentes.append(d.name)
    print(json.dumps(pendentes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
