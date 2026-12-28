# **Participantes (`participant`)**

Consulta de participantes e dos limites bolsa de um deles.

> **Veja também:** [Sessão e regras](index.md) · [Siglas](siglas.md)

---

```python
from integrations_b3.line_b3 import participant, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
    environment="certification",
) as session:
    participants = participant.fetch_all(session, filters={"code": participant_code})
    caps = participant.fetch_lmt_cap_b3(session, participant_code=participant_code)
```

## Funções

Seção e página são as do [Guia API LINE 5.0](https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf), versão 5, julho de 2026.

### cadastro

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_all(session, *, filters=None)` | `GET /v1.0/participant` | 5.6 | 33 |
| `fetch(session, *, participant_id)` | `GET /v1.0/participant/{participant_id}` | 5.6 | 33 |
| `fetch_base(session)` | `GET /v1.0/participant/base` | 5.6 | 33 |
| `fetch_pco(session, *, filters=None)` | `GET /v1.0/participant/pco` | 5.6 | 33 |
| `fetch_link(session, *, filters=None)` | `GET /v1.0/participant/link` | 5.6 | 33 |

### lmt

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_lmt_cap_b3(session, *, participant_code)` | `GET /v2.0/participant/{participant_code}/lmt/capB3` | 5.6 | 34 |
