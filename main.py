#!/usr/bin/env python3
"""
voz-mac — controle por voz inteligente do MacBook Pro
  • Whisper local para transcrição PT-BR
  • Qwen2.5 3B via Ollama (100% local, sem API key)
  • Voz neural Reed PT-BR para respostas faladas
  • AppleScript para controlar Telegram, WhatsApp, iMessage
"""

import argparse
import os
import subprocess
import sys
from rich.console import Console
import voice
from listener import carregar_modelo, escutar
from commander import processar, OLLAMA_URL, MODEL

console = Console()

BANNER = """[bold cyan]
╔══════════════════════════════════════════╗
║         VOZ MAC  🎙️                     ║
║   Telegram · WhatsApp · iMessage + IA   ║
╚══════════════════════════════════════════╝[/bold cyan]
[dim]100% local — Whisper + Qwen2.5 via Ollama[/dim]

[bold]Exemplos:[/bold]
  [green]"Abre o Telegram"[/green]
  [green]"Manda oi pra Maria no WhatsApp"[/green]
  [green]"Envia mensagem pro Pedro no Telegram: Estou chegando"[/green]
"""


def checar_ollama():
    import httpx
    try:
        r = httpx.get("http://localhost:11434/api/tags", timeout=3)
        modelos = [m["name"] for m in r.json().get("models", [])]
        if not any(MODEL.split(":")[0] in m for m in modelos):
            console.print(f"[yellow]Modelo {MODEL} não encontrado. Baixando…[/yellow]")
            subprocess.run(["ollama", "pull", MODEL], check=True)
    except Exception:
        console.print("[red]❌ Ollama não está rodando.[/red]")
        console.print("   Inicie com: [bold]ollama serve[/bold]")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--modelo-whisper", default=os.getenv("WHISPER_MODEL", "small"),
                        choices=["tiny", "base", "small", "medium"])
    args = parser.parse_args()

    console.print(BANNER)
    checar_ollama()
    carregar_modelo(args.modelo_whisper)
    voice.falar("Olá! Estou pronta. Segure espaço e fale o comando.", bloquear=False)
    escutar(processar)


if __name__ == "__main__":
    main()
