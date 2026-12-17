from datetime import date

import pytest
from fastmcp import Client, FastMCP

from mcp_fiscal_brasil.escalas import registrar_escalas, simular_escalas


async def test_comparacao_mcp() -> None:
    app = FastMCP("Escalas")
    registrar_escalas(app)
    async with Client(app) as client:
        result = await client.call_tool(
            "simular_escalas",
            {
                "data_inicio": "2026-12-28",
                "dias": 10,
                "minutos_por_turno": 420,
                "trabalhadores": 2,
            },
        )
    dados = result.structured_content
    assert dados["data_fim"] == "2027-01-06"
    assert [r["minutos_totais_equipe"] for r in dados["cenarios"]] == [7560, 6720, 5880]
    assert dados["cenarios"][1]["dias_de_folga"] == ["2027-01-02", "2027-01-03"]


def test_ciclo_parcial_bissexto() -> None:
    r = simular_escalas("2028-02-25", 5, 480)
    assert r.cenarios[-1].dias_de_folga == [date(2028, 2, 29)]
    assert r.cenarios[0].folgas_por_pessoa == 0


@pytest.mark.parametrize(
    "inicio,dias,minutos,pessoas",
    [
        ("2027-02-29", 1, 60, 1),
        ("9999-12-31", 2, 60, 1),
        ("2026-01-01", 0, 60, 1),
        ("2026-01-01", 367, 480, 1),
        ("2026-01-01", 1, 1441, 1),
        ("2026-01-01", 1, 480, 0),
    ],
)
def test_entradas_invalidas(inicio: str, dias: int, minutos: int, pessoas: int) -> None:
    with pytest.raises(ValueError):
        simular_escalas(inicio, dias, minutos, pessoas)
