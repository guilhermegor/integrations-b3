# **Exemplos**

Receitas por tarefa. Cada uma é independente: copie e ajuste.

> **Veja também:** [Uso](usage.md) · [Referência da API](api/index.md)

---

## Margem de uma carteira

O simulador aceita até `MAX_POSITIONS` linhas. Posições que se compensam reduzem a margem da carteira.

```python
from integrations_b3.margin_simulator import RiskPosition, calculate_risk

result = calculate_risk([
    RiskPosition("DI1F29", long_quantity=1),
    RiskPosition("DI1F27", short_quantity=1),
])
print(result.risk_without_collateral)
```

## Vários cálculos com um só token

`fetch_reference_data` baixa cerca de 850 KB. Reaproveite o resultado ao calcular várias carteiras.

```python
from integrations_b3.margin_simulator import RiskPosition, calculate_risk, fetch_reference_data

reference = fetch_reference_data()
for symbol in ("DI1F29", "WING27"):
    result = calculate_risk([RiskPosition(symbol, long_quantity=1)], reference_data=reference)
    print(symbol, result.risk_without_collateral)
```

## Tratar um código recusado

A B3 responde 200 mesmo quando não calcula. O pacote transforma essa resposta em erro.

```python
from integrations_b3.errors import SimulationError
from integrations_b3.margin_simulator import RiskPosition, calculate_risk

try:
    calculate_risk([RiskPosition("XXXX99", long_quantity=1)])
except SimulationError as err:
    print(err)  # XXXX99[1] is not ok: symbol invalid
```
