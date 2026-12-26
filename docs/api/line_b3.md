# **LINE 5.0**

Módulo `integrations_b3.line_b3`: cliente da API de controle de risco pré-negociação LINE 5.0.

> **Veja também:** [Uso](../usage.md) · [Erros](errors.md)

!!! warning "Não verificado contra a B3"
    O pacote nunca foi executado contra o ambiente de certificação nem contra o de produção. O
    guia da B3 lista os endereços e quase nunca os corpos: os corpos vêm do cliente antigo
    (`stpstone`) ou são montados por quem chama. **Nenhuma escrita foi verificada.** Teste na
    certificação antes de usar em produção.

---

## Sessão

```python
from integrations_b3.line_b3 import fetch_accounts, open_session

with open_session(
    user,
    password=password,
    broker_code="0001",
    category_code="01",
    environment="certification",
) as session:
    accounts = fetch_accounts(session, filters={"participantCode": "0001", "pnpCode": "01"})
```

`open_session(user, *, password, broker_code, category_code, environment, timeout=30.0)`

| `environment` | Endereço |
|---------------|----------|
| `"production"` | `https://api.line.bvmfnet.com.br/api` |
| `"certification"` | `https://api.line.trd.cert.bvmfnet.com.br/api` |

- `environment` é obrigatório e não tem padrão; outro valor levanta `ValueError`.
- O login vai no corpo do formulário, nunca na URL.
- O token de acesso é renovado antes de uma chamada feita a menos de um minuto do vencimento.
- **Não há logout:** o guia não documenta logout nem revogação. Ao fim do bloco a sessão apenas
  esquece os tokens, que continuam válidos na B3 até vencer.
- **Nenhuma chamada é repetida sozinha,** nem depois de um 401: um tempo esgotado não diz se a
  escrita foi aplicada. Consulte o estado antes de enviar de novo.
- Uma `LineSession` não deve ser compartilhada entre threads.

## Respostas, filtros e corpos

- Toda função recebe a sessão como primeiro argumento; os demais são passados por nome.
- Uma consulta devolve o JSON como a B3 o envia, com números decimais em `Decimal`. O formato das
  respostas não está no guia: o cliente só confere se o topo é uma lista ou um objeto, como
  esperado, e levanta `RequestError` quando não é.
- Uma escrita devolve a resposta da B3, ou `None` quando ela é vazia.
- `filters` vira a query string (seção 2.1 do guia).
- `body` é enviado como JSON. Use `Decimal` nos valores: cada dígito é escrito como está, sem
  passar por `float`.
- Remover instrumentos com `body` vazio levanta `ValueError`: a B3 poderia entender como remover todos.
- Um identificador vazio, `.` ou `..` levanta `ValueError` antes de qualquer chamada, porque
  endereçaria a coleção inteira ou outro recurso. Os demais caracteres são codificados.
- O pacote não repete o texto de erro da B3 no login e na renovação, porque ele pode conter as
  credenciais; nas outras chamadas, os tokens são mascarados.

## Funções

A coluna *Fonte* diz de onde vem o endereço: do guia da B3 [1] ou só do cliente `stpstone`.

### `line_b3.account` (guia 4.4)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_accounts(session, *, filters=None)` | `GET /v1.0/account` | guia |
| `fetch_account(session, *, account_code)` | `GET /v1.0/account/{account_code}` | guia |
| `register_account(session, *, account_code, body)` | `POST /v1.0/account/{account_code}` | guia |
| `fetch_account_limits(session, *, account_code)` | `GET /v1.0/account/{account_code}/lmt` | guia |
| `register_account_limits(session, *, account_code, body)` | `POST /v1.0/account/{account_code}/lmt` | guia |
| `delete_account_limits(session, *, account_code)` | `DELETE /v1.0/account/{account_code}/lmt` | guia |
| `fetch_account_markets(session, *, account_code)` | `GET /v1.0/account/{account_code}/lmt/mkta` | guia |
| `register_account_markets(session, *, account_code, body)` | `POST /v1.0/account/{account_code}/lmt/mkta` | guia |
| `delete_account_markets(session, *, account_code)` | `DELETE /v1.0/account/{account_code}/lmt/mkta` | guia |
| `fetch_account_spxi(session, *, account_code)` | `GET /v1.0/account/{account_code}/lmt/spxi` | guia |
| `register_account_spxi(session, *, account_code, body)` | `POST /v1.0/account/{account_code}/lmt/spxi` | guia |
| `delete_account_spxi(session, *, account_code, body)` | `DELETE /v1.0/account/{account_code}/lmt/spxi` | guia |
| `fetch_account_forward_balance(session, *, account_code)` | `GET /v1.0/account/{account_code}/lmt/std` | guia |
| `register_account_forward_balance(session, *, account_code, body)` | `POST /v1.0/account/{account_code}/lmt/std` | guia |
| `delete_account_forward_balance(session, *, account_code)` | `DELETE /v1.0/account/{account_code}/lmt/std` | guia |
| `delete_account_metric_limit(session, *, account_code, metric)` | `DELETE /v2.0/account/{account_code}/lmt` | `stpstone` |

### `line_b3.document` (guia 4.2)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_documents(session, *, filters=None)` | `GET /v1.0/document` | `stpstone` |
| `fetch_document(session, *, document_id)` | `GET /v1.0/document/{document_id}` | guia |
| `set_document_blocked(session, *, document_id, is_blocked)` | `POST /v1.0/document/{document_id}` | guia; corpo do `stpstone` |
| `update_document(session, *, document_id, body)` | `POST /v1.0/document/{document_id}` | guia |
| `fetch_document_limits(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt` | guia |
| `register_document_limits(session, *, document_id, body)` | `POST /v1.0/document/{document_id}/lmt` | guia |
| `delete_document_limits(session, *, document_id)` | `DELETE /v1.0/document/{document_id}/lmt` | guia |
| `fetch_document_markets(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt/mkta` | guia |
| `register_document_markets(session, *, document_id, body)` | `POST /v1.0/document/{document_id}/lmt/mkta` | guia |
| `delete_document_markets(session, *, document_id)` | `DELETE /v1.0/document/{document_id}/lmt/mkta` | guia |
| `fetch_document_spxi(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt/spxi` | guia |
| `register_document_spxi(session, *, document_id, body)` | `POST /v1.0/document/{document_id}/lmt/spxi` | guia |
| `delete_document_spxi(session, *, document_id, body)` | `DELETE /v1.0/document/{document_id}/lmt/spxi` | guia |
| `fetch_document_forward_balance(session, *, document_id)` | `GET /v1.0/document/{document_id}/lmt/std` | guia |
| `register_document_forward_balance(session, *, document_id, body)` | `POST /v1.0/document/{document_id}/lmt/std` | guia |
| `delete_document_forward_balance(session, *, document_id)` | `DELETE /v1.0/document/{document_id}/lmt/std` | guia |

### `line_b3.trader` (guia 4.5)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_traders(session, *, filters=None)` | `GET /v1.0/operationsProfessionalParticipant` | guia |
| `fetch_trader_codes(session, *, filters=None)` | `GET /v1.0/operationsProfessionalParticipant/code` | `stpstone` |
| `fetch_trader(session, *, trader_id)` | `GET /v1.0/operationsProfessionalParticipant/{trader_id}` | guia |
| `register_trader(session, *, trader_id, body)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}` | guia |
| `fetch_trader_limits(session, *, trader_id)` | `GET /v1.0/operationsProfessionalParticipant/{trader_id}/lmt` | guia |
| `register_trader_limits(session, *, trader_id, body)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}/lmt` | guia |
| `delete_trader_limits(session, *, trader_id)` | `DELETE /v1.0/operationsProfessionalParticipant/{trader_id}/lmt` | guia |
| `fetch_trader_markets(session, *, trader_id)` | `GET /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/mkta` | guia |
| `register_trader_markets(session, *, trader_id, body)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/mkta` | guia |
| `delete_trader_markets(session, *, trader_id)` | `DELETE /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/mkta` | guia |
| `fetch_trader_spxi(session, *, trader_id)` | `GET /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/spxi` | guia |
| `register_trader_spxi(session, *, trader_id, body)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/spxi` | guia |
| `delete_trader_spxi(session, *, trader_id, body)` | `DELETE /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/spxi` | guia |
| `fetch_trader_forward_balance(session, *, trader_id)` | `GET /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/std` | guia |
| `register_trader_forward_balance(session, *, trader_id, body)` | `POST /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/std` | guia |
| `delete_trader_forward_balance(session, *, trader_id)` | `DELETE /v1.0/operationsProfessionalParticipant/{trader_id}/lmt/std` | guia |

### `line_b3.participant` (guia 4.6)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_participant(session, *, participant_id)` | `GET /v1.0/participant/{participant_id}` | guia |
| `register_participant(session, *, participant_id, body)` | `POST /v1.0/participant/{participant_id}` | guia |

### `line_b3.risk_profile` (guia 4.7)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_risk_profiles(session, *, filters=None)` | `GET /v1.0/riskProfile` | guia |
| `register_risk_profiles(session, *, body)` | `POST /v1.0/riskProfile` | guia |
| `fetch_risk_profile(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}` | guia |
| `register_risk_profile(session, *, profile_id, body)` | `POST /v1.0/riskProfile/{profile_id}` | guia |
| `delete_risk_profile(session, *, profile_id)` | `DELETE /v1.0/riskProfile/{profile_id}` | guia |
| `fetch_risk_profile_entities(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/enty` | guia |
| `register_risk_profile_entity(session, *, profile_id, body)` | `POST /v1.0/riskProfile/{profile_id}/enty` | guia |
| `fetch_risk_profile_limits(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt` | guia |
| `register_risk_profile_limits(session, *, profile_id, body)` | `POST /v1.0/riskProfile/{profile_id}/lmt` | guia |
| `delete_risk_profile_limits(session, *, profile_id)` | `DELETE /v1.0/riskProfile/{profile_id}/lmt` | guia |
| `fetch_risk_profile_markets(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt/mktas` | guia |
| `register_risk_profile_markets(session, *, profile_id, body)` | `POST /v1.0/riskProfile/{profile_id}/lmt/mktas` | guia |
| `delete_risk_profile_markets(session, *, profile_id)` | `DELETE /v1.0/riskProfile/{profile_id}/lmt/mktas` | guia |
| `fetch_risk_profile_spxi(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt/spxis` | guia |
| `register_risk_profile_spxi(session, *, profile_id, body)` | `POST /v1.0/riskProfile/{profile_id}/lmt/spxis` | guia |
| `delete_risk_profile_spxi(session, *, profile_id, body)` | `DELETE /v1.0/riskProfile/{profile_id}/lmt/spxis` | guia |
| `fetch_risk_profile_forward_balance(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt/stds` | guia |
| `register_risk_profile_forward_balance(session, *, profile_id, body)` | `POST /v1.0/riskProfile/{profile_id}/lmt/stds` | guia |
| `delete_risk_profile_forward_balance(session, *, profile_id)` | `DELETE /v1.0/riskProfile/{profile_id}/lmt/stds` | guia |
| `fetch_risk_profile_tmox(session, *, profile_id)` | `GET /v1.0/riskProfile/{profile_id}/lmt/tmox` | `stpstone` |
| `register_risk_profile_tmox(session, *, profile_id, body)` | `POST /v1.0/riskProfile/{profile_id}/lmt/tmox` | `stpstone` |

### `line_b3.alert` (guia 4.1)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_last_alerts(session)` | `GET /v1.0/alert/lastalerts` | `stpstone` |

### `line_b3.alert_setting` (guia 4.3)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_alert_settings(session, *, filters=None)` | `GET /v1.0/alertCfgtn` | guia |
| `register_alert_setting(session, *, body)` | `POST /v1.0/alertCfgtn` | guia |
| `update_alert_setting(session, *, alert_setting_id, body)` | `POST /v1.0/alertCfgtn/{alert_setting_id}` | guia |
| `delete_alert_setting(session, *, alert_setting_id)` | `DELETE /v1.0/alertCfgtn/{alert_setting_id}` | guia |

### `line_b3.position` (guia 4.8)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_position_history(session, *, body)` | `POST /v1.0/position/hstry` | guia |
| `fetch_current_positions(session, *, filters=None)` | `GET /v1.0/position/cur` | guia |
| `fetch_position_rank(session, *, body)` | `POST /v1.0/position/rank` | guia |

### `line_b3.auxiliary` (guia 4.9)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_metric_types(session)` | `GET /v1.0/metricType` | guia |
| `fetch_profile_types(session)` | `GET /v1.0/profileType` | guia |
| `fetch_entity_types(session)` | `GET /v1.0/lineEntityType` | guia |
| `fetch_user(session)` | `GET /v1.0/user` | guia |

### `line_b3.exchange_limit` (guia 4)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_exchange_limits(session)` | `GET /v1.0/exchangeLimits/spxi/{broker_code}` | `stpstone` |
| `fetch_authorized_market_groups(session)` | `GET /v1.0/exchangeLimits/autorizedMarkets` | `stpstone` |
| `fetch_group_instruments(session, *, group_id)` | `POST /v1.0/exchangeLimits/findInstruments` | `stpstone` |

### `line_b3.symbol` (guia 4)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_symbols(session)` | `GET /v1.0/symbol` | `stpstone` |
| `fetch_symbol(session, *, symbol)` | `GET /v1.0/symbol/{symbol}` | `stpstone` |

### `line_b3.system_event` (guia 4)

| Função | Chamada | Fonte |
|--------|---------|-------|
| `fetch_system_events(session, *, body)` | `POST /v1.0/systemEvent` | `stpstone` |

## Onde o guia e o cliente antigo discordam

| Assunto | Guia | Cliente antigo | O pacote faz |
|---------|------|----------------|--------------|
| Remover instrumento SPCI/SPVI | `DELETE .../lmt/spxi` | `POST`, que o inclui | o guia |
| Login | formulário no corpo | parâmetros na URL | o guia |
| Histórico de posições | `/v1.0/position/hstry` | `/api/v2.0/position/hstry`, na certificação | o guia |
| Entidades de um perfil | `/riskProfile/{prflId}/enty` | `/riskProfile/enty?id=` | o guia |
| Limites de um perfil | `mktas`, `spxis`, `stds` | `mkta`, `spxi` | o guia |
| Bloquear cliente | sem corpo descrito | JSON na query string | envia no corpo |
| Remover limites de uma conta | sem query | `?accId=` | o guia |

O próprio guia também se contradiz: o exemplo da seção 3.4 usa `/v1.0/accounts`, e a tabela da
seção 4.4, `/v1.0/account` (o pacote segue a tabela); os endereços escritos como `/vi/...` e
`/v1/...` foram lidos como `/v1.0/...`.

## O que ficou de fora

- Os dois métodos de `Alert` da seção 4.1 (consultar e atualizar parâmetros de geração): o guia
  não informa o endereço. Há só a consulta dos últimos alertas, do cliente antigo.
- A chamada `/api/v2.0/document/v2.0/document/{docId}` do cliente antigo, cujo endereço parece
  errado; `fetch_document` consulta o mesmo cliente.
- Compressão GZIP além da que o `requests` já negocia.

## Referências

1. B3. *Guide to LINE 5.0 API*. O catálogo completo fica em `/api/endpoints`, no ambiente de
   certificação.
