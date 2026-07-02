from .base import run_applescript, notify, escape_as


def abrir():
    run_applescript('tell application "WhatsApp" to activate')
    notify("Voz Mac", "WhatsApp aberto")


def enviar_mensagem(contato: str, mensagem: str):
    script = f"""
    tell application "WhatsApp" to activate
    delay 1
    tell application "System Events"
        tell process "WhatsApp"
            keystroke "f" using command down
            delay 0.5
            keystroke "{escape_as(contato)}"
            delay 1
            key code 36
            delay 0.5
            keystroke "{escape_as(mensagem)}"
            delay 0.3
            key code 36
        end tell
    end tell
    """
    run_applescript(script)
    notify("WhatsApp", f"Mensagem enviada para {contato}")


def nova_conversa():
    script = """
    tell application "WhatsApp" to activate
    delay 0.5
    tell application "System Events"
        tell process "WhatsApp"
            keystroke "n" using command down
        end tell
    end tell
    """
    run_applescript(script)
