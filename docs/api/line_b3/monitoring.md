# **Monitoramento (`monitoring`)**

Alertas, configuração de alertas, posições, eventos do sistema e consumo de risco.

> **Veja também:** [Sessão e regras](index.md) · [Siglas](siglas.md)

---

```python
from integrations_b3.line_b3 import monitoring, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
    environment="certification",
) as session:
    alerts = monitoring.fetch_last_alerts(session)
    consumption = monitoring.fetch_risk_entity(session)
```

## Funções

Seção e página são as do [Guia API LINE 5.0](https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf), versão 5, julho de 2026.

O guia v5 **não lista** `fetch_system_events`: o endereço vem do cliente antigo (`stpstone`).

### alert

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_alerts(session, *, alert_seq)` | `GET /v1.0/alert` | 5.1 | 12 |
| `fetch_last_alerts(session, *, filters=None)` | `GET /v1.0/alert/lastalerts` | 5.1 | 12 |
| `fetch_alert_list(session, *, alert_seq)` | `GET /v1.0/alert/alertlist` | 5.1 | 12 |
| `fetch_alert_status(session, *, alert_seq)` | `GET /v1.0/alert/status` | 5.1 | 12 |
| `fetch_alert_detail(session, *, alert_seq)` | `GET /v1.0/alert/detail` | 5.1 | 12 |
| `fetch_alert_full_detail(session, *, alert_seq)` | `GET /v1.0/alert/fullDetail` | 5.1 | 12 |

### alert cfgtn

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_alert_cfgtn(session, *, filters=None)` | `GET /v1.0/alertCfgtn` | 5.3 | 21 |
| `register_alert_cfgtn(session, *, participant_code, body)` | `POST /v1.0/alertCfgtn` | 5.3 | 21 |

### position

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_position_history(session, *, body)` | `POST /v1.0/position/hstry` | 5.8 | 40 |
| `fetch_current_positions(session, *, participant_code, entity_code)` | `GET /v1.0/position/cur` | 5.8 | 40 |

### system event

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_system_events(session, *, body)` | `POST /v1.0/systemEvent` | não listado |  |

### risk monitor

| Função | Chamada | Seção | Página |
|--------|---------|-------|--------|
| `fetch_risk_entity(session, *, filters=None)` | `GET /v1.0/riskMonitor/entity` | 5.11 | 44 |
| `fetch_risk_instrument(session, *, filters=None)` | `GET /v1.0/riskMonitor/instrument` | 5.11 | 44 |
| `fetch_risk_trade_entity(session, *, filters=None)` | `GET /v1.0/riskTradeMonitor/entity` | 5.11 | 44 |
| `fetch_risk_trade_instrument(session, *, filters=None)` | `GET /v1.0/riskTradeMonitor/instrument` | 5.11 | 44 |
