# **iMercado**

Módulo `integrations_b3.imercado`: leitura, sem rede, dos arquivos que o iMercado da B3 entrega aos
participantes.

> **Veja também:** [Uso](../usage.md) · [Erros](errors.md)

---

Os dois leitores leem o arquivo inteiro ou nenhum dado: qualquer linha fora do layout levanta
`LayoutError`, com o número da linha. Valores são `Decimal`, sem passar por `float`.

## Margem requerida: dois campos diferentes

No registro 19 do IMBARQ014, não confunda:

| Campo | Layout | O que é |
|-------|--------|---------|
| `risk_without_collateral` | `Risco sem garantias` | a margem exigida **antes** das garantias |
| `initial_margin_call` | `Chamada de Margem Inicial` | apenas o que **falta** depois das garantias depositadas |

Os valores são os que a B3 envia; o sinal `+`/`-` do arquivo já vem aplicado em
`risk_without_collateral` e `collateral_balance`.

## `read_imbarq014(path)`

Lê o IMBARQ014 (Informações de Garantias), layout 1.0, e devolve um `Imbarq014`:

| Campo | Conteúdo |
|-------|----------|
| `movement_date` | data do movimento, do header |
| `deposited_collateral` | registros 18, garantias aportadas (`DepositedCollateral`) |
| `custodian_holdings` | registros 31, ações e ouro nos custodiantes (`CustodianHolding`) |
| `required_margins` | registros 19, margem requerida por conta (`RequiredMargin`) |

Cada registro traz todos os campos do layout, menos a reserva em branco; a docstring de cada classe
diz o campo do layout correspondente. Códigos são `str`; os indicadores `1`/`2` do arquivo (lista
`YesOrNoIndicator` da B3) viram `True`/`False`, e em branco, `None`.

É recusada a linha sem 1.000 caracteres, o tipo de registro desconhecido, a falta de header ou de
trailer, o total do trailer diferente do número de linhas de detalhe e número, data, sinal ou
indicador malformado.

O leitor foi testado **apenas no arquivo de exemplo público da B3**.

## `read_rcf(path)`

Lê o CSV de Risco de Capital do Fundo, que é também o layout do IMBARQ016: separado por `;`, UTF-8,
vírgula decimal. As colunas são achadas pelo nome. Devolve uma tupla de `FundCapitalRisk`, vazia
quando o arquivo só tem o cabeçalho.

- O mesmo fundo pode ter várias linhas, uma por corretora; todas são devolvidas.
- `risk_without_principal` mantém o sinal: perda é negativa.
- Códigos e CNPJs são `str`, então os zeros à esquerda permanecem.
- A data é aceita como `dd/mm/aaaa` ou `aaaa-mm-dd`, com ou sem hora (descartada).
