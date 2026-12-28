# **Comitentes (`document`)**

O mesmo para um comitente, identificado pelo documento, com o `std` e as chamadas da versão 2.0.

> **Veja também:** [Sessão e regras](index.md) · [Siglas](siglas.md)

---

```python
from decimal import Decimal

from integrations_b3.line_b3 import document, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
    environment="certification",
) as session:
    document.register_lmt(session, document_id="45", limits={"sdp": Decimal("1000.00")})
    document.set_mode(session, document_id="45", is_protected=True, is_blocked=False)
```

`document_id` é o **id interno** do comitente no LINE, e não o CPF ou CNPJ. Consulte `fetch_all` com
`participantCode`, `pnpCode` e `documentCode`: a resposta traz o id.

## Funções

O guia v5 **não lista** `fetch` nem o corpo de `set_profile`: os dois vêm do cliente antigo
(`stpstone`), usado com acesso à B3. O endereço de `fetch` repete mesmo o trecho `v2.0/document`.

Seção e página são as do [Guia API LINE 5.0](https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf), versão 5, julho de 2026.
Os corpos tipados (`BrpxLmt`, `Lmt`, `MktaLmt`, `SpxiLmt`, `StdLmt`, `TmoxLmt`) são importados de `integrations_b3.line_b3.document`.

### cadastro

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_all(session, *, filters=None)` | `GET /v1.0/document` | 5.2 | 13 |
| `set_mode(session, *, document_id, is_protected, is_blocked)` | `POST /v1.0/document/{document_id}` | 5.2 | 13 |
| `set_profile(session, *, document_id, profile_id, rmkt_evaluation)` | `POST /v1.0/document/{document_id}` | 5.2 (endereço) | 13 |
| `fetch(session, *, document_id)` | `GET /v2.0/document/v2.0/document/{document_id}` | não lista | — |
| `fetch_all_v2(session, *, filters=None)` | `GET /v2.0/document` | 5.2 | 14 |
| `fetch_download(session, *, filters=None)` | `GET /v2.0/document/download` | 5.2 | 15 |
| `fetch_executors(session, *, document_id)` | `GET /v2.0/document/{document_id}/executors` | 5.2 | 15 |

### lmt

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_lmt(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt` | 5.2 | 13 |
| `register_lmt(session, *, document_id, limits)` | `POST /v1.0/document/{document_id}/lmt` | 5.2 | 13 |
| `delete_lmt(session, *, document_id)` | `DELETE /v1.0/document/{document_id}/lmt` | 5.2 | 13 |
| `register_lmt_v2(session, *, document_id, limits)` | `POST /v2.0/document/{document_id}/lmt` | 5.2 | 14 |
| `delete_lmt_v2(session, *, document_id)` | `DELETE /v2.0/document/{document_id}/lmt` | 5.2 | 14 |
| `fetch_lmt_cap_b3(session, *, document_id)` | `GET /v2.0/document/{document_id}/lmt/capB3` | 5.2 | 15 |

### mkta

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_mkta(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt/mkta` | 5.2 | 14 |
| `register_mkta(session, *, document_id, limits)` | `POST /v1.0/document/{document_id}/lmt/mkta` | 5.2 | 14 |

### spxi

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_spxi(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt/spxi` | 5.2 | 14 |
| `register_spxi(session, *, document_id, limits)` | `POST /v1.0/document/{document_id}/lmt/spxi` | 5.2 | 14 |
| `fetch_spxi_exch_doc(session, *, document_id)` | `GET /v2.0/document/{document_id}/lmt/spxiExchDoc` | 5.2 | 14 |

### std

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_std(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt/std` | 5.2 | 14 |
| `register_std(session, *, document_id, limits)` | `POST /v1.0/document/{document_id}/lmt/std` | 5.2 | 14 |
| `fetch_std_carrying(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt/std/carrying` | 5.2 | 16 |

### tmox

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_tmox(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt/tmox` | 5.2 | 14 |
| `register_tmox(session, *, document_id, limits)` | `POST /v1.0/document/{document_id}/lmt/tmox` | 5.2 | 14 |
| `fetch_tmox_exch_doc(session, *, document_id)` | `GET /v2.0/document/{document_id}/lmt/tmoxExchDoc` | 5.2 | 15 |

### brpx

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_brpx(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt/brpx` | 5.2 | 14 |
| `register_brpx(session, *, document_id, limits)` | `POST /v1.0/document/{document_id}/lmt/brpx` | 5.2 | 14 |
