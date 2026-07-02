"""
Captura áudio enquanto ESPAÇO estiver pressionado (push-to-talk).
Usa sounddevice (PortAudio embutido — sem dependência do sistema).
"""

import threading
from typing import Optional
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
from pynput import keyboard
from rich.console import Console
import voice as tts

SAMPLE_RATE = 16_000
console = Console()
_model: Optional[WhisperModel] = None


def carregar_modelo(tamanho: str = "small"):
    global _model
    console.print(f"[cyan]Carregando Whisper [{tamanho}]…[/cyan]")
    _model = WhisperModel(tamanho, device="cpu", compute_type="int8")
    console.print("[green]Whisper pronto.[/green]")


def _transcrever(audio: np.ndarray) -> str:
    segs, _ = _model.transcribe(audio, language="pt", beam_size=5)
    return " ".join(s.text for s in segs).strip()


def escutar(callback):
    gravando = threading.Event()
    frames: list[np.ndarray] = []
    lock = threading.Lock()

    def audio_callback(indata, frame_count, time_info, status):
        if gravando.is_set():
            with lock:
                frames.append(indata[:, 0].copy())

    stream = sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        blocksize=1024,
        callback=audio_callback,
    )

    # loop de processamento em thread separada
    def _loop():
        while True:
            gravando.wait()              # espera apertar espaço
            with lock:
                frames.clear()
            console.print("[yellow]● Gravando…[/yellow]", end="\r")
            # aguarda soltar
            while gravando.is_set():
                threading.Event().wait(0.02)
            with lock:
                dados = frames.copy()
            if dados:
                console.print("[blue]  Transcrevendo…[/blue]", end="\r")
                audio = np.concatenate(dados)
                texto = _transcrever(audio)
                if texto:
                    console.print(f"\n[bold green]Você:[/bold green] {texto}")
                    callback(texto)

    threading.Thread(target=_loop, daemon=True).start()

    def on_press(key):
        if key == keyboard.Key.space:
            tts.parar()
            gravando.set()

    def on_release(key):
        if key == keyboard.Key.space:
            gravando.clear()
        if key == keyboard.Key.esc:
            return False

    console.print(
        "\n[bold cyan]Segure [ESPAÇO] para falar  •  [ESC] para sair[/bold cyan]\n"
    )
    with stream:
        with keyboard.Listener(on_press=on_press, on_release=on_release) as lst:
            lst.join()
