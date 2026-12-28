# Guia de Contribuição

Obrigado por considerar contribuir com o nosso projeto! Reserve um momento para ler estas diretrizes e garantir uma colaboração tranquila.

## Convenções de Desenvolvimento

### Padrões de Nomes de Variáveis

Variáveis e nomes privados levam um prefixo de tipo (`str_`, `int_`, `decimal_`, `dt_`, `path_`,
`list_`, `dict_`...); a tabela completa está em [`.claude/CLAUDE.md`](.claude/CLAUDE.md). Nomes
públicos não levam prefixo (`symbol`, `timeout`).

## Estratégia de Branches

**A `main` é protegida: commits e pushes diretos são bloqueados** (`no-commit-to-branch` localmente,
proteção de branch no servidor do GitHub). Toda mudança entra por branch, Pull Request e merge
(online).

### Convenção de Nomes de Branch

Toda branch segue o padrão `<propósito>/<número-da-issue>-<tarefa>`
(por exemplo `feat/42-user-authentication`). O workflow `branch-has-issue` rejeita uma
branch sem o número da issue, exceto `release/`, `dependabot/` e `renovate/`.

**Propósitos disponíveis:**

| Propósito       | Formato                     | Quando usar |
|-----------------|-----------------------------|-------------|
| Feature         | `feature/<N>-<nome>` ou `feat/<N>-<nome>` | Funcionalidade nova |
| Bugfix          | `bugfix/<N>-<descrição>` ou `fix/<N>-<descrição>` | Correção de defeito |
| Hotfix          | `hotfix/<N>-<descrição>` | Correções críticas em produção |
| Release         | `release/<versão>` | Preparação de versão |
| Documentation   | `docs/<N>-<descrição>` | Atualização de documentação |
| Refactor        | `refactor/<N>-<descrição>` | Melhorias de código |
| Chore           | `chore/<N>-<descrição>` | Manutenção do projeto |

**Exemplos:**
- `feat/42-user-authentication`
- `fix/57-login-validation-issue`
- `docs/63-update-api-reference`

## Padrões de Mensagem de Commit

Todo commit segue a especificação [Conventional Commits](https://www.conventionalcommits.org/): `<tipo>(<escopo>): <descrição>`.
As mensagens de commit são escritas em inglês, porque fazem parte do registro técnico.

**Tipos disponíveis:**

| Tipo       | Finalidade |
|------------|------------|
| `build`    | Mudanças no build ou nas dependências |
| `ci`       | Mudanças na configuração de CI |
| `docs`     | Atualizações de documentação |
| `feat`     | Funcionalidades novas |
| `fix`      | Correções de defeitos |
| `perf`     | Melhorias de desempenho |
| `refactor` | Reestruturação de código |
| `style`    | Mudanças de formatação |
| `test`     | Inclusão ou alteração de testes |
| `chore`    | Tarefas de manutenção |
| `revert`   | Reversão de mudanças |
| `bump`     | Atualização de versão |

**Exemplos:**
- `feat(auth): implement OAuth2 integration`
- `fix(calculations): correct rounding errors in tax computation`
- `docs(readme): add installation instructions`

**Verificação antes do commit:** `poe check_commit_msg <arquivo>` roda em segundos as mesmas
verificações de gitlint e commitizen que o hook `commit-msg` impõe, e pega um título longo demais
ou um tipo errado antes que o problema apareça depois de todo o gate de pre-commit (lint, testes,
cobertura) já ter rodado.

## Configuração do Ambiente de Desenvolvimento

1. **Gerenciamento de dependências**:
   - Use o Poetry (versão definida em `requirements.txt`)
   - Evite adicionar bibliotecas redundantes: confira o `pyproject.toml` antes
   - Rode `poetry install` para preparar o ambiente de desenvolvimento

2. **Hooks de pre-commit**:
   - Instale com `poe precommit`
   - Isso habilita, automaticamente:
     - Lint de código
     - Formatação
     - Varredura de vulnerabilidades de segurança
     - Detecção de arquivos grandes
     - Detecção de chaves secretas

3. **Framework de testes**:
   - Mantenha a estrutura padrão de arquivos:
     - Implementação: `src/integrations_b3/`
     - Testes: `tests/unit/test_<nome>.py` e `tests/integration/test_<nome>.py`
   - Rode os testes unitários com `poe unit_tests` (um recorte: `poe unit_tests -k <palavra-chave>`)
     e os gates de lint, formatação e ortografia com `poe lint`
   - Siga as regras de `tests/AGENTS.md`
   - Garanta 100% de cobertura de testes nos componentes críticos
   - Rode os testes localmente antes de enviar as mudanças

4. **Desenvolvimento guiado por testes**:
   - Escreva os testes antes da implementação sempre que possível
   - Inclua operações normais, casos de borda, condições de erro, validação de tipos e verificação dos exemplos das docstrings
   - Mantenha fixtures para os cenários complexos

5. **Ordem dos testes e falhas ligadas a uma seed**:
   - O `pytest-randomly` embaralha a ordem dos testes a cada execução e imprime a seed usada,
     com sucesso ou falha: uma dependência escondida entre testes (um teste de `get` que
     depende do estado deixado por um teste de `post`) falha, em vez de passar em silêncio
     para sempre.
   - A seed aparece no cabeçalho da sessão como `Using --randomly-seed=<N>`, em toda
     execução e não apenas na falha. Para reproduzir uma ordem, monte o comando com esse
     número: `pytest -p randomly --randomly-seed=<N>`.
   - **Um teste que falha apenas com uma seed específica é um defeito real, nunca uma
     instabilidade para rodar de novo até passar.** Rodar até ficar verde esconde exatamente
     o defeito que isso existe para pegar: informe a seed e o teste que falhou, em vez de
     tentar de novo.
   - Uma fixture com `scope="module"`/`"class"`/`"session"` compartilha a instância entre os
     testes, que é justamente a forma que uma dependência de ordem assume.
     O `check_fixture_scope.py` (um indicador, não um detector: veja a docstring do módulo)
     exige um comentário `# fixture-scope-ok: <motivo>` escrito antes de aceitar uma.

## Processo de Pull Request

1. **Abra uma issue primeiro**:
   - Confira as issues existentes na página de [Issues do GitHub](../../issues) deste repositório
   - Abra uma issue nova com o template do repositório se não houver uma para o seu trabalho
   - Diga o que você quer mudar e por quê, e liste os arquivos que serão tocados
   - Em trabalhos não triviais, espere a issue ser aceita antes de escrever código

2. **Crie a branch a partir da branch padrão**:
   - Nomeie como `<tipo>/<número-da-issue>-<slug>` (por exemplo `feat/42-user-authentication`);
     veja "Convenção de Nomes de Branch" acima

3. **Abrindo o PR**:
   - Coloque `Closes #<N>` no corpo do PR para que a issue feche quando o PR for mesclado
   - Preencha o template de PR por completo
   - Inclua:
     - Descrição detalhada
     - Mudanças feitas
     - Testes realizados
     - Atualizações de documentação
     - Qualquer dívida técnica criada

4. **Revisão de código**:
   - Espere feedback construtivo
   - Responda a todos os comentários da revisão
   - Atualize a documentação conforme necessário
   - Mantenha os commits organizados de forma lógica

5. **Aprovação do merge**:
   - O ruleset não exige aprovação; exige as threads de revisão resolvidas e as verificações
     obrigatórias verdes
   - Todos os testes devem passar
   - A cobertura de código não deve diminuir
   - A documentação deve estar atualizada

### Guardas de Baseline-Ratchet: o PR do Baseline Entra Primeiro

Uma guarda de baseline-ratchet tolera o que existe hoje e dá a todo arquivo novo um orçamento
zero. O orçamento de comentários (`bin/check_comment_budget.py`, baseline `comment_budget_baseline.txt`)
é a guarda atual. O baseline é um retrato da branch padrão, então todo PR que entra antes do PR
que o cria ou o regenera adiciona arquivos para os quais o retrato não tem linha, e esse PR fica
vermelho a cada atualização de branch, sem culpa própria.

- **O PR que cria ou regenera um baseline entra primeiro.** Segure a fila de merge até ele
  chegar; numa fila serial, caso contrário, ela nunca converge, e um PR de baseline vermelho
  empurrado para o fim da fila continua vermelho.
- **As violações novas de um PR posterior são de quem o escreveu corrigir, nunca de baselinar.**
  Não regenere o baseline para absorvê-las; o ratchet só desce.
- O `--write-baseline` registra o commit medido numa linha `base <sha>` (`unknown` quando o git
  não está disponível) e o imprime. Uma execução que falha imprime `baselined at <sha>, HEAD is
  at <sha>`, de modo que um baseline velho aparece no log do CI em vez de parecer um PR quebrado.

## Boas Práticas

- **Mantenha as branches focadas**: uma funcionalidade ou correção por branch
- **Faça commits pequenos e frequentes**: são mais fáceis de revisar
- **Escreva mensagens de commit descritivas**: explique o porquê, não só o quê
- **Atualize a documentação**: ao adicionar funcionalidades novas
- **Siga os padrões existentes**: mantenha a consistência
- **Comunique-se cedo**: se estiver travado ou precisar de esclarecimento

Agradecemos suas contribuições e esperamos colaborar com você!
