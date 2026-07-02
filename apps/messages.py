from .base import run_applescript, notify, escape_as


def abrir():
    run_applescript('tell application "Messages" to activate')
    notify("Voz Mac", "Mensagens aberto")


def enviar_mensagem(contato: str, mensagem: str):
    script = f"""
    tell application "Messages"
        set targetBuddy to "{escape_as(contato)}"
        set targetService to 1st service whose service type = iMessage
        set toBuddy to buddy targetBuddy of targetService
        send "{escape_as(mensagem)}" to toBuddy
    end tell
    """
    run_applescript(script)
    notify("Messages", f"Mensagem enviada para {contato}")
