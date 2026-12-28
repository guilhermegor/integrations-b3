# **Uso**

Como instalar o pacote e fazer o primeiro cálculo.

> **Veja também:** [Referência da API](api/index.md)

---

## Instalação

```bash
pip install integrations-b3
```

Ou com Poetry:

```bash
poetry add integrations-b3
```

Requer Python 3.11 ou mais novo.

---

## Uso básico

O simulador de margem é público, então funciona sem credencial:

```python
from integrations_b3.margin_simulator import RiskPosition, calculate_risk

result = calculate_risk([RiskPosition("DI1F29", long_quantity=1)])
print(result.risk_without_collateral)  # margem exigida, em reais
```

## Arquivos do iMercado

Leitura de arquivos já salvos em disco; veja a [referência](api/imercado.md).

```python
from pathlib import Path

from integrations_b3.imercado import read_imbarq014, read_rcf

file = read_imbarq014(Path("IMBARQ014.txt"))
for margin in file.required_margins:
    print(margin.requester_investor_code, margin.initial_margin_call)  # o que falta aportar

for row in read_rcf(Path("rcf.csv")):
    print(row.account_cnpj, row.risk_without_principal)  # perda é negativa
```

Para baixar o RCF no portal, com login:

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

O extra a instalar e o segundo fator estão na [referência](api/imercado.md).

## LINE 5.0

Com login; o ambiente é obrigatório. Veja a [referência](api/line_b3/index.md), que diz o que ainda não
foi verificado contra a B3.

```python
from integrations_b3.line_b3 import account, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
    environment="certification",
) as session:
    limits = account.fetch_lmt(session, account_code="123")
```

## Erros

Todo erro do pacote herda de `integrations_b3.errors.IntegrationsB3Error`:

| Erro | Quando |
|------|--------|
| `RequestError` | a B3 recusou a chamada, não respondeu ou respondeu em outro formato; [quando há `status`](api/errors.md) |
| `AuthenticationError` | credencial recusada ou sessão expirada; é um `RequestError` |
| `SimulationError` | o simulador respondeu sem calcular; a mensagem é a da B3 |
| `LayoutError` | um arquivo não segue o layout; a mensagem traz a linha |
| `PortalError` | uma etapa do portal não se completou; o nome está em `step` |

Nenhuma chamada é repetida sozinha, e o certificado TLS é sempre verificado.

---

## Executando os testes

```bash
poe unit_tests         # somente testes unitários
poe integration_tests  # somente testes de integração
poe test_cov           # testes unitários + relatório de cobertura + badge
```

---

## Lint e formatação

```bash
poe lint          # ruff check + ruff format + codespell + pydocstyle
```

---

## Publicação no PyPI

Dois workflows do GitHub Actions cuidam dos lançamentos (presentes quando o repositório tem um remoto no GitHub):

- **`release-test-pypi.yaml`** — publica primeiro no [Test PyPI](https://test.pypi.org).
- **`release-pypi.yaml`** — publica no [PyPI](https://pypi.org) e cria uma release no GitHub.

Dispare qualquer um pela aba **Actions** (`workflow_dispatch`) informando a versão a lançar.
Ambos exigem que a nova versão seja maior que a última já publicada, constroem o pacote com
Poetry e publicam por OIDC (trusted publishing), então nenhum segredo de token é necessário.

Configure uma única vez, em cada índice (pypi.org e test.pypi.org), um pending publisher:

- PyPI: workflow `release-pypi.yaml`, environment `release-pypi`.
- Test PyPI: workflow `release-test-pypi.yaml`, environment `release-test-pypi`.

Depois que a primeira execução de `release-pypi.yaml` criar a branch `gh-pages`, rode
`poe enable_pages` uma vez para publicar a documentação.
