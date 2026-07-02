# Changelog

## 1.1.0 — 2026-07-02

### Corrigido
- Dependência `pyobjc-framework-Cocoa` ausente do `requirements.txt` (necessária para `AppKit`/`Foundation`/`objc`).
- `.env.example` referenciava `ANTHROPIC_API_KEY`, mas o projeto é 100% local via Ollama — substituído por variáveis reais (`OLLAMA_URL`, `OLLAMA_MODEL`, `WHISPER_MODEL`).
- Injeção/quebra de AppleScript ao interpolar `contato`/`mensagem` sem escapar aspas — adicionado `escape_as()` em `apps/base.py` e aplicado em `telegram.py`, `whatsapp.py`, `messages.py`.
- Métodos `iniciar_gravacao`/`parar_gravacao` duplicados em `app_macos.py` (a segunda definição sombreava a primeira silenciosamente).
- Monkey-patch não thread-safe de `voice.falar` em `app_macos.py`, trocado por callback (`on_resposta`) passado explicitamente para `commander.processar`.
- Função `_processar` morta e duplicada em `listener.py` (nunca era chamada — só `_loop` rodava).
- Voz de fallback (`FALLBACK = "Luciana"`) declarada mas nunca usada — agora `voice.py` verifica se a voz Reed está instalada e cai para o fallback automaticamente.
- `app_macos.py` ignorava o modelo Whisper configurável, sempre usava `"small"` hardcoded.
- `run_applescript` não verificava código de retorno — erros do AppleScript passavam silenciosamente.

### Adicionado
- `OLLAMA_URL`/`OLLAMA_MODEL` agora configuráveis via variável de ambiente em `commander.py`.
- Testes (`tests/`) cobrindo escaping de AppleScript e fluxo de `commander.processar`.
- CI no GitHub Actions (lint com `ruff` + `pytest`).
- `README.md`, `LICENSE` (MIT), `CHANGELOG.md`, `pyproject.toml`.
- `.gitignore` (venv, `__pycache__`, `.env`, artefatos de build).
