# **Consultas de referência (`reference`)**

Limites bolsa, tipos de métrica, de perfil e de entidade, usuário e instrumentos.

> **Veja também:** [Sessão e regras](index.md) · [Siglas](siglas.md)

---

```python
from integrations_b3.line_b3 import reference, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
    environment="certification",
) as session:
    types = reference.fetch_metric_types(session)
    limits = reference.fetch_spxi_instruments(session, symbol="XXXX")
```

## Funções

Seção e página são as do [Guia API LINE 5.0](https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf), versão 5, julho de 2026.

O guia v5 **não lista** `fetch_symbols` e `fetch_symbol`: o endereço vem do cliente antigo (`stpstone`).

### exchange limit

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_authorized_markets(session)` | `GET /v1.0/exchangeLimits/autorizedMarkets` | 5.9 | 41 |
| `fetch_maturities(session)` | `GET /v1.0/exchangeLimits/maturities` | 5.9 | 41 |
| `fetch_instruments(session)` | `GET /v1.0/exchangeLimits/instruments` | 5.9 | 41 |
| `fetch_spxi_instruments(session, *, symbol=None)` | `GET /v1.0/exchangeLimits/lmt/spxi/instruments` | 5.9 | 41 |
| `fetch_tmox_instruments(session, *, symbol=None)` | `GET /v1.0/exchangeLimits/lmt/tmox/instruments` | 5.9 | 41 |
| `fetch_terms(session, *, symbol=None)` | `GET /v1.0/exchangeLimits/terms` | 5.9 | 41 |
| `fetch_irmkt(session)` | `GET /v1.0/exchangeLimits/irmkt` | 5.9 | 41 |
| `fetch_participants(session)` | `GET /v1.0/exchangeLimits/participant` | 5.9 | 42 |
| `fetch_spxi(session, *, participant_code)` | `GET /v1.0/exchangeLimits/spxi/{participant_code}` | 5.9 | 42 |
| `fetch_participant(session, *, participant_code)` | `GET /v1.0/exchangeLimits/participant/{participant_code}` | 5.9 | 42 |
| `fetch_find_instruments(session, *, body)` | `POST /v1.0/exchangeLimits/findInstruments` | 5.9 | 43 |

### auxiliary

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_metric_types(session)` | `GET /v1.0/metricType` | 5.10 | 44 |
| `fetch_profile_types(session)` | `GET /v1.0/profileType` | 5.10 | 44 |
| `fetch_entity_types(session)` | `GET /v1.0/lineEntityType` | 5.10 | 44 |
| `fetch_user(session)` | `GET /v1.0/user` | 5.10 | 44 |

### symbol

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_symbols(session)` | `GET /v1.0/symbol` | não listado |  |
| `fetch_symbol(session, *, symbol)` | `GET /v1.0/symbol/{symbol}` | não listado |  |
