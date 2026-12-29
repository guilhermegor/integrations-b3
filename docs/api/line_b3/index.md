# **LINE 5.0**

Pacote `integrations_b3.line_b3`: cliente da API de controle de risco pré-negociação LINE 5.0.

!!! info "Quando e de onde a API responde"
    A interface REST funciona de **segunda a sexta, das 7h às 19h**, e só pela **rede RCB**
    ([LiNe - Manual Conceitual](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf), 24/07/2026, capítulo 6, p. 149). Os dados de auditoria e
    os limites bolsa não saem por ela, segundo o mesmo capítulo.

!!! warning "Provisório: leituras e escritas não verificadas"
    O pacote nunca foi executado contra o ambiente de certificação nem contra o de produção, porque
    o autor não tem hoje um usuário de serviço. Teste na certificação antes de usar em produção.
    Uma correção pode mudar nomes ou comportamento em uma versão MINOR.

    Ele segue o guia v5 da B3. Os endereços, os passos do login e boa parte das rotas são os mesmos do
    cliente `stpstone`, que o autor escreveu quando tinha acesso à B3.

> **Veja também:** [Siglas](siglas.md) · [Erros](../errors.md)

---

## Assuntos

| Importe | Página |
|---------|--------|
| `from integrations_b3.line_b3 import account` | [Contas](account.md) |
| `from integrations_b3.line_b3 import document` | [Comitentes](document.md) |
| `from integrations_b3.line_b3 import trader` | [Operadores](trader.md) |
| `from integrations_b3.line_b3 import risk_profile` | [Perfis de risco](risk_profile.md) |
| `from integrations_b3.line_b3 import participant` | [Participantes](participant.md) |
| `from integrations_b3.line_b3 import monitoring` | [Monitoramento](monitoring.md) |
| `from integrations_b3.line_b3 import reference` | [Referência](reference.md) |

`integrations_b3.line_b3` exporta só `open_session` e `LineSession`; as funções ficam no pacote de
cada assunto, e todas recebem a sessão primeiro.

## Sessão

!!! warning "Precisa de um usuário de serviço"
    O usuário comum do LiNe entra no portal, mas não na API; o usuário de serviço entra só na API
    ([LiNe - Manual Conceitual](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf#page=152), 24/07/2026, seção 7.2.2, p. 152).

```python
from integrations_b3.line_b3 import account, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
    environment="certification",
) as session:
    accounts = account.fetch_all(session, filters={"participantCode": participant_code})
```

`open_session(user, *, password, participant_code, category_code, environment, timeout=30.0)`

| `environment` | Endereço |
|---------------|----------|
| `"production"` | `https://api.line.bvmfnet.com.br/api` |
| `"certification"` | `https://api.line.trd.cert.bvmfnet.com.br/api` |

- `environment` é obrigatório e não tem padrão; outro valor levanta `ValueError`.
- Os endereços vêm do cliente `stpstone`: o guia escreve `{line5.0-domain}` e só cita o catálogo
  `https://line.trd.cert.bvmfnet.com.br/#/endpoints`.
- O login vai no corpo do formulário, nunca na URL (seção 4.1, p. 8).
- O token é renovado antes de uma chamada feita a menos de um minuto do vencimento; a renovação
  pega o cabeçalho em `/api/v1.0/token/authorization` (seção 4.2, p. 9).
- **Não há logout:** o guia não documenta logout nem revogação. Ao fim do bloco a sessão só esquece
  os tokens, que continuam válidos na B3 até vencer.
- Uma `LineSession` não deve ser compartilhada entre threads.

## Regras das escritas

- **Nenhuma chamada é repetida sozinha,** nem depois de um 401: um tempo esgotado não diz se a
  escrita foi aplicada. Consulte antes de enviar de novo.
- Um limite por instrumento é removido com um `POST` que leva `"isRemoved": true`. Para mercado
  autorizado o guia não mostra como remover.
- `set_mode` exige `is_protected` **e** `is_blocked`, porque o guia envia os dois juntos e o efeito
  de omitir um é desconhecido.
- Um identificador vazio, `.` ou `..` levanta `ValueError` antes de qualquer chamada.

## Corpos tipados

Os nomes são os da B3. Antes de enviar, o pacote confere cada corpo: campo desconhecido ou
obrigatório ausente, lista vazia, corpo vazio e valor de outro tipo levantam `ValueError`, que
nomeia o campo e nunca o valor. Valores são `Decimal` finito, com expoente entre -50 e 50, ou `int`, nunca `float`.

| Tipo | Campos | Usado por |
|------|--------|-----------|
| `SpxiLmt` | `instrumentId`, `symbol`, `spci`, `spvi`, `isRemoved` | `register_spxi` |
| `TmoxLmt` | `instrumentId`, `symbol`, `tmoc`, `tmov`, `isRemoved` | `register_tmox` |
| `BrpxLmt` | `instrumentId`, `symbol`, `brpc`, `brpv`, `isRemoved` | `register_brpx` |
| `StdLmt` | `instrumentId`, `instrumentSymbol`, `stdBroker`, `isRemoved` | `register_std` |
| `MktaLmt` | `authorized`, `groupId`, `tmoc`, `tmov`, `brpc`, `brpv`, `spci`, `spvi` | `register_mkta` |
| `Lmt` | todos opcionais: `sfd`, `sdp`, `rmkt`, `rmktn`, `irmkt`, `spvd`, `sfdCap`, `sdpCap`, `rmktCap`, `rmktnCap`, `spvdCap`, `sfdCarrying`, `sdpCarrying`, `rmktCarrying`, `rmktnCarrying`, `spvdCarrying`, `sfdProfile`, `sdpProfile`, `rmktProfile`, `rmktnProfile`, `irmktProfile`, `spvdProfile`, `sfdCapAggregated`, `sdpCapAggregated`, `rmktCapAggregated`, `rmktnCapAggregated`, `spvdCapAggregated`, `rma`, `rmaBrk`, `rmaCap`, `rmaProfile`, `rmaBrkProfile`, `rmaCapAggregated` | `register_lmt`, `register_lmt_v2` |

No `Lmt` só vai o que for informado. O exemplo do guia mostra todos os campos com `0` e **não diz o
que significa `0` nem um campo ausente**: confira na certificação antes de confiar em qualquer um
dos dois.

## Corpos livres

Onde o guia não descreve os campos por completo, o corpo é um dicionário, enviado como está:

| Função | Campos do exemplo do guia |
|--------|---------------------------|
| `risk_profile.create` | `id`, `name`, `pnp` (`code`, `name`, `category`, `segment`), `participant` (idem), `entityType`, `type` |
| `risk_profile.register` | **dois corpos diferentes:** o mesmo de `create` (p. 36) ou `isProtected`, `isBlocked`, `isBlockedTrading`, `profileFull`, `rmktEvaluation`, `rmktnEvaluation` (p. 39) |
| `risk_profile.register_enty` | o guia não mostra corpo |
| `monitoring.register_alert_cfgtn` | `alertEnabledIndicator`, `alertType`, `entityType`, `limitPercentageValue`, `participantCode` |
| `monitoring.fetch_position_history` | `broker` (`category`, `code`, `name`, `segment`), `metricCodes`, `entityCode`, `entityType`, `pcoBroker` (como `broker`), `periodEnd`, `periodStart` |
| `monitoring.fetch_system_events` | do cliente `stpstone`: `participantCode`, `categoryType`, `entityType`, `startDate`, `endDate`, `startTime`, `endTime` |
| `reference.fetch_find_instruments` | o guia mostra só `symbol`; o cliente `stpstone` envia `authorizedMarketGroupId` e `isLimitSetted` |

## Respostas

Uma consulta devolve o JSON como a B3 o envia, com decimais em `Decimal`. O guia não descreve as
respostas: o pacote confere se o topo é uma lista ou um objeto, como esperado em cada função, e
levanta `RequestError` quando não é. Onde não há como saber, aceita os dois. `filters` vira a query
string (seção 3.1, p. 7). O pacote não repete o texto de erro da B3 no login e na renovação; nas
outras chamadas, os tokens são mascarados.

## Onde o guia se contradiz

| Assunto | O guia diz | O pacote faz | Página |
|---------|-----------|--------------|--------|
| Alertas a partir de um sequencial | tabela `alert/listalerts`, exemplo `alert/alertlist` | exemplo | 12 |
| Detalhe de um alerta | tabela `detail/{alertseq}`, exemplo `detail?alertSeq=` | exemplo | 12, 13 |
| Detalhe completo | tabela `fulldetail/{alertseq}`, exemplo `fullDetail?alertSeq=` | exemplo | 12, 13 |
| Parâmetro de `alertCfgtn` | tabela `pcpCd`, exemplos e glossário `pcptCd` | `pcptCd` | 21 |
| Excluir configuração de alerta | o texto cita excluir, nenhum endereço é listado | não implementa | 21 |
| Excluir um perfil de risco | tabela `/riskProfile/{prflId}`, exemplo sem `riskProfile` | tabela | 35, 36 |
| Corpo de `/riskProfile/{id}` | dois corpos diferentes | corpo livre | 36, 39 |
| `DELETE` de `lmt/spxi` de um comitente | há um exemplo, nenhuma linha na tabela | não implementa | 16 |
| `lmt/std/carrying` | só um exemplo | implementa | 16 |
| Paginação de `riskProfile/enty` | a seção 3.4 diz que a API não pagina; a tabela diz que o retorno é paginado para documentos, sem dizer como | devolve o que vier: **pode ser só uma página** | 7, 35 |
| Posição corrente | tabela `/vi/position/cur`, exemplo `/v1.0/position/cur` | `/v1.0` | 40, 41 |
| Tipos de perfil | `/vi/profileType` | `/v1.0/profileType` | 44 |
| Caminho das contas | exemplo `/v1.0/accounts`, tabela `/v1.0/account` | tabela | 11, 22 |
| Limites bolsa nos corpos | cita `findInstruments`, `lmt/spxi` e `lmt/tmox`; os exemplos usam `.../instruments` | os exemplos; `findInstruments` à parte | 41 a 43 |
| Métrica de limite bolsa de STD | glossário `stdCap`, corpos `sdpCap` | `sdpCap` | 5, 19 |
| Descrição do `POST` de `tmox` do operador | chama de SPXI | trata como TMOX | 29 |

## No que este cliente se apoia

O autor não tem hoje um usuário de serviço da B3. Cada chamada foi conferida com o guia v5 e com o
cliente antigo (`stpstone`), que ele escreveu e usou quando tinha acesso. Uma linha com os dois é a mais
confiável; nenhuma foi executada por este pacote.

| Assunto | Guia v5 | `stpstone` | O pacote faz |
|---------|---------|------------|--------------|
| Endereço de produção | não diz | sim | o do `stpstone` |
| Cabeçalho `Basic` e token | sim | iguais | os dois passos do guia |
| Envio do login | campos no corpo | mesmos campos, na URL | no corpo, para a senha não ir na URL |
| Certificado da B3 | não diz | conferido nas consultas, não no login | sempre conferido |
| Id da conta e do comitente | "Id da conta", "Id do documento" | id interno, obtido na consulta | `account_id` e `document_id` internos |
| `spxi` de conta e de comitente | sim | iguais | os do guia |
| Remover um limite por instrumento | `POST` com `isRemoved` | igual | o do guia |
| Perfis de risco: lista, entidades, `lmt`, `mkta`, `spxi`, `tmox` | sim | iguais | os do guia |
| Limites bolsa e mercados autorizados | sim | iguais | os do guia |
| Códigos de operador | sim | igual | o do guia |
| Modo protegido ou bloqueado | envia os dois campos | envia um só, com `id` | os dois, como o guia |
| Perfil de um comitente | não lista | sim | `document.fetch` e `document.set_profile` |
| `symbol` e `systemEvent` | não lista | sim | os do `stpstone` |
| Demais chamadas | sim | não tem | só o guia |

## O que ficou de fora

- `DELETE /v2.0/account/{id}/lmt` com `metric`, do `stpstone`: o guia não lista. Se a B3 ignorasse o
  parâmetro, a chamada apagaria todos os limites da conta.
- O histórico de posições na `v2.0`, do `stpstone`: o guia traz a `v1.0`, com outro corpo.

- A atualização dos parâmetros de geração de alertas (seção 5.1, p. 12): o guia lista um `POST` sem
  endereço nem exemplo.
- O `DELETE` de `lmt/spxi` de um comitente, citado só num exemplo (p. 16).
- Compressão GZIP além da que o `requests` já negocia.
- `document.fetch_download`: o guia não diz o formato; uma resposta que não seja JSON levanta
  `RequestError`.

## Referências

1. B3. *Guia API LINE 5.0*, versão 5, julho de 2026. [PDF](https://b3.com.br/data/files/B0/92/49/87/0A420A105BF9020AAC094EA8/GUIA%20API%20LINE%20v5.pdf)
2. B3. *LiNe - Manual Conceitual*, 24/07/2026. [PDF](https://b3.com.br/data/files/28/14/BC/A8/D049F91094DCD8F9AC094EA8/LiNe%20-%20Manual%20Conceitual_3.12.pdf)
