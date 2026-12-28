# **Simulador de margem**

Módulo `integrations_b3.margin_simulator`: cliente do
[simulador de margem](https://simulador.b3.com.br/) da B3, público e sem login.

> **Veja também:** [Exemplos](../examples.md) · [Erros](errors.md)

---

## CORE0, CORE1 e CORE2

A B3 aplica a metodologia CORE em três módulos de cálculo. O que os separa é a operação já estar
alocada e quem a colateraliza: o comitente ou o participante de negociação pleno ou de liquidação.
Seções e páginas abaixo são do
[*Manual de Administração de Risco da Câmara B3*](https://www.b3.com.br/data/files/38/C7/92/BC/3508F910FC0436F9AC094EA8/Manual%20de%20Administracao%20de%20Risco%20da%20Camara%20B3.pdf),
de 06/07/2026; a divisão está na seção 7.2, p. 250.

| Módulo | Operações | Quem colateraliza | Compensação e risco | Seção e página |
|--------|-----------|-------------------|---------------------|----------------|
| CORE0 | alocadas | comitente | avalia posições e garantias de cada comitente no seu pior cenário; as posições podem se compensar, e só este módulo usa a estratégia otimizada, que procura preservar *hedges* | 7.7, p. 344; 7.4.2, p. 254-255; 7.4.2.7, p. 317-318 |
| CORE1 | não alocadas | participante | ganhos não compensam perdas, porque não se sabe se irão para o mesmo comitente | 7.8, p. 352-353 |
| CORE2 | alocadas, do mercado à vista | participante | soma as perdas, em um mesmo cenário, dos N comitentes de maior risco; a B3 define N, de no mínimo 2 | 7.9.1, p. 355-357 |

- No CORE1, as posições elegíveis ao recurso de liquidez são avaliadas juntas, como uma só
  carteira, e as de operações estruturadas, por estrutura (seção 7.8, p. 353).
- Ainda no CORE1, ao risco das operações fora das contas máster elegíveis somam-se os maiores
  riscos dessas contas, ao menos 2 (seção 7.8, p. 352 e 355).
- Só o mercado à vista admite colateral do participante: derivativos, empréstimos e as operações à
  vista decorrentes de exercício de opção são sempre do comitente (seção 1.2.1, p. 12).
- O risco que o participante colateraliza não inclui posições de exercício de opção, de falha nem
  de recompra (seção 1.2.1.1, p. 14-15).

**Qual módulo o simulador usa:** o
[*Manual Operacional Margin Simulator*](https://www.b3.com.br/lumis/portal/file/fileDownload.jsp?fileId=8AA8D0CD6B86CEE5016B8B1846D51D76)
da B3 (aviso "Importante!", p. 3; sem data impressa, PDF de 17/06/2019) diz que o Margin Simulator
está ligado por uma API ao módulo CORE0. Esse manual descreve o acesso pelo suplemento do Excel; a
[página do serviço](https://www.b3.com.br/en_us/solutions/platforms/risk-management/risk-services/margin-simulator/)
informa que a ferramenta também é acessada em `https://simulador.b3.com.br`, o site que este módulo
consulta.

Este pacote só consulta o simulador. O cálculo é assunto do
[purecore-b3](https://github.com/guilhermegor/purecore-b3).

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
