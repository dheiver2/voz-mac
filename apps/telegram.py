from .base import run_applescript, notify, escape_as


def abrir():
    run_applescript('tell application "Telegram" to activate')
    notify("Voz Mac", "Telegram aberto")


def enviar_mensagem(contato: str, mensagem: str):
    script = f"""
    tell application "Telegram" to activate
    delay 1
    tell application "System Events"
        tell process "Telegram"
            keystroke "k" using command down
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
    notify("Telegram", f"Mensagem enviada para {contato}")


def novo_chat():
    script = """
    tell application "Telegram" to activate
    delay 0.5
    tell application "System Events"
        tell process "Telegram"
            keystroke "n" using command down
        end tell
    end tell
    """
    run_applescript(script)
