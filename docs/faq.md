# **FAQ**

Respostas para perguntas comuns sobre o uso e o desenvolvimento desta biblioteca. Acrescente
entradas específicas do projeto conforme elas surgirem nas issues.

> **Veja também:** [Uso](usage.md) · [Exemplos](examples.md) · [Contribuindo](contributing.md).

---

## Como instalo?

```bash
pip install integrations-b3
```

## O simulador de margem precisa de login?

Não. Ele é público, e o pacote o chama sem credencial nem cookie.

## Por que o valor difere da chamada de margem do dia?

O simulador calcula com os preços e cenários da última sessão e só com as posições enviadas. A
chamada oficial considera a carteira inteira na câmara e as garantias depositadas.

## Como adiciono ou atualizo uma dependência?

Use o Poetry para que o arquivo de lock continue sendo a fonte da verdade:

```bash
poetry add <package>          # dependência de runtime
poetry add --group dev <package>   # ferramenta somente de desenvolvimento
```

Todo pacote que o código importa deve ser uma dependência **direta** — nunca conte com ele
chegando de forma transitiva por outro pacote.

## Quais versões do Python são suportadas?

Veja a restrição `python = "..."` no `pyproject.toml`; o CI roda a matriz de testes contra cada uma.

## Como a versão é definida?

A versão é a **tag do git** (via poetry-dynamic-versioning); o `pyproject.toml` guarda um
valor provisório `0.0.0`. Faça o lançamento pelo workflow de release — veja
[Contribuindo](contributing.md).
