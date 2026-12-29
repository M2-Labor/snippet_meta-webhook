"""Webhook da Meta (WhatsApp Cloud API): verificação e assinatura.

Cobre o ciclo que a Meta exige de um receptor de webhook:
1. ``GET`` de verificação (``hub.mode``/``hub.verify_token``/``hub.challenge``);
2. ``POST`` com assinatura ``X-Hub-Signature-256`` (HMAC-SHA256 do corpo cru);
3. extração das mensagens do payload aninhado da WhatsApp Cloud API.
"""

from __future__ import annotations

import hashlib
import hmac
from typing import Any


def handshake(
    modo: str,
    token: str,
    challenge: str,
    token_esperado: str,
) -> tuple[int, str]:
    """Responde ao GET de verificação do webhook.

    Args:
        modo: Valor de ``hub.mode`` (deve ser ``subscribe``).
        token: Valor de ``hub.verify_token``.
        challenge: Valor de ``hub.challenge`` devolvido em caso de sucesso.
        token_esperado: Token configurado no receptor.

    Returns:
        Par ``(status, corpo)``: ``(200, challenge)`` ou ``(403, "")``.
    """
    if modo == "subscribe" and hmac.compare_digest(token, token_esperado):
        return 200, challenge
    return 403, ""


def assinar(app_secret: str, raw_body: bytes) -> str:
    """Calcula o header ``X-Hub-Signature-256`` de um corpo cru.

    Args:
        app_secret: App Secret da Meta.
        raw_body: Corpo da requisição exatamente como recebido.

    Returns:
        Valor no formato ``sha256=<hex>``.
    """
    digest = hmac.new(app_secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def verificar_assinatura(app_secret: str, raw_body: bytes, header: str) -> bool:
    """Valida o header ``X-Hub-Signature-256`` em tempo constante.

    Args:
        app_secret: App Secret da Meta.
        raw_body: Corpo cru recebido.
        header: Conteúdo do header de assinatura.

    Returns:
        ``True`` se a assinatura confere; ``False`` caso contrário.
    """
    if not header.startswith("sha256="):
        return False
    esperado = assinar(app_secret, raw_body)
    return hmac.compare_digest(esperado, header)


def extrair_mensagens(payload: dict[str, Any]) -> list[dict[str, str]]:
    """Extrai mensagens de texto de um payload da WhatsApp Cloud API.

    Args:
        payload: JSON recebido no POST do webhook.

    Returns:
        Lista de dicionários ``{"de": ..., "texto": ...}``; vazia para eventos
        que não são mensagens de texto (status, mídia) ou payloads malformados.
    """
    mensagens: list[dict[str, str]] = []
    entradas = payload.get("entry")
    if not isinstance(entradas, list):
        return mensagens

    for entrada in entradas:
        if not isinstance(entrada, dict):
            continue
        changes = entrada.get("changes")
        if not isinstance(changes, list):
            continue
        for change in changes:
            if not isinstance(change, dict):
                continue
            value = change.get("value")
            if not isinstance(value, dict):
                continue
            mensagens_brutas = value.get("messages")
            if not isinstance(mensagens_brutas, list):
                continue
            for mensagem in mensagens_brutas:
                if not isinstance(mensagem, dict):
                    continue
                texto = mensagem.get("text")
                if mensagem.get("type") != "text" or not isinstance(texto, dict):
                    continue
                de = str(mensagem.get("from", ""))
                corpo = str(texto.get("body", ""))
                if de and corpo:
                    mensagens.append({"de": de, "texto": corpo})
    return mensagens


def main() -> int:
    """Demo offline: handshake, assinatura e extração.

    Returns:
        ``0`` em sucesso.
    """
    app_secret = "segredo-de-demo"  # nosec B105 - valor fixo da demo offline
    print("handshake ok:", handshake("subscribe", "token123", "desafio42", "token123"))
    print("handshake token errado:", handshake("subscribe", "errado", "desafio42", "token123")[0])

    corpo = b'{"object":"whatsapp_business_account"}'
    header = assinar(app_secret, corpo)
    print("assinatura ok:", verificar_assinatura(app_secret, corpo, header))
    print("assinatura alterada:", verificar_assinatura(app_secret, corpo + b" ", header))

    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {"from": "5511999999999", "type": "text", "text": {"body": "oi"}},
                                {"from": "5511888888888", "type": "image"},
                            ]
                        }
                    }
                ]
            }
        ]
    }
    print("mensagens:", extrair_mensagens(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
