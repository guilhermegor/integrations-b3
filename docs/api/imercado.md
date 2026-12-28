# **iMercado**

Módulo `integrations_b3.imercado`: leitura, sem rede, dos arquivos que o iMercado da B3 entrega aos
participantes. O download no portal fica à parte, em `integrations_b3.imercado.portal`.

> **Veja também:** [Uso](../usage.md) · [Erros](errors.md)

---

Os dois leitores leem o arquivo inteiro ou nenhum dado: qualquer linha fora do layout levanta
`LayoutError`, com o número da linha. Valores são `Decimal`, sem passar por `float`.

## Download do RCF no portal

Precisa do Google Chrome e do extra `imercado`:

```bash
pip install "integrations-b3[imercado]"
```

```python
from pathlib import Path

from integrations_b3.imercado.portal import download_rcf, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
) as session:
    path = download_rcf(session, directory=Path("rcf"))
```

`open_session` abre uma janela do Chrome com perfil vazio e preenche usuário e senha. **O portal
pede o segundo fator a alguns usuários e a outros não.** Se não pedir, a função segue sozinha; se pedir,
uma pessoa o digita nessa janela, em até `login_timeout` segundos (300 por padrão), e sem ninguém na
frente o resultado é `AuthenticationError`. Para quem não passa pelo segundo fator, `headless=True` abre o
Chrome sem janela. Ao sair do bloco ela encerra a sessão no portal,
mesmo depois de um erro; se isso falhar, emite um `RuntimeWarning` e fecha o navegador.

`download_rcf` baixa o relatório que o portal mostra por padrão, o mais recente, e devolve o caminho do
CSV.

- O portal prende o participante ao login: quem opera dois abre duas sessões, uma depois da outra.
- Chame `download_rcf` uma vez por sessão.
- `timeout` limita cada passo e o início do download, não o fim: o navegador não oferece esse limite.
- Um arquivo que já existe na pasta nunca é substituído: levanta `FileExistsError`. Use uma pasta para
  cada participante.
- O usuário precisa ter um único sistema na tela inicial do portal; com mais de um, levanta `PortalError`.
- Os códigos de participante e de categoria são os que o portal lista.
- O arquivo é lido antes de ser salvo: relatório vazio ou fora do layout levanta erro e não chega à pasta.
- O endereço do portal só existe em algumas redes, como a do participante. Fora delas o erro é
  `ERR_NAME_NOT_RESOLVED`.
- Página que mudou levanta `PortalError` com o nome da etapa em `step`.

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

> **Quantidades cortadas pela B3.** Em `valued_quantity`, `distributed_quantity` e
> `blocked_quantity`, o layout só reserva nove dígitos antes da vírgula, e a B3 corta o que passa
> disso. No próprio exemplo dela, uma quantidade aceita de 2.870.147.502,59 vem com quantidade
> valorizada de 870.147.502,59. O corte já vem no arquivo e o valor original não pode ser
> recuperado. `accepted_quantity` vem inteira, mas é outro campo: não a use como se fosse a
> quantidade valorizada.

É recusada a linha sem 1.000 caracteres, com texto na reserva em branco, o tipo de registro desconhecido, a falta de header ou de
trailer, o total do trailer diferente do número de linhas de detalhe e número, data, sinal ou
indicador malformado.

O leitor foi testado **apenas no arquivo de exemplo público da B3**.

## `read_rcf(path)`

Lê o CSV de Risco de Capital do Fundo, que é também o layout do IMBARQ016: separado por `;`, UTF-8,
vírgula decimal. As colunas são achadas pelo nome. Devolve uma tupla de `FundCapitalRisk`, vazia
quando o arquivo só tem o cabeçalho.

- O mesmo fundo pode ter várias linhas, uma por corretora; todas são devolvidas.
- **Conta com mais de um gestor vem repetida**, uma linha por gestor, com o mesmo valor. Antes de somar
  `risk_without_principal`, fique com uma linha por `participant_code` e `account`.
- O arquivo não diz o código do participante, e o nome dado pelo portal também não.
- `risk_without_principal` mantém o sinal: perda é negativa.
- Códigos e CNPJs são `str`, então os zeros à esquerda permanecem.
- O arquivo precisa terminar com quebra de linha, como o portal grava: sem ela, a última linha pode
  estar cortada. O CSV não traz total de linhas, então a falta de linhas inteiras não é percebida.
- A data é aceita como `dd/mm/aaaa` ou `aaaa-mm-dd`, com ou sem hora (descartada).
