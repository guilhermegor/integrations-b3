# **Índice de nomes públicos**

Os nomes abaixo podem ser importados direto de `integrations_b3`; os do LINE, de
`integrations_b3.line_b3`.

> **Veja também:** [Visão geral](index.md)

---

| Nome | O que é | Página |
|------|---------|--------|
| `calculate_risk` | calcula a margem de uma carteira | [Simulador de margem](margin_simulator.md) |
| `fetch_reference_data` | busca o token e os códigos aceitos | [Simulador de margem](margin_simulator.md) |
| `MAX_POSITIONS` | máximo de linhas em uma carteira | [Simulador de margem](margin_simulator.md) |
| `RiskPosition` | uma linha da carteira | [Simulador de margem](margin_simulator.md) |
| `MarginResult` | resultado do cálculo | [Simulador de margem](margin_simulator.md) |
| `ReferenceData` | token, limite e códigos aceitos | [Simulador de margem](margin_simulator.md) |
| `SymbolGroup` | códigos aceitos por tipo de posição | [Simulador de margem](margin_simulator.md) |
| `read_imbarq014` | lê o arquivo IMBARQ014 | [iMercado](imercado.md) |
| `Imbarq014` | conteúdo de um IMBARQ014 | [iMercado](imercado.md) |
| `DepositedCollateral` | registro 18, garantia aportada | [iMercado](imercado.md) |
| `CustodianHolding` | registro 31, ativo no custodiante | [iMercado](imercado.md) |
| `RequiredMargin` | registro 19, margem requerida | [iMercado](imercado.md) |
| `read_rcf` | lê o CSV de Risco de Capital do Fundo | [iMercado](imercado.md) |
| `FundCapitalRisk` | uma linha do RCF | [iMercado](imercado.md) |
| `IntegrationsB3Error` | base dos erros | [Erros](errors.md) |
| `RequestError` | chamada recusada ou sem resposta | [Erros](errors.md) |
| `AuthenticationError` | credencial recusada | [Erros](errors.md) |
| `SimulationError` | carteira que o simulador não calculou | [Erros](errors.md) |
| `LayoutError` | arquivo fora do layout | [Erros](errors.md) |
| `PortalError` | etapa do portal que não se completou | [Erros](errors.md) |

As funções do portal precisam do extra `imercado`, então ficam só em
[`integrations_b3.imercado.portal`](imercado.md): `open_session`, `download_rcf` e `PortalSession`.

## LINE 5.0

Importe de `integrations_b3.line_b3`; a página é [LINE 5.0](line_b3.md). `LineSession` é o estado da
sessão.

| Módulo | Nomes |
|--------|-------|
| `account` | `delete_account_forward_balance`, `delete_account_limits`, `delete_account_markets`, `delete_account_metric_limit`, `delete_account_spxi`, `fetch_account`, `fetch_account_forward_balance`, `fetch_account_limits`, `fetch_account_markets`, `fetch_account_spxi`, `fetch_accounts`, `register_account`, `register_account_forward_balance`, `register_account_limits`, `register_account_markets`, `register_account_spxi` |
| `alert` | `fetch_last_alerts` |
| `alert_setting` | `delete_alert_setting`, `fetch_alert_settings`, `register_alert_setting`, `update_alert_setting` |
| `auxiliary` | `fetch_entity_types`, `fetch_metric_types`, `fetch_profile_types`, `fetch_user` |
| `document` | `delete_document_forward_balance`, `delete_document_limits`, `delete_document_markets`, `delete_document_spxi`, `fetch_document`, `fetch_document_forward_balance`, `fetch_document_limits`, `fetch_document_markets`, `fetch_document_spxi`, `fetch_documents`, `register_document_forward_balance`, `register_document_limits`, `register_document_markets`, `register_document_spxi`, `set_document_blocked`, `update_document` |
| `exchange_limit` | `fetch_authorized_market_groups`, `fetch_exchange_limits`, `fetch_group_instruments` |
| `participant` | `fetch_participant`, `register_participant` |
| `position` | `fetch_current_positions`, `fetch_position_history`, `fetch_position_rank` |
| `risk_profile` | `delete_risk_profile`, `delete_risk_profile_forward_balance`, `delete_risk_profile_limits`, `delete_risk_profile_markets`, `delete_risk_profile_spxi`, `fetch_risk_profile`, `fetch_risk_profile_entities`, `fetch_risk_profile_forward_balance`, `fetch_risk_profile_limits`, `fetch_risk_profile_markets`, `fetch_risk_profile_spxi`, `fetch_risk_profile_tmox`, `fetch_risk_profiles`, `register_risk_profile`, `register_risk_profile_entity`, `register_risk_profile_forward_balance`, `register_risk_profile_limits`, `register_risk_profile_markets`, `register_risk_profile_spxi`, `register_risk_profile_tmox`, `register_risk_profiles` |
| `session` | `open_session` |
| `symbol` | `fetch_symbol`, `fetch_symbols` |
| `system_event` | `fetch_system_events` |
| `trader` | `delete_trader_forward_balance`, `delete_trader_limits`, `delete_trader_markets`, `delete_trader_spxi`, `fetch_trader`, `fetch_trader_codes`, `fetch_trader_forward_balance`, `fetch_trader_limits`, `fetch_trader_markets`, `fetch_trader_spxi`, `fetch_traders`, `register_trader`, `register_trader_forward_balance`, `register_trader_limits`, `register_trader_markets`, `register_trader_spxi` |
