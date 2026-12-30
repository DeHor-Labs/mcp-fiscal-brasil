"""Composição da estimativa na transição, inclusive no contrato MCP."""

import pytest
from fastmcp import Client

from mcp_fiscal_brasil.agentic.reforma import simular_transicao_reforma_tributaria
from mcp_fiscal_brasil.server import app


async def test_transicao_mcp_sem_dupla_contagem() -> None:
    async with Client(app) as client:
        resultado = await client.call_tool(
            "simular_transicao_reforma_tributaria",
            {"faturamento_anual": 1_000_000, "setor": "comercio", "regime_atual": "Lucro Real"},
        )
    resposta = resultado.structured_content
    assert resposta is not None
    anos = {r["ano"]: r for r in resposta["resultados_por_ano"]}
    for ano, cbs, carga_nova, total in ((2027, 10.4, 10.5, 225000), (2028, 8.7, 8.8, 208000)):
        r = anos[ano]
        assert r["ibs_estadual_pct"] == r["ibs_municipal_pct"] == 0.05
        assert r["ibs_pct"] == 0.1
        assert r["cbs_pct"] == cbs
        assert r["carga_regime_novo_pct"] == carga_nova
        assert r["carga_total_reais"] == total
        assert "0,05%" in r["nota_ano"]
    assert anos[2026]["compensacao_assumida_pct"] == 1
    assert all(r["compensacao_assumida_pct"] == 0 for r in list(anos.values())[1:])
    assert anos[2026]["ibs_pct"] == 0.1
    assert anos[2026]["cbs_pct"] == 0.9
    assert anos[2026]["carga_regime_novo_pct"] == 0
    assert anos[2029]["ibs_pct"] == 1.77
    assert "ibs_municipal_pct" not in anos[2033]
    assert "344" in str(resposta["fontes"])
    assert "347" in str(resposta["fontes"])


@pytest.mark.parametrize("valor", [float("inf"), float("nan")])
def test_rejeita_faturamento_nao_finito(valor: float) -> None:
    with pytest.raises(ValueError, match="faturamento"):
        simular_transicao_reforma_tributaria(valor, "serviços", "Lucro Real")
