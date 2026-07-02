#!/bin/bash
set -e
cd "$(dirname "$0")"

VENV=".venv"

if [ ! -d "$VENV" ]; then
    echo "→ Criando ambiente virtual…"
    python3 -m venv "$VENV"
    source "$VENV/bin/activate"
    pip install --upgrade pip -q
    pip install -r requirements.txt -q
    echo "✓ Instalação concluída."
else
    source "$VENV/bin/activate"
fi

# Verifica Acessibilidade
python3 - <<'PY'
import subprocess, sys
r = subprocess.run(
    ["osascript", "-e", 'tell application "System Events" to get name of first process'],
    capture_output=True
)
if r.returncode != 0:
    print("⚠️  Permissão de ACESSIBILIDADE necessária:")
    print("   Ajustes do Sistema → Privacidade e Segurança → Acessibilidade → Terminal ✓")
    sys.exit(1)
PY

# Verifica Microfone
python3 - <<'PY'
import sys
try:
    import sounddevice as sd
    sd.query_devices(kind="input")
except Exception as e:
    print(f"⚠️  Permissão de MICROFONE necessária: {e}")
    print("   Ajustes do Sistema → Privacidade e Segurança → Microfone → Terminal ✓")
    sys.exit(1)
PY

# Garante que o Ollama está rodando
if ! pgrep -x "ollama" > /dev/null; then
    echo "→ Iniciando Ollama em background…"
    ollama serve &>/tmp/ollama.log &
    sleep 2
fi

# Interface nativa macOS (menu bar + painel)
python3 app_macos.py "$@"
