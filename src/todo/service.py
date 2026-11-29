"""Regras de negócio e validação das tarefas."""

import math
from datetime import date

from flask import current_app

from todo import repository

TAMANHO_MAXIMO_TITULO = 200
TAMANHO_PAGINA = 20
MSG_TITULO_OBRIGATORIO = "O título é obrigatório."
MSG_TITULO_LONGO = "O título deve ter no máximo 200 caracteres."
FILTROS = ("todas", "pendentes", "concluidas")
OPCOES_FILTRO = (
    ("todas", "Todas"),
    ("pendentes", "Pendentes"),
    ("concluidas", "Concluídas"),
)
DIAS_DA_SEMANA = (
    "Segunda-feira",
    "Terça-feira",
    "Quarta-feira",
    "Quinta-feira",
    "Sexta-feira",
    "Sábado",
    "Domingo",
)
MESES = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)
MESES_CURTOS = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")
TITULOS_FILTRO = {
    "todas": "Todas as tarefas",
    "pendentes": "Tarefas pendentes",
    "concluidas": "Tarefas concluídas",
}
_CONCLUIDA_POR_FILTRO = {"todas": None, "pendentes": False, "concluidas": True}


class ErroValidacao(ValueError):
    def __init__(self, mensagem: str) -> None:
        super().__init__(mensagem)
        self.mensagem = mensagem


def validar_titulo(bruto: str | None) -> str:
    titulo = (bruto or "").strip()
    if not titulo:
        raise ErroValidacao(MSG_TITULO_OBRIGATORIO)
    if len(titulo) > TAMANHO_MAXIMO_TITULO:
        raise ErroValidacao(MSG_TITULO_LONGO)
    return titulo


def normalizar_filtro(valor) -> str:
    return valor if valor in FILTROS else "todas"


def concluida_do_filtro(filtro) -> bool | None:
    return _CONCLUIDA_POR_FILTRO[normalizar_filtro(filtro)]


def formatar_data(data: date) -> dict[str, str]:
    dia = DIAS_DA_SEMANA[data.weekday()]
    return {
        "iso": data.isoformat(),
        "completa": f"{dia}, {data.day} de {MESES[data.month - 1]}",
        "curta": f"{dia}, {data.day} {MESES_CURTOS[data.month - 1]}",
    }


def hoje() -> date:
    return current_app.config["HOJE"]()


def titulo_do_filtro(filtro) -> str:
    return TITULOS_FILTRO[normalizar_filtro(filtro)]


def criar_tarefa(titulo_bruto: str | None) -> int:
    return repository.criar_tarefa(validar_titulo(titulo_bruto))


def contar_tarefas(filtro=None) -> int:
    return repository.contar_tarefas(concluida_do_filtro(filtro))


def calcular_total_paginas(total_tarefas: int) -> int:
    return max(1, math.ceil(total_tarefas / TAMANHO_PAGINA))


def total_paginas(filtro=None) -> int:
    return calcular_total_paginas(contar_tarefas(filtro))


def normalizar_pagina(valor, ultima: int | None = None) -> int:
    try:
        pagina = int(valor)
    except (TypeError, ValueError):
        return 1
    pagina = max(pagina, 1)
    if ultima is not None:
        pagina = min(pagina, ultima)
    return pagina


def listar_tarefas(filtro=None, pagina: int = 1):
    return repository.listar_tarefas(
        concluida_do_filtro(filtro),
        limite=TAMANHO_PAGINA,
        deslocamento=(pagina - 1) * TAMANHO_PAGINA,
    )


def alternar_tarefa(tarefa_id: int) -> bool:
    return repository.alternar_tarefa(tarefa_id)


def contar_pendentes() -> int:
    return repository.contar_pendentes()


def contagens_por_filtro() -> dict[str, int]:
    pendentes = contar_pendentes()
    concluidas = contar_concluidas()
    return {"todas": pendentes + concluidas, "pendentes": pendentes, "concluidas": concluidas}


def progresso(contagens: dict[str, int]) -> dict[str, int]:
    total = contagens["todas"]
    return {"concluidas": contagens["concluidas"], "total": total, "maximo": max(total, 1)}


def obter_tarefa(tarefa_id: int):
    return repository.obter_tarefa(tarefa_id)


def editar_titulo(tarefa_id: int, titulo_bruto: str | None) -> bool:
    return repository.atualizar_titulo(tarefa_id, validar_titulo(titulo_bruto))


def excluir_tarefa(tarefa_id: int) -> bool:
    return repository.excluir_tarefa(tarefa_id)


def contar_concluidas() -> int:
    return repository.contar_concluidas()


def limpar_concluidas() -> int:
    return repository.limpar_concluidas()
