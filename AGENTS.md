# AGENTS.md

Guia de entrada para agentes de IA neste repositório. Leia apenas o que a tarefa exigir (progressive disclosure).

## O que é este projeto

Todo List web simples, em pt-BR, para um único usuário local: Python 3.12 + Flask (renderização no servidor, sem JavaScript, interface responsiva conforme `docs/mockups/`) + SQLite, testado com behave e pytest.

## Onde está cada coisa

| Preciso saber… | Leia |
|---|---|
| O que a aplicação deve fazer (USs, CAs, RFs, RNFs, fora de escopo) | [docs/PRD.md](docs/PRD.md) |
| Como ela é construída, stack, ADRs e **comandos de build/teste** | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| O que já mudou e quando | [docs/CHANGELOG.md](docs/CHANGELOG.md) |
| O que falta implementar (em ordem) | `docs/plans/*.md` |
| O que já foi implementado | `docs/plans/done/` |
| Últimos relatórios de validação | `docs/validation/` |

## Fluxo de trabalho (plugin `senai-sdlc`)

1. `/projetar <ideia>` — atualiza PRD/ARCHITECTURE e gera planos em `docs/plans/` (PR `design/*`).
2. `/implementar` — implementa o próximo plano (BDD primeiro) e abre PR `plan/*`. Um plano por vez; rode de novo após o merge.
3. `/validar` — valida o estado completo da aplicação (PR `validation/*`).

## Regras

- Idioma dos documentos: **pt-BR**. Gherkin: palavras-chave em inglês (`Feature`, `Scenario`, `Given`, `When`, `Then`, `And`), texto dos passos em pt-BR.
- Todo cenário BDD é tagueado com a US e o CA que cobre: `@US-001` na Feature, `@US-001.CA-02` no Scenario. Única exceção: cenários de verificação técnica tagueados `@smoke` (ex.: bootstrap), que não cobrem CA.
- IDs de US/CA/RF/RNF/ADR são imutáveis.
- Use somente os comandos da seção **Comandos** do `docs/ARCHITECTURE.md`.
- Nenhuma mudança de comportamento sem US/CA correspondente no PRD.
