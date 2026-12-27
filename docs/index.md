# **integrations-b3** <img src="assets/logo.png" align="right" width="200" style="border-radius: 15px;" alt="integrations-b3">

Clientes Python para os sistemas da B3: LINE 5.0, simulador de margem CORE e iMercado (Risco de Capital do Fundo e IMBARQ014).

O pacote conversa com os sistemas em nome de quem chama: lê o estado do participante, executa
comandos ou calcula sobre as posições enviadas. Os arquivos que a B3 publica para todos ficam no
[opendata-b3](https://guilhermegor.github.io/opendata-b3/).

---

## Conteúdo

| Seção | Descrição |
|-------|-----------|
| [Uso](usage.md) | Instalação e primeiro cálculo |
| [Exemplos](examples.md) | Receitas por tarefa |
| [Referência da API](api/index.md) | Funções e tipos de cada módulo |

## Módulos

| Módulo | Sistema | Login | Estado |
|--------|---------|-------|--------|
| [`margin_simulator`](api/margin_simulator.md) | Simulador de margem CORE | não | disponível |
| [`rcf_simulator`](api/rcf_simulator.md) | Simulador de Risco de Capital de Fundo (RCF), cobrado por simulação | sim | escrito pelo manual, nunca conferido com a B3 |
| [`imercado`](api/imercado.md) | iMercado: Risco de Capital do Fundo e IMBARQ014 | só no download | disponível |
| [`line_b3`](api/line_b3/index.md) | LINE 5.0, controle de risco pré-negociação | sim | disponível, não verificado na certificação |
