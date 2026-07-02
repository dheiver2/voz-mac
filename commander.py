"""
Usa Ollama (local, sem API key) para interpretar linguagem natural em PT-BR
e despachar para a ação correta nos apps.
"""

import json
import os
from typing import Optional
import httpx
from rich.console import Console
from apps import telegram, whatsapp, messages
from apps.base import notify
import voice

console = Console()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b-instruct")

SYSTEM_PROMPT = """Você é o cérebro de um assistente de voz que controla apps no MacBook Pro.
Interprete o comando do usuário em português e retorne um JSON com a ação a executar.

Apps disponíveis: telegram, whatsapp, messages (iMessage)

Formato de resposta — APENAS JSON, sem texto extra, sem markdown:
{"acao":"<abrir|enviar_mensagem|nova_conversa|resposta_verbal>","app":"<telegram|whatsapp|messages|null>","contato":"<nome ou null>","mensagem":"<texto ou null>","resposta":"<frase curta em PT-BR para falar em voz alta>"}

Exemplos:
- "abre o telegram" → {"acao":"abrir","app":"telegram","contato":null,"mensagem":null,"resposta":"Abrindo o Telegram."}
- "manda oi pro João no zap" → {"acao":"enviar_mensagem","app":"whatsapp","contato":"João","mensagem":"Oi","resposta":"Mensagem enviada pro João no WhatsApp."}
- "nova conversa no telegram" → {"acao":"nova_conversa","app":"telegram","contato":null,"mensagem":null,"resposta":"Abrindo nova conversa no Telegram."}
- "que horas são" → {"acao":"resposta_verbal","app":null,"contato":null,"mensagem":null,"resposta":"Só consigo controlar seus apps de mensagem por enquanto."}

Responda APENAS com o JSON, sem nenhum texto adicional."""


def _interpretar(texto: str) -> dict:
    payload = {
        "model": MODEL,
        "system": SYSTEM_PROMPT,
        "prompt": texto,
        "stream": False,
        "options": {"temperature": 0.1},
    }
    resp = httpx.post(OLLAMA_URL, json=payload, timeout=30)
    resp.raise_for_status()
    raw = resp.json()["response"].strip()
    # remove blocos ```json``` se o modelo incluir
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw)


def processar(texto: str, on_resposta: Optional[callable] = None):
    def _falar(t: str):
        if on_resposta:
            on_resposta(t)
        voice.falar(t)

    console.print(f"[dim]LLM ({MODEL}) interpretando…[/dim]")
    try:
        cmd = _interpretar(texto)
    except Exception as e:
        console.print(f"[red]Erro LLM:[/red] {e}")
        _falar("Tive um problema ao interpretar o comando.")
        return

    console.print(f"[dim]→ {json.dumps(cmd, ensure_ascii=False)}[/dim]")

    acao = cmd.get("acao", "")
    app = cmd.get("app") or ""
    contato = cmd.get("contato") or ""
    mensagem = cmd.get("mensagem") or ""
    resposta = cmd.get("resposta") or "Pronto."

    _APP_MAP = {
        "telegram": telegram,
        "whatsapp": whatsapp,
        "messages": messages,
    }
    mod = _APP_MAP.get(app)

    try:
        if acao == "abrir" and mod:
            mod.abrir()

        elif acao == "enviar_mensagem":
            if not mod:
                _falar("Qual app você quer usar? Telegram, WhatsApp ou Mensagens?")
                return
            if not contato:
                _falar("Pra quem você quer mandar a mensagem?")
                return
            if not mensagem:
                _falar("O que você quer enviar?")
                return
            mod.enviar_mensagem(contato, mensagem)

        elif acao == "nova_conversa" and mod:
            fn = getattr(mod, "nova_conversa", None) or getattr(mod, "novo_chat", None)
            if fn:
                fn()

    except Exception as e:
        console.print(f"[red]Erro ao executar:[/red] {e}")
        resposta = "Tive um problema ao executar isso."

    _falar(resposta)
