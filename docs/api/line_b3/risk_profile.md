# **Perfis de risco (`risk_profile`)**

Perfis que concentram limites de várias contas, comitentes ou operadores.

> **Veja também:** [Sessão e regras](index.md) · [Siglas](siglas.md)

---

```python
from integrations_b3.line_b3 import risk_profile, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
    environment="certification",
) as session:
    profiles = risk_profile.fetch_all(session, filters={"participantCode": participant_code})
    entities = risk_profile.fetch_enty(session, profile_id="8200")
```

## Funções

Seção e página são as do [Guia API LINE 5.0](https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf), versão 5, julho de 2026.
Os corpos tipados (`BrpxLmt`, `Lmt`, `MktaLmt`, `SpxiLmt`, `StdLmt`, `TmoxLmt`) são importados de `integrations_b3.line_b3.risk_profile`.

### cadastro

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_all(session, *, filters=None)` | `GET /v1.0/riskProfile` | 5.7 | 35 |
| `create(session, *, participant_code, body)` | `POST /v1.0/riskProfile` | 5.7 | 35 |
| `fetch(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}` | 5.7 | 35 |
| `register(session, *, profile_id, body)` | `POST /v1.0/riskProfile/{profile_id}` | 5.7 | 35 |
| `delete(session, *, profile_id)` | `DELETE /v1.0/riskProfile/{profile_id}` | 5.7 | 35 |

### enty

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_enty_all(session, *, participant_code, profile_id)` | `GET /v1.0/riskProfile/enty` | 5.7 | 35 |
| `fetch_enty(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/enty` | 5.7 | 35 |
| `register_enty(session, *, profile_id, body)` | `POST /v1.0/riskProfile/{profile_id}/enty` | 5.7 | 35 |

### lmt

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_lmt(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt` | 5.7 | 35 |
| `register_lmt(session, *, profile_id, limits)` | `POST /v1.0/riskProfile/{profile_id}/lmt` | 5.7 | 35 |

### mkta

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_mkta(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt/mkta` | 5.7 | 35 |
| `register_mkta(session, *, profile_id, limits)` | `POST /v1.0/riskProfile/{profile_id}/lmt/mkta` | 5.7 | 35 |

### spxi

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_spxi(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt/spxi` | 5.7 | 35 |
| `register_spxi(session, *, profile_id, limits)` | `POST /v1.0/riskProfile/{profile_id}/lmt/spxi` | 5.7 | 35 |

### std

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_std(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt/std` | 5.7 | 35 |
| `register_std(session, *, profile_id, limits)` | `POST /v1.0/riskProfile/{profile_id}/lmt/std` | 5.7 | 35 |

### tmox

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_tmox(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt/tmox` | 5.7 | 35 |
| `register_tmox(session, *, profile_id, limits)` | `POST /v1.0/riskProfile/{profile_id}/lmt/tmox` | 5.7 | 35 |

### brpx

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_brpx(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt/brpx` | 5.7 | 35 |
| `register_brpx(session, *, profile_id, limits)` | `POST /v1.0/riskProfile/{profile_id}/lmt/brpx` | 5.7 | 36 |
