# **Índice de nomes públicos**

Direto de `integrations_b3` vêm só os erros e `__version__`. Os demais nomes da primeira tabela vêm de
`integrations_b3.margin_simulator` e `integrations_b3.imercado`. Os do simulador de RCF vêm de
`integrations_b3.rcf_simulator` ([Simulador de RCF](rcf_simulator.md)). A sessão do LINE vem de
`integrations_b3.line_b3`, e os demais nomes dele, do subpacote de cada assunto, como
`integrations_b3.line_b3.account`.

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
| `SimulationError` | carteira que um simulador não calculou | [Erros](errors.md) |
| `LayoutError` | arquivo fora do layout | [Erros](errors.md) |
| `PortalError` | etapa do portal que não se completou | [Erros](errors.md) |
| `__version__` | versão instalada do pacote | [Visão geral](index.md) |

As funções do portal precisam do extra `imercado`, então ficam só em
[`integrations_b3.imercado.portal`](imercado.md): `open_session`, `download_rcf` e `PortalSession`.

## Simulador de RCF

**Provisório**, fora da garantia da 1.x: veja [Referência da API](index.md).

`integrations_b3.rcf_simulator` exporta `open_session`, `RcfSession`, `fetch_reference_data`, `fetch_risk_accounts`,
`fetch_risk_portfolio`, `start_calculation` e `fetch_calculation`; os tipos `ReferenceData`, `InstrumentGroup`,
`OtcContractCodes`, `RiskAccount`, `RiskPortfolio`, `RiskPosition`, `Security`, `SecurityGroup`, `Collateral`,
`Position`, `OtcContract`, `SwapLeg`, `OptionBarrier`, `Option`, `SecurityLending`, `FcrResult` e `FcrLine`
([página](rcf_simulator.md)).

## LINE 5.0

**Provisório**, fora da garantia da 1.x: veja [Referência da API](index.md).

`integrations_b3.line_b3` exporta `open_session` e `LineSession` ([sessão](line_b3/index.md)). As funções ficam
em um subpacote por assunto.

| Subpacote | Nomes | Página |
|-----------|-------|--------|
| `account` | `BrpxLmt`, `delete_lmt`, `fetch_all`, `fetch_brpx`, `fetch_lmt`, `fetch_mkta`, `fetch_spxi`, `fetch_tmox`, `Lmt`, `MktaLmt`, `register_brpx`, `register_lmt`, `register_mkta`, `register_spxi`, `register_tmox`, `set_mode`, `SpxiLmt`, `TmoxLmt` | [Contas](line_b3/account.md) |
| `document` | `BrpxLmt`, `delete_lmt`, `delete_lmt_v2`, `fetch`, `fetch_all`, `fetch_all_v2`, `fetch_brpx`, `fetch_download`, `fetch_executors`, `fetch_lmt`, `fetch_lmt_cap_b3`, `fetch_mkta`, `fetch_spxi`, `fetch_spxi_exch_doc`, `fetch_std`, `fetch_std_carrying`, `fetch_tmox`, `fetch_tmox_exch_doc`, `Lmt`, `MktaLmt`, `register_brpx`, `register_lmt`, `register_lmt_v2`, `register_mkta`, `register_spxi`, `register_std`, `register_tmox`, `set_mode`, `set_profile`, `SpxiLmt`, `StdLmt`, `TmoxLmt` | [Comitentes](line_b3/document.md) |
| `trader` | `BrpxLmt`, `delete_lmt`, `fetch_all`, `fetch_brpx`, `fetch_codes`, `fetch_lmt`, `fetch_mkta`, `fetch_spxi`, `fetch_tmox`, `Lmt`, `MktaLmt`, `register_brpx`, `register_lmt`, `register_mkta`, `register_spxi`, `register_tmox`, `set_mode`, `SpxiLmt`, `TmoxLmt` | [Operadores](line_b3/trader.md) |
| `risk_profile` | `BrpxLmt`, `create`, `delete`, `fetch`, `fetch_all`, `fetch_brpx`, `fetch_enty`, `fetch_enty_all`, `fetch_lmt`, `fetch_mkta`, `fetch_spxi`, `fetch_std`, `fetch_tmox`, `Lmt`, `MktaLmt`, `register`, `register_brpx`, `register_enty`, `register_lmt`, `register_mkta`, `register_spxi`, `register_std`, `register_tmox`, `SpxiLmt`, `StdLmt`, `TmoxLmt` | [Perfis de risco](line_b3/risk_profile.md) |
| `participant` | `fetch`, `fetch_all`, `fetch_base`, `fetch_link`, `fetch_lmt_cap_b3`, `fetch_pco` | [Participantes](line_b3/participant.md) |
| `monitoring` | `fetch_alert_cfgtn`, `fetch_alert_detail`, `fetch_alert_full_detail`, `fetch_alert_list`, `fetch_alert_status`, `fetch_alerts`, `fetch_current_positions`, `fetch_last_alerts`, `fetch_position_history`, `fetch_risk_entity`, `fetch_risk_instrument`, `fetch_risk_trade_entity`, `fetch_risk_trade_instrument`, `fetch_system_events`, `register_alert_cfgtn` | [Monitoramento](line_b3/monitoring.md) |
| `reference` | `fetch_authorized_markets`, `fetch_entity_types`, `fetch_find_instruments`, `fetch_instruments`, `fetch_irmkt`, `fetch_maturities`, `fetch_metric_types`, `fetch_participant`, `fetch_participants`, `fetch_profile_types`, `fetch_spxi`, `fetch_spxi_instruments`, `fetch_symbol`, `fetch_symbols`, `fetch_terms`, `fetch_tmox_instruments`, `fetch_user` | [Referência](line_b3/reference.md) |
