# **Contas (`account`)**

Modo, limites, mercados autorizados e limites por instrumento de uma conta.

> **Veja também:** [Sessão e regras](index.md) · [Siglas](siglas.md)

---

```python
from decimal import Decimal

from integrations_b3.line_b3 import account, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
    environment="certification",
) as session:
    limits = account.fetch_lmt(session, account_code="123")
    account.register_spxi(
        session,
        account_code="123",
        limits=[
            {
                "instrumentId": 2877,
                "symbol": "XXXX",
                "spci": Decimal("20"),
                "spvi": Decimal("20"),
                "isRemoved": False,
            }
        ],
    )
```

## Funções

Seção e página são as do [Guia API LINE 5.0](https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf), versão 5, julho de 2026.
Os corpos tipados (`BrpxLmt`, `Lmt`, `MktaLmt`, `SpxiLmt`, `TmoxLmt`) são importados de `integrations_b3.line_b3.account`.

### cadastro

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_all(session, *, filters=None)` | `GET /v1.0/account` | 5.4 | 22 |
| `set_mode(session, *, account_code, is_protected, is_blocked)` | `POST /v1.0/account/{account_code}` | 5.4 | 22 |

### lmt

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_lmt(session, *, account_code)` | `GET /v1.0/account/{account_code}/lmt` | 5.4 | 22 |
| `register_lmt(session, *, account_code, limits)` | `POST /v1.0/account/{account_code}/lmt` | 5.4 | 22 |
| `delete_lmt(session, *, account_code)` | `DELETE /v1.0/account/{account_code}/lmt` | 5.4 | 22 |

### mkta

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_mkta(session, *, account_code)` | `GET /v1.0/account/{account_code}/lmt/mkta` | 5.4 | 22 |
| `register_mkta(session, *, account_code, limits)` | `POST /v1.0/account/{account_code}/lmt/mkta` | 5.4 | 22 |

### spxi

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_spxi(session, *, account_code)` | `GET /v1.0/account/{account_code}/lmt/spxi` | 5.4 | 22 |
| `register_spxi(session, *, account_code, limits)` | `POST /v1.0/account/{account_code}/lmt/spxi` | 5.4 | 23 |

### tmox

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_tmox(session, *, account_code)` | `GET /v1.0/account/{account_code}/lmt/tmox` | 5.4 | 23 |
| `register_tmox(session, *, account_code, limits)` | `POST /v1.0/account/{account_code}/lmt/tmox` | 5.4 | 23 |

### brpx

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_brpx(session, *, account_code)` | `GET /v1.0/account/{account_code}/lmt/brpx` | 5.4 | 23 |
| `register_brpx(session, *, account_code, limits)` | `POST /v1.0/account/{account_code}/lmt/brpx` | 5.4 | 23 |
