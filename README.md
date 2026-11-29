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

## Documentação

- [PRD](docs/PRD.md): requisitos, histórias de usuário e critérios de aceite
- [Arquitetura](docs/ARCHITECTURE.md): stack, ADRs e comandos
- [Changelog](docs/CHANGELOG.md)
- [AGENTS.md](AGENTS.md): guia para agentes de IA e fluxo de trabalho `senai-sdlc`
