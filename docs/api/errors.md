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
| `LayoutError` | `IntegrationsB3Error` | um arquivo não segue o layout; a mensagem traz a linha e o problema |

`RequestError.status` é o código HTTP da recusa. É `None` quando não houve resposta e também quando
a B3 aceitou a chamada, mas respondeu em outro formato.

A mensagem repete o texto que a B3 respondeu, e esse texto pode citar o que foi enviado, como um
código de negociação. O pacote não acrescenta parâmetros, corpo ou cabeçalhos.
