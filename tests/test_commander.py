from unittest.mock import patch

from commander import processar


@patch("commander.voice.falar")
@patch("commander._interpretar")
def test_processar_pede_contato_quando_ausente(mock_interpretar, mock_falar):
    mock_interpretar.return_value = {
        "acao": "enviar_mensagem",
        "app": "whatsapp",
        "contato": None,
        "mensagem": None,
        "resposta": "ignorada",
    }
    processar("manda uma mensagem no whatsapp")
    mock_falar.assert_called_once_with("Pra quem você quer mandar a mensagem?")


@patch("commander.voice.falar")
@patch("commander._interpretar", side_effect=RuntimeError("ollama indisponível"))
def test_processar_trata_erro_do_llm(mock_interpretar, mock_falar):
    processar("qualquer coisa")
    mock_falar.assert_called_once_with("Tive um problema ao interpretar o comando.")


@patch("commander.voice.falar")
@patch("commander._interpretar")
def test_processar_chama_on_resposta_callback(mock_interpretar, mock_falar):
    mock_interpretar.return_value = {
        "acao": "resposta_verbal",
        "app": None,
        "contato": None,
        "mensagem": None,
        "resposta": "Olá!",
    }
    recebidas = []
    processar("oi", on_resposta=recebidas.append)
    assert recebidas == ["Olá!"]
    mock_falar.assert_called_once_with("Olá!")
