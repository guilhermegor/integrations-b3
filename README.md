<!-- readme-archetype: library -->
# integrations-b3

<p align="center"><img src="https://raw.githubusercontent.com/guilhermegor/integrations-b3/main/assets/logo_lorem_ipsum.png" width="200" alt="integrations-b3 logo"></p>

[![Project Status: Active](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)
![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)
[![PyPI](https://img.shields.io/pypi/v/integrations-b3.svg)](https://pypi.org/project/integrations-b3/)
[![Downloads](https://img.shields.io/pepy/dt/integrations-b3)](https://pepy.tech/projects/integrations-b3)
[![Docs](https://img.shields.io/badge/docs-latest-blue.svg)](https://guilhermegor.github.io/integrations-b3/)
[![Linting](https://img.shields.io/badge/linting-ruff_%7C_codespell-blue)](https://github.com/astral-sh/ruff)
[![Mypy](https://img.shields.io/badge/type--checked-mypy-blue)](https://mypy-lang.org)
![Test Coverage](https://raw.githubusercontent.com/guilhermegor/integrations-b3/badges/coverage.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Open Issues](https://img.shields.io/github/issues/guilhermegor/integrations-b3)
![Contributions Welcome](https://img.shields.io/badge/contributions-welcome-darkgreen.svg)

<!-- slug: overview -->
## Visão geral

Clientes Python para os sistemas da B3: LINE 5.0, simulador de margem CORE e iMercado (Risco de Capital do Fundo e IMBARQ014)

<!-- slug: features -->
## Funcionalidades

- **Simulador de margem CORE:** margem de uma carteira hipotética, sem login.
- **iMercado:** download do Risco de Capital do Fundo no portal e leitura dele e do IMBARQ014.
- **Simulador de RCF:** simulação do Risco de Capital de Fundo pela API da B3, cobrada por simulação;
  escrito pelo manual e nunca conferido com a B3.
- **LINE 5.0:** consulta e ajuste de limites de risco pré-negociação, com login; ainda não verificado
  no ambiente de certificação da B3.
- Valores em `Decimal`; nenhuma chamada recusada vira dado vazio.
- Respostas em tipos imutáveis nos simuladores e no iMercado; o LINE devolve o JSON como a B3 o envia.

<!-- slug: documentation -->
## Documentação

O site de documentação fica em https://guilhermegor.github.io/integrations-b3/. Para servi-lo localmente, rode `poetry run poe docs_serve`.

<!-- slug: getting-started -->
## Primeiros passos

O Python 3.11+ é o único pré-requisito; o `bin/venv.sh` instala o [Poetry](https://python-poetry.org/) quando ele estiver ausente.

<!-- slug: install -->
### Instalação

#### Como dependência

```bash
pip install integrations-b3
poetry add integrations-b3
```

#### Para desenvolver

```bash
git clone https://github.com/guilhermegor/integrations-b3.git
cd integrations-b3
bash bin/venv.sh
poetry run poe init
```

O `poe` vive dentro do virtualenv, então o `bin/venv.sh` o cria primeiro; em seguida o
`poetry run poe init` o executa sem ativar nada. Se o `poetry` não estiver no `PATH` (por exemplo
logo depois de o `bin/venv.sh` instalá-lo com `--user`), use `bash bin/poe_exec.sh init`, que
encontra o `poe` do venv sozinho. Atrás de um proxy com inspeção TLS e com `bin/corporate_ca.pem`
no lugar, rode o `init` por `bash bin/poe_exec.sh init`, para que o bundle de CAs seja usado nos downloads.

<!-- slug: usage -->
### Uso

```python
from integrations_b3.margin_simulator import RiskPosition, calculate_risk

result = calculate_risk([RiskPosition("DI1F29", long_quantity=1)])
print(result.risk_without_collateral)  # margem exigida, em reais
```

Leitura de arquivos do iMercado já salvos em disco:

```python
from pathlib import Path

from integrations_b3.imercado import read_imbarq014, read_rcf

file = read_imbarq014(Path("IMBARQ014.txt"))
for margin in file.required_margins:
    print(margin.requester_investor_code, margin.initial_margin_call)  # o que falta aportar

for row in read_rcf(Path("rcf.csv")):
    print(row.account_cnpj, row.risk_without_principal)  # perda é negativa
```

Download no portal, com o extra `integrations-b3[imercado]` e o Chrome; se o portal pedir o segundo fator, uma pessoa o digita:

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

Limites no LINE 5.0, com o ambiente escolhido por quem chama (o que falta verificar está na
[referência](https://guilhermegor.github.io/integrations-b3/latest/api/line_b3/)):

```python
from integrations_b3.line_b3 import account, open_session

with open_session(
    user,
    password=password,
    participant_code=participant_code,
    category_code=category_code,
    environment="certification",
) as session:
    limits = account.fetch_lmt(session, account_id="123")
```

<!-- slug: project-structure -->
## Estrutura do projeto

```text
integrations-b3/
├── .github/        workflows, CODEOWNERS e template de PR
├── .specs/         specs de funcionalidades e trackers de backlog
├── bin/            scripts de gate e utilitários
├── docs/           documentação publicada
├── src/            código do pacote
├── tests/
│   ├── unit/
│   └── integration/
├── pyproject.toml
└── poe_tasks.toml  pontos de entrada do task runner
```

<!-- slug: development -->
## Desenvolvimento

Depois do bootstrap descrito em Instalação, qualquer tarefa pode ser executada com
`poetry run poe <task>`; e `poetry run poe` sem tarefa lista todas elas.

```bash
poetry run poe unit_tests
poetry run poe integration_tests
```

Quando o deploy da documentação do primeiro release tiver criado a branch `gh-pages`, rode
`poetry run poe enable_pages` uma vez: até que essa branch exista, o `init` deixa o Pages intocado.

### `poetry run poe` ou `bash bin/poe_exec.sh`?

Os dois rodam a mesma tarefa do mesmo `poe` do venv. Use `poetry run poe`, o comando que a
comunidade conhece; o `bin/poe_exec.sh` cobre os casos em que ele não basta:

| Situação | `poetry run poe` | `bash bin/poe_exec.sh` |
|---|---|---|
| Máquina comum, `poetry` no `PATH` | funciona | funciona |
| `poetry` fora do `PATH` (ex.: recém-instalado com `--user` pelo `bin/venv.sh`) | falha: `poetry: command not found` | funciona: acha `.venv/bin/poe` (ou `.venv/Scripts/poe.exe` no Windows) sem o `poetry` |
| Rede corporativa com inspeção TLS (`bin/corporate_ca.pem` presente) | tarefas que baixam algo podem falhar com erro de certificado | funciona: monta o bundle de CAs e exporta `REQUESTS_CA_BUNDLE`, `SSL_CERT_FILE`, `CURL_CA_BUNDLE` e `PIP_CERT` antes de rodar a tarefa |
| `poe` não instalado | erro genérico do Poetry | lista as formas de instalar (`bin/venv.sh`, `pipx`, plugin do Poetry) |

<!-- slug: public-api -->
## API pública

Importe do módulo de cada sistema: `integrations_b3.margin_simulator`,
`integrations_b3.rcf_simulator`, `integrations_b3.imercado`, `integrations_b3.line_b3` e
`integrations_b3.errors`.
Veja a [referência da API](https://guilhermegor.github.io/integrations-b3/latest/api/).

A partir da 1.0.0 a API pública segue o [semver](https://semver.org/lang/pt-BR/): remover ou mudar de
forma incompatível um nome público exige uma versão MAJOR. As partes provisórias, listadas abaixo,
**não** fazem parte dessa API pública.

- **Público:** os nomes no `__all__` da raiz e dos pacotes que as páginas da referência mandam
  importar, menos os provisórios, e os erros de `integrations_b3.errors`.
- **Fora da garantia:** `_internal/`, nomes que começam com `_` (menos `__version__`, que é
  público), o caminho dos módulos internos de cada pacote (como `line_b3.account.lmt`), os campos
  das sessões e o conteúdo das respostas do LINE, que são devolvidas como a B3 as envia.
- **Provisório:** o simulador de RCF e o LINE 5.0, nunca conferidos com a B3 por este pacote. Uma
  correção neles pode mudar nomes ou comportamento em uma versão MINOR, com aviso nas notas.

<!-- slug: publishing -->
## Publicação

Os lançamentos saem dos workflows de release em `.github/workflows/`; a tag do git é a versão.

O caminho da 0.x até a 1.0.0, e o gate de lançamento que o protege, está em
[docs/releasing-1-0-0.md](docs/releasing-1-0-0.md).

<!-- slug: contributing -->
## Contribuindo

Veja o [CONTRIBUTING.md](CONTRIBUTING.md) para as regras de branch, commit e revisão.

<!-- slug: license -->
## Licença

Este projeto é licenciado sob MIT; veja [LICENSE](LICENSE).

<!-- slug: authors -->
## Autores

- guilhermegor — [GitHub](https://github.com/guilhermegor) | [LinkedIn](https://www.linkedin.com/in/guilhermegor)

<!-- slug: useful-links -->
## Links úteis

- [Repositório no GitHub](https://github.com/guilhermegor/integrations-b3)
- [Issue Tracker](https://github.com/guilhermegor/integrations-b3/issues)
- [Documentação](https://guilhermegor.github.io/integrations-b3/)

---

<sub>Gerado a partir do template lib-minimal via [BlueprintX](https://github.com/guilhermegor/blueprintx). Pacote comunitário, sem vínculo com a B3. Foto do logo: [Jakub Zerdzicki, no Pexels](https://www.pexels.com/pt-br/foto/analise-do-mercado-de-acoes-com-base-em-telas-de-tablets-e-laptops-35501997/).</sub>
<!-- disclaimers and credits go inside the sub tag above, never in the body: e.g. "Unofficial, community library. Not affiliated with or endorsed by ORG_NAME." and "Logo photo by AUTHOR on Pexels." -->
