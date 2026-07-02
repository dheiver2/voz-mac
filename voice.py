"""
Síntese de voz em PT-BR usando a voz neural Reed (macOS built-in).
Nenhuma dependência externa — apenas o comando `say` do macOS.
"""

import functools
import subprocess
import threading
from typing import Optional

# Voz neural PT-BR disponível no macOS (Configurações → Acessibilidade → Fala)
VOICE = "Reed (Português (Brasil))"
# Fallback caso Reed não esteja instalada
FALLBACK = "Luciana"

_lock = threading.Lock()
_proc: Optional[subprocess.Popen] = None


@functools.lru_cache(maxsize=1)
def _voz_disponivel() -> str:
    """Escolhe VOICE se instalada, senão cai para FALLBACK."""
    try:
        vozes = subprocess.run(
            ["say", "-v", "?"], capture_output=True, text=True, timeout=5
        ).stdout
        nome_reed = VOICE.split(" (")[0]
        if any(linha.startswith(nome_reed) for linha in vozes.splitlines()):
            return VOICE
    except Exception:
        pass
    return FALLBACK


def falar(texto: str, bloquear: bool = True):
    """Fala o texto em PT-BR. Se bloquear=False, retorna imediatamente."""
    global _proc
    with _lock:
        if _proc and _proc.poll() is None:
            _proc.terminate()
        _proc = subprocess.Popen(
            ["say", "-v", _voz_disponivel(), "-r", "185", texto],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    if bloquear:
        _proc.wait()


def falar_async(texto: str):
    threading.Thread(target=falar, args=(texto,), daemon=True).start()


def parar():
    global _proc
    with _lock:
        if _proc and _proc.poll() is None:
            _proc.terminate()
