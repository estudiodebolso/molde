#!/usr/bin/env python3
"""legenda_palavras.py — transcreve videos/<id>/video/assets/audio/narracao.wav
palavra por palavra (faster-whisper, CPU) e salva videos/<id>/palavras.json:
    [{"w": "palavra", "s": 1.23, "e": 1.48}, ...]  (tempos em segundos)

Uso:
    python scripts/legenda_palavras.py videos/<id>

Modelo pequeno (small) para caber no tempo/CPU de um runner do GitHub Actions;
suficiente para legenda, nao para transcricao profissional.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        sys.exit("uso: python scripts/legenda_palavras.py videos/<id>")
    pasta = Path(sys.argv[1]).resolve()
    wav = pasta / "video" / "assets" / "audio" / "narracao.wav"
    saida = pasta / "palavras.json"
    if not wav.exists():
        sys.exit(f"[erro] nao achei {wav} (rode voz_gemini.py primeiro)")
    if saida.exists():
        print(f"ja existe {saida}; nada a fazer")
        return 0

    from faster_whisper import WhisperModel  # import tardio: so falha aqui se faltar instalar

    modelo = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    roteiro_txt = pasta / "roteiro.md"
    prompt = None
    if roteiro_txt.exists():
        prompt = roteiro_txt.read_text(encoding="utf-8")[:600]
    segs, info = modelo.transcribe(str(wav), language="pt", word_timestamps=True,
                                   beam_size=5, initial_prompt=prompt, vad_filter=False)
    pal = []
    for s in segs:
        for w in s.words:
            pal.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)})
    saida.write_text(json.dumps(pal, ensure_ascii=False), encoding="utf-8")
    dur = round(pal[-1]["e"], 1) if pal else 0
    print(f"ok: {len(pal)} palavras; {dur}s; {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
