# **Simulador de margem**

Módulo `integrations_b3.margin_simulator`: cliente do
[simulador de margem](https://simulador.b3.com.br/) da B3, público e sem login.

> **Veja também:** [Exemplos](../examples.md) · [Erros](errors.md)

---

## `calculate_risk(positions, *, reference_data=None, liquidity_resource=0, timeout=30.0)`

Calcula a margem de uma carteira não vazia, com até `MAX_POSITIONS` posições, e devolve um
`MarginResult`.

| Parâmetro | Tipo | Descrição |
|-----------|------|-----------|
| `positions` | sequência de `RiskPosition` | a carteira |
| `reference_data` | `ReferenceData` ou `None` | reaproveita um token já baixado; sem ele, baixa um |
| `liquidity_resource` | `int` | recurso de liquidez, em reais |
| `timeout` | `float` | segundos de espera por etapa da resposta |

Levanta `ValueError` para carteira vazia ou acima de `MAX_POSITIONS`, `SimulationError` quando a B3
responde sem calcular e `RequestError` quando a chamada falha ou a resposta vem em outro formato.
`RiskPosition` com um campo de outro tipo levanta `TypeError`.

## `fetch_reference_data(*, timeout=30.0)`

Baixa o token da sessão de preços e os códigos aceitos, e devolve um `ReferenceData`.

## Tipos

Todos são imutáveis, e os valores são `Decimal`, lidos do texto da resposta sem passar por `float`.

### `RiskPosition`

| Campo | Padrão | Descrição |
|-------|--------|-----------|
| `symbol` | | código de negociação, como `DI1F29` |
| `long_quantity` | `0` | quantidade comprada |
| `short_quantity` | `0` | quantidade vendida |
| `position_type` | `0` | `0` para posição, `1` para ativo em garantia |
| `long_price`, `short_price` | `0` | preço de cada ponta; zero usa o da B3. Preço com mais dígitos do que cabem no envio levanta `ValueError`, em vez de ser arredondado |

### `MarginResult`

| Campo | Descrição |
|-------|-----------|
| `risk_without_collateral` | margem exigida antes das garantias, positiva |
| `total_collateral_value` | valor atribuído às garantias |
| `total_deficit_surplus` | garantias menos margem: negativo é chamada de margem |
| `liquidity_resource` | recurso de liquidez usado |
| `scenario_id` | identificador do pior cenário |

### `ReferenceData` e `SymbolGroup`

`ReferenceData` tem `token`, `liquidity_resource_limit` e `groups`. Cada `SymbolGroup` lista os
`symbols` aceitos para um `position_type` e um `security_type`.

## Limitação conhecida

O cálculo com ativo em garantia (`position_type=1`) foi recusado pela B3 nos testes, com a mensagem
`Collateral is required`: falta descobrir que campo a garantia exige.
