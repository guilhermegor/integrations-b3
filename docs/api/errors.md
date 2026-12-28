# **Erros**

Módulo `integrations_b3.errors`.

> **Veja também:** [Uso](../usage.md)

---

| Erro | Herda de | Quando |
|------|----------|--------|
| `IntegrationsB3Error` | `Exception` | base de todos os outros |
| `RequestError` | `IntegrationsB3Error` | a B3 recusou a chamada, não respondeu ou respondeu em outro formato |
| `AuthenticationError` | `RequestError` | resposta 401 ou 403 (no login do simulador de RCF e no do LINE, também 400): credencial recusada ou sessão expirada; no portal, login não concluído a tempo |
| `PortalError` | `IntegrationsB3Error` | uma etapa do portal do iMercado não se completou |
| `SimulationError` | `IntegrationsB3Error` | o simulador de margem ou o de RCF respondeu sem calcular |
| `LayoutError` | `IntegrationsB3Error` | um arquivo não segue o layout; a mensagem traz a linha e o problema |

`RequestError.status` é o código HTTP quando a B3 recusou a chamada ou respondeu algo que não é
JSON. É `None` quando não houve resposta ou quando o JSON veio sem os campos esperados.

`PortalError.step` é o nome da etapa e `PortalError.reason`, o motivo. O texto do navegador não é repetido, porque pode conter a senha
digitada.

Nos demais, a mensagem repete o texto que a B3 respondeu, e esse texto pode citar o que foi enviado, como um
código de negociação. O pacote não acrescenta parâmetros, corpo ou cabeçalhos. O [simulador de RCF](rcf_simulator.md) é a
exceção: seus erros de chamada trazem só a rota e a causa. Já um resultado recusado levanta
`SimulationError` com o texto de `messageStatus` que a B3 respondeu.
