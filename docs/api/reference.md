# **Índice de nomes públicos**

Todo nome público pode ser importado direto de `integrations_b3`.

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
