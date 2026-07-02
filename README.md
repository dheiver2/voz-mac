# Voz Mac 🎙️

Controle por voz 100% local do seu MacBook para Telegram, WhatsApp e iMessage.

- **Whisper local** (faster-whisper) para transcrição em PT-BR
- **Qwen2.5 3B via Ollama** — 100% local, sem API key
- **Voz neural PT-BR** (comando `say` do macOS) para respostas faladas
- **AppleScript** para controlar Telegram, WhatsApp e iMessage

## Requisitos

- macOS
- [Ollama](https://ollama.com) instalado e rodando (`ollama serve`)
- Python 3.10+
- Permissões de **Microfone** e **Acessibilidade** concedidas ao Terminal (ou ao app gerado)

## Instalação

```bash
git clone https://github.com/<seu-usuario>/voz-mac.git
cd voz-mac
./run.sh
```

O `run.sh` cria o virtualenv, instala as dependências, verifica as permissões
necessárias, garante que o Ollama está rodando e abre o app de barra de menus.

## Uso

### App de barra de menus (recomendado)

```bash
./run.sh
```

Um ícone 🎙️ aparece na barra de menus. Clique em **Gravar** (ou `⌘R`) para
falar um comando, ou use o painel flutuante.

### CLI (push-to-talk)

```bash
python3 main.py
```

Segure **ESPAÇO** para falar, solte para transcrever e executar. `ESC` para sair.

### Exemplos de comando

```
"Abre o Telegram"
"Manda oi pra Maria no WhatsApp"
"Envia mensagem pro Pedro no Telegram: Estou chegando"
```

## Configuração

Copie `.env.example` para `.env` e ajuste se necessário — todas as variáveis
são opcionais, o projeto funciona 100% local sem nenhuma chave de API:

| Variável        | Padrão                                    | Descrição                          |
|-----------------|--------------------------------------------|-------------------------------------|
| `OLLAMA_URL`    | `http://localhost:11434/api/generate`       | Endpoint do Ollama                  |
| `OLLAMA_MODEL`  | `qwen2.5:3b-instruct`                       | Modelo usado para interpretar comandos |
| `WHISPER_MODEL` | `small`                                     | Tamanho do modelo Whisper (`tiny`/`base`/`small`/`medium`) |

## Gerar um `.app` nativo

```bash
./create_app.sh
```

Gera `~/Desktop/VozMac.app`, um bundle nativo sem necessidade de terminal aberto.

## Desenvolvimento

```bash
pip install -r requirements.txt
pip install pytest ruff
pytest
ruff check .
```

## Estrutura

```
app_macos.py    # app de barra de menus (painel flutuante)
main.py         # CLI push-to-talk
listener.py     # captura de áudio + transcrição Whisper
commander.py    # interpretação via LLM (Ollama) + despacho de ações
voice.py        # síntese de voz PT-BR (say)
apps/           # integrações por AppleScript (telegram, whatsapp, messages)
```

## Licença

MIT — veja [LICENSE](LICENSE).
