#!/usr/bin/env python3
"""voz_gemini.py — gera a narracao em WAV a partir de videos/<id>/roteiro.md,
usando a API do Gemini TTS com a chave do ALUNO (GEMINI_API_KEY).

Uso:
    python scripts/voz_gemini.py videos/<id>

Le a secao "## Roteiro" do roteiro.md (markdown com front-matter YAML simples),
gera o audio em pedacos (a API tem um limite por chamada) e salva em
    videos/<id>/video/assets/audio/narracao.wav

Nao usa nenhuma biblioteca externa (so stdlib) para nao depender de pip no runner.
Credito: baseado no mesmo endpoint/formato do FERRAMENTAS/narrar_gemini.py do curso.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
SR, SW, CH = 24000, 2, 1  # 24 kHz, 16-bit, mono (saida do TTS)
MAX_CHARS = 900  # geracoes muito longas tendem a derivar o tom da voz


def api_key() -> str:
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    if not k:
        sys.exit(
            "[erro] variavel GEMINI_API_KEY ausente. No repositorio do aluno: "
            "Settings > Secrets and variables > Actions > New repository secret, "
            "nome GEMINI_API_KEY, valor = chave gratuita do https://aistudio.google.com/apikey"
        )
    return k


def ler_canal(raiz: Path) -> dict:
    canal = json.loads((raiz / "canal.json").read_text(encoding="utf-8"))
    return canal.get("voz", {"model": "gemini-3.8-flash-tts", "voice": "Algieba",
                              "estilo": "Brazilian Portuguese. Natural narration."})


def ler_roteiro(pasta_video: Path) -> tuple[dict, str]:
    """Retorna (front-matter, texto da secao Roteiro)."""
    txt = (pasta_video / "roteiro.md").read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", txt, re.S)
    if not m:
        sys.exit("[erro] roteiro.md sem front-matter (precisa comecar com ---)")
    fm_txt, corpo = m.group(1), m.group(2)
    fm = {}
    for linha in fm_txt.splitlines():
        if ":" in linha:
            k, v = linha.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    sec = re.search(r"##\s*Roteiro\s*\n(.*?)(?=\n##\s|\Z)", corpo, re.S)
    if not sec:
        sys.exit("[erro] roteiro.md sem secao '## Roteiro'")
    return fm, sec.group(1).strip()


def split_paragraphs(text: str, max_chars: int) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    partes, cur = [], ""
    for p in paras:
        if len(p) > max_chars:
            for frase in re.split(r"(?<=[.!?])\s+", p):
                if cur and len(cur) + len(frase) + 1 > max_chars:
                    partes.append(cur)
                    cur = frase
                else:
                    cur = f"{cur} {frase}" if cur else frase
            continue
        if cur and len(cur) + len(p) + 2 > max_chars:
            partes.append(cur)
            cur = p
        else:
            cur = f"{cur}\n\n{p}" if cur else p
    if cur:
        partes.append(cur)
    return partes


class QuotaEsgotada(Exception):
    pass


def segundos_do_prazo(msg: str) -> float | None:
    cands = []
    for m in re.finditer(r"retry in\s+((?:\d+(?:\.\d+)?\s*[hms]\s*)+)", msg, re.I):
        s = 0.0
        for n, u in re.findall(r"(\d+(?:\.\d+)?)\s*([hms])", m.group(1), re.I):
            s += float(n) * {"h": 3600, "m": 60, "s": 1}[u.lower()]
        cands.append(s)
    for m in re.finditer(r'retryDelay"?\s*:\s*"?(\d+(?:\.\d+)?)s', msg):
        cands.append(float(m.group(1)))
    return max(cands) if cands else None


def tts(text: str, voice: str, style: str, model: str, key: str) -> bytes:
    content = {"type": "text", "text": text}
    if style:
        content["annotations"] = [{"type": "speech_metadata", "style": style}]
    body = json.dumps({
        "model": model,
        "input": [{"type": "user_input", "content": [content]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice}]},
    }).encode()
    espera = 20
    for tentativa in range(1, 7):
        req = urllib.request.Request(ENDPOINT, data=body, method="POST", headers={
            "x-goog-api-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:600]
            if e.code == 429:
                prazo = segundos_do_prazo(msg)
                if "PerDay" in msg or "per day" in msg.lower() or tentativa >= 4 or (prazo or 0) > 600:
                    raise QuotaEsgotada(msg)
                espera = max(espera, int(prazo) + 5) if prazo else espera
                print(f"    429 (limite por minuto) - esperando {espera}s...", flush=True)
            elif e.code >= 500:
                print(f"    HTTP {e.code} - tentando de novo em {espera}s...", flush=True)
            else:
                raise RuntimeError(f"HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"    rede: {e} - tentando de novo em {espera}s...", flush=True)
        time.sleep(espera)
        espera = min(espera * 2, 180)
    else:
        raise RuntimeError("falhou depois de varias tentativas")

    audio_b64 = None
    for step in data.get("steps", []):
        for c in step.get("content", []) or []:
            if c.get("type") == "audio" and c.get("data"):
                audio_b64 = c["data"]
    if audio_b64 is None and isinstance(data.get("output_audio"), dict):
        audio_b64 = data["output_audio"].get("data")
    if not audio_b64:
        raise RuntimeError("resposta sem audio: " + json.dumps(data)[:600])
    raw = base64.b64decode(audio_b64)
    if raw[:4] == b"RIFF":
        with wave.open(io.BytesIO(raw)) as w:
            if w.getframerate() != SR or w.getsampwidth() != SW or w.getnchannels() != CH:
                raise RuntimeError(f"formato inesperado: {w.getparams()}")
            return w.readframes(w.getnframes())
    return raw


def main() -> int:
    if len(sys.argv) != 2:
        sys.exit("uso: python scripts/voz_gemini.py videos/<id>")
    pasta = Path(sys.argv[1]).resolve()
    raiz = pasta.parent.parent  # videos/<id> -> raiz do repo
    saida = pasta / "video" / "assets" / "audio" / "narracao.wav"
    if saida.exists():
        print(f"ja existe {saida}; nada a fazer (apague o arquivo para refazer)")
        return 0

    cfg = ler_canal(raiz)
    fm, corpo = ler_roteiro(pasta)
    partes = split_paragraphs(corpo, MAX_CHARS)
    chars = sum(len(p) for p in partes)
    print(f"{len(partes)} parte(s), {chars} caracteres, voz={cfg.get('voice')}")

    key = api_key()
    pcm = b""
    try:
        for i, parte in enumerate(partes, 1):
            t0 = time.time()
            trecho = tts(parte, cfg.get("voice", "Algieba"), cfg.get("estilo", ""),
                         cfg.get("model", "gemini-3.8-flash-tts"), key)
            pcm += trecho
            if i < len(partes):
                pcm += b"\x00\x00" * int(SR * 0.35)  # respiro entre partes
            print(f"  parte {i}/{len(partes)} ok ({time.time()-t0:.0f}s)", flush=True)
    except QuotaEsgotada as e:
        prazo = segundos_do_prazo(str(e))
        quando = f"em {prazo/3600:.1f}h" if prazo else "prazo nao informado pelo Google"
        print(f"\n[parado] cota diaria do Gemini TTS esgotada ({quando}). "
              f"Nao fique tentando em laco: espere o prazo e rode de novo.\n{str(e)[:300]}")
        return 2

    saida.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(saida), "wb") as w:
        w.setnchannels(CH); w.setsampwidth(SW); w.setframerate(SR)
        w.writeframes(pcm)
    print(f"ok: {saida} ({len(pcm)/SW/SR/60:.2f} min)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
