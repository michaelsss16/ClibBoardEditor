# Tarefas: Padronizar `__init__.py`

**Entrada**: documentos de design em `/specs/001-padroes-init/`

**Pré-requisitos**: `plan.md` e `spec.md` obrigatórios

**Testes**: a especificação exige cobertura automatizada mínima na História de Usuário 3

**Organização**: as tarefas estão agrupadas por história de usuário para permitir implementação e validação independentes

## Formato: `[ID] [P?] [História] Descrição`

- **[P]**: pode ser executada em paralelo (arquivos diferentes e sem dependência)
- **[História]**: identifica a história correspondente
- Todas as descrições incluem caminhos de arquivo explícitos

---

## Fase 1: Preparação

**Objetivo**: confirmar o estado inicial e os padrões de validação antes das renomeações

- [x] T001 Registrar o estado atual da árvore Git e a branch `001-padroes-init` em `git status`
- [x] T002 Inventariar os símbolos internos e os métodos exigidos por NVDA/wxPython em `addon/globalPlugins/ClipBoardEditor/__init__.py`
- [x] T003 Executar a linha de base dos testes existentes com `uv run python -m unittest discover -s tests -v`

---

## Fase 2: Fundamentos

**Objetivo**: estabelecer o conjunto completo de nomes internos e referências que serão alterados

**CRÍTICO**: nenhuma história de usuário deve começar até esta fase ser concluída

- [x] T004 Definir o mapeamento nominal em português para funções, parâmetros, atributos e variáveis internas de `addon/globalPlugins/ClipBoardEditor/__init__.py`, preservando `GlobalPlugin`, `__init__`, `terminate`, `script_*`, `event_*` e métodos exigidos por wxPython
- [x] T005 Identificar os fluxos não triviais que precisam de documentação em português em `addon/globalPlugins/ClipBoardEditor/__init__.py`
- [x] T006 Confirmar que o fluxo não cria armazenamento persistente e mantém o histórico em memória limitado a dez itens conforme `specs/001-padroes-init/spec.md`

**Checkpoint**: referências, exceções de compatibilidade e pontos documentáveis estão definidos

---

## Fase 3: História de Usuário 1 - Código interno em português claro (Prioridade: P1) 🎯 MVP

**Objetivo**: padronizar a nomenclatura interna sem alterar APIs exigidas pelos frameworks

**Teste independente**: revisar o módulo e confirmar que todos os nomes internos criados pelo projeto estão em português claro, os nomes de framework permanecem intactos e o comportamento continua aprovado

### Implementação da História de Usuário 1

- [x] T007 [US1] Renomear funções internas não obrigatórias para português em `addon/globalPlugins/ClipBoardEditor/__init__.py`, incluindo `detectFormat`, `formatSQL`, `formatXML` e `save_literal`
- [x] T008 [US1] Renomear a classe auxiliar e os atributos internos da interface de português em `addon/globalPlugins/ClipBoardEditor/__init__.py`
- [x] T009 [US1] Renomear métodos, parâmetros e variáveis internos do diálogo para português em `addon/globalPlugins/ClipBoardEditor/__init__.py`, atualizando todas as ligações e chamadas internas
- [x] T010 [US1] Renomear métodos, parâmetros e variáveis internos do plugin global para português em `addon/globalPlugins/ClipBoardEditor/__init__.py`, preservando `__init__`, `terminate` e `script_clipboardEditor`
- [x] T011 [US1] Revisar o módulo completo e confirmar que nenhuma abreviação obscura ou nome interno inglês permaneceu em `addon/globalPlugins/ClipBoardEditor/__init__.py`

**Checkpoint**: a História de Usuário 1 está completa e o módulo pode ser revisado independentemente por nomenclatura

---

## Fase 4: História de Usuário 2 - Comentários úteis e consistentes (Prioridade: P2)

**Objetivo**: explicar somente os fluxos não triviais e remover comentários óbvios ou manter o mínimo necessário

**Teste independente**: revisar fluxos complexos de formatação, histórico, monitoramento e substituição de edição e confirmar explicações breves em português sem comentários redundantes em métodos simples

### Implementação da História de Usuário 2

- [x] T012 [P] [US2] Adicionar comentários ou docstrings em português aos fluxos de detecção e formatação em `addon/globalPlugins/ClipBoardEditor/__init__.py`
- [x] T013 [P] [US2] Adicionar comentários ou docstrings em português ao histórico, monitoramento e encerramento em `addon/globalPlugins/ClipBoardEditor/__init__.py`
- [x] T014 [P] [US2] Adicionar comentários ou docstrings em português à substituição segura de edição e ao controle de teclado em `addon/globalPlugins/ClipBoardEditor/__init__.py`
- [x] T015 [US2] Remover ou evitar comentários óbvios que apenas repetem o código em `addon/globalPlugins/ClipBoardEditor/__init__.py`

**Checkpoint**: a História de Usuário 2 está completa e cada fluxo não trivial identificado possui contexto em português

---

## Fase 5: História de Usuário 3 - Conformidade verificável (Prioridade: P3)

**Objetivo**: comprovar que renomeações e comentários não alteraram o comportamento nem reduziram a conformidade

**Teste independente**: executar testes relevantes, análise estática, hooks e build; revisar o changelog e confirmar que não houve alteração de gestos, textos, privacidade ou comportamento visível

### Testes da História de Usuário 3

- [x] T016 [P] [US3] Adicionar testes unitários mínimos para detecção e formatação em `tests/unit/` usando substituições ou isolamento que evitem dependências reais de NVDA/wxPython
- [x] T017 [P] [US3] Adicionar testes unitários mínimos para preservar limites de tamanho, conteúdo inválido e comportamento sem substituição de dados em `tests/unit/`

### Implementação da História de Usuário 3

- [x] T018 [US3] Atualizar `changelog.md` com a entrada da padronização concluída
- [x] T019 [US3] Executar `uv run python -m unittest discover -s tests -v`
- [x] T020 [US3] Executar `uv run ruff format --check .`, `uv run ruff check .` e `uv run pyright`
- [x] T021 [US3] Executar `uv run prek run --all-files`
- [x] T022 [US3] Executar `uv run scons` e verificar a geração do pacote `.nvda-addon`

**Checkpoint**: todos os testes relevantes, verificações estáticas, hooks e build passaram

---

## Fase 6: Polimento e preocupações transversais

**Objetivo**: concluir revisão final sem alterar o escopo funcional

- [x] T023 [P] Revisar o diff final para confirmar ausência de mudanças em gestos, strings visíveis, privacidade e comportamento funcional em `addon/globalPlugins/ClipBoardEditor/__init__.py` e `changelog.md`
- [x] T024 [P] Confirmar em `specs/001-padroes-init/spec.md` que os critérios SC-001 a SC-005 têm evidência verificável
- [x] T025 Atualizar o estado da tarefa e o relatório de conclusão em `specs/001-padroes-init/tasks.md`

---

## Dependências e ordem de execução

### Dependências entre fases

- **Preparação (Fase 1)**: não depende de tarefas anteriores
- **Fundamentos (Fase 2)**: depende da conclusão da Preparação e bloqueia todas as histórias
- **Histórias (Fases 3+)**: dependem dos Fundamentos
- **Polimento (Fase 6)**: depende das três histórias concluídas

### Dependências das histórias

- **História de Usuário 1 (P1)**: pode começar após a Fase 2 e não depende das demais histórias
- **História de Usuário 2 (P2)**: pode começar após a Fase 2 e usa o conjunto nominal definido pela História de Usuário 1
- **História de Usuário 3 (P3)**: pode começar após as alterações das Histórias 1 e 2

### Dentro de cada história

- A nomenclatura deve ser atualizada antes da revisão final da História 1
- Os comentários devem ser adicionados após o conjunto nominal estável da História 2
- Testes e documentação devem ser concluídos antes das verificações finais da História 3

---

## Oportunidades de paralelismo

- T005 pode ser preparada em paralelo com a revisão de nomenclatura T004
- T012, T013 e T014 podem ser feitas em paralelo porque modificam grupos independentes de comentários no mesmo arquivo, mas devem ser consolidadas sequencialmente para evitar conflitos
- T016 e T017 podem ser desenvolvidos em paralelo em arquivos diferentes de `tests/unit/`
- T023 e T024 podem ser executados em paralelo

## Estratégia de implementação

### MVP recomendado

1. Concluir a Fase 1 e a Fase 2
2. Concluir a História de Usuário 1
3. Executar revisão de nomenclatura e testes básicos
4. Incluir apenas depois as Histórias 2 e 3

### Entrega incremental

1. Preparação e fundamentos
2. História 1: nomes internos padronizados
3. História 2: documentação dos fluxos complexos
4. História 3: testes, changelog e validações completas

---

## Notas

- Tarefas marcadas com `[P]` são paralelizáveis somente se não tiverem conflito no mesmo arquivo
- O rótulo de história identifica rastreabilidade até `spec.md`
- Cada tarefa usa o formato obrigatório de checkbox, ID, marcador opcional e descrição
