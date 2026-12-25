# **Erros**

Módulo `integrations_b3.errors`.

> **Veja também:** [Uso](../usage.md)

---

| Erro | Herda de | Quando |
|------|----------|--------|
| `IntegrationsB3Error` | `Exception` | base de todos os outros |
| `RequestError` | `IntegrationsB3Error` | a B3 recusou a chamada, não respondeu ou respondeu em outro formato |
| `AuthenticationError` | `RequestError` | resposta 401 ou 403: credencial recusada ou sessão expirada |
| `SimulationError` | `IntegrationsB3Error` | o simulador de margem respondeu sem calcular |

`RequestError.status` é o código HTTP, ou `None` quando não houve resposta. A mensagem nunca traz os
parâmetros, o corpo ou os cabeçalhos enviados.
