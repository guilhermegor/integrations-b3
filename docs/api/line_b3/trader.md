# **Operadores (`trader`)**

Modo e limites de um operador (`operationsProfessionalParticipant`).

> **Veja também:** [Sessão e regras](index.md) · [Siglas](siglas.md)

---

```python
from integrations_b3.line_b3 import trader, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
    environment="certification",
) as session:
    codes = trader.fetch_codes(session, filters={"participantCode": participant_code})
    trader.set_mode(session, trader_id="7", is_protected=False, is_blocked=True)
```

## Funções

Seção e página são as do [Guia API LINE 5.0](https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf), versão 5, julho de 2026.
Os corpos tipados (`BrpxLmt`, `Lmt`, `MktaLmt`, `SpxiLmt`, `TmoxLmt`) são importados de `integrations_b3.line_b3.trader`.

### cadastro

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_all(session, *, filters=None)` | `GET /v1.0/operationsProfessionalParticipant` | 5.5 | 28 |
| `fetch_codes(session, *, filters=None)` | `GET /v1.0/operationsProfessionalParticipant/code` | 5.5 | 31 |
| `set_mode(session, *, trader_id, is_protected, is_blocked)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}` | 5.5 | 28 |

### lmt

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_lmt(session, *, trader_id)` | `GET /v1.0/operationsProfessionalParticipant/{trader_id}/lmt` | 5.5 | 28 |
| `register_lmt(session, *, trader_id, limits)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}/lmt` | 5.5 | 28 |
| `delete_lmt(session, *, trader_id)` | `DELETE /v1.0/operationsProfessionalParticipant/{trader_id}/lmt` | 5.5 | 28 |

### mkta

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_mkta(session, *, trader_id)` | `GET /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/mkta` | 5.5 | 28 |
| `register_mkta(session, *, trader_id, limits)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/mkta` | 5.5 | 29 |

### spxi

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_spxi(session, *, trader_id)` | `GET /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/spxi` | 5.5 | 29 |
| `register_spxi(session, *, trader_id, limits)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/spxi` | 5.5 | 29 |

### tmox

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_tmox(session, *, trader_id)` | `GET /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/tmox` | 5.5 | 29 |
| `register_tmox(session, *, trader_id, limits)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/tmox` | 5.5 | 29 |

### brpx

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_brpx(session, *, trader_id)` | `GET /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/brpx` | 5.5 | 29 |
| `register_brpx(session, *, trader_id, limits)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/brpx` | 5.5 | 29 |
