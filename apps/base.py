import subprocess


def run_applescript(script: str) -> str:
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "erro ao executar AppleScript")
    return result.stdout.strip()


def escape_as(texto: str) -> str:
    """Escapa aspas e barras invertidas antes de interpolar num script AppleScript."""
    return texto.replace("\\", "\\\\").replace('"', '\\"')


def notify(title: str, message: str):
    run_applescript(
        f'display notification "{escape_as(message)}" with title "{escape_as(title)}"'
    )
