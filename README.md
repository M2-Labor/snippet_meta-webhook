# meta-webhook

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/snippet_meta-webhook/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/snippet_meta-webhook/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Tests](https://img.shields.io/badge/tests-12%20passed-brightgreen)

Receptor de webhook da **Meta (WhatsApp Cloud API)**: handshake `GET` de
verificação, validação da assinatura `X-Hub-Signature-256` (HMAC-SHA256 do
corpo cru, timing-safe) e extração de mensagens do payload aninhado.
Stdlib only — zero dependências externas.

## Como rodar

```bash
python run.py
```

A demo é offline (sem chamar a Meta). Equivale a `python meta_webhook.py`.

Testes:

```bash
python -m pytest -q --cov=meta_webhook --cov-report=term
```

## O que prova

- **Handshake** da Meta: só devolve o `hub.challenge` com modo `subscribe` e token correto
- **Assinatura** `sha256=` do corpo cru em tempo constante; corpo alterado ou segredo errado → `False`
- Extrai `from`/`text` do payload real da WhatsApp Cloud API e **ignora** status, mídia e payloads malformados
- 11 testes offline, sem app secret real

## Output real

```text
$ python run.py
handshake ok: (200, 'desafio42')
handshake token errado: 403
assinatura ok: True
assinatura alterada: False
mensagens: [{'de': '5511999999999', 'texto': 'oi'}]
```

## Limitação

Não sobe o servidor HTTP nem chama a API de envio da Meta; foco na recepção
e validação. Próximo passo: plugar em um servidor (ver `webhook-receiver`) e
adicionar envio com `access_token`.

## Estrutura

```text
meta_webhook.py     # handshake, assinatura e extração
run.py              # demo offline
test_meta_webhook.py
```
