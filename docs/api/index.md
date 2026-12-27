# **Referência da API**

A interface pública, agrupada pela divisão de nível superior do próprio código.

> **Veja também:** [Uso](../usage.md)

## Páginas

| Grupo | Conteúdo |
|-------|----------|
| [Simulador de margem](margin_simulator.md) | Margem de uma carteira hipotética, sem login |
| [Simulador de RCF](rcf_simulator.md) | Simulação do Risco de Capital de Fundo, com contrato e cobrança por simulação |
| [iMercado](imercado.md) | Download do Risco de Capital do Fundo no portal e leitura dele e do IMBARQ014 |
| [LINE 5.0](line_b3/index.md) | Limites e perfis de risco pré-negociação, com login |
| [Erros](errors.md) | Os erros que todo módulo levanta |
| [Índice de nomes](reference.md) | Todo nome público e a página dele |

## Fazendo esta seção crescer

Esta seção é um **diretório, e não uma página única**, de propósito. Uma referência de API cresce
a cada unidade entregue, então um único `api.md` vira a maior página do repositório; dividi-lo
depois é trivial, mas **quebra todo link profundo já publicado** — e para sempre, quando a
documentação versionada estiver no ar, porque `/<version>/api/#anchor` existe eternamente. O
custo de começar como diretório é um arquivo a mais e um nível a mais no nav, pago uma só vez.

Ao adicionar páginas:

- **Agrupe pela divisão de nível superior do próprio código — nunca invente uma taxonomia
  paralela** (por exemplo, uma página por módulo público, espelhando a divisão do pacote). Assim,
  quem conhece o pacote consegue adivinhar a URL, e a documentação não se afasta de uma estrutura
  que ela espelha.
- **A profundidade segue a quantidade, não o gosto.** O eixo real define as seções; só o volume
  decide se uma seção precisa de um segundo nível.
- O texto compartilhado por um grupo fica uma única vez na página desse grupo, sem ser repetido
  em cada item.
- **Registre toda página nova em `nav:` no `mkdocs.yml` no mesmo commit.** O MkDocs publica uma
  página não registrada mesmo assim — ela só some da navegação, que é como uma página desaparece
  em silêncio (e o que o gate `check_docs_sections.py` existe para pegar).
