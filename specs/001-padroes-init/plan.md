# Plano de Implementação: Padronizar `__init__.py`

**Branch**: `001-padroes-init` | **Data**: 2026-11-28 | **Spec**: [spec.md](./spec.md)

## Resumo

Padronizar os identificadores internos do módulo principal em Português do Brasil, preservando inteiramente os nomes exigidos pelo NVDA e wxPython. A implementação será uma refatoração nominal limitada ao módulo global plugin, aos testes unitários e ao changelog.

## Contexto Técnico

- **Idioma/Versão**: Python 3.13
- **Dependências principais**: NVDA 2026.3+, wxPython e APIs internas existentes
- **Armazenamento**: nenhum; histórico somente em memória, limitado a dez textos
- **Testes**: `unittest`, Ruff, Pyright e hooks `prek`
- **Plataforma alvo**: Windows
- **Tipo de projeto**: complemento global desktop para NVDA
- **Desempenho**: monitoramento a cada segundo e limite aproximado de análise de 300 KB
- **Restrições**: não bloquear a thread principal; não alterar a área de transferência antes de salvar
- **Escopo**: um módulo principal, testes mínimos e changelog

## Verificação da Constituição

- **Acessibilidade**: aprovada; gestos, foco, rótulos e teclado não serão alterados.
- **Privacidade**: aprovada; não haverá armazenamento ou transmissão nova.
- **Edição segura**: aprovada; salvar, cancelar e substituir edição não serão alterados.
- **Verificação automatizada**: aprovada; testes e análises serão executados.
- **Simplicidade**: aprovada; não haverá nova arquitetura.
- **Idioma**: aprovada como objetivo principal.
- **Compatibilidade**: nomes exigidos por NVDA/wxPython serão preservados.

Nenhuma violação exige rastreamento adicional de complexidade.

## Estrutura do Projeto

```text
addon/
└── globalPlugins/
    └── ClipBoardEditor/
        └── __init__.py

tests/
├── unit/
└── e2e/

specs/001-padroes-init/
├── plan.md
├── spec.md
├── checklists/
└── tasks.md

changelog.md
```

**Decisão de estrutura**: manter o projeto monomódulo e limitar a alteração ao módulo existente. Não serão criados contratos externos ou entidades persistentes.

## Estratégia de Nomenclatura

- Converter funções, parâmetros, atributos, variáveis, classes auxiliares e constantes criadas pelo projeto para nomes claros em Português do Brasil.
- Preservar `GlobalPlugin`, `__init__`, `terminate`, `script_*`, `event_*` e métodos exigidos por wxPython.
- Atualizar todas as declarações, ligações de eventos e chamadas internas em conjunto.
- Adicionar explicação somente a fluxos não triviais de formatação, histórico, monitoramento e substituição de edição.

## Validação

1. Testes unitários mínimos para detecção e formatação.
2. Suite `unittest` existente.
3. Ruff, Pyright e hooks `prek`.
4. Build SCons e pacote `.nvda-addon`.
5. Revisão do diff para assegurar ausência de mudanças de gesto, texto visível, privacidade ou comportamento.
