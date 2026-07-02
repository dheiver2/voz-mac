from apps.base import escape_as


def test_escape_as_plain_text():
    assert escape_as("oi") == "oi"


def test_escape_as_escapes_quotes():
    assert escape_as('Diz "oi" pra ela') == 'Diz \\"oi\\" pra ela'


def test_escape_as_escapes_backslashes():
    assert escape_as("caminho\\arquivo") == "caminho\\\\arquivo"


def test_escape_as_prevents_script_breakout():
    malicioso = '" -- tell application "Finder" to delete everything --'
    escapado = escape_as(malicioso)
    assert '\\"' in escapado
    assert escapado.count('"') == 0 or all(
        escapado[i - 1] == "\\" for i, c in enumerate(escapado) if c == '"'
    )
