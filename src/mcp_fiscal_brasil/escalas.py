"""Simulação de capacidade em ciclos fixos, sem interpretação de normas trabalhistas."""

from datetime import date, timedelta
from typing import Annotated, Literal

from fastmcp import FastMCP
from pydantic import BaseModel, Field, validate_call


class Cenario(BaseModel):
    escala: Literal["6x1", "5x2", "4x3"]
    turnos_por_pessoa: int
    folgas_por_pessoa: int
    minutos_totais_equipe: int
    minutos_semanais_por_pessoa: int
    dias_de_folga: list[date]


class Comparacao(BaseModel):
    data_inicio: date
    data_fim: date
    trabalhadores: int
    minutos_por_turno: int
    cenarios: list[Cenario]
    avisos: list[str]


@validate_call
def simular_escalas(
    data_inicio: Annotated[str, Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")],
    dias: Annotated[int, Field(strict=True, ge=1, le=366)],
    minutos_por_turno: Annotated[int, Field(strict=True, ge=1, le=1440)],
    trabalhadores: Annotated[int, Field(strict=True, ge=1, le=1_000_000)] = 1,
) -> Comparacao:
    """Compare capacidade e folgas de 6x1, 5x2 e 4x3 com o mesmo turno líquido.

    Informe o primeiro dia de trabalho (AAAA-MM-DD), duração em dias corridos,
    minutos efetivos por turno e tamanho da equipe. Todos iniciam na mesma fase.
    Apenas simulação operacional, sem determinar legalidade, salário ou horas extras.
    """
    try:
        inicio = date.fromisoformat(data_inicio)
        fim = inicio + timedelta(days=dias - 1)
    except (ValueError, OverflowError) as exc:
        raise ValueError("Informe uma data válida e um período dentro do calendário.") from exc

    cenarios = []
    ciclos: dict[Literal["6x1", "5x2", "4x3"], int] = {"6x1": 6, "5x2": 5, "4x3": 4}
    for escala, jornadas in ciclos.items():
        folgas = [inicio + timedelta(days=i) for i in range(dias) if i % 7 >= jornadas]
        turnos = dias - len(folgas)
        cenarios.append(
            Cenario(
                escala=escala,
                turnos_por_pessoa=turnos,
                folgas_por_pessoa=len(folgas),
                minutos_totais_equipe=turnos * minutos_por_turno * trabalhadores,
                minutos_semanais_por_pessoa=jornadas * minutos_por_turno,
                dias_de_folga=folgas,
            )
        )
    return Comparacao(
        data_inicio=inicio,
        data_fim=fim,
        trabalhadores=trabalhadores,
        minutos_por_turno=minutos_por_turno,
        cenarios=cenarios,
        avisos=[
            "Toda a equipe inicia no primeiro dia do ciclo. Não há revezamento ou ajuste por feriados.",
            "Capacidade teórica. Verifique jornada, descansos e convenções coletivas antes de aplicar.",
        ],
    )


def registrar_escalas(app: FastMCP) -> None:
    app.tool(
        simular_escalas,
        annotations={
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    )


def main() -> None:
    app = FastMCP("Escalas Brasil")
    registrar_escalas(app)
    app.run(transport="stdio")


if __name__ == "__main__":
    main()
