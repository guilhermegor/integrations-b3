# **Simulador de RCF**

Módulo `integrations_b3.rcf_simulator`: cliente da API do simulador de Risco de Capital de Fundo
(RCF) dos Risk Services da B3. Ele calcula o RCF de uma carteira copiada da B3 ou de uma carteira
hipotética, com o resultado por instrumento.

!!! warning "Escrito só pelo manual, nunca conferido com a B3"

    Este cliente foi escrito a partir do manual público da API e **nunca foi executado contra a
    B3**, nem em produção nem em certificação. Os testes usam respostas inventadas no formato dos
    exemplos do manual.

!!! danger "Cada simulação é cobrada"

    O serviço exige contrato e um pacote de acesso (certificado, chave, `client_id` e
    `client_secret`), diferente para cada ambiente, e a B3 cobra por simulação.

Não confunda com o RCF do [iMercado](imercado.md): lá está o **relatório** que a B3 gera sobre as
posições reais, baixado do portal; aqui a B3 **simula** uma carteira, em outro endereço, com outro
login e outro contrato.

Fontes da B3:

- [Página do serviço](https://www.b3.com.br/pt_br/solucoes/plataformas/gestao-de-risco/risk-services/simulador-rcf/):
  funciona das 07:00 às 23:30 em dias úteis;
- [Manual Webservice, API RCF](https://www.b3.com.br/lumis/portal/file/fileDownload.jsp?fileId=8AE490CA93CEEB9201953D2DD6962A0F),
  versão 1.0, janeiro de 2025;
- [Política comercial](https://www.b3.com.br/lumis/portal/file/fileDownload.jsp?fileId=8AE490CAA188B57F01A1A1671A660C74),
  versão 4.0, 09/11/2026: contrato e certificado nas seções 1.2 e 2 (p. 7), preço por simulação na
  seção 3.2 (p. 8).

> **Veja também:** [Erros](errors.md) · [Simulador de margem](margin_simulator.md)

---

## Uso

Os nomes vêm de `integrations_b3.rcf_simulator`. O simulador de margem tem outro `RiskPosition` e
outro `ReferenceData`, em `integrations_b3.margin_simulator`.

```python
from decimal import Decimal

from integrations_b3.rcf_simulator import (
    Position,
    RiskPosition,
    Security,
    SecurityGroup,
    fetch_calculation,
    fetch_reference_data,
    open_session,
    start_calculation,
)


with open_session(
    client_id=str_client_id,
    client_secret=str_client_secret,
    certificate_path=path_certificate,
    key_path=path_key,
    environment="certification",
) as session:
    reference = fetch_reference_data(session)
    token = start_calculation(  # cobrado
        session,
        positions=[
            RiskPosition(
                security=Security("PETR4"),
                security_group=SecurityGroup(0),
                position=Position(long_quantity=Decimal(100)),
            )
        ],
        reference_data=reference,
        liquidity_resource=Decimal("1000000.00"),
    )
    # guarde o token: com ele a consulta pode ser repetida sem pagar outra simulação
    result = fetch_calculation(session, calculation_token=token)
```

Para simular a cópia de uma carteira real, passe `portfolio=fetch_risk_portfolio(...)`. As linhas
copiadas vão pelo token da cópia; `positions` acrescenta linhas e `excluded_positions` retira as
copiadas pelo `position_identification` (um identificador que não está na cópia, ou sem `portfolio`, levanta `ValueError`).

## Funções

| Função | Chamada | Manual |
|--------|---------|--------|
| `open_session(*, client_id, client_secret, certificate_path, key_path, environment, timeout=30.0)` | `POST .../oauth/token` | 2.1-2.5, p. 5-10 |
| `fetch_reference_data(session)` | `GET /v2/reference-data` | 3.1.3, p. 13-15 |
| `fetch_risk_accounts(session)` | `GET /v2/risk-accounts` | 3.1.4, p. 15-17 |
| `fetch_risk_portfolio(session, *, participant_id, account_id, end_of_day=None)` | `GET /v2/risk-portfolio/` | 3.1.5, p. 18-21 |
| `start_calculation(session, *, positions=(), reference_data, liquidity_resource, portfolio=None, excluded_positions=())` | `POST /v2/fcr-calculation` | 3.1.6, p. 22-27 |
| `fetch_calculation(session, *, calculation_token)` | `GET /v2/fcr-calculation/{token}` | 3.1.6, p. 23-25 |

## Regras

- **O `POST` é enviado uma vez e nunca é repetido.** Depois de um erro a simulação pode ter rodado e
  sido cobrada.
- **Não há espera automática.** O manual não informa de quanto em quanto tempo consultar. Enquanto o
  resultado não estiver pronto, `fetch_calculation` levanta erro; chame de novo com o mesmo token.
- **Todas as páginas são lidas** (`Page=1` até `meta.totalPages`). Página que falta, total que não
  confere ou dado que muda entre páginas levanta `RequestError`: nunca há resultado parcial.
- **Valores são `Decimal`**, lidos do texto da resposta e escritos dígito a dígito no envio. Um
  `float` em uma posição levanta `TypeError`.
- **Os erros não repetem** o texto da resposta, credenciais nem tokens: só a rota e a causa (o status
  ou o nome da exceção de rede, como `ConnectTimeout` ou `ReadTimeout`). As
  exceções são os nomes de campos desconhecidos e as mensagens de `status.messageStatus`, em
  `SimulationError`. Num resultado com sucesso elas ficam em `FcrResult.messages`.
- O TLS é sempre verificado. A chave precisa estar em PEM **sem senha**: com senha, `open_session`
  levanta `ValueError`.

## Onde o manual não diz ou se contradiz

Cada escolha abaixo é uma suposição, a conferir em certificação.

| Ponto | O que o manual traz | O que o cliente faz |
|-------|---------------------|---------------------|
| URL do token | p. 7 escreve `corsapp`; o diagrama da p. 7 e os exemplos da p. 9 escrevem `cors-app` | segue a p. 9 ao pé da letra, porque `cors-app` é também o das demais URLs: `/cors-app/api/oauth/token` em produção e `/api/cors-app/oauth/token` em certificação |
| Logout | nenhum | esquece o token ao sair; ele vale na B3 até expirar |
| Renovação do token | `expires_in` de 3600 no exemplo, sem renovação | não renova; depois de expirar, abra outra sessão |
| `status.requestStatus` | sem lista de códigos; o exemplo da p. 24 traz `0` junto com a mensagem `"erro 1"` | `0` é sucesso, com ou sem mensagem: o resultado é devolvido e os textos ficam em `FcrResult.messages`; outro código levanta `SimulationError` com as mensagens |
| Paginação | `links` e `meta`, sem regra | usa `meta.totalPages` e `meta.totalRecords` e ignora `links`; os demais campos precisam ser iguais em todas as páginas |
| `totalRecords` dos dados de referência | não diz o que é um registro | não confere a contagem, só as páginas, e recusa a última página vazia |
| Limite de liquidez | `LiquidityResourceLimit` na tabela (p. 13), `liquidityResourceLimitQuantity` no exemplo (p. 14) | lê o do exemplo e, na falta dele, o da tabela |
| Campos obrigatórios das respostas | só os exemplos | nos grupos de instrumentos e nas contas, todos; nas linhas do resultado, só `fcrValue` |
| Corpo do `POST` | exemplo com `data` em volta; a tabela da p. 23 não mostra | segue o exemplo; `riskPortfolioToken` vai vazio em carteira nova (p. 18) |
| Campos obrigatórios de uma posição | nenhuma regra por instrumento | não valida; a B3 julga |

Se uma recusa de `requestStatus` vier de um código que na verdade é de sucesso, o resultado continua
na B3: guarde o token da simulação.

## Campos das posições

`RiskPosition` segue o JSON da B3, com os nomes em `snake_case`, e traz todos os campos dos
exemplos do manual (p. 19-20 e 25-27): `security`, `security_group`, `collateral`, `position`,
`otc_contract` (com `swap_legs`, `option_barriers` e `option`) e `security_lending`.

**Um campo que o cliente não conhece nunca é descartado em silêncio:** se a B3 enviar um em uma
posição copiada, em um grupo de instrumentos, em uma conta ou em uma linha do resultado, a chamada levanta
`RequestError` com o nome do campo.

## Fora do escopo

Renovação do token, espera automática pelo resultado, o parâmetro `Page-size` e chaves com senha.
