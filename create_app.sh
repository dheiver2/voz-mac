#!/bin/bash
set -e
cd "$(dirname "$0")"
PROJECT_DIR="$(pwd)"
DESKTOP="$HOME/Desktop"
APP="$DESKTOP/VozMac.app"
PYTHON="$HOME/.vozmac-venv/bin/python3"

echo "→ Gerando ícone…"
python3 make_icon.py

echo "→ Criando bundle .app…"
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS"
mkdir -p "$APP/Contents/Resources"

# ── Info.plist ────────────────────────────────────────────────────────────────
cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key>          <string>VozMac</string>
  <key>CFBundleDisplayName</key>   <string>Voz Mac</string>
  <key>CFBundleIdentifier</key>    <string>br.dheiver.vozmac</string>
  <key>CFBundleVersion</key>       <string>1.0</string>
  <key>CFBundleIconFile</key>      <string>AppIcon</string>
  <key>CFBundleExecutable</key>    <string>VozMac</string>
  <key>LSUIElement</key>           <true/>
  <key>NSMicrophoneUsageDescription</key>
    <string>Voz Mac precisa do microfone para capturar seus comandos.</string>
  <key>NSAppleEventsUsageDescription</key>
    <string>Voz Mac controla apps via AppleScript.</string>
</dict>
</plist>
PLIST

# ── ícone ─────────────────────────────────────────────────────────────────────
cp "$PROJECT_DIR/VozMac.icns" "$APP/Contents/Resources/AppIcon.icns"

# ── executável Python puro ────────────────────────────────────────────────────
cat > "$APP/Contents/MacOS/VozMac" <<PYEOF
#!$PYTHON
import subprocess, os, sys, time

if subprocess.run(["pgrep", "-x", "ollama"], capture_output=True).returncode != 0:
    subprocess.Popen(["/opt/homebrew/bin/ollama", "serve"],
                     stdout=open("/tmp/ollama.log", "w"), stderr=subprocess.STDOUT)
    time.sleep(2)

sys.path.insert(0, "$PROJECT_DIR")
os.chdir("$PROJECT_DIR")

from app_macos import VozMacApp
VozMacApp().run()
PYEOF
chmod +x "$APP/Contents/MacOS/VozMac"

# remove quarentena (bloqueia apps não assinados)
xattr -cr "$APP"

touch "$APP"
echo ""
echo "✅  VozMac.app criado na Área de Trabalho!"
echo "   Dê duplo clique para iniciar."
