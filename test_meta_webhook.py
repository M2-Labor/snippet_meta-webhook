"""Testes offline do webhook da Meta."""

from __future__ import annotations

from meta_webhook import assinar, extrair_mensagens, handshake, main, verificar_assinatura


def test_handshake_valido() -> None:
    """GET com modo e token corretos devolve o challenge."""
    assert handshake("subscribe", "tok", "abc123", "tok") == (200, "abc123")


def test_handshake_token_errado() -> None:
    """Token divergente resulta em 403."""
    assert handshake("subscribe", "errado", "abc123", "tok") == (403, "")


def test_handshake_modo_errado() -> None:
    """Modo diferente de subscribe resulta em 403."""
    assert handshake("unsubscribe", "tok", "abc123", "tok")[0] == 403


def test_assinatura_valida() -> None:
    """Header gerado a partir do corpo confere."""
    corpo = b'{"a": 1}'
    assert verificar_assinatura("segredo", corpo, assinar("segredo", corpo)) is True


def test_assinatura_corpo_alterado() -> None:
    """Corpo modificado invalida a assinatura."""
    corpo = b'{"a": 1}'
    header = assinar("segredo", corpo)
    assert verificar_assinatura("segredo", b'{"a": 2}', header) is False


def test_assinatura_segredo_errado() -> None:
    """Segredo diferente invalida a assinatura."""
    corpo = b'{"a": 1}'
    assert verificar_assinatura("outro", corpo, assinar("segredo", corpo)) is False


def test_assinatura_header_malformado() -> None:
    """Header sem o prefixo sha256= é rejeitado."""
    assert verificar_assinatura("segredo", b"x", "abc") is False


def test_extrai_mensagem_de_texto() -> None:
    """Extrai remetente e texto de uma mensagem de texto."""
    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {"from": "5511999999999", "type": "text", "text": {"body": "oi"}}
                            ]
                        }
                    }
                ]
            }
        ]
    }
    assert extrair_mensagens(payload) == [{"de": "5511999999999", "texto": "oi"}]


def test_ignora_evento_de_status() -> None:
    """Payload de status (sem messages) retorna lista vazia."""
    payload = {"entry": [{"changes": [{"value": {"statuses": [{"id": "x"}]}}]}]}
    assert extrair_mensagens(payload) == []


def test_ignora_midia() -> None:
    """Mensagem que não é texto é ignorada."""
    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [{"from": "55", "type": "image", "image": {"id": "1"}}]
                        }
                    }
                ]
            }
        ]
    }
    assert extrair_mensagens(payload) == []


def test_payload_malformado_nao_quebra() -> None:
    """Payloads com tipos inesperados retornam lista vazia."""
    assert extrair_mensagens({}) == []
    assert extrair_mensagens({"entry": "nao-e-lista"}) == []
    assert extrair_mensagens({"entry": [{"changes": [{"value": None}]}]}) == []


def test_main_demo() -> None:
    """A demo offline roda e retorna 0."""
    assert main() == 0
