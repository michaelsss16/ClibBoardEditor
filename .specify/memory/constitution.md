<!-- Sync Impact Report
- Mudança de versão: 1.0.0 -> 1.1.0
- Princípios modificados: I. Acessibilidade NVDA em primeiro lugar; II. Privacidade local da área de transferência;
  III. Edição segura e previsível; IV. Verificação automatizada; V. Simplicidade sustentável
- Princípios adicionados: VI. Idioma da documentação e dos artefatos do Spec Kit;
  VII. Idioma e nomenclatura em português no código
- Seções adicionadas: Restrições Técnicas, Fluxo de Desenvolvimento
- Seções removidas: nenhuma
- Pendências: RATIFICATION_DATE permanece como TODO até que a data original seja registrada
-->

# Constituição do ClipBoard Editor

## Princípios Fundamentais

### I. Acessibilidade NVDA em Primeiro Lugar

O complemento DEVE permanecer integralmente operável por teclado e por leitores de tela.
Todas as janelas, diálogos e controles criados com wxPython DEVEM possuir rótulos acessíveis,
ordem de tabulação lógica, foco inicial adequado e navegação completa por teclado, incluindo
fechamento pela tecla Esc. Toda mudança de estado, seleção, salvamento, cancelamento, formatação
e erro DEVE produzir feedback humano compreensível. Os gestos já documentados DEVEM ser
preservados, salvo alteração deliberada especificada e documentada.

### II. Privacidade Local da Área de Transferência

O conteúdo da área de transferência DEVE permanecer local ao processo do usuário no NVDA.
O complemento NÃO PODE enviar, transmitir ou persistir em disco o conteúdo copiado nem o
histórico da área de transferência. O histórico em memória DEVE limitar-se aos dez textos
distintos mais recentes e DEVE ser descartado ao encerrar o NVDA.

### III. Edição Segura e Previsível

A formatação NÃO PODE modificar a área de transferência antes que o usuário escolha salvar.
Entradas JSON, XML ou SQL inválidas DEVEM manter o texto editável intacto e informar o problema
de forma acionável. Cancelar DEVE preservar o estado existente da área de transferência.
Ao tentar abrir uma segunda edição, o complemento DEVE avisar antes de descartar trabalho não salvo.

### IV. Verificação Automatizada

Toda alteração funcional, correção de bug ou melhoria DEVE ser coberta pelo menor teste unitário
ou de ponta a ponta capaz de demonstrar o comportamento alterado. Os testes DEVEM permanecer
executáveis pelos comandos `uv` documentados. Antes de concluir uma tarefa, os testes relevantes,
os hooks do `prek` e o build do pacote `.nvda-addon` DEVEM passar sem avisos ou erros.

### V. Simplicidade Sustentável e Arquitetura Modular

As mudanças DEVEM ser pequenas, claras e compatíveis com os padrões existentes. A lógica NÃO DEVE
ficar concentrada no arquivo principal do global plugin. Janelas e diálogos, regras de manipulação
de texto e da área de transferência e funcionalidades reaproveitáveis DEVEM ser separadas em módulos
Python distintos dentro do pacote do complemento. Métodos e funções com alta complexidade lógica,
estado de interface ou fluxos não triviais DEVEM possuir docstring ou comentário simples em
português explicando propósito e comportamento. Comentários óbvios em métodos simples são proibidos.

Novas dependências exigem uma necessidade documentada e compatibilidade com o piso de Python e NVDA
definido pelo projeto.

### VI. Idioma da Documentação e dos Artefatos do Spec Kit

Todos os documentos, especificações e artefatos gerados pelo Spec Kit, incluindo `constitution.md`,
`spec.md`, `plan.md`, `tasks.md`, `research.md`, `data-model.md`, checklists e contratos, DEVEM ser
redigidos integralmente em Português do Brasil. Cabeçalhos, cenários, critérios de aceite, justificativas
e listas de tarefas DEVEM usar português claro. Termos técnicos consagrados e identificadores
obrigatórios de API podem permanecer em inglês.

### VII. Idioma e Nomenclatura do Código

Todos os métodos, funções, classes auxiliares, parâmetros e variáveis internas criados pelo projeto
DEVEM usar português claro, nomes descritivos e nenhuma abreviação obscura. A exceção é estrita:
assinaturas, métodos de ciclo de vida e hooks exigidos pela API do NVDA ou wxPython, como
`GlobalPlugin`, `__init__`, `terminate`, `script_*`, `event_*` e `GetValue`, DEVEM manter os nomes
originais em inglês exigidos pela compatibilidade. Essa exceção NÃO autoriza alterar nomes internos
ou nomes de APIs que não sejam exigidos pelo framework.

## Restrições Técnicas

- O complemento DEVE suportar Windows, Python 3.13 e NVDA 2026.3 ou posterior.
- A implementação DEVE usar os padrões existentes de global plugin, wxWidgets, NVDA UI e APIs de
  área de transferência.
- Todas as strings destinadas ao usuário final DEVEM usar tradução por meio de
  `addonHandler.initTranslation()` e `_()`.
- Nenhuma operação síncrona demorada pode bloquear a thread principal do NVDA.
- O processamento de texto pode considerar o limite aproximado de 300 KB; textos maiores NÃO DEVEM
  receber análise completa de formatação.
- O código gerado ou modificado DEVE obedecer às regras de formatação e análise estática do
  `pyproject.toml`, incluindo Ruff e Pyright.
- A estrutura de diretórios e os nomes de arquivos DEVEM permanecer compatíveis com o empacotamento
  automatizado por SCons e GitHub Actions.
- O projeto DEVE preservar os termos da licença GPL 2 e a atribuição de contribuição.

## Fluxo de Desenvolvimento

- Especificações de recursos e correções DEVEM identificar requisitos de acessibilidade, privacidade,
  comportamento de teclado, documentação e testes antes da implementação.
- Toda alteração funcional, correção de bug ou melhoria DEVE atualizar obrigatoriamente o
  changelog ou a documentação de versão antes que a tarefa seja considerada concluída.
- Implementações DEVEM preservar compatibilidade mínima, gestos existentes e recursos
  translatáveis, salvo migração definida explicitamente.
- Mudanças de complexidade ou dependências DEVEM ser justificadas na especificação e aprovadas
  durante a revisão.
- Pull requests DEVEM documentar o comportamento alterado e registrar os resultados dos testes,
  dos hooks do `prek`, da análise estática e do build do pacote.

## Governança

Esta constituição supera práticas informais do repositório. Alterações exigem justificativa
documentada, atualização da versão da constituição e revisão do mantenedor.

O versionamento semântico é obrigatório: MAJOR para remoções ou redefinições incompatíveis de
princípios ou governança; MINOR para princípios adicionados ou orientação materialmente ampliada;
PATCH para esclarecimentos, correções ou ajustes não semânticos. As revisões de conformidade
DEVEM verificar idioma, acessibilidade, privacidade, modularidade, documentação de complexidade,
cobertura de testes, compatibilidade com NVDA e geração do pacote.

**Versão**: 1.1.0 | **Ratificada**:
TODO(RATIFICATION_DATE): registrar a data original de adoção
| **Última Emenda**: 2026-11-28
