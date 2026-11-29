# Todo List Web

Lista de tarefas web simples, em pt-BR, para um único usuário local. Construída com Python 3.12 + Flask (renderização no servidor, sem JavaScript) + SQLite, e testada com behave (BDD) e pytest.

## Funcionalidades

- Criar, listar, concluir/reabrir, editar e excluir tarefas
- Filtrar por todas, pendentes ou concluídas
- Contador de pendentes
- Limpar tarefas concluídas
- Dados persistidos em SQLite entre reinícios

## Requisitos

- [uv](https://docs.astral.sh/uv/) (gerencia o Python 3.12 e as dependências)

## Como executar

```bash
uv sync
uv run flask --app todo run
```

Acesse <http://127.0.0.1:5000>.

## Testes e qualidade

| Ação | Comando |
|---|---|
| Testes unitários | `uv run pytest` |
| Suite BDD completa | `uv run behave` |
| Suite BDD por tag | `uv run behave --tags=@US-001` |
| Lint / formatação | `uv run ruff check . && uv run ruff format --check .` |

## Estrutura

```
src/todo/        código da aplicação
features/        cenários BDD (.feature) e steps
tests/           testes unitários
docs/            PRD, arquitetura, changelog, planos e validações
```

## Desenvolvimento com o plugin `senai-sdlc`

Este projeto é desenvolvido com o [Claude Code](https://claude.com/claude-code) e o plugin [senai-sdlc](https://github.com/pxcx/senai-sdlc), um harness de desenvolvimento guiado por PRD.

### Instalação

O plugin já está configurado em `.claude/settings.json`. Ao abrir o Claude Code na pasta do projeto e confiar nela, aceite a instalação do marketplace `senai-sdlc` e do plugin. Para conferir ou instalar manualmente, use `/plugin`.

### Fluxo básico

1. **`/projetar <ideia>`**: descreva uma mudança ou nova funcionalidade. O plugin conduz uma entrevista, atualiza o [PRD](docs/PRD.md) e a [Arquitetura](docs/ARCHITECTURE.md) e gera planos numerados em `docs/plans/`. Abre um PR `design/*`.
2. **`/implementar`**: implementa o próximo plano pendente, começando pelos cenários BDD (red → green), e abre um PR `plan/*`. É um plano por vez: faça o merge e rode de novo até `docs/plans/` esvaziar.
3. **`/validar`**: valida a aplicação inteira (cobertura do PRD, arquitetura, segurança, vazamento de recursos e regressão), grava o relatório em `docs/validation/` e, se houver falhas, gera planos de correção. Abre um PR `validation/*`.

Regra principal: nenhuma mudança de comportamento sem uma US/CA correspondente no PRD. Por isso, mudanças passam por `/projetar` antes de `/implementar`. Veja as demais regras em [AGENTS.md](AGENTS.md).

## Documentação

- [PRD](docs/PRD.md): requisitos, histórias de usuário e critérios de aceite
- [Arquitetura](docs/ARCHITECTURE.md): stack, ADRs e comandos
- [Changelog](docs/CHANGELOG.md)
- [AGENTS.md](AGENTS.md): guia para agentes de IA e fluxo de trabalho `senai-sdlc`
